#!/usr/bin/env python3
"""borda_escola.py COPIA [--aplicar | --desfazer] - P206: devolve a borda verde dos feiticos da escola do mago especialista na criacao (pc-linux, 25/12/2026).

O jogo so deixa seguir com um feitico da escola aprendido e memorizado, e o texto (fala 24318) manda procurar a "borda verde". A interface do IWD2 perdeu essa borda.
Poe um quinto quadro na UI2MAGQ.BAM (o vermelho de "escolhido" com vermelho e verde trocados) e o usa nas duas telas do ui.menu. Sem opcao so diz o que mudaria.
Saida 0 = feito ou ja certo; 1 = falta aplicar; 2 = a tela mudou e o conserto nao se encaixa.
"""
import argparse
import re
import sys
from pathlib import Path

ESCOLHER_ANTES = "\treturn m and (m.known and 3 or m.enabled and 2) or 0\nend\n"
ESCOLHER = """\treturn m and (m.known and 3 or m.enabled and 2 or ui2DaEscola(m) and 4) or 0
end
-- 4 da escola do especialista, que ele tem de memorizar; 2 ja memorizada
function ui2QuadroMemoriza(i)
	local m = chargen.choose_spell[i]
	return m and (ui2DaEscola(m) and 4 or m.count > 0 and 2) or 0
end
function ui2DaEscola(m)
	local nivel = spellBook[chargen.currentSpellLevelChoice]
	return nivel and nivel[m.key] and nivel[m.key].specialist
end
"""
MEMORIZA = re.compile(r"chargen\.choose_spell\[(ui2NaGrade\(rowNumber, \d\))\] and chargen\.choose_spell\[\1\]\.count > 0 and 2 or 0")


def tela(t):
    """o ui.menu com a borda; ValueError se nao se encaixa"""
    if "ui2QuadroMemoriza" in t:
        return t
    i = t.find("name 'CHARGEN_MEMORIZE_MAGE'")
    f = t.find("\nmenu\n", i)
    novo, n = MEMORIZA.subn(r"ui2QuadroMemoriza(\1)", t[i:f])
    if i < 0 or f < 0 or n != 6 or t.count(ESCOLHER_ANTES) != 1:
        raise ValueError(f"a tela mudou: {n} quadros de 6 no memorizar, {t.count(ESCOLHER_ANTES)} funcao de 1")
    return (t[:i] + novo + t[f:]).replace(ESCOLHER_ANTES, ESCOLHER)


def quadros(eet, b):
    """a UI2MAGQ com o quinto quadro"""
    sys.path.insert(0, str(eet / "ferramentas"))
    import iwd2_ui
    import telas_iwd2
    from PIL import Image
    m = telas_iwd2.Bam(b)
    qs = [m.quadro(q).convert("RGBA") for q in m.ciclos[0]]
    if len(qs) == 5:
        return b
    r, g, z, a = qs[2].split()
    return iwd2_ui.gravar_bam([[*qs, Image.merge("RGBA", (g, r, z, a))]])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("--aplicar", action="store_true")
    ap.add_argument("--desfazer", action="store_true")
    ap.add_argument("--eet", type=Path, default=Path.home() / "Projetos/Enhanced Edition Trilogy (EET)")
    o = ap.parse_args()
    if not o.copia.resolve().name.startswith("_prova"):
        ap.error("so em copia _prova-*")
    ov, guarda = o.copia / "override", o.copia / ".borda-escola"
    nomes = {p.name.lower(): p for p in ov.iterdir() if p.name.lower() in ("ui.menu", "ui2magq.bam")}
    if o.desfazer:
        for p in guarda.iterdir() if guarda.is_dir() else ():
            p.replace(ov / p.name)
        print("desfeito")
        return 0
    menu, bam = nomes["ui.menu"], nomes["ui2magq.bam"]
    try:
        novo = {menu: tela(menu.read_bytes().decode("utf-8")).encode("utf-8"), bam: quadros(o.eet, bam.read_bytes())}
    except ValueError as e:
        print(e)
        return 2
    muda = {p: b for p, b in novo.items() if p.read_bytes() != b}
    print(*(f"muda {p.name}" for p in muda) if muda else ["ja esta certo"], sep="\n")
    if muda and o.aplicar:
        guarda.mkdir(exist_ok=True)
        for p, b in muda.items():
            p.replace(guarda / p.name)  # arquivo novo: o original pode ser ligado ao de outra copia
            p.write_bytes(b)
        print("aplicado")
    return int(bool(muda) and not o.aplicar)


if __name__ == "__main__":
    sys.exit(main())
