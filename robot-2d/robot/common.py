"""Outils communs : clés (variables d'environnement), appels HTTP, IA texte (Gemini puis Agnès)."""
import os, json, time, urllib.request, urllib.error

UA = {"User-Agent": "Mozilla/5.0"}


def env(name):
    v = os.environ.get(name, "").strip()
    if not v:
        raise SystemExit(f"Secret manquant : {name}")
    return v


def http(url, data=None, headers=None, timeout=300, tries=6, raw=False):
    h = dict(UA)
    h.update(headers or {})
    body = json.dumps(data).encode() if isinstance(data, (dict, list)) else data
    if isinstance(data, (dict, list)):
        h.setdefault("Content-Type", "application/json")
    last = None
    for i in range(tries):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, data=body, headers=h), timeout=timeout)
            b = r.read()
            return b if raw else json.loads(b)
        except urllib.error.HTTPError as e:
            last = f"HTTP {e.code} {e.read()[:300]!r}"
            if e.code in (400, 401, 402, 403, 404):
                break
        except Exception as e:  # réseau, timeout
            last = repr(e)
        time.sleep(min(90, 8 * (i + 1)))
    raise RuntimeError(f"{url.split('?')[0]} : {last}")


def gemini(prompt, json_mode=True):
    key = env("GEMINI_API_KEY")
    model = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash")
    body = {"contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.9, "maxOutputTokens": 32000}}
    if json_mode:
        body["generationConfig"]["responseMimeType"] = "application/json"
    r = http(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}", body, tries=4)
    return "".join(p.get("text", "") for p in r["candidates"][0]["content"]["parts"])


def agnes_text(prompt):
    key = env("AGNES_API_KEY")
    body = {"model": os.environ.get("AGNES_TEXT_MODEL", "agnes-3.0-pro"),
            "messages": [{"role": "user", "content": prompt}], "temperature": 0.9}
    r = http("https://apihub.agnes-ai.com/v1/chat/completions", body,
             headers={"Authorization": f"Bearer {key}"}, tries=4, timeout=600)
    return r["choices"][0]["message"]["content"]


def llm(prompt, json_mode=True):
    """Gemini d'abord, Agnès en secours. Renvoie du texte (ou un objet si json_mode)."""
    errs = []
    for name, fn in (("gemini", gemini), ("agnes", agnes_text)):
        if name == "gemini" and not os.environ.get("GEMINI_API_KEY"):
            continue
        for _ in range(2):
            try:
                t = fn(prompt, json_mode) if name == "gemini" else fn(prompt)
                if not json_mode:
                    return t
                t = t.strip()
                if t.startswith("```"):
                    t = t.split("\n", 1)[1].rsplit("```", 1)[0]
                a, b = t.find("{"), t.rfind("}")
                return json.loads(t[a:b + 1])
            except Exception as e:
                errs.append(f"{name}: {e}")
        print("IA texte en échec :", errs[-1])
    raise RuntimeError("Aucune IA texte n'a répondu : " + " | ".join(errs))
