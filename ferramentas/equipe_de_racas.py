#!/usr/bin/env python3
"""equipe_de_racas.py - P341: alguma raca ou sub-raca e obrigatoria na equipe de 6 mais forte? (so le)

A conta e a do equipe_de_seis.py (forca = raiz de dano x vida, os mesmos cenarios), com a raca de cada um por cima. Os numeros de cada raca saem do jogo pelo juiz_racas.py do univo-core.
Obrigatoria: a melhor equipe SEM a raca fica abaixo de 95% da melhor de todas, num nivel, em todos os cenarios. Morta: a melhor equipe COM ela nunca chega a 95%.
Conta: Forca (acerto e dano), Destreza (armadura), Constituicao (vida), acerto com a arma da raca, vida no nivel 1, armadura natural, salvamento, resistencia a magia, pena sob o sol (metade do tempo)
e a experiencia (quem precisa de mais fica niveis atras com a mesma experiencia; medido no meio do caminho entre um nivel e o outro).
Quem joga rola 18 onde importa: guerreiro 18 (76), 18 e 18 de Forca, Destreza e Constituicao; os outros 17, 18 e 16. A raca soma ou limita depois.
LIMITES: poder nato da raca, resistencia a elemento, encantamento e sono, visao, passo, furto e o que so vale contra um tipo de inimigo saem na tabela, nao na forca; kit que recusa a raca nao e visto; Inteligencia, Sabedoria e Carisma
nao contam. E conta de papel: escolhe o que ver em partida.
Uso: python3 ferramentas/equipe_de_racas.py JOGO [--niveis 1,5,10,20,30] [--fonte] [--md ARQ]      saida 0 = nenhuma raca obrigatoria nem morta
"""
import argparse
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(1, str(Path.home() / "Projetos/univo-core/entregas-eet"))
import equipe_de_seis as e  # noqa: E402
import juiz_classes as jc  # noqa: E402
import juiz_racas as jr  # noqa: E402

NOTA = {"guerreiro": (18, 18, 18), "outros": (17, 18, 16)}  # Forca, Destreza, Constituicao antes da raca
CONTA = ("grande", "acerto pelo tamanho", "armadura pelo tamanho", "Força com", "Destreza com", "Constituição com", "acerto com", "vida no nível 1", "CA natural", "salvamento contra", "resistência à magia", "sob o sol", "experiência", "classe")
GRANDE = 1  # pontos a mais por golpe do inimigo: as armas que ganham contra grandes ganham 2 em media (dado_grande.py), e metade dos inimigos usa arma
SALVA = ("morte", "varinhas", "magias", "sopro", "transformação")


def da_raca(j, olhos, tipo, nivel=1):
    """os numeros da raca para o fechar(), com os atributos de quem joga; a resistencia por nivel do gnomo das profundezas (2460) sobe 5 em cada nivel depois do 3, ate o 9"""
    forca, des, con = (olhos[f"{a} com {n}"] for a, n in zip(("Força", "Destreza", "Constituição"), NOTA[tipo]))
    t, x = j.tab("strmod")[str(forca)], j.tab("strmodex")["76"] if forca == 18 and tipo == "guerreiro" else {"TO_HIT": 0, "DAMAGE": 0}
    arma = max([v for k, v in olhos.items() if k.startswith("acerto com ")] or [0])
    sol = olhos.get("sob o sol", 0) / 2
    return {"acerto": int(t["TO_HIT"]) + int(x["TO_HIT"]) + arma + sol + olhos.get("acerto pelo tamanho", 0), "armadura": olhos.get("armadura pelo tamanho", 0), "leva": GRANDE * olhos.get("grande", 0), "dano": int(t["DAMAGE"]) + int(x["DAMAGE"]),
            "vida": int(j.tab("hpconbon")[str(con)]["WARRIOR" if tipo == "guerreiro" else "OTHER"]), "destreza": -int(j.tab("dexmod")[str(des)]["AC"]),
            "vida1": olhos.get("vida no nível 1", 0), "natural": 10 - olhos.get("CA natural", 0), "salvamento": sum(olhos.get(f"salvamento contra {s}", 0) for s in SALVA) / len(SALVA) + sol,
            "resistencia": olhos.get("resistência à magia", 0) + min(olhos.get("resistência à magia por nível", 0), 5 * max(nivel - 3, 0))}


def nivel_com(j, classe, nivel, parte):
    """o nivel de quem recebe `parte`% da experiencia que poe os outros no meio do caminho entre este nivel e o seguinte"""
    if parte == 100:
        return nivel
    t = j.tab("xplevel")[classe]
    xp = (int(t[str(nivel)]) + int(t.get(str(nivel + 1), t[str(nivel)]))) / 2 * parte / 100
    n = 1
    while n < 50 and int(t[str(n)]) < int(t[str(n + 1)]) <= xp:  # depois do ultimo nivel a tabela repete ou traz -1
        n += 1
    return n


def membros(j, racas, nivel, cenario):
    """{kit: {raca: membro}}"""
    out, lidos = {}, {}
    for quem in j.classes():
        base = e.ler(j, quem, nivel, cenario)
        kit, classe = base["r"]["kit"], base["r"]["classe"]
        tipo = "guerreiro" if classe in e.GUERREIROS else "outros"
        for raca, (_, olhos) in racas.items():
            if f"classe {classe}" not in olhos:
                continue
            n = nivel_com(j, classe, nivel, olhos["experiência"])
            if n != nivel and (kit, n) not in lidos:
                lidos[kit, n] = e.ler(j, quem, n, cenario)
            # menos nivel, os mesmos inimigos: o alvo e o golpe que leva sao os do nivel da equipe
            b = base if n == nivel else {**lidos[kit, n], "ca_alvo": base["ca_alvo"], "mais": base["mais"]}
            m = e.fechar(b, da_raca(j, olhos, tipo, n), nivel)
            out.setdefault(kit, {})[raca] = {**m, "raca": raca}
    return out


def melhor(ms, sem=None, com=None):
    """(forca, equipe) da melhor equipe de 6 kits, cada um na raca que mais lhe serve, sem a raca `sem` ou com ao menos um da raca `com`"""
    topo = (0, [])
    for k in range(41):
        p = 10 ** (k / 10 - 3)
        nota = lambda m: m["dano"] + p * m["vida"]  # noqa: E731, B023
        um = sorted((max((m for r, m in v.items() if r != sem), key=nota) for v in ms.values() if set(v) - {sem}), key=nota, reverse=True)
        fixos = sorted((v[com] for v in ms.values() if com in v), key=nota, reverse=True)[:3] if com else [None]
        for cantor in [None] + [max((m for r, m in v.items() if r != sem), key=nota) for v in ms.values() if next(iter(v.values()))["cancoes"] and set(v) - {sem}]:
            for f in fixos:
                postos = [x for x in (f, cantor) if x]
                if len({m["kit"] for m in postos}) < len(postos):
                    continue
                t = (postos + [m for m in um if m["kit"] not in {x["kit"] for x in postos}])[:6]
                topo = max(topo, (e.forca(t), t), key=lambda x: x[0])
    return topo


def julgar(ms, racas):
    """((forca, equipe) do topo, {raca: (parte sem ela, parte com ela)}). A busca nao garante o otimo: toda equipe achada vale para cada raca que ela tem ou deixa de ter"""
    todas = [melhor(ms)] + [melhor(ms, **{c: k}) for k in racas for c in ("sem", "com")]
    topo = max(todas, key=lambda x: x[0])
    vale = lambda k, tem: max([f for f, t in todas if t and (k in {m["raca"] for m in t}) == tem] or [0]) / topo[0]  # noqa: E731
    return topo, {k: (vale(k, False), vale(k, True)) for k in racas}


def um(x):
    jogo, n, racas, fonte = x
    j = e.abrir_jogo(jogo, fonte)
    return [(cenario, n, *julgar(membros(j, racas, n, cenario), racas)) for cenario in e.CENARIOS]


def resumo(contas):
    """(obrigatorias {raca: {nivel: [parte sem ela]}}, mortas {raca: a melhor parte com ela})"""
    sem, com = {}, {}
    for _, n, _, g in contas:
        for k, (s, c) in g.items():
            sem.setdefault(k, {}).setdefault(n, []).append(s)
            com[k] = max(com.get(k, 0), c)
    ob = {k: {n: v for n, v in x.items() if max(v) < e.FOLGA} for k, x in sem.items()}
    return {k: v for k, v in ob.items() if v}, {k: v for k, v in com.items() if v < e.FOLGA}, com


def folgas(contas):
    """{nivel: (a melhor equipe sem a raca que mais falta, a raca)}: 0 obrigatorias com a folga em 95,8% e passar raspando (o drow, 30/12)"""
    out = {}
    for n in sorted({n for _, n, _, _ in contas}):
        g = [g for _, m, _, g in contas if m == n]
        out[n] = min((max(x[k][0] for x in g), k) for k in g[0])
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--niveis", default="1,5,10,20,30")
    ap.add_argument("--fonte", action="store_true", help="mede com o 2190 desta pasta por cima do jogo, sem instalar (as racas sao as do jogo)")
    ap.add_argument("--md", type=Path)
    a = ap.parse_args(argv)
    racas = jr.ler_jogo(a.jogo)
    for n, r in json.loads((jc.RAIZ / "docs/racas-jogaveis.json").read_text(encoding="utf-8"))["racas"].items():
        if any("criatura grande" in x for x in r["outros"]):
            for o in [o for k, (_, o) in racas.items() if k.lower() == n]:  # raca do documento que esta copia ainda nao tem: quem acusa e o corpos_racas.py
                o["grande"] = 1
    with ProcessPoolExecutor(4) as p:
        contas = [c for cs in p.map(um, [(str(a.jogo), n, racas, a.fonte) for n in map(int, a.niveis.split(","))]) for c in cs]
    ob, mortas, com = resumo(contas)
    l = [f"nivel {n:2}, {c[0]} inimigo(s), {c[1]} lutas por dia: " + ", ".join(sorted(f"{m['kit']} {m['raca'].split(': ')[-1]}" for m in t)) for c, n, (_, t), _ in contas]
    l += [f"OBRIGATORIA {k}: sem ela a melhor equipe fica em " + ", ".join(f"{min(x):.0%} a {max(x):.0%} (nivel {n})" for n, x in v.items()) for k, v in ob.items()]
    l += [f"MORTA {k}: com ela a melhor equipe nunca passa de {v:.0%}" for k, v in mortas.items()]
    l += ["a melhor equipe com cada raca, no melhor cenario: " + ", ".join(f"{k.split(': ')[-1]} {v:.0%}" for k, v in sorted(com.items(), key=lambda x: -x[1]))]
    l += [f"a raca que mais falta (reprova abaixo de {e.FOLGA:.0%}): " + ", ".join(f"nivel {n} {k.split(': ')[-1]} {v:.1%}" for n, (v, k) in folgas(contas).items())]
    l.append(f"{len(ob)} obrigatorias, {len(mortas)} mortas, de {len(racas)}")
    print("\n".join(l))
    if a.md:
        fora = [f"| {k} | " + ("; ".join(f"{o} {v}" for o, v in sorted(x.items()) if not o.startswith((*CONTA, "ladrão", "Inteligência", "Sabedoria", "Carisma"))) or "-") + " |" for k, (_, x) in racas.items()]
        a.md.write_text("# As raças na equipe de seis (P341)\n\nGerado por `ferramentas/equipe_de_racas.py JOGO --md`. Conta de papel, sem partida; regras e limites no cabeçalho do programa.\n\n```\n" + "\n".join(l)
                        + "\n```\n\n## O que a conta não soma\n\n| Raça | Fica de fora |\n|---|---|\n" + "\n".join(fora) + "\n", encoding="utf-8")
    return int(bool(ob or mortas))


if __name__ == "__main__":
    sys.exit(main())
