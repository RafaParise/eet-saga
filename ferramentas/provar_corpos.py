#!/usr/bin/env python3
"""provar_corpos.py - P119, P134, P143, P144, numa COPIA: os corpos novos em jogo, com arma, escudo e elmo na escala: parados, em luta, mortos e no inventario.

Uma partida por caso, varias ao mesmo tempo, cinco pessoas cada: a ficha do save ja traz o numero do corpo, o jogo desenha. Fotos e folha.png no destino; a folha e para olhar.
Uso: python3 ferramentas/provar_corpos.py COPIA DESTINO --base SAVE --equipe SAVE [--so-folha]
"""
import argparse
import shutil
import struct
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gerar_aparencias as ga  # noqa: E402
import gerar_magias_iwd2 as gm  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_classes as pc  # noqa: E402
import provar_progressao as g  # noqa: E402
import provar_volta as v  # noqa: E402
from provar_reforma import eval_  # noqa: E402

VERDE, OGRO, PELO, AZUL, ROSA = (104, 128, 60), (150, 120, 70), (140, 95, 55), (80, 110, 160), None
# caso: [(nome, numero do corpo, sexo, itens, cor da pele)]
FERRO, ARCO, MAGO = ("SW1H01", "SHLD01", "HELM01"), ("BOW01", "AROW01"), ("STAF01",)
CASOS = {
    "a": [("gnomo", 0x6104, 1, FERRO, ROSA), ("gnoma maga", 0x6214, 2, MAGO, ROSA), ("meio-orc", 0x6105, 1, ("AX1H01", "HELM01"), VERDE), ("meia-orc ladra", 0x6315, 2, ARCO, VERDE), ("orc", 0x61C0, 1, FERRO, VERDE)],
    "b": [("orquisa", 0x61C1, 2, FERRO, VERDE), ("goblin ladrao", 0x63C2, 1, ("SW1H07",), VERDE), ("goblina", 0x61C3, 2, FERRO, VERDE), ("ogro", 0x61C4, 1, ("SW2H01",), OGRO), ("ogra", 0x61C5, 2, FERRO, OGRO)],
    "d": [("hobgoblin", 0x61C6, 1, FERRO, OGRO), ("hobgoblina ladra", 0x63C7, 2, ARCO, OGRO), ("kobold", 0x61C8, 1, FERRO, PELO), ("kobolda ladra", 0x63C9, 2, ("SW1H07",), PELO), ("gnoll", 0x61CA, 1, ("HALB01", "HELM01"), PELO)],
    "e": [("gnolla", 0x61CB, 2, FERRO, PELO), ("bugbear", 0x61CC, 1, ("AX1H01", "SHLD01"), PELO), ("bugbeara ladra", 0x63CD, 2, ARCO, PELO), ("meio-ogro", 0x61CE, 1, ("SW2H01",), OGRO), ("meia-ogra", 0x61CF, 2, FERRO, OGRO)],
    "f": [("ogro mago", 0x61D0, 1, ("SW2H01",), AZUL), ("ogra maga", 0x62D1, 2, MAGO, AZUL), ("ogro mago, manto", 0x62E1, 1, MAGO, AZUL), ("ogra ladra", 0x63D1, 2, ("SW1H07",), AZUL), ("gnomo, para comparar", 0x6104, 1, FERRO, ROSA)],
    "c": [("lobisomem", 0x7E00, 1, (), ROSA), ("lobisomem femea", 0x7E10, 2, (), ROSA), ("ela se transforma", 0x6110, 2, ("CDBRBRP",), ROSA), ("ele se transforma", 0x6100, 1, ("CDBRBRP",), ROSA),
          ("humano, para comparar", 0x6100, 1, FERRO, ROSA)],
    # armadura completa (nivel 4, desenho por classe) e o escudo do halfling, que no INI pede a altura H e so tem figura de inventario nela
    "g": [("gnomo de placas", 0x6104, 1, ("PLAT04", *FERRO), ROSA), ("orc clerigo de placas", 0x60C0, 1, ("PLAT04", "SHLD01"), VERDE), ("kobolda de placas", 0x61C9, 2, ("PLAT04", "SW1H01"), PELO),
          ("halfling com escudo", 0x6103, 1, FERRO, ROSA), ("humano de placas", 0x6100, 1, ("PLAT04", *FERRO), ROSA)],
    # P126 (1080): o Chapeu de Mago nos corpos que nao tinham o desenho; o mago humano e a comparacao
    "h": [("goblina de chapeu", 0x61C3, 2, ("UVVHAT",), VERDE), ("gnolla de chapeu", 0x61CB, 2, ("UVVHAT",), PELO), ("mago anao de chapeu", 0x6202, 1, ("UVVHAT",), ROSA), ("ogra de chapeu", 0x61C5, 2, ("UVVHAT",), OGRO),
          ("mago humano, para comparar", 0x6200, 1, ("UVVHAT",), ROSA)],
    # P129: a cor de quatro itens no boneco contra o icone
    "i": [("Saqueadora da Donzela", 0x6100, 1, ("UVVREA",), ROSA), ("Escudo da Fortitude", 0x6100, 1, ("SW1H01", "UVVFOR"), ROSA), ("Vinganca de Sartessa (paralisa homem)", 0x6110, 2, ("SW1H01", "UVVSAR"), ROSA), ("Escudo Refletor", 0x6100, 1, ("SW1H01", "UVVREF"), ROSA),
          ("escudo comum, para comparar", 0x6100, 1, FERRO, ROSA)],
    # P121 (1110): a figura e o icone de quatro itens com a cor que o texto diz
    "j": [("clava de osso", 0x6100, 1, ("UVVOSS",), ROSA), ("maca de lapis-lazuli", 0x6100, 1, ("UVVLAP",), ROSA), ("adaga de aco preto", 0x6110, 2, ("UVVADA",), ROSA), ("escudo de ferro vermelho", 0x6100, 1, ("SW1H01", "UVVSDR"), ROSA),
          ("escudo comum, para comparar", 0x6100, 1, FERRO, ROSA)],
    # P129 (1130): elmos e bordao do boneco iguais ao icone
    "k": [("mulher, HELM02 (H4)", 0x6110, 2, ("SW1H01", "HELM02"), ROSA), ("ana, HELM09 (H3)", 0x6112, 2, ("SW1H01", "HELM09"), ROSA), ("anao, HELM02 (H4)", 0x6102, 1, ("SW1H01", "HELM02"), ROSA), ("homem, bordao (QS)", 0x6100, 1, ("UVVBOR",), ROSA),
          ("orc, HELM01 (H0)", 0x61C0, 1, FERRO, VERDE)],
    # P312 (2080): o malho em varios corpos; a alabarda, de onde ele saiu, para comparar
    "l": [("humano, malho", 0x6100, 1, ("UVMAL0",), ROSA), ("anao, malho +1", 0x6102, 1, ("UVMAL1",), ROSA), ("meio-ogro, malho +3", 0x61CE, 1, ("UVMAL3",), OGRO), ("mulher, malho +2", 0x6110, 2, ("UVMAL2",), ROSA),
          ("humano, alabarda", 0x6100, 1, ("HALB01",), ROSA)],
    "m": [("elfo, malho +4", 0x6101, 1, ("UVMAL4",), ROSA), ("halfling, malho", 0x6103, 1, ("UVMAL0",), ROSA), ("gnomo, malho +2", 0x6104, 1, ("UVMAL2",), ROSA), ("ogro, malho +1", 0x61C4, 1, ("UVMAL1",), OGRO), ("gnoll, malho +3", 0x61CA, 1, ("UVMAL3",), PELO)],
}
# copia de prova do item, sem classe proibida nem atributo minimo: aqui se olha o desenho, nao a regra
LIVRES = {"UVVHAT": "RGWHAT01", "UVVREA": "IDREAVER", "UVVFOR": "Z5SHLDFO", "UVVSAR": "SHLD07P", "UVVREF": "SHLD24A",
          "UVVOSS": "BLUN23", "UVVLAP": "Z0MACEAR", "UVVADA": "Z5DAGGLT", "UVVSDR": "Z0SHLDRF", "UVVBOR": "Z0STAF80"}
LUGAR = {"PLAT": "SLOT_ARMOR", "SHLD": "SLOT_SHIELD", "HELM": "SLOT_HELMET", "AROW": "SLOT_AMMO", "UVVH": "SLOT_HELMET", "UVVF": "SLOT_SHIELD", "UVVS": "SLOT_SHIELD", "UVVR": "SLOT_SHIELD"}
FORCA, JUNTOS = 18, 4  # provar_gigantes.py muda os dois: ha arco que pede 19, e com outra sessao jogando cabe menos
FOTOS = ("parado", "luta1", "luta2", "luta3", "mortos")


def perto(graus, cor):
    """a cor do jogo cujo tom medio e o mais parecido"""
    return min(range(256), key=lambda n: sum((a - b) ** 2 for a, b in zip(graus[n][5], cor)))


def fases(gente, x, y, inventario):
    """(x, y): onde o protagonista esta; cada um vai para um lugar proprio, com a camera no meio"""
    out = [(600, "uvLog('comeca')")] + [(120, eval_(f'ActionOverride("{v.MARCA}{i}",JumpToPoint([{x + 62 * i - 40}.{y + (i % 2) * 34}]))')) for i in range(5)]
    out += [(300, eval_(f"MoveViewPoint([{x + 84}.{y}],INSTANT)"))]
    for i, (_, _, _, itens, _) in enumerate(gente):
        for r in itens:
            quem = f"{v.MARCA}{i}"
            out += [(250, eval_(f'ActionOverride("{quem}",GiveItemCreate("{r}",Myself,20,0,0))')),
                    (450, eval_(f'ActionOverride("{quem}",XEquipItem("{r}",Myself,{"SLOT_WEAPON" if r == "UVVREA" else LUGAR.get(r[:4], "SLOT_WEAPON")},EQUIP))'))]
    out += [(2500, "uvLog('pronto')")]
    for i in range(1, 6) if inventario else ():
        out += [(3500, f"Infinity_OnPortraitLClick({i}) uvLog('vaga{i}')")]
    out += [(400, eval_(f'CreateCreature("OGRE01",[{x + 60 + 70 * k}.{y + 78}],8)')) for k in range(2)]
    out += [(100, eval_(f'ActionOverride("{v.MARCA}{i}",AttackReevaluate(NearestEnemyOf(Myself),200))')) for i in range(5)]
    out += [(7000, "uvLog('luta')")] + [(150, eval_(f'ActionOverride("{v.MARCA}{i}",Kill(Myself))')) for i in range(5)]
    return out + [(4000, "uvLog('morte')"), (1500, "uvLog('acabou')")]


def livre(d):
    b = bytearray(d)
    b[0x1E:0x22] = bytes(4)
    b[0x24:0x34] = bytes(16)  # nivel, atributos e kits proibidos; o 0x31 (pericia) sai junto e nao muda o desenho
    return bytes(b)


def passos(inventario):
    vagas = " ".join(f"log:UVREF.vaga{i} espera:0.3 tecla:i espera:1.2 foto:inv{i} tecla:i" for i in range(1, 6)) if inventario else ""
    return (f"log:UVREF.pronto espera:0.3 foto:parado {vagas}"
            " log:UVREF.luta foto:luta1 espera:1 foto:luta2 espera:1 foto:luta3 log:UVREF.morte espera:2.5 foto:mortos log:UVREF.acabou")


def folha(destino, inventario=True, casos=CASOS):
    corte, inv = (460, 190, 860, 490), (420, 40, 800, 380)
    o = Image.new("RGB", (800 * len(FOTOS), 600 * len(casos)))
    o2, falta = Image.new("RGB", (380 * 5, 340 * len(casos))), []
    for i, (caso, gente) in enumerate(casos.items()):
        for j, foto in enumerate(FOTOS):
            f = destino / caso / f"{foto}.png"
            if f.is_file():
                o.paste(Image.open(f).convert("RGB").crop(corte).resize((800, 600), 0), (800 * j, 600 * i))
            else:
                falta.append(str(f))
        ImageDraw.Draw(o).text((6, 600 * i + 6), f"{caso}: " + ", ".join(z[0] for z in gente), fill="yellow")
        for j in range(5) if inventario else ():
            f = destino / caso / f"inv{j + 1}.png"
            if f.is_file():
                o2.paste(Image.open(f).convert("RGB").crop(inv), (380 * j, 340 * i))
            else:
                falta.append(str(f))
            ImageDraw.Draw(o2).text((380 * j + 6, 340 * i + 6), gente[j][0], fill="yellow")
    o.save(destino / "folha.png")
    if inventario:
        o2.save(destino / "inventario.png")
    print(*(f"SEM FOTO: {f}" for f in falta), destino / "folha.png", destino / "inventario.png", sep="\n")
    return int(bool(falta))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so-folha", action="store_true")
    ap.add_argument("--sem-inventario", action="store_true", help="so o mapa: metade do tempo")
    ap.add_argument("--casos", default=",".join(CASOS), help="ex.: c,d,e,f; quatro por vez cabem na memoria")
    a = ap.parse_args(argv)
    casos = {c: CASOS[c] for c in a.casos.split(",")}
    if a.so_folha:
        return folha(a.destino, not a.sem_inventario, casos)
    graus = ga.degrades(ga.Fonte(a.copia))
    gam = v.gam_de(a.base).read_bytes()
    x, y = struct.unpack_from("<HH", gam, struct.unpack_from("<I", gam, 0x20)[0] + 0x20)
    com = not a.sem_inventario
    reg, molde = next(z for z in v.criados(v.gam_de(a.equipe).read_bytes()) if z[1][0x273] == 2)
    bases = {}
    for caso, gente in casos.items():
        fichas = []
        for _, num, sexo, _, pele in gente:
            b = bytearray(pc.nua(molde, 2, 0, (10, 1)))
            g.sem_memorizadas(b)
            struct.pack_into("<HH", b, 0x24, 90, 90)
            struct.pack_into("<I", b, 0x18, 500001)
            struct.pack_into("<I", b, 0x28, num)
            b[0x238] = b[0x23C] = FORCA  # forca para as armas pesadas
            b[0x237] = b[0x275] = sexo
            if pele:
                b[0x2F] = perto(graus, pele)
            fichas.append((reg, bytes(b)))
        pasta = a.destino / f"base-{caso}"
        shutil.rmtree(pasta, ignore_errors=True)
        shutil.copytree(a.base, pasta)
        gam = v.gam_de(pasta)
        gam.write_bytes(v.montar(gam.read_bytes(), fichas))
        bases[caso] = pasta
    usados = {r for gente in casos.values() for z in gente for r in z[3] if r in LIVRES}
    leitor = gm.Leitor(a.copia)
    postos = {a.copia / f"override/{r.lower()}.itm": livre(leitor.ler(LIVRES[r].lower(), "itm")) for r in usados}
    try:
        for f, b in postos.items():
            f.write_bytes(b)
        saidas = p.rodar(a.copia, a.destino, {c: fases(z, x, y, com) for c, z in casos.items()}, dict.fromkeys(casos, passos(com)), base=bases, juntos=JUNTOS)
    finally:
        for f in postos:
            f.unlink(missing_ok=True)
    erros = 0  # erro de Lua tambem reprova: antes so a foto que faltasse contava
    for caso, linhas in saidas.items():
        ruins = [x for x in linhas if x.startswith("ERRO")]
        erros += len(ruins)
        print(caso, *ruins, sep="\n")
    return folha(a.destino, com, casos) or int(bool(erros))


if __name__ == "__main__":
    sys.exit(main())
