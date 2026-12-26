#!/usr/bin/env python3
"""gatilhos_chefes.py - P169: todo gatilho de chefe e de fim de capitulo da saga, tirado dos roteiros e das conversas (so le o jogo)

Gatilho = bloco que MOVE A HISTORIA: muda o capitulo, comeca cena, tela de texto, fim de campanha ou vai a outra campanha. "De chefe" quando a condicao espera a morte de alguem.
De cada um: jogo, roteiro, quem tem de morrer, variaveis exigidas, e o que acontece. Defeito que a leitura prova:
  NINGUEM  espera a morte de um nome interno que nenhuma ficha do jogo tem: nunca dispara
  SEM LUGAR  a ficha existe, mas nenhuma area, roteiro ou conversa a poe no jogo
  SEM CENA  a cena que ele comeca nao existe
Nao diz se o gatilho dispara EM JOGO: isso e da prova (docs/GATILHOS.md tem a coluna).
Uso: python3 gatilhos_chefes.py [JOGO] [--json ARQ] [--conferir]     --conferir: saida 1 se houver defeito sem linha em gatilhos-motivos.json ("TIPO:roteiro:nome" ou "TIPO:*:nome")
"""
import argparse
import collections
import concurrent.futures
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import historia_intacta as h  # noqa: E402
from lojas_itens import Leitor, res  # noqa: E402
from matriz_mods import jogo_da_area  # noqa: E402
from unicos_repetidos import atores_are  # noqa: E402

MOTIVOS = Path(__file__).resolve().parent.parent / "docs/gatilhos-motivos.json"
MORTE = {"dead", "died", "numdead", "numdeadgt"}
CONTA = {"numdead": "global", "numdeadgt": "globalgt"}  # a mesma conta sobre a variavel SPRITE_IS_DEAD
PROPRIO = "(ele mesmo)"  # Die(): o roteiro e do proprio morto
CENA = {"startcutscene", "startcutsceneex"}
HISTORIA = CENA | {"incrementchapter", "textscreen", "endcredits", "movetocampaign"}
CRIA = re.compile(r"creat|spawn|transform|changeanimation|replace", re.I)


def ids(l, nome):
    p = l.over.get(f"{nome}.ids")
    t = (p.read_bytes() if p else l.jogo.conteudo(nome, 0x3F0) or b"").decode("latin-1")
    out = {}
    for x in t.splitlines():
        if m := re.match(r"\s*(0x[0-9a-fA-F]+|\d+)\s+(\w+)\s*\(", x):
            out.setdefault(int(m[1], 0), m[2].lower())
    return out


def bloco(trs, acoes, trig, act):
    """{"mortes", "quantas", "vars", "outras", "faz", "cria", "poe"} de um bloco; nomes ja em minusculas. quantas: ao lado de cada morte, (conta, numero) ou None = uma basta"""
    mortes, quantas, var, outras, faz, cria, poe = [], [], [], [], [], [], []
    for x in trs:
        m = re.match(r'(\d+) (-?\d+) (\d+) .*?"([^"]*)" "([^"]*)"', x)
        if not m:
            continue
        nome, nao = trig.get(int(m[1]), ""), m[3] == "1"
        morto = re.match(r"GLOBAL(?:SPRITE_IS_DEAD)(.+)", m[4], re.I)
        if nome == "die" and not nao:
            mortes.append(PROPRIO)
            quantas.append(None)
        elif morto and nome.startswith("global"):  # Global("SPRITE_IS_DEADx","GLOBAL",0) = x ainda vive
            mortes.append(("!" if nao != (nome == "global" and m[2] == "0") else "") + morto[1].lower())
            quantas.append((nome, int(m[2])) if m[2] != "0" else None)
        elif nome in MORTE and m[4]:
            mortes.append(("!" if nao else "") + m[4].lower())
            quantas.append((CONTA[nome], int(m[2])) if nome in CONTA else None)
        elif nome.startswith("global") and m[4]:
            var.append(f"{'!' if nao else ''}{nome}({m[4][6:]},{m[4][:6]},{m[2]})")
        else:
            outras.append(("!" if nao else "") + (nome or m[1]))
    for x in acoes:
        m, textos = re.match(r"(\d+)OB", x), re.findall(r'"([^"]*)"', x)
        nome = act.get(int(m[1]), "") if m else ""
        alvo = next((t.lower() for t in textos if t), "")
        if nome in HISTORIA:
            faz.append((nome, alvo))
        elif nome == "setglobal" and re.fullmatch(r"global(chapter|\w*_chapter)", alvo):
            faz.append(("chapter", re.split(r"OB ", x)[-1].split('"')[0].split()[0]))
        if nome in ("setglobal", "incrementglobal") and alvo:
            poe.append(alvo)
        if CRIA.search(nome):
            cria += [t.lower() for t in textos if t]
    return {"mortes": mortes, "quantas": quantas, "vars": var, "outras": outras, "faz": faz, "cria": cria, "poe": poe}


def ler_bcs(args):
    jogo, nomes = args
    l = Leitor(jogo)
    trig, act = ids(l, "trigger"), ids(l, "action")
    out, cria, marca = [], collections.defaultdict(set), collections.defaultdict(set)
    for n in nomes:
        for i, (trs, resp) in enumerate(h.bcs(l.ler(n, "bcs"))):
            b = bloco(trs, [a for _, z in resp for a in z], trig, act)
            for c in b.pop("cria"):
                cria[c].add(n)
            for v in b.pop("poe"):  # a morte liga uma variavel, e outro roteiro espera por ela
                marca[v] |= {n if q == PROPRIO else q for q in b["mortes"] if not q.startswith("!")}
            if b["faz"]:
                out.append({"roteiro": n, "bloco": i, **b})
    return out, dict(cria), {k: v for k, v in marca.items() if v}


def levantar(jogo, partes=4):
    l = Leitor(jogo)
    nomes = l.nomes("bcs")
    out, cria, marca = [], collections.defaultdict(set), collections.defaultdict(set)
    with concurrent.futures.ProcessPoolExecutor(partes) as ex:
        for z, c, w in ex.map(ler_bcs, [(jogo, nomes[i::partes * 4]) for i in range(partes * 4)]):
            out += z
            for k, v in c.items():
                cria[k] |= v
            for k, v in w.items():
                marca[k] |= v
    for n in l.nomes("dlg"):  # conversa tambem cria gente
        for x in re.findall(rb'(?i)(?:creat|spawn)\w*\s*\(\s*"([^"]+)"', l.ler(n, "dlg")):
            cria[x.decode("latin-1").lower()].add(f"{n}.dlg")
    for g in out:  # morte -> variavel -> gatilho
        g["por_variavel"] = sorted({q for x in g["vars"] if (m := re.fullmatch(r"(!?)(\w+)\((.*),([^,]*),(-?\d+)\)", x)) and not (m[1] == "" and m[2] == "global" and m[5] == "0")
                                    for q in marca.get((m[4] + m[3]).lower(), ())})
    fichas, usa = collections.defaultdict(set), collections.defaultdict(set)  # nome interno -> fichas; roteiro -> fichas que o usam
    for n in l.nomes("cre"):
        d = l.ler(n, "cre")
        if len(d) >= 0x2A0:
            fichas[res(d[0x280:0x2A0]).lower()].add(n)
            for o in range(0x248, 0x270, 8):
                usa[res(d[o:o + 8]).lower()].add(n)
    areas, dono, letreiro = collections.defaultdict(set), collections.defaultdict(set), collections.defaultdict(set)
    for a in l.nomes("are"):
        d = l.ler(a, "are")
        if len(d) < 0x9C:
            continue
        dono[res(d[0x94:0x9C]).lower()].add(a)
        for f in atores_are(d):
            areas[f.lower() if isinstance(f, str) else str(f).lower()].add(a)
        o, n = struct.unpack_from("<IH", d, 0x54)
        for i in range(n):  # o ator pode ter nome interno proprio, que passa por cima do da ficha (bandeira 0x8)
            letreiro[d[o + 272 * i:o + 272 * i + 32].split(b"\0")[0].decode("latin-1").lower()].add(a)
    return l, sorted(out, key=lambda x: (x["roteiro"], x["bloco"])), cria, fichas, areas, dono, letreiro, usa


def defeitos(gat, cria, fichas, areas, letreiro, cenas):
    out = set()
    for g in gat:
        for q in g["mortes"]:
            q = q.lstrip("!")
            if q in letreiro or q == PROPRIO:
                continue
            if q not in fichas:
                out.add(("NINGUEM", g["roteiro"], q))
            elif not any(f in cria or f in areas for f in fichas[q]):
                out.add(("SEM LUGAR", g["roteiro"], q))
        out |= {("SEM CENA", g["roteiro"], alvo) for nome, alvo in g["faz"] if nome in CENA and alvo and alvo not in cenas}
    return sorted(out)


def dar_jogo(gat, dono, usa, areas, comprados):
    """de que jogo e cada gatilho: a area dona do roteiro; a area de quem o usa; quem chama a cena; por fim, o jogo comprado que ja tinha o arquivo"""
    for g in gat:
        g["jogo"] = jogo_de(g["roteiro"], dono)
        if g["jogo"] == "?":
            g["jogo"] = next((j for f in sorted(usa.get(g["roteiro"], ())) for a in sorted(areas.get(f, ())) if (j := jogo_da_area(a))), "?")
    for _ in range(6):  # cena que chama cena
        chama = {alvo: g["jogo"] for g in gat if g["jogo"] != "?" for nome, alvo in g["faz"] if nome in CENA}
        for g in gat:
            if g["jogo"] == "?":
                g["jogo"] = chama.get(g["roteiro"], "?")
    for g in gat:
        if g["jogo"] == "?":
            tem = [n for n, nomes in comprados.items() if g["roteiro"] in nomes]
            g["jogo"] = tem[0] if len(tem) == 1 else "+".join(tem) if tem else "de mod"


def jogo_de(rot, dono):
    return next((j for a in sorted(dono.get(rot, ())) if (j := jogo_da_area(a))), None) or jogo_da_area(rot[:6]) or ("IWD2" if re.match(r"\d\d", rot) else "?")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path, nargs="?", default=Path.home() / "Jogos/EET-iwd/eet")
    ap.add_argument("--json", type=Path)
    ap.add_argument("--conferir", action="store_true")
    a = ap.parse_args(argv)
    l, gat, cria, fichas, areas, dono, letreiro, usa = levantar(a.jogo)
    raiz = Path(__file__).resolve().parent.parent
    pastas = {"BG1/SoD": "Baldur's Gate Enhanced Edition", "BG2": "Baldur's Gate II Enhanced Edition", "IWD": "Icewind Dale Enhanced Edition"}
    dar_jogo(gat, dono, usa, areas, {k: set(Leitor(raiz / v).nomes("bcs")) for k, v in pastas.items() if (raiz / v).is_dir()})
    d = defeitos(gat, cria, fichas, areas, letreiro, set(l.nomes("bcs")))
    mot = json.loads(MOTIVOS.read_text(encoding="utf-8")) if MOTIVOS.exists() else {}
    sem = [x for x in d if not {f"{x[0]}:{x[1]}:{x[2]}", f"{x[0]}:*:{x[2]}"} & set(mot)]
    chefe = [g for g in gat if g["por_variavel"] or any(not q.startswith("!") for q in g["mortes"])]
    cap = [g for g in gat if any(n in ("incrementchapter", "chapter", "endcredits", "movetocampaign") for n, _ in g["faz"])]
    print(f"{len(gat)} gatilhos de historia; {len(chefe)} esperam uma morte ({sum(not any(not q.startswith("!") for q in g["mortes"]) for g in chefe)} por variavel); {len(cap)} mudam capitulo ou campanha")
    print("por jogo:", dict(collections.Counter(g["jogo"] for g in gat)))
    print(f"{len(d)} defeito(s), {len(d) - len(sem)} com motivo escrito")
    print(*(f"  {t}: {q} <- {r}" for t, r, q in sem), sep="\n")
    if a.json:
        a.json.write_text(json.dumps({"gatilhos": gat, "defeitos": d}, ensure_ascii=False, indent=1), encoding="utf-8")
    return int(a.conferir and bool(sem))


if __name__ == "__main__":
    sys.exit(main())
