# fontes.py : letra da legenda e dos letreiros. Usa a do sistema se existir; senao, a Archivo Black que vem junto (licenca livre OFL)
import os; D=os.path.dirname(os.path.abspath(__file__)); LIVRE=D+'/fontes/ArchivoBlack-Regular.ttf'
def acha(*L):
    for f in L:
        if os.path.exists(f): return f
    return LIVRE
def legenda(): return acha('/System/Library/Fonts/Supplemental/Arial Black.ttf','C:/Windows/Fonts/ariblk.ttf')
def letreiro(): return acha('/System/Library/Fonts/Supplemental/Rockwell.ttc','C:/Windows/Fonts/ROCKB.TTF')
def skia_letreiro():
    import skia; f=letreiro()
    for n in ('Rockwell','American Typewriter'):
        t=skia.Typeface(n,skia.FontStyle.Bold())
        if t and n.lower().split()[0] in t.getFamilyName().lower(): return t
    return skia.Typeface.MakeFromFile(f) or skia.Typeface.MakeFromFile(LIVRE)
