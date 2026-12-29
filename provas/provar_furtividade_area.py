#!/usr/bin/env python3
"""provar_furtividade_area.py - P334 (EET) e P100, num CLONE _prova-*: o motor aceita mudar a chance de furtividade pelo tipo da area? (univo-core, 29/12/2026)

O heroi (80 e 80 na ficha) passa por ar livre, floresta, cidade, masmorra e interior sem tipo, entrando e saindo. Um roteiro nele anota o valor FINAL de Esconder-se e de Silencio,
lido cerca de 1,5 e 8 s depois de chegar. Os mapas do caminho ficam sem gente, sem roteiro e sem armadilha durante a prova (em 29/12 o primeiro era o acampamento dos bandidos). Feiticos de teste, tirados no fim: a aura (272, a cada 6 s) lanca UVTERR2, que so lanca a perda UVTERR3 (275 e 59, 50%) quando a area nao e natureza.
  aura      natureza = valor cheio; o resto = metade, sem somar a cada volta
  controle  o mesmo caminho sem a aura: a area sozinha nao muda nada
Tipo da area = marca do arquivo ARE (0x48): 1 ar livre, 8 cidade, 16 floresta, 32 masmorra; interior sem tipo nao tem nenhuma.
Uso: python3 provar_furtividade_area.py COPIA DESTINO [aura|controle]      Saida 0 = certo; 1 = diferenca; 2 = falta prova
"""
import argparse
import re
import struct
import sys
from pathlib import Path

import provar_poderes_lancados as t

CAMINHO = (("BG2600", None), ("BG1900", (1465, 669)), ("BG0700", (222, 522)), ("BG5201", (2256, 1673)), ("BG0110", (1265, 674)), ("BG1900", (1465, 669)))
ESPERAS = (1500, 6500)  # a aura volta a cada 6 s; cidade, masmorra e interior seguidos sao mais de tres voltas: se somasse, o numero cairia a cada parada
CHEIO, STAT = 80, 0x106
PASSOS = " ".join(f"log:UVREF.le.{k}.{len(ESPERAS) - 1}" for k in range(len(CAMINHO))) + " foto:fim log:UVREF.fim"  # um passo por parada: cada um tem 40 s para chegar
LIDOS = {"UVTSOMB": "HIDEINSHADOWS", "UVTSILE": "STEALTH"}


def natureza(marca):
    return bool(marca & 1) and not marca & (8 | 32)


def efeito(op, p1=0, p2=0, res="", modo=9, dur=0):
    return struct.pack("<HBBiiBBIBB8sIIIiI", op, 2, 0, p1, p2, modo, 0, dur, 100, 0, res.encode(), 0, 0, 0, 0, 0)


def feitico(molde, *efs):
    """um feitico em si mesmo, sem projetil, com estes efeitos"""
    b = bytearray(molde[:0x72 + 40])
    struct.pack_into("<H", b, 0x68, 1)
    struct.pack_into("<I", b, 0x6A, 0x72 + 40)
    struct.pack_into("<HH", b, 0x6E, 0, 0)
    b[0x72 + 12] = 5
    struct.pack_into("<H", b, 0x72 + 16, 1)
    struct.pack_into("<HH", b, 0x72 + 0x1E, len(efs), 0)
    struct.pack_into("<H", b, 0x72 + 0x26, 1)
    return bytes(b) + b"".join(efs)


def condicoes(tabela):
    """(splprot com tres linhas a mais, {nome: numero da linha})"""
    linhas = tabela.rstrip().splitlines()
    n = len(linhas) - 3
    novas = (("CIDADE", 8, 8), ("MASMORRA", 32, 8), ("FECHADO", 1, 9))
    return "\n".join([*linhas, *(f"UV_{a} {STAT} {v} {r}" for a, v, r in novas)]) + "\n", {a: n + i for i, (a, _, _) in enumerate(novas)}


def arquivos(ler, eff):
    molde = ler("sppr101", "spl")
    tabela, linha = condicoes(ler("splprot", "2da").decode("latin1"))
    e = bytearray(eff)
    e[0x30:0x38] = b"UVTERR2\0"
    tira = efeito(321, res="UVTERR3", modo=1)
    return {"splprot.2da": tabela.encode("latin1"), "uvterre.eff": bytes(e),
            "uvterr1.spl": feitico(molde, efeito(272, 6, 3, "UVTERRE")),
            "uvterr2.spl": feitico(molde, tira, *(efeito(326, 0, n, "UVTERR3", modo=1) for n in linha.values())),
            "uvterr3.spl": feitico(molde, tira, efeito(275, 50, 2), efeito(59, 50, 2))}


def vazia(are):
    """a area sem criatura, sorteio, regiao nem roteiro; a marca do tipo (0x48) fica"""
    b = bytearray(are)
    struct.pack_into("<HH", b, 0x58, 0, 0)
    struct.pack_into("<I", b, 0x64, 0)
    b[0x94:0x9C] = bytes(8)
    return bytes(b)


def roteiro():
    return "".join(f"""IF
  !Global("{gl}","GLOBAL",{x})
  CheckStat(Myself,{x},{s})
THEN
  RESPONSE #100
    SetGlobal("{gl}","GLOBAL",{x})
    Continue()
END
""" for gl, s in LIDOS.items() for x in range(151))


def fases(E, aura):
    le = lambda k, n: "uvLog('le " + f"{k} {n} '" + "".join(f"..Infinity_GetScriptVarInt('{g}')..' '" for g in LIDOS) + "..'.')"  # noqa: E731
    out = [(800, "uvLog('comeca')"), (300, E('ActionOverride("imoen2",DestroySelf())') + " " + E('SetGlobal("TalkedToGorion","GLOBAL",1)')), (1500, E('ActionOverride(Player1,ChangeAIScript("UVTERR",OVERRIDE))'))]
    if aura:
        out.append((6500, E('ActionOverride(Player1,ApplySpellRES("UVTERR1",Myself))')))
    for k, (area, onde) in enumerate(CAMINHO):
        if onde:
            out.append((2000, E(f'ActionOverride(Player1,LeaveAreaLUA("{area}","",[{onde[0]}.{onde[1]}],0))')))
            out.append((1500, "game:SelectAll() game:CenterOnGroupLeader()"))
        out += [(ms, "uvLog('x')") if i % 2 == 0 else (100, le(k, i // 2)) for i, ms in enumerate(x for y in ESPERAS for x in (y, y))]
    return out + [(1500, "uvLog('fim')")]


def ler_log(linhas):
    """{(parada, leitura): (sombras, silencio)}"""
    return {(int(a), int(b)): (int(c), int(d)) for x in linhas for a, b, c, d in re.findall(r"^le (\d+) (\d) (-?\d+) (-?\d+) ", x)}


def julgar(lidos, marcas, aura):
    """([erros], [sem prova]). A ultima leitura de cada parada decide; o cheio e o que se leu na primeira parada, que e ar livre"""
    falta = [f"parada {k + 1} ({CAMINHO[k][0]}): sem leitura {n}" for k in range(len(marcas)) for n in range(len(ESPERAS)) if (k, n) not in lidos]
    if falta:
        return [], falta
    cheio = lidos[0, len(ESPERAS) - 1]
    if min(cheio) < CHEIO // 2:
        return [], [f"o valor cheio saiu {cheio}: o roteiro nao leu"]
    erros = []
    for k, m in enumerate(marcas):
        quer = cheio if natureza(m) or not aura else tuple(x // 2 for x in cheio)
        ve = lidos[k, len(ESPERAS) - 1]
        if any(abs(a - b) > 1 for a, b in zip(ve, quer)):
            erros.append(f"parada {k + 1} ({CAMINHO[k][0]}): {ve}, esperava {quer}")
    return erros, []


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("qual", nargs="?", choices=("aura", "controle"))
    a = ap.parse_args(argv)
    a.copia, a.destino = a.copia.resolve(), a.destino.resolve()
    if not a.copia.name.startswith("_prova"):
        sys.exit("so em copia _prova-*")
    import provar_talentos_dados as d  # poe as ferramentas da EET no caminho
    from lojas_itens import Leitor
    l, o, pior = Leitor(a.copia), a.copia / "override", 0
    marcas = [struct.unpack_from("<H", l.ler(x.lower(), "are"), 0x48)[0] for x, _ in CAMINHO]
    novos = {**arquivos(l.ler, l.ler("uvtd04g", "eff")), "uvterr.bcs": d.compilar(a.copia, roteiro), **{f"{x.lower()}.are": vazia(l.ler(x.lower(), "are")) for x, onde in CAMINHO if onde}}
    nomes = {p.name.lower(): p for p in o.iterdir()}
    antes = {n: (nomes.get(n, o / n), nomes[n].read_bytes() if n in nomes else None) for n in novos}
    a.destino.mkdir(parents=True, exist_ok=True)
    base = a.destino / "base"
    t.por_base(d, base)
    gam = d.v.gam_de(base)
    g = bytearray(gam.read_bytes())
    p, = struct.unpack_from("<I", g, 0x20)
    c, = struct.unpack_from("<I", g, p + 4)
    g[c + 0x45] = g[c + 0x68] = CHEIO  # Esconder-se e Silencio do heroi
    gam.write_bytes(g)
    try:
        for n, b in novos.items():
            antes[n][0].write_bytes(b)
        for qual in [a.qual] if a.qual else ["aura", "controle"]:
            linhas = d.p.rodar(a.copia, a.destino, {qual: fases(d.E, qual == "aura")}, {qual: PASSOS}, base=base, juntos=1)[qual]
            lidos = ler_log(linhas)
            erros, falta = julgar(lidos, marcas, qual == "aura")
            print(f"== {qual}: {'ERRO' if erros else 'SEM PROVA' if falta else 'ok'}", *(f"\n   {x}" for x in [*erros, *falta][:8]))
            for k, (area, _) in enumerate(CAMINHO):
                print(f"   {area} marca {marcas[k]:3} {'natureza' if natureza(marcas[k]) else 'fora    '} Esconder-se/Silencio aos 1,5 e 8 s:", *(lidos.get((k, n), "-") for n in range(len(ESPERAS))))
            print(*(f"   {y}" for y in linhas if y.startswith(("ERRO", "nao"))), sep="\n")
            pior = max(pior, 2 if erros else 1 if falta else 0)
    finally:
        for n, (onde, b) in antes.items():
            onde.write_bytes(b) if b is not None else onde.unlink(missing_ok=True)
    return (0, 2, 1)[pior]


if __name__ == "__main__":
    sys.exit(main())
