#!/usr/bin/env python3
"""provar_folha_p129.py - P129 e P121 da EET, numa CÓPIA: ícone, boneco do inventário e boneco do mapa do mesmo item lado a lado, com a pessoa na cor comum e pintada pela janela de cores.

A janela pinta a PESSOA (magias UVK<parte><cor>, as mesmas que ela lança); a cor própria do item não pode mudar com isso. Três partidas, cinco pessoas cada; os itens vão sem classe nem atributo proibido.
Uso: python3 provar_folha_p129.py COPIA DESTINO --base SAVE --equipe SAVE [--casos escudos,armas,elmos] [--so-folha]
Saída 0 = todas as fotos e nenhum erro no jogo; 1 = faltou; 2 = uso errado. A folha.png é para OLHAR: o programa não julga a cor da foto."""
import argparse
import struct
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(Path.home() / "Projetos-locais/Enhanced Edition Trilogy (EET)/ferramentas")]
import provar_corpos as pcs  # noqa: E402
from estocada_antiga import Bam  # noqa: E402
from icones_certos import desenha  # noqa: E402
from lojas_itens import Leitor  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

H, M = 0x6100, 0x6110  # homem e mulher
# caso: [(nome, item, corpo, sexo)]
ITENS = {
    "escudos": [("Presa Vermelha", "Z0SHLDRF", H, 1), ("azul", "SHLD27", H, 1), ("aço negro", "SHLD31A", M, 2), ("branco e vermelho", "REVENAN", H, 1), ("verde", "SHLD25", M, 2)],
    "armas": [("mangual", "BLUN30", H, 1), ("cajado", "STAF24", M, 2), ("ouro vermelho", "Z0SWDBRC", H, 1), ("lápis-lazúli", "Z0MACEAR", H, 1), ("arco", "BOW25", M, 2)],
    "elmos": [("crista vermelha", "HELM16", H, 1), ("dragão", "HELM21", H, 1), ("HELM02 (H4)", "HELM02", M, 2), ("HELM09 (H3)", "HELM09", H, 1), ("bordão (QS)", "Z0STAF80", H, 1)],
    # P127 (1160): a cor de partida de quem não tinha nenhuma
    "inicial": [("arco", "Z0BOWL88", H, 1), ("escudo C2", "SHLD05", M, 2), ("elmo H5", "HELM05", H, 1), ("cajado", "STAF18", H, 1), ("cimitarra de gelo", "MISC9Q", M, 2)],
}
QUERO = {"M": (190, 60, 190), "N": (60, 170, 60), "P": (40, 70, 200), "S": (200, 160, 30), "L": (190, 40, 40), "A": (40, 160, 170)}  # parte: cor viva; a tinta do jogo mais perto dela
TINTA = {}
CASO = {"SHLD": "SLOT_SHIELD", "REVE": "SLOT_SHIELD", "Z0SH": "SLOT_SHIELD", "HELM": "SLOT_HELMET", "AROW": "SLOT_AMMO"}


def copias(itens=ITENS):
    """{código de prova: item}; o começo do nome diz o lugar ao provar_corpos.fases"""
    return {f"UVX{i:X}{j}": z[1] for i, gente in enumerate(itens.values()) for j, z in enumerate(gente)}


def montar(itens=ITENS):
    """os casos no formato do provar_corpos: escudo e elmo vão com uma espada na mão, arco com flecha"""
    de = {v: k for k, v in copias(itens).items()}
    out = {}
    for caso, gente in itens.items():
        out[caso] = [(nome, corpo, sexo, ("SW1H01", de[r]) if r[:4] in CASO else ("AROW01", de[r]) if "BOW" in r[:5] else (de[r],), None) for nome, r, corpo, sexo in gente]
    return out


def fases(gente, x, y, _inventario=True):
    out = [(600, "uvLog('comeca')")] + [(120, pcs.eval_(f'ActionOverride("{pcs.v.MARCA}{i}",JumpToPoint([{x + 62 * i - 40}.{y + (i % 2) * 34}]))')) for i in range(5)]
    out += [(300, pcs.eval_(f"MoveViewPoint([{x + 84}.{y}],INSTANT)"))]
    livres = copias()
    for i, (_, _, _, itens, _) in enumerate(gente):
        quem = f"{pcs.v.MARCA}{i}"
        for r in itens:
            lugar = CASO.get(livres.get(r, r)[:4], "SLOT_WEAPON")
            out += [(250, pcs.eval_(f'ActionOverride("{quem}",GiveItemCreate("{r}",Myself,20,0,0))')), (450, pcs.eval_(f'ActionOverride("{quem}",XEquipItem("{r}",Myself,{lugar},EQUIP))'))]
    for vez in ("comum", "pintada"):
        if vez == "pintada":
            out += [(60, pcs.eval_(f'ActionOverride("{pcs.v.MARCA}{i}",ReallyForceSpellRES("UVK{p}{c:02X}",Myself))')) for i in range(5) for p, c in TINTA.items()]
        out += [(40, pcs.eval_(f'ActionOverride("{pcs.v.MARCA}{i}",Face(0))')) for i in range(5)]  # de frente: lançar a magia vira a pessoa e escondia o escudo
        out += [(3500, f"uvLog('mapa{vez}')")] + [(3500, f"Infinity_OnPortraitLClick({i}) uvLog('{vez}{i}')") for i in range(1, 6)]
    return out + [(1500, "uvLog('acabou')")]


def passos():
    return " ".join(f"log:UVREF.mapa{v} espera:0.5 foto:{v} espera:1 foto:{v}-1s " + " ".join(f"log:UVREF.{v}{i} espera:0.3 tecla:i espera:1.2 foto:{v}{i} tecla:i" for i in range(1, 6)) for v in ("comum", "pintada")) + " log:UVREF.acabou"


def folha(copia, destino, itens=ITENS):
    """por caso: a faixa do mapa (comum em cima, pintada embaixo; à direita a mesma 1 s depois, porque o brilho pulsa) e, por item, ícone, inventário comum e inventário pintado"""
    mapa, inv, falta = (500, 296, 800, 416), (550, 120, 730, 330), []
    im = Image.new("RGB", (2400, len(itens) * 1290), (90, 90, 90))
    d, l = ImageDraw.Draw(im), Leitor(copia)

    def poe(arq, corte, tam, onde):
        if arq.is_file():
            im.paste(Image.open(arq).convert("RGB").crop(corte).resize(tam, Image.NEAREST), onde)
        else:
            falta.append(str(arq))
    for k, (caso, gente) in enumerate(itens.items()):
        y0 = 1290 * k
        for v, vez in enumerate(("comum", "pintada")):
            for w, quando in enumerate(("", "-1s")):
                poe(destino / caso / f"{vez}{quando}.png", mapa, (1190, 476), (1200 * w, y0 + 18 + 494 * v))
                d.text((4 + 1200 * w, y0 + 4 + 494 * v), f"{caso}: mapa, pessoa {vez}{quando}", fill=(255, 255, 0))
        for i, (nome, r, *_x) in enumerate(gente):
            x0 = 480 * i
            b = l.ler(r.lower(), "itm")
            ic = desenha(Bam(l.ler(b[0x3A:0x42].split(b"\0")[0].decode("latin1").lower(), "bam")))
            e = 130 / max(ic.size)
            im.paste(ic.resize((int(ic.width * e), int(ic.height * e)), Image.NEAREST), (x0 + 5, y0 + 1014))
            for v, vez in enumerate(("comum", "pintada")):
                poe(destino / caso / f"{vez}{i + 1}.png", inv, (168, 196), (x0 + 140 + 170 * v, y0 + 1014))
            d.text((x0 + 5, y0 + 996), f"{nome} ({r}): ícone, comum, pintada", fill=(255, 255, 0))
    im.save(destino / "folha.png")
    print(*(f"SEM FOTO: {f}" for f in falta), destino / "folha.png", sep="\n")
    return int(bool(falta))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--casos", default="escudos,armas,elmos", help="há também: inicial")
    ap.add_argument("--so-folha", action="store_true")
    a = ap.parse_args(argv)
    itens = {c: ITENS[c] for c in a.casos.split(",")}
    if a.so_folha:
        return folha(a.copia, a.destino, itens)
    if not (a.base and a.equipe):
        ap.error("faltam --base e --equipe")
    # o provar_corpos monta as pessoas, põe e tira os itens de prova e roda as partidas; aqui mudam as fases, as fotos e a folha
    graus = pcs.ga.degrades(pcs.ga.Fonte(a.copia))
    TINTA.update({k: pcs.perto(graus, c) for k, c in QUERO.items()})
    print("pintada com", TINTA)
    pcs.CASOS, pcs.fases, pcs.passos = montar(), fases, lambda _inventario: passos()
    pcs.LIVRES = {**pcs.LIVRES, **copias()}
    pcs.folha = lambda *_a, **_k: 0
    r = pcs.main([str(a.copia), str(a.destino), "--base", str(a.base), "--equipe", str(a.equipe), "--casos", a.casos])
    return folha(a.copia, a.destino, itens) or r


if __name__ == "__main__":
    sys.exit(main())
