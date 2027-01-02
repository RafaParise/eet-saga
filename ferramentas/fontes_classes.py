#!/usr/bin/env python3
"""fontes_classes.py - P199: toda vantagem de classe ou kit que a saga da a mais tem jogo original ou livro por tras? (so le)

Compara cada tabela de classe e kit com as do BG1, BG2 e IWD1 comprados, ate o nivel 40 (alem disso e so a extensao do EET). Poder novo precisa de linha em
docs/classes-fontes.json; com "igual", o programa confere que aquele jogo da o poder nos MESMOS niveis. Kits do Icewind Dale 2: kits_iwd2.py confere, aqui so se listam.
Uso: python3 ferramentas/fontes_classes.py JOGO     saida 1 = vantagem sem fonte, ou nivel diferente do original citado
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import classes_do_livro as cl  # noqa: E402
from kits_saga import ORIGINAIS, PROJETO, linhas  # noqa: E402
from lojas_itens import Leitor  # noqa: E402
from origem_override import TIPOS, Jogo  # noqa: E402

BASE = {"1": "clabma01", "3": "clabpr01", "4": "clabth01", "5": "clabba01", "6": "clabpa01", "11": "clabdr01", "12": "clabrn01", "20": "clabmo01"}
DO_IWD2 = ("UVK", "UVG", "UVMMON7", "UVP")  # poderes, dominios e bonus dos kits do IWD2: kits_iwd2.py e gerar_magias_iwd2.py


def poderes(texto):
    """{AP_x: [niveis ate 40]} de uma tabela de classe"""
    out = {}
    for l in (texto or "").splitlines()[3:]:
        for n, v in enumerate(l.split()[1:], 1):
            if v[:3].upper() in ("AP_", "GA_") and n <= 40:
                out.setdefault(v.upper(), []).append(n)
    return {k: sorted(v) for k, v in out.items()}


def sem_fonte(saga, originais, fontes, base=None, velhos=None):
    """[(tabela, poder, niveis, motivo)]; saga = {tabela: poderes}; originais = {jogo: {tabela: poderes}}
    base = {tabela de kit que nenhum original tem: tabela da classe}: o que a classe da, nos mesmos niveis, o kit herda
    velhos = {poder que ficou: [os que o 2750 juntou nele]}: vale a fonte de qualquer um deles"""
    def falta(tab, p, niveis, novo):
        if any(p in ts.get(tab, {}) for ts in originais.values()) or p[3:].startswith(DO_IWD2):
            return None
        if novo and any(ts.get((base or {}).get(tab), {}).get(p) == niveis for ts in originais.values()):
            return None
        f = fontes.get(p)
        if not f:
            return "sem fonte"
        if "igual" in f and tab not in f.get("a_mais", {}):
            jogo, la = f["igual"]
            return None if (la, niveis) in todos[jogo] else f"o {jogo} nao da {la} nesses niveis"
        return None if any(f.get(k) for k in ("igual", "livro", "interno", "original")) else "linha sem livro, jogo nem motivo"
    out = []
    todos = {j: [p for t in ts.values() for p in t.items()] for j, ts in originais.items()}
    for tab, ps in sorted(saga.items()):
        novo = not any(ts.get(tab) for ts in originais.values())
        for p, niveis in sorted(ps.items()):
            por = [falta(tab, p[:3] + n, niveis, novo) for n in (p[3:], *(velhos or {}).get(p[3:], ()))]
            if all(por):
                out.append((tab, p, niveis, por[0]))
    return out


def com_o_nome_que_ficou(fontes, troca):
    """o poder que o 2750 juntou a um igual tem a fonte dos dois: a do que ficou, ou a do que saiu"""
    out = dict(fontes)
    for velho, novo in troca.items():
        for p in ("AP_", "GA_"):
            if p + velho.upper() in fontes:
                out.setdefault(p + novo.upper(), fontes[p + velho.upper()])
    return out


def todas(l, jogo=None):
    """docs/classes-fontes.json mais os poderes das fichas (componente 2190), que trazem a fonte na ficha. jogo = a pasta, para os nomes que o 2750 juntou"""
    d = json.loads((PROJETO / "docs/classes-fontes.json").read_text(encoding="utf8"))
    if cl.instalado(l):
        d |= cl.fontes(cl.montar(cl.como_era(l, jogo) if jogo else l))
    if not jogo:
        return d
    from enxuga import trocados
    return com_o_nome_que_ficou(d, trocados(jogo))


def main(argv=None):
    a = (argv or sys.argv[1:])
    if len(a) != 1:
        sys.exit(__doc__)
    from usos_uma_vez import sem_guarda
    l = sem_guarda(Leitor(Path(a[0])))  # o 2970 poe uma marca entre a tabela e o poder
    fontes = todas(l, Path(a[0]))
    base = {x[5].lower(): BASE.get(x[8]) for x in linhas(l.ler("kitlist", "2da").decode("latin-1")) if len(x) > 8 and "*" not in x[5]}
    nomes = set(base) | {n for n in l.nomes("2da") if n.startswith("clab")}
    saga = {n: poderes((l.ler(n, "2da") or b"").decode("latin-1")) for n in nomes}
    originais = {}
    for j, pasta in ORIGINAIS.items():
        if j != "IWD2":
            o = Jogo(PROJETO / pasta)
            originais[j] = {n: poderes((o.conteudo(n, TIPOS["2da"]) or b"").decode("latin-1")) for n in nomes}
    from enxuga import nomes_velhos
    f = sem_fonte(saga, originais, fontes, base, {n.upper(): [v.upper() for v in vs] for n, vs in nomes_velhos(a[0]).items()})
    print(f"{len(saga)} tabelas de classe e kit; {len(f)} vantagem(ns) sem fonte")
    for x in f:
        print("  ", *x)
    return int(bool(f))


if __name__ == "__main__":
    sys.exit(main())
