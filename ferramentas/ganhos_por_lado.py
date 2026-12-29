#!/usr/bin/env python3
"""ganhos_por_lado.py - P331: o que a saga da ao bom, ao neutro e ao mau, por jogo (ouro, experiencia, itens, poderes, companheiros, lojas), e onde o mau perde sem nada em troca (so le; 29/12/2026)

Junta quatro contas: (1) as conversas, pelo grafo do portas_do_mau.py, cada perfil com o que so ele alcanca; (2) os itens que se acham no jogo e que um lado nao pode usar (bits de uso do .itm);
(3) o preco das lojas pela reputacao (repmodst.2da); (4) o familiar de cada alinhamento.
Perde sem troca = o mau (reputacao 10 ou 1) deixa de ganhar algo numa conversa e, nela, nada ha que so ele ganhe. So passa com a troca escrita em docs/ganhos-trocas.json.
Recompensa de roteiro entra quando pede uma marca que so uma fala fechada grava. Limite: "so ele alcanca" nao diz que o caminho e facil.
Uso: python3 ganhos_por_lado.py JOGO PASTA_DO_TEXTO [--md docs/GANHOS-POR-LADO.md]      ~40 s; saida 0 = o mau nao perde sem troca; 1 = perde; 2 = nao deu para ler
"""
import argparse
import collections
import itertools
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import atos_morais as atos  # noqa: E402
import portas_do_mau as portas  # noqa: E402
from lojas_itens import Leitor, levantar  # noqa: E402

LADOS = ("bom18", "neutro10", "mau10", "mau1")
NOME = {"bom18": "bom (rep. 18)", "neutro10": "neutro (rep. 10)", "mau10": "mau (rep. 10)", "mau1": "mau (rep. 1)"}
VALE = ("experiencia", "ouro", "item", "poder", "companheiro", "loja")
TROCAS = Path(__file__).resolve().parent.parent / "docs/ganhos-trocas.json"
VEREDITOS = TROCAS.with_name("atos-vereditos.json")
USO = {"mau": 1 << 1, "bom": 1 << 2, "neutro": 1 << 3}  # bits de 0x1e do ITM: quem NAO usa


def medir(acoes):
    """{coluna: valor} do que um conjunto de acoes da; a mesma acao em duas falas conta uma vez"""
    v = collections.Counter()
    for a in set(acoes):
        xp, ouro, itens = portas.ganho(a)
        v["experiencia"] += xp
        v["ouro"] += ouro
        v["item"] += len(itens)
        v["poder"] += len(re.findall(r"AddSpecialAbility\(|ReallyForceSpellRES\(\"SPIN|PermanentStatChange\(", a, re.I))
        v["companheiro"] += len(re.findall(r"\bJoinParty\w*\(", a, re.I))
        v["loja"] += len(re.findall(r"\bStartStore\(", a, re.I))
    return +v


def por_conversa(al):
    """{conversa: {perfil: ganhos}}"""
    out = collections.defaultdict(dict)
    for p in LADOS:
        d = collections.defaultdict(set)
        for c, a in al[p][0]:
            d[c].add(a)
        for c, s in d.items():
            m = medir(s)
            if m and c not in atos.TESTE:
                out[c][p] = m
    return out


def perdas(conv):
    """[(conversa, perfil mau, o que perde, o que so ele ganha)]"""
    out = []
    for c, v in conv.items():
        b = v.get("bom18", {})
        for p in ("mau10", "mau1"):
            m = v.get(p, {})
            perde = {k: b.get(k, 0) - m.get(k, 0) for k in VALE if b.get(k, 0) > m.get(k, 0)}
            ganha = {k: m.get(k, 0) - b.get(k, 0) for k in VALE if m.get(k, 0) > b.get(k, 0)}
            if perde:
                out.append((c, p, perde, ganha))
    return out


RE_BLOCO = re.compile(r"AddexperienceParty|AddXPObject|GiveItemCreate|GivePartyGold|AddSpecialAbility|JoinParty", re.I)


def roteiros_fechados(linhas, fechadas):
    """{perfil: [(bloco, ganhos)]}: recompensa de roteiro que pede uma marca que esse perfil nunca consegue (so a igualdade, Global(NOME,valor); o resto conta como possivel)"""
    out = collections.defaultdict(list)
    for x in linhas:
        if not RE_BLOCO.search(x):
            continue
        cab, _, resto = x.partition(" IF ")
        cond, _, faz = resto.partition(" THEN ")
        pede = [(n.upper(), v) for nao, n, v in re.findall(r'(!?)\bGlobal\("?([^,"()]+)"?,(-?\d+)\)', cond) if not nao]
        faz = re.sub(r'(GiveItemCreate)\([^()"]*"([^"]+)" ""\)', r'\1("\2")', faz, flags=re.I)
        limpo = re.sub(r'(?: -?\d+){4}""(?: "")?|(?: 0)+""(?: "")?', "", faz)
        for p, f in fechadas.items():
            if any(v in f.get(n, ()) for n, v in pede):
                m = medir([limpo])
                if m:
                    out[p].append((cab, m))
    return out


def bolsa(l, nome):
    """(experiencia por pessoa, ouro, itens) de quem mata essa criatura: o que ela vale e o que carrega"""
    d = l.ler(nome, "cre")
    if d[:8] != b"CRE V1.0":
        return 0, 0, 0
    xp, = struct.unpack_from("<I", d, 0x14)
    ouro, = struct.unpack_from("<I", d, 0x1C)
    return round(xp / 6), ouro, struct.unpack_from("<I", d, 0x2C0)[0]


def melhor(g, c, r, teto=1500):
    """(experiencia, ouro, itens, luta?) do melhor caminho que comeca nesta resposta"""
    alvo = r[3] if r[3] in g else None
    fim = itertools.islice(portas.caminhos(g, alvo, ((c, None),), r[2]), teto) if alvo else [r[2]]
    v = [(*portas.ganho(a)[:2], len(set(portas.ganho(a)[2])), bool(atos.CAUSA["luta"].search(a))) for a in fim]
    return max(v) if v else (0, 0, 0, False)


def por_escolha(g, ruins, dono, l):
    """[(jogo, onde, (exp, ouro, itens) da escolha ma, o mesmo da melhor irma que nao e ma)]; matar conta o que o morto vale e carrega"""
    out, falas = [], collections.defaultdict(set)
    for onde in ruins:
        c, f, r = re.match(r"(.+) f(\d+) r(\d+)$", onde).groups()
        falas[c, int(f)].add(int(r))
    for (c, f), rs in falas.items():
        if (c, f) not in g or c in atos.TESTE:
            continue
        todas = {i: melhor(g, c, r) for i, r in enumerate(g[c, f][2], 1)}
        honestas = [v[:3] for i, v in todas.items() if i not in rs]
        for i in sorted(rs & set(todas)):
            v, quem = todas[i], sorted(dono.get(c, (None, ()))[1])
            b = bolsa(l, quem[0]) if v[3] and quem else (0, 0, 0)
            out.append((dono.get(c, (None,))[0], f"{c} f{f} r{i}", tuple(x + y for x, y in zip(v, b)), max(honestas) if honestas else (0, 0, 0)))
    return out


def itens_vedados(l):
    """{lado: [itens que se acham no jogo e esse lado nao usa]}"""
    itens, _, onde = levantar(l)
    out = {k: [] for k in USO}
    for n in itens:
        if not onde.get(n):
            continue
        u, = struct.unpack_from("<I", l.ler(n, "itm"), 0x1E)
        proibe = {k for k, b in USO.items() if u & b}
        if len(proibe) < 3:
            for k in proibe:
                out[k].append(n)
    return out


def precos(l):
    t = [x.split() for x in l.ler("repmodst", "2da").decode("latin1").split("\n") if x.strip()]
    return dict(zip(map(int, t[2]), map(int, t[3][1:])))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("texto", type=Path)
    ap.add_argument("--md", type=Path)
    ap.add_argument("--vereditos", type=Path, default=VEREDITOS, help="{resposta: [peso, por que]}, lidos a mao")
    a = ap.parse_args(argv)
    if not (a.texto / "dlg.txt").exists():
        print("falta o dlg.txt: rode o texto_do_jogo.py")
        return 2
    l = Leitor(a.jogo)
    g = portas.ler(open(a.texto / "dlg.txt", encoding="utf-8", errors="replace").read().splitlines())
    _, al = portas.portas(g, a.texto)
    conv = por_conversa(al)
    dono = atos.donos(atos.fichas(l), atos.gente_das_areas(l))
    motivos = json.loads(TROCAS.read_text(encoding="utf-8")) if TROCAS.exists() else {}  # {conversa: o que o mau ganha em troca, e onde}
    total = collections.defaultdict(collections.Counter)
    for c, v in conv.items():
        for p, m in v.items():
            total[str(dono.get(c, (None,))[0]), p].update(m)
    t = ["# O que a saga dá ao bom, ao neutro e ao mau (P331)", "", "Gerado por `ferramentas/ganhos_por_lado.py`; não editar à mão. Só leitura.", "",
         "## Conversas: tudo o que cada lado alcança, por jogo", "", "`None` = conversa de companheiro ou de criatura que o roteiro cria. Experiência por pessoa.", "",
         "| Jogo | Lado | Experiência | Ouro | Itens | Poderes | Companheiros | Lojas |", "|---|---|---|---|---|---|---|---|"]
    for j in sorted({k[0] for k in total}):
        t += [f"| {j} | {NOME[p]} | " + " | ".join(str(total[j, p][k]) for k in VALE) + " |" for p in LADOS]
    soma = {p: sum((total[k] for k in total if k[1] == p), collections.Counter()) for p in LADOS}
    t += [f"| **soma** | {NOME[p]} | " + " | ".join(str(soma[p][k]) for k in VALE) + " |" for p in LADOS]
    ps = perdas(conv)
    fechado = roteiros_fechados(open(a.texto / "bcs.txt", encoding="utf-8", errors="replace"), {p: al[p][2] for p in LADOS})
    do_bom = {b for b, _ in fechado["bom18"]}
    sem = sorted({c for c, _, _, ganha in ps if not ganha and not motivos.get(c)})
    junta = lambda d: ", ".join(f"{k} {v}" for k, v in d.items()) or "nada"  # noqa: E731
    t += ["", "## Onde o mau ganha menos que o bom", "", "| Conversa | Jogo | Quem | Perde | Ganha só ele | Troca |", "|---|---|---|---|---|---|"]
    t += [f"| {c} | {dono.get(c, (None,))[0]} | {NOME[p]} | {junta(x)} | {junta(y)} | {motivos.get(c) or ('na própria conversa' if y else '**nenhuma**')} |" for c, p, x, y in sorted(ps)]
    mais = sorted((c, p, {k: v[p][k] - v.get('bom18', {}).get(k, 0) for k in VALE if v[p][k] > v.get('bom18', {}).get(k, 0)}) for c, v in conv.items() for p in ("mau10", "mau1") if p in v)
    mais = [x for x in mais if x[2]]
    t += ["", f"## Onde o mau ganha mais que o bom: {len({x[0] for x in mais})} conversas", "", "| Conversa | Jogo | Quem | Ganha a mais |", "|---|---|---|---|"] + [f"| {c} | {dono.get(c, (None,))[0]} | {NOME[p]} | {junta(x)} |" for c, p, x in mais]
    if a.vereditos.exists():
        ruins = [k for k, v in json.loads(a.vereditos.read_text(encoding="utf-8")).items() if v[0] < 0]
        es = por_escolha(g, ruins, dono, l)
        pior = [e for e in es if e[2] < e[3] and e[2][1] <= e[3][1] and e[2][2] <= e[3][2]]
        t += ["", f"## Escolha má contra a melhor honesta da mesma fala: {len(es)} respostas; {len(pior)} rendem menos em tudo", "",
              "Experiência por pessoa, ouro e itens. Matar conta o que o morto vale e carrega; o que o roteiro dá depois não conta.", "", "| Jogo | Resposta | Má | Honesta |", "|---|---|---|---|"]
        t += [f"| {j} | {o} | {' / '.join(map(str, m))} | {' / '.join(map(str, b))} |" for j, o, m, b in sorted(pior, key=lambda e: str(e[0]) + e[1])]
        print(f"escolhas mas: {len(es)}; rendem menos que a honesta em tudo: {len(pior)}; soma ma {[sum(e[2][i] for e in es) for i in range(3)]}, honesta {[sum(e[3][i] for e in es) for i in range(3)]}")
    t += ["", "## Recompensa que o roteiro só dá a um lado (a marca que ela pede vem de fala fechada ao outro)", "", "| Fechada para | Roteiro | O que dá |", "|---|---|---|"]
    t += [f"| {NOME[p]} | {b} | {junta(m)} |" for p in LADOS for b, m in fechado[p] if p == "bom18" or b not in do_bom]
    rot = sorted({b for p in ("mau10", "mau1") for b, _ in fechado[p]} - do_bom)
    sem += [b for b in rot if not motivos.get(b)]
    print(f"recompensa de roteiro fechada so ao mau: {len(rot)} {rot[:12]}; so ao bom: {len(do_bom - {b for p in ('mau10', 'mau1') for b, _ in fechado[p]})}; marcas fechadas {({p: len(al[p][2]) for p in LADOS})}")
    ved, pr = itens_vedados(l), precos(l)
    t += ["", "## Itens que se acham no jogo e um lado não usa", ""] + [f"- {k}: {len(v)} itens vedados" for k, v in ved.items()]
    t += ["", "## Preço das lojas pela reputação (`repmodst.2da`, 100 = normal)", "", ", ".join(f"{r}: {v}" for r, v in pr.items()), ""]
    if a.md:
        a.md.write_text("\n".join(t), encoding="utf-8")
    for x in t[8:8 + 2 + 4 * (len({k[0] for k in total}) + 1)]:
        print(x)
    print("itens vedados:", {k: len(v) for k, v in ved.items()}, "| conversas em que o mau ganha mais:", len({x[0] for x in mais}))
    print(f"o mau perde sem troca em {len(sem)} conversas: {' '.join(sem)}")
    return 1 if sem else 0


if __name__ == "__main__":
    sys.exit(main())
