#!/usr/bin/env python3
"""provar_adormecidos.py - P82, numa COPIA: na torre da Denaini (ID5203), os 6 sacerdotes que comecam dormindo acordam se os visiveis morrerem so por magia? (univo-core, 02/01/2027)

A conversa dela pede 25 mortos; a torre tem 33, 12 deles desligados no comeco (6 aqui, 6 na ID5202). Quem os liga e a marca AREA_GROUP_VAR da area, que so sobe com AttackedBy num visivel.
  golpe    controle: o heroi bate num deles; os adormecidos TEM de acordar
  magia    so bolas de fogo do heroi, ate os 9 visiveis cairem
  rajada   os 9 caem no mesmo instante (Kill, no lugar de uma magia que mata na hora): o roteiro de nenhum deles chega a rodar
Uso: ~/.cache/eet-vaga.sh python3 provar_adormecidos.py COPIA DESTINO [--casos golpe,magia] [--so-comparar]     ~2 min por caso
Saida 0 = acordam nos tres; 1 = ficam dormindo sem ninguem para os acordar; 2 = falta prova. Mede uma area so: a conversa so trava se acontecer o mesmo na ID5202.
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_risco as r  # noqa: E402
import provar_familiar as fam  # noqa: E402
import provar_gatilhos_iwd as g  # noqa: E402

E = g.E
AREA, NOME, PRECISA = "ID5203", "SH_Cleric_Dead", 25
VISIVEIS, DORMEM = ("DELFAC", "DELFCL", "DELFPR"), ("DELFACZ", "DELFCLZ")
MORTO = 0xFC0
PONTOS = ("600.650", "740.690", "460.600", "620.420")   # o meio de cada grupo de visiveis
CASOS = ("golpe", "magia", "rajada")


def fases(caso):
    salva = lambda n: E(f'SetGlobal("{g.pe.MARCA}","GLOBAL",{n})') + " " + E("SaveGame(1)")  # noqa: E731
    out = [*g.IMORTAL, (12000, f"uvC:MoveToArea('{AREA}')"), (3000, E("ActionOverride(Player1,JumpToPoint([640.700]))")), (6000, "uvLog('chegou')"), (4000, salva(1)), (300, "uvLog('um')")]
    if caso == "golpe":
        out += [(20000, E(f'ActionOverride(Player1,AttackReevaluate("{NOME}",90))'))]
    elif caso == "magia":
        out += [(1600, E(f'ActionOverride(Player1,ReallyForceSpellPointRES("SPWI304",[{q}]))')) for _ in range(8) for q in PONTOS] + [(8000, "uvLog('fogo')")]
    else:
        out += [(12000, " ".join([E(f'Kill("{NOME}")')] * 9))]
    out += [(4000, salva(2)), (300, "uvLog('dois')")]
    return [(ms, "uvSolta() " + x) for ms, x in out] + [(500, "uvLog('fim')")]


PASSOS = "log:UVREF.chegou " * 2 + "foto:antes " + "log:UVREF.um " * 2 + "saves:s1,1 " + "log:UVREF.dois " * 2 + "saves:s2,1 foto:depois log:UVREF.fim"


def local(ficha, nome):
    """valor de uma variavel local gravada na ficha (efeito 187), ou None"""
    o, n = struct.unpack_from("<II", ficha, 0x2C4)
    return next((struct.unpack_from("<i", ficha, z + 0x14)[0] for z in range(o, o + 264 * n, 264)
                 if struct.unpack_from("<I", ficha, z + 8)[0] == 187 and r.TEXTO(ficha[z + 0xA0:z + 0xC0]) == nome.upper()), None)


def da_area(are, nome):
    o, n = struct.unpack_from("<II", are, 0x88)
    return next((struct.unpack_from("<i", are, z + 0x28)[0] for z in range(o, o + 84 * n, 84) if r.TEXTO(are[z:z + 32]) == nome.upper()), 0)


def contar(criaturas):
    """(visiveis de pe, dos que comecam dormindo: quantos de pe, quantos ainda escondidos) de [(nome sem a 1a letra, ficha)]"""
    de_pe = [(c, f) for c, f in criaturas if not struct.unpack_from("<I", f, 0x20)[0] & MORTO]
    z = [f for c, f in de_pe if c in DORMEM]
    return sum(c in VISIVEIS for c, _ in de_pe), len(z), sum(local(f, "IwIHidden") == 1 for f in z)


def julgar(caso, antes, depois, marca):
    """(estado, texto); antes e depois = contar(); marca = o sinal da area no fim"""
    acordou = bool(marca & 2) or depois[2] == 0
    diz = f"visiveis {antes[0]} > {depois[0]}; adormecidos {antes[1]} > {depois[1]}, ainda escondidos {depois[2]}; sinal da area {marca}"
    if antes[:2] != (9, 6) or antes[2] != 6:
        return "SEM PROVA", "a torre nao comecou com 9 de pe e 6 dormindo: " + diz
    if caso == "golpe":
        return ("ok" if acordou else "SEM PROVA"), diz + ("" if acordou else " (o controle tinha de acordar)")
    if acordou:
        return "ok", diz
    return ("SEM PROVA", diz + " (ainda ha visivel para acordar os outros)") if depois[0] else ("DEFEITO", diz)


def conferir(destino, caso):
    lidos = []
    for n in (1, 2):
        s = g.pe.do_bloco(destino / caso / f"s{n}", n)
        if s is None:
            return "SEM PROVA", f"falta o save {n}"
        if (onde := g.pas.ler(s)["area"]) != AREA:
            return "SEM PROVA", f"no save {n} a equipe esta em {onde}"
        are = g.pas.ler_sav(g.pas.arquivo(s, "baldur.sav").read_bytes()).get(AREA + ".ARE", b"")
        lidos.append((contar(r.vivos(s)), da_area(are, "AREA_GROUP_VAR") if are else 0, fam.ler(s)["globais"].get("sprite_is_dead" + NOME.lower(), 0)))
    estado, texto = julgar(caso, lidos[0][0], lidos[1][0], lidos[1][1])
    return estado, f"{texto}; mortos contados {lidos[0][2]} > {lidos[1][2]}"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--casos", default=",".join(CASOS))
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    quais = o.casos.split(",")
    if not o.copia.resolve().name.startswith("_prova") or set(quais) - set(CASOS):
        ap.error("so em copia _prova-*, e casos: " + ", ".join(CASOS))
    if not o.so_comparar:
        x = g.p.rodar(o.copia, o.destino, {c: fases(c) for c in quais}, {c: PASSOS for c in quais}, base=g.can.BASE, ganchos={**g.pe.GANCHOS, **g.p.CAPITULO}, juntos=1, extra=g.pe.AJUDA + g.ULTIMA)
        print(*(y for z in x.values() for y in z if y.startswith("ERRO")), sep="\n")
    saiu = [(c, *conferir(o.destino, c)) for c in quais]
    for c, estado, texto in saiu:
        print(f"{estado:9} {c}: {texto}")
    estados = {e for _, e, _ in saiu}
    return 1 if "DEFEITO" in estados else 2 if "SEM PROVA" in estados else 0


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
