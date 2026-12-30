#!/usr/bin/env python3
"""provar_furtividade_area.py - P334 (EET) e P100, num CLONE _prova-*: o motor aceita mudar a chance de furtividade pelo tipo da area? (univo-core, 29/12/2026)

O heroi (80 e 80 na ficha) passa por ar livre, floresta, cidade, masmorra e interior sem tipo, entrando e saindo. Um roteiro nele anota o valor FINAL de Esconder-se e de Silencio,
lido cerca de 1,5, 4,5 e 8 s depois de chegar. Os mapas do caminho ficam sem gente, sem roteiro e sem armadilha durante a prova (em 29/12 o primeiro era o acampamento dos bandidos). Feiticos de teste, tirados no fim: a aura (272, a cada 6 s) lanca UVTERR2, que so lanca a perda UVTERR3 (275 e 59, 50%) quando a area nao e natureza.
  aura      natureza = valor cheio; o resto = metade, sem somar a cada volta
  terreno   escolhe cidade (ruas e casas) e depois troca por subterraneo (masmorra): no terreno escolhido o valor cheio e mais 10, na natureza o cheio, no resto a metade.
            No fim, a ficha no save tem UMA aura so, a do ultimo terreno
  kit       com o bonus do Perseguidor (SPCL331, +20 somado): a perda tem de dar metade de TUDO. kit2 = o mesmo com a perda que ainda desconta metade do bonus (275 e 59 com -10)
  feras2    o mesmo com o Mestre das Feras (SPCL341, +15): desconta 7, arredondado a favor de quem joga. A perda e uma por kit
  controle  o mesmo caminho sem a aura: a area sozinha nao muda nada
Tipo da area = marca do arquivo ARE (0x48): 1 ar livre, 8 cidade, 16 floresta, 32 masmorra; interior sem tipo nao tem nenhuma.
Uso: python3 provar_furtividade_area.py COPIA DESTINO [aura|terreno|controle|kit|kit2|feras2]      Saida 0 = certo; 1 = diferenca; 2 = falta prova
"""
import argparse
import re
import struct
import sys
from pathlib import Path

import provar_poderes_lancados as t
from provar_menu_duplo import heroi

CAMINHO = (("BG2600", None), ("BG1900", (1465, 669)), ("BG0700", (222, 522)), ("BG5201", (2256, 1673)), ("BG0110", (1265, 674)), ("BG1900", (1465, 669)))
# (area, ponto, feitico lancado ao chegar, terreno que vale ali). Sem ponto = fica onde esta
TERRENOS = (("BG2600", None, "UVTERRC", "cidade"), ("BG0700", (222, 522), "", "cidade"), ("BG0110", (1265, 674), "", "cidade"), ("BG5201", (2256, 1673), "", "cidade"),
            ("BG5201", None, "UVTERRS", "subterraneo"), ("BG0110", (1265, 674), "", "subterraneo"), ("BG1900", (1465, 669), "", "subterraneo"))
MAIS = 10
COM_KIT = lambda qual: (("BG2600", None, "SPCL341" if qual == "feras2" else "SPCL331", None), ("BG5201", (2256, 1673), "", None), ("BG1900", (1465, 669), "", None))  # noqa: E731
COMECO = {"aura": "UVTERR1", "terreno": "UVTERR1", "kit": "UVTERR1", "kit2": "UVTERRK", "feras2": "UVTERRB"}
NO_FIM = {"aura": ["UVTERR1"], "terreno": ["UVTERRS"], "controle": [], "kit": ["UVTERR1"], "kit2": ["UVTERRK"], "feras2": ["UVTERRB"]}
ESPERAS = (1500, 3000, 3500)  # a aura volta a cada 6 s; cidade, masmorra e interior seguidos sao mais de tres voltas: se somasse, o numero cairia a cada parada
CHEIO, STAT = 80, 0x106
LIDOS = {"UVTSOMB": "HIDEINSHADOWS", "UVTSILE": "STEALTH", "UVTSOMM": "HIDEINSHADOWSMTPBONUS", "UVTSILM": "MOVESILENTLYMTPBONUS"}  # o ganho somado (275 e 59 com p2 0) mora nos dois ultimos


def natureza(marca):
    return bool(marca & 1) and not marca & (8 | 32)


def caminho(qual):
    """[(area, ponto, feitico, terreno)]"""
    return TERRENOS if qual == "terreno" else COM_KIT(qual) if qual.startswith(("kit", "feras")) else tuple((a, o, "", None) for a, o in CAMINHO)


def quanto(cheio, marca, qual, terreno=None):
    """a regra, escrita aqui: masmorra e subterraneo; rua e casa sao cidade; o resto e natureza"""
    if qual == "controle" or natureza(marca):
        return cheio
    return cheio + MAIS if terreno == ("subterraneo" if marca & 32 else "cidade") else cheio // 2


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
    # UVTERR3 = a perda, UVTERR4 = o ganho; cada um tira os dois antes de entrar. O ultimo 326 que serve manda: a masmorra tambem "nao e ar livre"
    limpa = [efeito(321, res=x, modo=1) for x in ("UVTERR3", "UVTERR4", "UVTERR5", "UVTERR6")]
    if_ = lambda onde, qual: efeito(326, 0, linha[onde], qual, modo=1)  # noqa: E731
    out = {"splprot.2da": tabela.encode("latin1"), "uvterr3.spl": feitico(molde, *limpa, efeito(275, 50, 2), efeito(59, 50, 2)), "uvterr4.spl": feitico(molde, *limpa, efeito(275, MAIS), efeito(59, MAIS)),
           **{f"uvterr{n}.spl": feitico(molde, *limpa, efeito(275, 50, 2), efeito(59, 50, 2), efeito(275, -menos), efeito(59, -menos)) for n, menos in ((5, 10), (6, 7))}}
    auras = {"UVTERR1": ("UVTERR3", "UVTERR3"), "UVTERRC": ("UVTERR4", "UVTERR3"), "UVTERRS": ("UVTERR3", "UVTERR4"), "UVTERRK": ("UVTERR5", "UVTERR5"), "UVTERRB": ("UVTERR6", "UVTERR6")}  # (na rua e na casa, na masmorra)
    for a, (rua, masmorra) in auras.items():
        volta = "UVTERV" + a[-1]
        e = bytearray(eff)
        e[0x30:0x38] = volta.encode().ljust(8, b"\0")
        out[f"uvtere{a[-1].lower()}.eff"] = bytes(e)
        out[f"{a.lower()}.spl"] = feitico(molde, *(efeito(321, res=x, modo=1) for x in auras), *limpa, efeito(272, 6, 3, "UVTERE" + a[-1]))
        out[f"{volta.lower()}.spl"] = feitico(molde, *limpa, if_("CIDADE", rua), if_("FECHADO", rua), if_("MASMORRA", masmorra))
    return out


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
""" for gl, s in LIDOS.items() for x in range(-30 if gl.endswith("M") else 0, 151))


def fases(E, qual):
    le = lambda k, n: "uvLog('le " + f"{k} {n} '" + "".join(f"..Infinity_GetScriptVarInt('{g}')..' '" for g in LIDOS) + "..'.')"  # noqa: E731
    out = [(800, "uvLog('comeca')"), (300, E('ActionOverride("imoen2",DestroySelf())') + " " + E('SetGlobal("TalkedToGorion","GLOBAL",1)')), (1500, E('ActionOverride(Player1,ChangeAIScript("UVTERR",OVERRIDE))'))]
    if qual != "controle":
        out.append((6500, E(f'ActionOverride(Player1,ApplySpellRES("{COMECO[qual]}",Myself))')))
    for k, (area, onde, poder, _) in enumerate(caminho(qual)):
        if onde:
            out.append((2000, E(f'ActionOverride(Player1,LeaveAreaLUA("{area}","",[{onde[0]}.{onde[1]}],0))')))
            out.append((1500, "game:SelectAll() game:CenterOnGroupLeader()"))
        if poder:
            out.append((6500, E(f'ActionOverride(Player1,ApplySpellRES("{poder}",Myself))')))
        out += [(ms, "uvLog('x')") if i % 2 == 0 else (100, le(k, i // 2)) for i, ms in enumerate(x for y in ESPERAS for x in (y, y))]
    return out + [(1200, E("SaveGame(1)")), (900, "uvLog('salvo1.')"), (1500, "uvLog('fim')")]


def ler_log(linhas):
    """{(parada, leitura): (sombras, silencio)}, ja com o ganho somado"""
    return {(int(a), int(b)): (int(c) + int(e), int(d) + int(f)) for x in linhas for a, b, c, d, e, f in re.findall(r"^le (\d+) (\d) (-?\d+) (-?\d+) (-?\d+) (-?\d+) ", x)}


def julgar(lidos, marcas, qual):
    """([erros], [sem prova]). Vale toda leitura menos a primeira de cada parada, quando a aura pode nao ter passado; o cheio e o da primeira parada, que e ar livre"""
    paradas, ultima = caminho(qual), len(ESPERAS) - 1
    falta = [f"parada {k + 1} ({paradas[k][0]}): sem leitura {n}" for k in range(len(marcas)) for n in range(len(ESPERAS)) if (k, n) not in lidos]
    if falta:
        return [], falta
    cheio = lidos[0, ultima]
    if min(cheio) < CHEIO // 2:
        return [], [f"o valor cheio saiu {cheio}: o roteiro nao leu"]
    erros = []
    for k, m in enumerate(marcas):
        quer = tuple(quanto(x, m, qual, paradas[k][3]) for x in cheio)
        for n in range(1, ultima + 1):
            if any(abs(a - b) > 1 for a, b in zip(lidos[k, n], quer)):
                erros.append(f"parada {k + 1} ({paradas[k][0]}), leitura {n + 1}: {lidos[k, n]}, esperava {quer}")
    return erros, []


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("qual", nargs="?", choices=tuple(NO_FIM))
    a = ap.parse_args(argv)
    a.copia, a.destino = a.copia.resolve(), a.destino.resolve()
    if not a.copia.name.startswith("_prova"):
        sys.exit("so em copia _prova-*")
    import provar_talentos_dados as d  # poe as ferramentas da EET no caminho
    from lojas_itens import Leitor
    l, o, pior = Leitor(a.copia), a.copia / "override", 0
    marca = {x: struct.unpack_from("<H", l.ler(x.lower(), "are"), 0x48)[0] for x, _ in CAMINHO}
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
        for qual in [a.qual] if a.qual else ["aura", "terreno", "controle"]:
            paradas = caminho(qual)
            marcas = [marca[x[0]] for x in paradas]
            passos = " ".join(f"log:UVREF.le.{k}.{len(ESPERAS) - 1}" for k in range(len(paradas))) + " log:UVREF.salvo1[.] saves:s1,0 log:UVREF.fim"  # um passo por parada: cada um tem 40 s para chegar
            linhas = d.p.rodar(a.copia, a.destino, {qual: fases(d.E, qual)}, {qual: passos}, base=base, juntos=1)[qual]
            lidos = ler_log(linhas)
            erros, falta = julgar(lidos, marcas, qual)
            save = next(iter((a.destino / qual).glob("s1/000000001-*")), None)
            auras = sorted(e[5] for e in t.efeitos(heroi(d.v.gam_de(save).read_bytes())) if e[0] == 272 and e[5].startswith("UVTERR")) if save else None
            quer = NO_FIM[qual]
            if auras is None:
                falta.append("sem o save do fim")
            elif auras != quer:
                erros.append(f"auras na ficha: {auras}, esperava {quer}")
            print(f"== {qual}: {'ERRO' if erros else 'SEM PROVA' if falta else 'ok'}; auras na ficha: {auras}", *(f"\n   {x}" for x in [*erros, *falta][:8]))
            for k, (area, _, poder, terreno) in enumerate(paradas):
                print(f"   {area} marca {marcas[k]:3} {terreno or '-':11} {poder:7} Esconder-se/Silencio:", *(lidos.get((k, n), "-") for n in range(len(ESPERAS))))
            print(*(f"   {y}" for y in linhas if y.startswith(("ERRO", "nao"))), sep="\n")
            pior = max(pior, 2 if erros else 1 if falta else 0)
    finally:
        for n, (onde, b) in antes.items():
            onde.write_bytes(b) if b is not None else onde.unlink(missing_ok=True)
    return (0, 2, 1)[pior]


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
