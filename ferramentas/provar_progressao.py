#!/usr/bin/env python3
"""provar_progressao.py - P139, P140 e P141, numa COPIA: TODAS as classes, kits e multiclasses sobem de nivel pela tela do jogo, e cada save e conferido.

O esperado sai das tabelas do proprio jogo (auditar_progressao.py), nunca escrito a mao: niveis pelo XP, vida, THAC0, salvaguardas, magias por dia e os poderes que
cada nivel da (GA_ na lista de especiais, AP_ nos efeitos). Fichas nuas do nivel 0 (pura) ou 1 (multiclasse); quatro paradas: niveis 5, 10, 20 e 40.
Uso: python3 ferramentas/provar_progressao.py COPIA DESTINO --base SAVE_DO_EET --equipe SAVE [--grupos 0,1,2] [--so-comparar] [--listar]
Cinco fichas por grupo, tres partidas ao mesmo tempo, ~1,5 min cada tres. Saida 0 = tudo como nas tabelas; 1 = diferenca; 2 = alguma partida nao acabou.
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
import provar_reforma as r  # noqa: E402
import provar_tela_dupla as t  # noqa: E402
import provar_volta as v  # noqa: E402
import saves_rapidos as sr  # noqa: E402

MULTI = {7: "FIGHTER_MAGE", 8: "FIGHTER_CLERIC", 9: "FIGHTER_THIEF", 10: "FIGHTER_MAGE_THIEF", 13: "MAGE_THIEF", 14: "CLERIC_MAGE", 15: "CLERIC_THIEF",
         16: "FIGHTER_DRUID", 17: "FIGHTER_MAGE_CLERIC", 18: "CLERIC_RANGER"}
NIVEIS = (5, 10, 20, 40)
SALVA = {"FIGHTER": "SAVEWAR", "PALADIN": "SAVEWAR", "RANGER": "SAVEWAR", "CLERIC": "SAVEPRS", "DRUID": "SAVEPRS", "SHAMAN": "SAVEPRS", "THIEF": "SAVEROG", "BARD": "SAVEROG",
         "MAGE": "SAVEWIZ", "SORCERER": "SAVEWIZ", "MONK": "SAVEMONK"}
MAGIAS = {"MAGE": ("MXSPLWIZ", 1), "SORCERER": ("MXSPLSRC", 1), "BARD": ("MXSPLBRD", 1), "CLERIC": ("MXSPLPRS", 0), "DRUID": ("MXSPLDRU", 0), "PALADIN": ("MXSPLPAL", 0),
          "RANGER": ("MXSPLRAN", 0), "SHAMAN": ("MXSPLSHM", 0)}
SAI = {"UVMOIN": 12}  # versao sem o 1280: reforco do 670 que o monge perde no nivel 12
TENDENCIA = {"PALADIN": 0x11, "BLACKGUARD": 0x33, "DRUID": 0x22, "RANGER": 0x11, "MONK": 0x21}
PADRAO = {"MAGE": "MA", "FIGHTER": "FI", "CLERIC": "PR", "THIEF": "TH", "BARD": "BA", "PALADIN": "PA", "DRUID": "DR", "RANGER": "RN", "MONK": "MO", "SHAMAN": "SH"}
GANCHOS = {**d.GANCHOS, "name 'CHARGEN_CHOOSE_SPELLS'": "uvTick()"}


def casos(x):
    """[(nome, classe, campo do kit na ficha, [classes que a formam], linha do kit)]"""
    out = [(n, c, 0, [n], None) for c, n in a.CLASSES.items()]
    for n, k in x.kits():
        c, ids = a.num(k["CLASS"]), a.num(k["KITIDS"])
        if c in a.CLASSES and not k["ROWNAME"].endswith("_X"):
            # na ficha as duas metades do numero do kit vao trocadas
            out.append((k["ROWNAME"], c, (ids & 0xFFFF) << 16 | ids >> 16, [a.CLASSES[c]], k))
    return out + [(n, c, 0, n.split("_"), None) for c, n in MULTI.items()]


def limiar(x, classe, nivel):
    return a.num(x.tab("XPLEVEL").v(classe, nivel - 1))


def nivel_de(x, classe, xp):
    n = 0
    for i in range(60):
        q = limiar(x, classe, i + 1)
        if q is None or q < 0 or (i and q == 0) or q > xp:
            break
        n = i + 1
    return n


def xp_da(x, caso, parada):
    return len(caso[3]) * limiar(x, caso[3][0], NIVEIS[parada]) + len(caso[3])


def sem_memorizadas(b):
    """a ficha-molde e de um kensai de verdade: sem isto os usos de Kai dele passam para todas as fichas de prova"""
    o, n = struct.unpack_from("<II", b, 0x2A8)
    for i in range(n):
        struct.pack_into("<II", b, o + 16 * i + 8, 0, 0)
    struct.pack_into("<I", b, 0x2B4, 0)


def ficha(base, caso):
    n = len(caso[3])
    b = bytearray(pc.nua(base, caso[1], caso[2], (0, 1) if n == 1 else (1, 1)))
    b[0x234:0x237] = bytes((0, 1, 1) if n == 1 else (1, 1, 1))
    sem_memorizadas(b)
    al = TENDENCIA.get(caso[0]) or next((TENDENCIA[c] for c in caso[3] if c in TENDENCIA), 0x22)
    b[0x27B] = al
    return bytes(b)


def esperado(x, caso, parada):
    """o que as tabelas mandam ter na parada"""
    nome, _, _, partes, kit = caso
    xp = xp_da(x, caso, parada) // len(partes)
    nv = [nivel_de(x, c, xp) for c in partes]
    tac = [a.num(x.tab("THAC0").v(c, n - 1)) for c, n in zip(partes, nv)]
    salva = [[a.num(x.tab(SALVA[c]).lin[s][1][n - 1]) for s in range(5)] for c, n in zip(partes, nv)]
    # o especialista e o mago desvairado tem uma magia a mais por circulo que ja lancam; o discipulo do dragao, uma a menos (texto de cada kit)
    mais = 1 if kit and partes == ["MAGE"] else -1 if nome == "DRAGON_DISCIPLE" else 0
    menos = 2 if partes == ["PALADIN"] else 0  # o +2 do paladino em todas e do motor, ja na ficha
    out = {"niveis": tuple(nv), "thac0": min(tac), "salva": tuple(min(s) - menos for s in zip(*salva))}
    for c, n in zip(partes, nv):
        if c in MAGIAS and nome != "INQUISITOR":  # o inquisidor nao lanca magia, regra do kit original
            tab, tipo = MAGIAS[c]
            tb = x.tab(tab)
            linha = tb.d.get(str(n), [])
            out.setdefault("magias", {})[tipo] = [max(q) for q in zip(*(y + [0] * (9 - len(y)) for y in ([(a.num(z) or 0) + (mais if a.num(z) else 0) for z in linha], out.get("magias", {}).get(tipo, []))))]
    ga, ap, celulas = collections.Counter(), {}, []
    for c, n in zip(partes, nv):
        # o feiticeiro puro nao tem tabela: a CLABSO01 e do discipulo de dragao
        tb = x.tab(kit["ABILITIES"]) if kit and kit["ABILITIES"] != "*" else x.tab(f"CLAB{PADRAO[c]}01") if c in PADRAO else None
        for _, linha in tb.lin if tb else ():
            for i, cel in enumerate(linha[:n]):
                m = re.fullmatch(r"(GA|AP)_(\S+)", cel, re.I)
                if m and (len(partes) == 1 or i):  # a multiclasse nasce no nivel 1: o que o 1 da nao passa por ela
                    if m[1].upper() == "GA":
                        ga[m[2].upper()] += 1
                    else:
                        ap[m[2].upper()] = ap.get(m[2].upper(), 0) + 1
                        celulas.append((i, m[2].upper()))
    out["ga"], out["ap"], out["valem"] = ga, ap, os_que_valem(x, [s for _, s in sorted(celulas, key=lambda z: z[0])])
    return out


def os_que_valem(x, postos):
    """{poder: quantas vezes segue na ficha}, na ordem dos niveis: o degrau novo tira os irmaos e a si mesmo (321) antes de entrar (02/01/2027: 266 falsas na zero)"""
    fica = collections.Counter()
    for s in postos:
        for op, rec in efeitos_do_poder(x, s):
            if op == 321:
                fica[rec] = 0
        fica[s] += 1
    return fica


def vida(x, caso, nv):
    """dado cheio; multiclasse: a tabela dela, se houver, ou cada classe dividida"""
    n = caso[0] if caso[0] in x.tab("HPCLASS").d else caso[3][0]
    tab = x.tab("HPCLASS").v(n, "TABLE")
    tb = x.tab(tab) if tab and tab != "*" else None
    if len(caso[3]) > 1 or not tb:
        return None
    return sum(int(l[0]) * int(l[1]) + int(l[2]) for _, l in tb.lin[:nv[0]])


def efeitos_que_ficam(x, spl, nivel):
    """quantos efeitos do poder o jogo grava na ficha: permanentes, menos os que agem na hora (dar magia, mudar atributo-base, mensagem, som, visual)"""
    if not x.tem(spl, a.SPL):
        return 0
    b = x.k.pega(spl, a.SPL)
    oh, nh, oe = struct.unpack_from("<IHI", b, 0x64)
    hs = [oh + 40 * i for i in range(nh)]
    h = max((q for q in hs if struct.unpack_from("<H", b, q + 0x10)[0] <= nivel), key=lambda q: struct.unpack_from("<H", b, q + 0x10)[0], default=hs[0] if hs else None)
    if h is None:
        return 0
    ne, pe = struct.unpack_from("<HH", b, h + 0x1E)
    n = 0
    for j in range(pe, pe + ne):
        q = oe + 48 * j
        op, tempo = struct.unpack_from("<H", b, q)[0], b[q + 0xC]
        n += tempo == 9 and op not in HORA and b[q + 0x12] == 100  # tempo 1 muda a ficha na hora e nao deixa registro
    return n


def efeitos_do_poder(x, spl):
    """(opcode, recurso) de todos os efeitos do poder"""
    b = x.k.pega(spl, a.SPL) if x.tem(spl, a.SPL) else b""
    oe = struct.unpack_from("<I", b, 0x6A)[0] if b else 0
    return [(struct.unpack_from("<H", b, q)[0], b[q + 0x14:q + 0x1C].split(b"\0")[0].decode("latin1").upper()) for q in range(oe, len(b) - 47, 48)]


def itens_do_poder(x, ap):
    """itens que os poderes poem na mao (garras do urso): vale o ultimo poder que mexe em cada lugar"""
    por = {}
    for s in ap:
        b = x.k.pega(s, a.SPL) if x.tem(s, a.SPL) else b""
        for q in range(struct.unpack_from("<I", b, 0x6A)[0] if b else 0, len(b) - 47, 48):
            if struct.unpack_from("<H", b, q)[0] == 143:
                por[struct.unpack_from("<I", b, q + 4)[0]] = b[q + 0x14:q + 0x1C].split(b"\0")[0].decode("latin1").upper()
    return set(por.values())


def vida_do_poder(x, spl, classe=None):
    """vida que o poder soma, tambem a que entra por dentro dele se a pessoa e da classe (326 com a linha 105 da SPLPROT, CLASS=n: o +1 por nivel do clerigo)"""
    b, soma = x.k.pega(spl, a.SPL), 0
    for q in range(struct.unpack_from("<I", b, 0x6A)[0], len(b) - 47, 48):
        op, p1, p2 = struct.unpack_from("<H", b, q)[0], *struct.unpack_from("<iI", b, q + 4)
        rec = b[q + 0x14:q + 0x1C].split(b"\0")[0].decode("latin1").upper()
        if op == 18 and b[q + 0xC] in (1, 9) and p2 in (0, 3):
            soma += p1
        elif op == 326 and p2 == 105 and p1 == classe and rec != spl and x.tem(rec, a.SPL):
            soma += vida_do_poder(x, rec, classe)
    return soma


HORA = {17, 141, 143, 139, 147, 148, 146, 171, 172, 174, 187, 188, 215, 256, 321, 326, 330, 337, 50, 51, 52, 61, 122, 123, 112, 68, 111, 170, 309, 265, 342, 318, 324, 18, 23, 93, 161, 163, 240}  # 18 soma na vida; 23, 93, 161, 163 e 240 agem e somem (163: nenhum gravado nas 72 fichas da zero)


def conferir(x, caso, parada, f):
    e, out = esperado(x, caso, parada), []
    c = v.c.ler_cre(f)
    tem = tuple(f[0x234:0x234 + len(caso[3])])
    if tem != e["niveis"]:
        return [f"niveis {tem}, as tabelas dao {e['niveis']}"]
    if f[0x52] != e["thac0"]:
        out.append(f"THAC0 {f[0x52]}, a tabela da {e['thac0']}")
    if tuple(f[0x54:0x59]) != e["salva"]:
        out.append(f"salvaguardas {tuple(f[0x54:0x59])}, as tabelas dao {e['salva']}")
    hp = vida(x, caso, tem)
    if hp is not None:
        hp += sum(vida_do_poder(x, s, f[0x273]) * q for s, q in e["ap"].items() if x.tem(s, a.SPL))
    if hp is not None and c["vida max"] - 8 != hp:
        out.append(f"vida {c['vida max'] - 8}, o dado cheio da {hp}")
    if hp is None and not 0 < c["vida max"] - 8:
        out.append(f"vida {c['vida max']}")
    o, n = struct.unpack_from("<II", f, 0x2A8)
    vagas = collections.defaultdict(lambda: [0] * 9)
    for i in range(n):
        circ, base, cheias, tipo = struct.unpack_from("<HHHH", f, o + 16 * i)
        if tipo < 2 and circ < 9:
            vagas[tipo][circ] = base
    for tipo, quer in e.get("magias", {}).items():
        if vagas[tipo] != quer:
            out.append(f"magias de {'mago' if tipo else 'sacerdote'} {vagas[tipo]}, a tabela da {quer}")
    for s, q in e["ga"].items():
        if x.tem(s, a.SPL) and struct.unpack_from("<H", x.k.pega(s, a.SPL), 0x1C)[0] in (1, 2):  # magia de livro: entra como aprendida
            if not c["sabe"][s]:
                out.append(f"magia {s} fora do livro")
        elif c["memo"][s] != q:
            out.append(f"poder {s}: {c['memo'][s]} uso(s), a tabela da {q}")
    out += [f"item {i} do poder fora da ficha" for i in sorted(itens_do_poder(x, e["ap"])) if i.encode() not in f.upper()]
    origem = collections.Counter()
    for (_, _, rec), q in c["efeitos"].items():
        origem[rec] += q
    for s, q in e["ap"].items():
        por = efeitos_que_ficam(x, s, max(tem))
        if s in SAI and max(tem) >= SAI[s] or s in ("UVLAGO", "UVLAAT", "UVLBAC", "UVLBAT") and len(caso[3]) > 1:  # o reforco do ladrao e so do ladrao puro (670 e 1280)
            por = q = 0
        if caso[0] == "CAVALIER" and s == "CDIPLIF":
            por -= 1  # uma das imunidades ele ja tem pelo kit
        q = min(q, e["valem"][s])
        if (por or s in SAI) and origem[s] != por * q:
            out.append(f"efeito {s}: {origem[s]} gravado(s), {q} vez(es) x {por} = {por * q}")
    return out


def fases(x, grupo):
    out = [(1000, "uvLog('comeca')")]
    for q in range(len(NIVEIS)):
        for vaga, caso in enumerate(grupo):
            out.append((300, r.eval_(f'AddXPObject("{v.MARCA}{vaga}",{pc.a_dar(xp_da(x, caso, q)) - (pc.a_dar(xp_da(x, caso, q - 1)) if q else 0)})')))
        out.append((500, "uvLog('xp')"))
        for vaga, caso in enumerate(grupo):
            out += [(600, f"uvVai({vaga + 1})"), (800, f"uvLog('sobe {vaga} ' .. tostring(characterScreen:IsLevelUpButtonClickable())) characterScreen:OnLevelUpButtonClick()"),
                    (450, "uvAnda()")]
        out += [(1000, "e:SelectEngine(worldScreen)"), (3500, r.eval_("SaveGame(1)"))]
    return out + [(500, "uvLog('fim')")]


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
    todos = casos(x)
    grupos = [todos[i:i + 5] for i in range(0, len(todos), 5)]
    if o.listar:
        print(*(f"{i}: {', '.join(c[0] for c in g)}" for i, g in enumerate(grupos)), sep="\n")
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
            bases[f"g{n}"] = o.destino / f"base{n}"
        extra = d.GASTA + t.AJUDA + pc.AJUDA
        passos = {f"g{n}": "log:UVREF.fim " * 4 + f"foto:fim saves:save,{len(NIVEIS)}" for n in quais}
        p.rodar(o.copia, o.destino, {f"g{n}": fases(x, grupos[n]) for n in quais}, passos, base=bases, ganchos=GANCHOS, extra=extra)
    ruim = falta = 0
    for n in quais:
        saves = sr.em_ordem((o.destino / f"g{n}" / "save").glob("000000001-*"))
        if len(saves) != len(NIVEIS):
            print(f"SEM PROVA: grupo {n} com {len(saves)} de {len(NIVEIS)} saves")
            falta = 1
            continue
        for q, s in enumerate(saves):
            fs = {v.c.txt(f[0x280:0x2A0]): f for _, f in v.criados(v.gam_de(s).read_bytes())}
            for vaga, caso in enumerate(grupos[n]):
                f = fs.get(f"{v.MARCA}{vaga}")
                for e in conferir(x, caso, q, f) if f else ["sumiu da equipe"]:
                    ruim += 1
                    print(f"{caso[0]} nivel {NIVEIS[q]}: {e}")
    print(f"{ruim} diferenca(s) em {sum(len(grupos[n]) for n in quais)} classes, kits e multiclasses")
    return 2 if falta else int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
