#!/usr/bin/env python3
"""o_que_se_perde.py - o documento do P285: o que a equipe perde para sempre, por prazo ou por escolha, e o que so os guias dizem (so le o jogo; 27/12/2026)

Junta missoes_exclusivas.py e prazos_das_missoes.py (rodados agora, no jogo dado) com os vereditos lidos a mao: docs/missoes-exclusivas-motivos.json e docs/prazos-motivos.json.
Os casos so dos guias que ja foram lidos no jogo ficam em docs/guias-motivos.json com a evidencia (recurso e regex), procurada de novo a cada vez; NOME.area = caminhos daquela área.
Candidata nova sem veredito, evidencia que sumiu, veredito "conferir" ou prazo que sumiu do jogo REPROVA: montagem nova pede leitura nova. Os dias saem sempre do jogo.
Uso: python3 ferramentas/o_que_se_perde.py JOGO [--md docs/O-QUE-SE-PERDE.md]        ~40 s; saida 0 = tudo lido; 1 = falta veredito; 2 = nao deu para ler
"""
import argparse
import fnmatch
import functools
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from lojas_itens import Leitor  # noqa: E402
from pontos_sem_volta import levantar, linhas_area  # noqa: E402
from texto_do_jogo import Texto  # noqa: E402

RAIZ = AQUI.parent
DUET = RAIZ / "entrada-duet/DUET-SO-UMA-VEZ.md"
JOGOS = {"Baldur's Gate II": "Baldur's Gate II", "Throne of Bhaal": "Trono de Bhaal", "Baldur's Gate (": "Baldur's Gate", "Siege of": "Siege of Dragonspear", "Icewind Dale +": "Icewind Dale", "Icewind Dale II": "Icewind Dale II"}
ORDEM = ["Baldur's Gate", "Siege of Dragonspear", "Baldur's Gate II", "Trono de Bhaal", "Icewind Dale", "Icewind Dale II"]


def lidos(d):
    return {k: v for k, v in d.items() if not k.startswith("_")}


def faltas(fechos, prazos, mf, mz):
    """o que impede o documento de sair: candidata sem leitura, ou leitura de prazo que o jogo nao tem"""
    mz, tem = lidos(mz), {p["prazo"] for p in prazos}
    chaves = sorted({f"{f['nome']}|{f['variavel']}" for f in fechos})
    return ([f"missão sem veredito: {k}" for k in chaves if mf.get(k, ["conferir"])[0] == "conferir"]
            + [f"prazo sem veredito: {p['prazo']}" for p in prazos if p["perde"] and p["prazo"] not in mz]
            + [f"prazo que não existe no jogo: {k}" for k in mz if k not in tem])


def evidencias(mg, ler, nomes):
    """as leituras de guia que o jogo nao confirma mais; ler(nome, ext) -> linhas, nomes(ext) -> recursos"""
    out = []
    for k, (ver, _, evs) in lidos(mg).items():
        if ver not in ("certo", "em parte", "errado") or not any(not a.startswith("!") for a, _ in evs):
            out.append(f"leitura de guia sem prova: {k}")
        for alvo, rx in evs:
            nega, (n, ext) = alvo.startswith("!"), alvo.lstrip("!").rsplit(".", 1)
            tem = any(re.search(rx, x, re.I) for r in (fnmatch.filter(nomes(ext), n) if "*" in n else [n]) for x in ler(r, ext))
            if tem == nega:
                out.append(f"guia {k}: {'apareceu' if nega else 'sumiu'} em {alvo.lstrip('!')}: {rx}")
    return out


def dias(ds):
    ns = [f"{d:g}".replace(".", ",") for d in sorted(d for d in ds if d < 1000)]  # 1000 dias = o roteiro desliga o prazo
    return (", ".join(ns[:-1]) + " ou " + ns[-1] if ns[1:] else ns[0]) + (" dia" if ns == ["1"] else " dias")


def guias(txt):
    """[(jogo, numero, tipo, faz, perde, ate quando, grau)] das tabelas do Duet"""
    out, jogo = [], None
    for x in txt.splitlines():
        if x.startswith("## "):
            jogo = next((JOGOS[k] for k in sorted(JOGOS, key=len, reverse=True) if x[3:].startswith(k)), None)
        elif jogo and re.match(r"\| \d+ \|", x):
            c = [y.strip() for y in x.strip().strip("|").split("|")]
            if len(c) == 7:
                out.append((jogo, *c[:5], c[6]))
    return out


def texto(fechos, prazos, mf, mz, gs, mg={}):
    dia = {p["prazo"]: p["dias"] for p in prazos}
    s = ["# O que se perde para sempre (P285)", "",
         "Gerado por `ferramentas/o_que_se_perde.py`; não editar à mão. As duas primeiras partes foram lidas nos roteiros e nas conversas do jogo, não vistas em partida. A última é de guia.",
         "Áreas e passagens sem volta: `docs/SEM-VOLTA.md`.", "", "## Prazos que correm em silêncio", "",
         "Vários números = o roteiro usa mais de um: em geral o primeiro é a cobrança e o outro é o fim, ou depende da conversa.", "",
         "| Jogo | O que fazer | Prazo | Se passar |", "|---|---|---|---|"]
    ps = [(ORDEM.index(v[1]) if v[1] in ORDEM else 99, v[2], k, v) for k, v in lidos(mz).items() if v[0] == "perde"]
    s += [f"| {v[1]} | {v[2]} | {dias(dia[k])} | {v[3]} |" for _, _, k, v in sorted(ps, key=lambda x: x[:3])]
    s += ["", "## Escolhas que fecham uma missão", ""]
    s += sorted({f"- **{f['nome']}**: {mf[k][1]}." for f in fechos if mf[k := f"{f['nome']}|{f['variavel']}"][0] == "perde"})
    s += ["", "## O que os guias dizem, conferido no jogo", "", "Fonte dos guias: `entrada-duet/DUET-SO-UMA-VEZ.md`, mesmo jogo e mesmo número. A coluna \"No jogo\" foi lida nos roteiros e conversas, não vista em partida.", "",
          "| Jogo | # | O guia diz | Que se perde | No jogo |", "|---|---|---|---|---|"]
    lido = lambda g: mg.get(f"{g[0]}|{g[1]}")  # noqa: E731
    s += [f"| {j} | {n} | {a} | {b} | **{x[0].capitalize()}:** {x[1]} |" for j in ORDEM for g in gs if g[0] == j and (x := lido(g)) for _, n, _, a, b, _, _ in [g]]
    s += ["", "## Só nos guias, não conferido no jogo", "", "Mesma fonte. Onde contradiz as partes de cima, valem as de cima."]
    for j in ORDEM:
        if da := [g for g in gs if g[0] == j and g[2] != "—" and not lido(g)]:
            s += ["", f"### {j}", "", "| # | O que se faz | O que se perde | Até quando dá | Grau |", "|---|---|---|---|---|"] + [f"| {n} | {a} | {b} | {c} | {g} |" for _, n, _, a, b, c, g in da]
    return "\n".join(s) + "\n"


def leitor(l):
    """ler(nome, ext) -> linhas: conversa e roteiro pelo texto_do_jogo.py, NOME.area pelos caminhos do pontos_sem_volta.py (so levantados se alguem pedir)"""
    t, areas = Texto(l), functools.cache(lambda: linhas_area(levantar(l)))
    return functools.cache(lambda n, e: areas().get(n, []) if e == "area" else t.de(n, e))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--md", type=Path)
    o = ap.parse_args(argv)
    with tempfile.TemporaryDirectory() as t:
        js = [Path(t) / n for n in ("missoes_exclusivas", "prazos_das_missoes")]
        ps = [subprocess.Popen([sys.executable, str(AQUI / f"{j.name}.py"), str(o.jogo), "--json", str(j)], stdout=subprocess.DEVNULL) for j in js]
        # as evidencias dos guias nao dependem das duas leituras: andam junto com elas
        mf, mz, mg = (json.loads((RAIZ / "docs" / n).read_text()) for n in ("missoes-exclusivas-motivos.json", "prazos-motivos.json", "guias-motivos.json"))
        try:
            l = Leitor(o.jogo)
            provas = evidencias(mg, leitor(l), l.nomes)
        finally:
            rs = [p.wait() for p in ps]
        if any(rs):
            print("SEM PROVA: não deu para ler o jogo")
            return 2
        fechos, prazos = json.loads(js[0].read_text())["fechos"], json.loads(js[1].read_text())
    f = faltas(fechos, prazos, mf, mz) + provas
    print(*f, f"{len(fechos)} fechos, {len(prazos)} prazos e {len(lidos(mg))} casos de guia lidos; {len(f)} sem veredito ou sem prova", sep="\n")
    if f:
        return 1
    if o.md:
        o.md.write_text(texto(fechos, prazos, mf, mz, guias(DUET.read_text()), mg))
        print("escrito:", o.md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
