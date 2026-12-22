"""sous_titres : garde les temps de la transcription, mais affiche TOUJOURS les mots exacts du script."""
import re, difflib, unicodedata


def mots_script(texte):
    t = re.sub(r"\[.*?\]", " ", texte).replace("…", " ").replace("’", "'")
    return [w for w in t.split() if re.search(r"\w", w)]


def cle(w):
    w = unicodedata.normalize("NFD", w.lower())
    return re.sub(r"[^a-z0-9]", "", w)


def caler(mots, texte, a, b):
    """mots = transcription [(mot, début, fin)] ; renvoie les mots du script calés entre a et b"""
    ws = mots_script(texte)
    tr = [m for m in mots if a - .08 <= m[1] < b]
    out = []

    def repartir(lst, t0, t1):
        n, tot = 0, sum(len(w) + 2 for w in lst)
        for w in lst:
            d = t0 + (t1 - t0) * n / tot
            n += len(w) + 2
            out.append((w, d, t0 + (t1 - t0) * n / tot))
    if not tr:
        repartir(ws, a, b)
        return out
    for op, i0, i1, j0, j1 in difflib.SequenceMatcher(None, [cle(m[0]) for m in tr], [cle(w) for w in ws], autojunk=False).get_opcodes():
        if op == "equal" or (op == "replace" and i1 - i0 == j1 - j0):
            out += [(ws[j], tr[i][1], tr[i][2]) for i, j in zip(range(i0, i1), range(j0, j1))]
        elif op == "replace":
            repartir(ws[j0:j1], tr[i0][1], tr[i1 - 1][2])
        elif op == "insert":                               # mot du script que la transcription a raté : juste avant le suivant
            t0 = tr[i0 - 1][2] if i0 else a
            t1 = tr[i0][1] if i0 < len(tr) else b
            if t1 - t0 < .12 * (j1 - j0):
                t0 = max(a, t1 - .16 * (j1 - j0))
            repartir(ws[j0:j1], t0, t1)
    return sorted(out, key=lambda x: x[1])


if __name__ == "__main__":
    t = [("Un", 1.0, 1.2), ("maître.", 1.2, 1.6), ("Le", 2.0, 2.1), ("gant", 2.1, 2.4), ("frôle", 2.4, 2.7), ("s'ajoute.", 2.7, 3.2)]
    r = caler(t, "[x] Un mètre. Le gant frôle sa joue.", 1.0, 3.3)
    print(r)
    assert [w for w, _, _ in r] == ["Un", "mètre.", "Le", "gant", "frôle", "sa", "joue."]
