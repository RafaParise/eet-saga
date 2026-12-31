#!/usr/bin/env python3
"""provar_duplas_todas.py - P140, numa COPIA: TODAS as origens de classe dupla (classe e kit) mudam pela tela do jogo, empatam e recuperam a classe antiga.

A pessoa sobe a VELHA (nivel 5) pela tela, muda de classe, sobe a nova ate EMPATA (5) e depois ate VOLTA (7). Tres saves, conferidos contra as tabelas:
  mudou: classe combinada, niveis 5 e 1, vida igual, THAC0 e salvaguardas so da nova;  empata: ainda so da nova;
  voltou: o melhor das duas em THAC0 e salvaguardas, vida so dos niveis acima da antiga, magias das duas, poderes das duas (com os do kit).
Pares: toda classe pura com cada destino da DUALCLAS, e cada kit com um destino (em rodizio). Uso como o provar_progressao.py: COPIA DESTINO --base S --equipe S [--grupos ..]
"""
import argparse
import collections
import re
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import auditar_progressao as a  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_classes as pc  # noqa: E402
import provar_dupla as d  # noqa: E402
import provar_progressao as g  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_tela_dupla as t  # noqa: E402
import provar_volta as v  # noqa: E402

VELHA, EMPATA, VOLTA = 5, 5, 7
JUNTA = {frozenset(n.split("_")): c for c, n in g.MULTI.items() if n.count("_") == 1}
NUMERO = {n: c for c, n in a.CLASSES.items()}
GANCHOS = {**g.GANCHOS, "name 'CHARGEN_DUALCLASS'": "uvTick()"}
ALINHA = {"L_G": 0x11, "L_N": 0x21, "L_E": 0x31, "N_G": 0x12, "N_N": 0x22, "N_E": 0x32, "C_G": 0x13, "C_N": 0x23, "C_E": 0x33}


INIMIGO = """
function uvInimigo()
  uvPasso('inimigo')
  if not Infinity_IsMenuOnStack('CHARGEN_HATEDRACE') then return end
  createCharScreen:OnRacialEnemySelectButtonClick(chargen.hatedRace[1].id)
  Infinity_PopMenu('CHARGEN_HATEDRACE')
  createCharScreen:OnDoneButtonClick()
end
"""


def tendencia(x, *linhas):
    t2 = x.tab("ALIGNMNT")
    for c in t2.col:
        if c in ALINHA and all(t2.v(n, c) == "1" for n in linhas if n.upper() in t2.d):
            return ALINHA[c]
    return None


def pares(x):
    """[(caso da origem, classe nova, tendencia)]"""
    t2, out, giro = x.tab("DUALCLAS"), [], collections.Counter()
    for caso in g.casos(x):
        if len(caso[3]) > 1 or caso[0].upper() not in t2.d:
            continue
        novas = [c for c in t2.col if t2.v(caso[0], c) == "1" and c != caso[3][0] and frozenset((c, caso[3][0])) in JUNTA and tendencia(x, caso[0], c)]
        if caso[4] and novas:
            novas = [novas[giro[caso[3][0]] % len(novas)]]
            giro[caso[3][0]] += 1
        out += [(caso, c, tendencia(x, caso[0], c)) for c in novas]
    return out


def ficha(base, par):
    caso, _, al = par
    b = bytearray(pc.nua(base, caso[1], caso[2], (0, 1)))
    b[0x234:0x237] = bytes((0, 1, 1))
    g.sem_memorizadas(b)
    b[0x238:0x23A] = b"\x12\x00"
    b[0x23A:0x23F] = b"\x12" * 5
    b[0x27B] = al
    return bytes(b)


def xp(x, classe, nivel):
    return pc.a_dar(g.limiar(x, classe, nivel) + 1)


def fases(x, grupo):
    salva = [(900, "e:SelectEngine(worldScreen)"), (3300, r.eval_("SaveGame(1)"))]
    da = lambda i, q: (300, r.eval_(f'AddXPObject("{v.MARCA}{i}",{q})'))  # noqa: E731
    sobe = lambda i: [(600, f"uvVai({i + 1})"), (800, "characterScreen:OnLevelUpButtonClick()"), (450, "uvAnda()")]  # noqa: E731
    out = [(1000, "uvLog('comeca')")] + [da(i, xp(x, par[0][3][0], VELHA)) for i, par in enumerate(grupo)] + [(500, "uvLog('xp')")]
    for i in range(len(grupo)):
        out += sobe(i)
    for i, par in enumerate(grupo):
        out += [(800, f"uvVai({i + 1})"),
                (1500, f"uvLog('muda {i} ' .. tostring(characterScreen:IsDualClassButtonClickable())) uvGuarda() uvDuplaGuarda() characterScreen:OnDualClassButtonClick()"),
                (700, "createCharScreen:OnMenuButtonClick()"), (700, f"uvEscolhe({NUMERO[par[1]]})"),
                (700, "Infinity_PopMenu() createCharScreen:OnDoneButtonClick() uvPasso('classe')")]
        out += [(600, "uvAvanca()"), (600, "uvPronto()")] * t.VOLTAS + ([(700, "uvInimigo()")] if par[1] == "RANGER" else []) + [(700, "uvPasso('resumo')"), (900, "createCharScreen:OnDoneButtonClick() uvPasso('saiu')")]
    out += salva
    antes = 0
    for nivel in (EMPATA, VOLTA):
        out += [da(i, xp(x, par[1], nivel) - (xp(x, par[1], antes) if antes else 0)) for i, par in enumerate(grupo)] + [(500, "uvLog('xp')")]
        for i in range(len(grupo)):
            out += sobe(i)
        out += [(900, f"uvVai({len(grupo)})")] + salva  # voltar a ficha: e nela que o componente 760 refaz os poderes de kit
        antes = nivel
    return out + [(500, "uvLog('fim')")]


def conferir(x, par, fs):
    """[(momento, diferenca)] com as fichas (mudou, empata, voltou)"""
    caso, nova, _ = par
    velha, out = caso[3][0], []
    junta = JUNTA[frozenset((velha, nova))]
    ordem = g.MULTI[junta].split("_")
    so = lambda c, n: (a.num(x.tab("THAC0").v(c, n - 1)), tuple(a.num(x.tab(g.SALVA[c]).lin[s][1][n - 1]) for s in range(5)))  # noqa: E731
    vida0 = v.c.ler_cre(fs[0])["vida max"]
    dado = x.tab(a.VIDA[nova])
    for quando, f, n in zip(("mudou", "empata", "voltou"), fs, (1, EMPATA, VOLTA)):
        c = v.c.ler_cre(f)
        nv = {velha: VELHA, nova: n}
        if f[0x273] != junta or tuple(f[0x234:0x236]) != tuple(nv[q] for q in ordem):
            out.append((quando, f"classe {f[0x273]} niveis {tuple(f[0x234:0x236])}, esperava {junta} {tuple(nv[q] for q in ordem)}"))
            continue
        th, sv = so(nova, n)
        if quando == "voltou":
            th2, sv2 = so(velha, VELHA)
            th, sv = min(th, th2), tuple(map(min, sv, sv2))
        if f[0x52] != th:
            out.append((quando, f"THAC0 {f[0x52]}, esperava {th}"))
        if tuple(f[0x54:0x59]) != sv:
            out.append((quando, f"salvaguardas {tuple(f[0x54:0x59])}, esperava {sv}"))
        quer = vida0 + sum(int(l[0]) * int(l[1]) + int(l[2]) for _, l in dado.lin[VELHA:n])
        if c["vida max"] != quer:
            out.append((quando, f"vida {c['vida max']}, esperava {quer}"))
        if quando != "voltou":
            continue
        for cl, m, kit in ((velha, VELHA, caso[4]), (nova, VOLTA, None)):
            tab = x.tab(kit["ABILITIES"]) if kit and kit["ABILITIES"] != "*" else x.tab(f"CLAB{g.PADRAO[cl]}01")
            conta = collections.Counter(q[1].upper() for _, w in tab.lin for cel in w[:m] if (q := re.fullmatch(r"GA_(\S+)", cel, re.I)))
            for s, q in conta.items():
                livro = x.tem(s, a.SPL) and struct.unpack_from("<H", x.k.pega(s, a.SPL), 0x1C)[0] in (1, 2)
                if (not c["sabe"][s]) if livro else c["memo"][s] < q:
                    out.append((quando, f"poder {s} de {cl}: {c['sabe' if livro else 'memo'][s]} de {q}"))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--grupos", type=lambda s: [int(n) for n in s.split(",")])
    ap.add_argument("--so-comparar", action="store_true")
    ap.add_argument("--listar", action="store_true")
    o = ap.parse_args(argv)
    x = a.Auditoria(o.copia)
    pc.PCT_XP = pc.pct_xp(pc.Leitor(o.copia.resolve()).ler("uvhumano", "spl"))
    todos = pares(x)
    grupos = [todos[i:i + 5] for i in range(0, len(todos), 5)]
    if o.listar:
        print(*(f"{i}: " + ", ".join(f"{q[0][0]}>{q[1]}" for q in gr) for i, gr in enumerate(grupos)), sep="\n")
        return 0
    quais = o.grupos or list(range(len(grupos)))
    if not o.so_comparar:
        reg, base = next(q for q in v.criados(v.gam_de(o.equipe).read_bytes()) if q[1][0x273] == 2)
        bases = {}
        for n in quais:
            shutil.rmtree(o.destino / f"base{n}", ignore_errors=True)
            shutil.copytree(o.base, o.destino / f"base{n}")
            gam = v.gam_de(o.destino / f"base{n}")
            gam.write_bytes(v.montar(gam.read_bytes(), [(reg, ficha(base, c)) for c in grupos[n]]))
            bases[f"d{n}"] = o.destino / f"base{n}"
        p.rodar(o.copia, o.destino, {f"d{n}": fases(x, grupos[n]) for n in quais}, {f"d{n}": "log:UVREF.fim " * 5 + "foto:fim saves:save,3" for n in quais}, base=bases,
                ganchos=GANCHOS, extra=d.GASTA + t.AJUDA + pc.AJUDA + INIMIGO)
    ruim = falta = 0
    for n in quais:
        saves = sorted((o.destino / f"d{n}" / "save").glob("000000001-*"), key=lambda q: struct.unpack_from("<I", v.gam_de(q).read_bytes(), 8)[0])
        if len(saves) != 3:
            print(f"SEM PROVA: grupo {n} com {len(saves)} de 3 saves")
            falta = 1
            continue
        fs = [{v.c.txt(f[0x280:0x2A0]): f for _, f in v.criados(v.gam_de(s).read_bytes())} for s in saves]
        for i, par in enumerate(grupos[n]):
            for quando, e in conferir(x, par, [q[f"{v.MARCA}{i}"] for q in fs]):
                ruim += 1
                print(f"{par[0][0]} > {par[1]}, {quando}: {e}")
    print(f"{ruim} diferenca(s) em {sum(len(grupos[n]) for n in quais)} classes duplas")
    return 2 if falta else int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
