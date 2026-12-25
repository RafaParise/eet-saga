#!/usr/bin/env python3
"""gerar_recrutas.py - componente 850: completa os recrutaveis que ficaram abaixo do pedido (P26) com arma +2 comum, de perto e a distancia.

Complemento do 500 (que veste os do BG1 e do Dragonspear pelo molde do Rafael). So ACRESCENTA: ninguem perde item nem estrela. Para cada ficha de
medir_recrutaveis.py com falta: escolhe o tipo de arma em que a pessoa ja tem mais estrelas e que a classe, o kit, a raca e a tendencia dela podem usar;
sem nenhuma estrela, da UMA no tipo escolhido. Arma +2 = a generica mais comum da saga (universo.py), nunca unica. Lancador leva duas pilhas de municao.
Uso: python3 ferramentas/gerar_recrutas.py JOGO [--gerar mods/univo_eet/lib/recrutas.tpa]
"""
import argparse
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import auditar_fichas as af  # noqa: E402
import medir_recrutaveis as mr  # noqa: E402
import universo as u  # noqa: E402
from gerar_equipamento import WEIDU  # noqa: E402
from lojas_itens import Leitor  # noqa: E402
from matriz_mods import alcance  # noqa: E402

NOSSAS = {"uvdagg2", "uvaxe2", "uvhamm2", "uvsper2"}  # arremesso +2 do componente 100
FORA = re.compile(r"e\d\d$|a$|.*dead$")  # copias de inimigo com o nome dele (Black Pits, ilusao) e cadaver: nao entram na equipe
PREFERE = {"perto": (90, 91, 96, 102, 101, 97, 115, 95, 92, 93, 98, 89, 94, 99, 100), "distancia": (107, 105, 104, 103, 96, 106, 92, 97, 98)}


def genericas(l):
    """{(perto|distancia, pericia): [(item, categoria de municao | None)]} e {categoria: municao}; +2, comuns, da mais espalhada a menos"""
    c = u.comuns(l, u.fontes(l, alcance(l)))
    arm, mun = {}, {}
    lista = [(len(x["fontes"]), max(x["peso"], key=x["peso"].get)) for x in c.values() if x["tipo"] in ("equipamento", "municao") and not u.RE_INGLES.search(x["nome"])]
    for _q, i in sorted(lista, reverse=True) + [(0, n) for n in sorted(NOSSAS)]:
        d = l.ler(i, "itm")
        cat, enc, per = struct.unpack_from("<H", d, 0x1C)[0], struct.unpack_from("<I", d, 0x60)[0], d[0x31]
        if enc != 2 and not (cat in af.MUNICAO.values() and enc == 1):
            continue
        tipos = {t for t, *_ in mr.armas(l, [i])}
        if cat in af.MUNICAO.values():
            if enc == 2 or cat not in mun:
                mun[cat] = i if cat not in mun or struct.unpack_from("<I", l.ler(mun[cat], "itm"), 0x60)[0] < 2 else mun[cat]
        elif 1 in tipos and 2 not in tipos:
            arm.setdefault(("perto", per), []).append((i, None))
        elif 2 in tipos:
            arm.setdefault(("distancia", per), []).append((i, None))
        elif 4 in tipos:
            arm.setdefault(("distancia", per), []).append((i, af.MUNICAO.get(cat)))
    return arm, mun


def escolher(faltas, ficha, per, arm, itens):
    """[(item, categoria de municao|None, pericia, precisa de estrela?)] para cada lado com falta"""
    out = []
    for lado in ("perto", "distancia"):
        if not any(lado in f for f in faltas):
            continue
        ops = [(per.get(p, 0), -PREFERE[lado].index(p), i, m, p) for (ld, p), v in arm.items() if ld == lado and p in PREFERE[lado]
               for i, m in v if not af.proibido(ficha, itens[i])]
        if ops:
            estrelas, _ordem, i, m, p = max(ops, key=lambda x: x[:2])
            out.append((i, m, p, estrelas == 0))
    return out


def tpa(tabela):
    t = ["// GERADO por ferramentas/gerar_recrutas.py: mudar la, nao aqui. Arma +2 comum de perto e a distancia para quem ainda nao tinha (P26).",
         "INCLUDE ~univo_eet/lib/vestir.tpa~"]
    for c, (quem, linhas) in sorted(tabela.items()):
        t.append(f"COPY_EXISTING ~{c}.cre~ ~override~ // {quem}")
        t += ["  " + x for x in linhas] + ["BUT_ONLY"]
    return "\n".join(t) + "\n"


def vagas(l):
    """{classe: vagas de arma na tela}, da numwslot.2da"""
    linhas = [x.split() for x in l.ler("numwslot", "2da").decode("latin-1").splitlines()[3:]]
    n = {x[0].lower().replace("_", "/"): int(x[1]) for x in linhas if len(x) > 1 and x[1].isdigit()}
    en = {1: "mage", 2: "fighter", 3: "cleric", 4: "thief", 5: "bard", 6: "paladin", 7: "fighter/mage", 8: "fighter/cleric", 9: "fighter/thief", 10: "fighter/mage/thief",
          11: "druid", 12: "ranger", 13: "mage/thief", 14: "cleric/mage", 15: "cleric/thief", 16: "fighter/druid", 17: "fighter/mage/cleric", 18: "cleric/ranger",
          19: "sorcerer", 20: "monk", 21: "shaman"}
    return {k: n.get(v, 2) for k, v in en.items()}


def montar(l):
    limite = vagas(l)
    itens, _fichas = af.levantar(l)
    arm, mun = genericas(l)
    tabela, nada = {}, []
    for quem, c, tem, per in mr.fichas(l):
        faltas = mr.falhas(mr.armas(l, tem), per)
        if not faltas or quem in ("wilson", "bdcaelar") or FORA.match(c):
            continue
        ficha = af.ler_ficha(l.ler(c, "cre"))
        esc = escolher(faltas, ficha, per, arm, itens)
        for lado in ("perto", "distancia"):
            if any(lado in f for f in faltas) and not any((x[2], x[0]) in [(p, i) for (ld, p), v in arm.items() if ld == lado for i, _ in v] for x in esc):
                nada.append((quem, c, lado))
        maos = [] if ficha["classe"] == 20 else [f"arma{n}" for n in range(1, limite.get(ficha["classe"], 2) + 1)]  # monge luta com os punhos: vai na mochila
        livres = [p for p in maos if p not in ficha["pos"]] + [f"mochila{i}" for i in range(1, 17) if f"mochila{i}" not in ficha["pos"]]
        aljavas = [p for p in ("aljava1", "aljava2", "aljava3") if p not in ficha["pos"]]
        nomes = {**WEIDU}
        linhas = []
        for i, m, p, estrela in esc:
            if estrela:
                linhas.append(f"LPF uv_saber INT_VAR qual = {p} pontos = 1 END")
            if i not in tem:
                linhas.append(f"ADD_CRE_ITEM ~{i}~ (0) (0) (0) ~IDENTIFIED~ ~{nomes[livres.pop(0)]}~")
            if m and mun.get(m):
                for lugar in (aljavas or livres)[:2]:
                    linhas.append(f"ADD_CRE_ITEM ~{mun[m]}~ (40) (0) (0) ~IDENTIFIED~ ~{nomes[lugar]}~")
        if linhas:
            tabela[c] = (quem, linhas)
    return tabela, nada


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--gerar", type=Path)
    a = ap.parse_args(argv)
    tabela, nada = montar(Leitor(a.jogo))
    print(f"{len(tabela)} fichas de {len({q for q, _ in tabela.values()})} recrutaveis a completar; sem arma que possam usar: {nada}")
    if a.gerar:
        a.gerar.write_text(tpa(tabela), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
