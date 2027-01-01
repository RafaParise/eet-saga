#!/usr/bin/env python3
"""livros_classes.py - P199: cada característica que o livro dá a uma classe está no jogo, ou tem o motivo de ficar fora? (so le)

Le docs/classes-livros.json, confere no JOGO (poder na tabela da classe; frase na descricao que o jogador le) e exige as 11 classes e 100% dos kits da kitlist.
Kit: a fonte e o jogo original dele (tabela KITLIST dos quatro jogos comprados); poder a mais que o original tem de estar em docs/classes-fontes.json, o que fontes_classes.py cobra.
Uso: python3 ferramentas/livros_classes.py JOGO [--md docs/CLASSES-LIVROS.md]     saida 1 = caracteristica que falta, classe sem linha ou kit sem origem
"""
import argparse
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import classes_do_livro as cl  # noqa: E402
import fontes_classes as fc  # noqa: E402
import kits_saga as ks  # noqa: E402
from lojas_itens import Leitor  # noqa: E402
from magias_iwd2 import JogoIwd2  # noqa: E402
from origem_override import TIPOS, Jogo  # noqa: E402

CLASSES = {"MAGE", "FIGHTER", "CLERIC", "THIEF", "BARD", "PALADIN", "DRUID", "RANGER", "SORCERER", "MONK", "SHAMAN", "BARBARIAN"}
COMO = {"tabela": "tem", "texto": "tem", "motor": "tem, do próprio jogo", "fora": "não cabe", "versao2": "versão 2"}


SO_NOSSOS = {"UVMONT"}  # kit que o Rafael aprovou (P387, 2730): a parte de ladrao e a do Assassino, e fontes_classes.py confere poderes e niveis


def conferir(classes, poderes, textos):
    """[(classe, caracteristica, motivo)]; poderes = {tabela: {AP_x: niveis}}; textos = {classe: descricao}"""
    out = [(c, "", "classe sem linha no docs/classes-livros.json") for c in sorted(CLASSES - set(classes))]
    for c, d in classes.items():
        for l in d["linhas"]:
            como, valor = l["como"], l["valor"]
            if como not in COMO or not valor:
                out.append((c, l["o_que"], "linha sem decisao nem motivo"))
            elif como == "tabela" and valor.upper() not in poderes.get(d["tabela"], {}):
                out.append((c, l["o_que"], f"{valor} nao esta em {d['tabela']}"))
            elif como == "texto" and not re.search(valor, textos.get(c, ""), re.I):
                out.append((c, l["o_que"], f"a descricao nao diz /{valor}/"))
    return out


def niveis(classes, poderes, originais, fontes):
    """({(classe, caracteristica): nivel no jogo}, [faltas]): nivel diferente do livro so passa se o jogo original da o mesmo, ou se classes-fontes.json explica o poder"""
    tem, ruim = {}, []
    for c, d in classes.items():
        for l in d["linhas"]:
            p = l["valor"].upper()
            onde = poderes.get(d["tabela"], {}).get(p) if l["como"] == "tabela" else None
            if not onde:
                continue
            tem[c, l["o_que"]] = n = min(onde)
            if n != l["nivel"] and p not in fontes and not any(n == min(o.get(d["tabela"], {}).get(p) or [0]) for o in originais.values()):
                ruim.append((c, l["o_que"], f"nivel {n} no jogo, {l['nivel']} no livro, e o jogo original nao explica"))
    return tem, ruim


def origem_kits(kits, originais):
    """{kit: [jogos que o trazem]}; originais = {jogo: nomes}"""
    return {k: [j for j, ns in originais.items() if k in ns] for k in kits if k not in ks.FORA}


def tabela_md(classes, kits, extras, tem=None):
    def nivel(c, l):
        n = (tem or {}).get((c, l["o_que"]), l["nivel"])
        return str(n) if n == l["nivel"] else f"{l['nivel']}; no jogo, {n} (como no original)"

    out = ["# Classes e kits: o que os livros dão e o que o jogo tem (P199)", "", "Gerado por `python3 ferramentas/livros_classes.py JOGO --md ARQ`; não editar à mão. Fonte dos dados: `docs/classes-livros.json` e `docs/classes-fontes.json`.",
           "Regra: classe que existe no AD&D 2 confere com o Player's Handbook, que é a regra do jogo; monge, feiticeiro e bárbaro, com o SRD 3.5. Classe fraca (medida em `CLASSES.md`) pode receber do SRD 3.5 o que o livro dá.", ""]
    for c, d in classes.items():
        out += [f"## {c}", f"Livro: {d['livro']}. {d['url']}", "", "| Característica do livro | Nível | No jogo | Onde ou por quê |", "|---|---|---|---|"]
        out += [f"| {l['o_que']}{' (' + l['livro'] + ')' if 'livro' in l else ''} | {nivel(c, l)} | {COMO[l['como']]} | {l['valor'] if l['como'] != 'texto' else 'dito na descrição da classe'} |" for l in d["linhas"]] + [""]
    out += ["## Kits", "A fonte de cada kit é o jogo comprado que o traz. Poder a mais do que o original tem a fonte ao lado.", "", "| Kit | Jogos que o trazem | Poderes a mais e a fonte |", "|---|---|---|"]
    out += [f"| {k} | {', '.join(js)} | {extras.get(k) or 'nenhum'} |" for k, js in kits.items()]
    return "\n".join(out) + "\n"


def descricoes(jogo, l):
    b = (jogo / "lang/pt_BR/dialog.tlk").read_bytes()
    base = struct.unpack_from("<I", b, 14)[0]

    def fala(i):
        p, t = struct.unpack_from("<II", b, 18 + 26 * i + 18)
        return b[base + p:base + p + t].decode("utf-8", "replace")
    return {x[0]: fala(int(x[4])) for x in fc.linhas(l.ler("clastext", "2da").decode("latin-1")) if x[0] in CLASSES and x[4].isdigit()}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--md", type=Path)
    a = ap.parse_args(argv)
    l = Leitor(a.jogo)
    classes = json.loads((ks.PROJETO / "docs/classes-livros.json").read_text(encoding="utf8"))["classes"]
    fontes = fc.todas(l, a.jogo)
    from enxuga import trocados
    kitlist = fc.linhas(l.ler("kitlist", "2da").decode("latin-1"))
    tabs = {x[1].upper(): x[5].lower() for x in kitlist if len(x) > 8 and "*" not in x[5]}
    pod = {t: fc.poderes((l.ler(t, "2da") or b"").decode("latin-1")) for t in {*tabs.values(), *(d["tabela"] for d in classes.values())}}
    for t, trocas in (cl.no_lugar(l) if cl.instalado(l) else {}).items():  # o poder da ficha que entrou no lugar vale pelo do jogo, nos niveis dele
        for velha, (_, ns) in trocas.items():
            pod.setdefault(t, {}).setdefault("GA_" + velha, ns)
    for velho, novo in trocados(a.jogo).items():  # 2750: a tabela passou a dar o igual que ficou, e a lista dos livros diz o nome de antes
        for x in pod.values():
            for p in ("AP_", "GA_"):
                if p + novo.upper() in x:
                    x.setdefault(p + velho.upper(), x[p + novo.upper()])
    nomes, dados = {}, {}
    for j, pasta in ks.ORIGINAIS.items():
        if j == "IWD2":
            nomes[j] = {x.upper() for x in ks.kits_iwd2(JogoIwd2(ks.PROJETO / pasta).conteudo("kitlist", TIPOS["2da"]).decode("latin-1"))}
        else:
            o = Jogo(ks.PROJETO / pasta)
            nomes[j] = {x[1].upper() for x in ks.linhas(o.conteudo("kitlist", TIPOS["2da"]).decode("latin-1"))}
            dados[j] = {t: fc.poderes((o.conteudo(t, TIPOS["2da"]) or b"").decode("latin-1")) for t in pod}
    kits = origem_kits(tabs, nomes)
    extras = {}
    for k in kits:
        novos = [p for p in pod[tabs[k]] if not any(p in d.get(tabs[k], {}) for d in dados.values()) and not p[3:].startswith(fc.DO_IWD2) and p in fontes and "interno" not in fontes[p]]
        extras[k] = "; ".join(f"{fontes[p]['o_que']} ({fontes[p].get('livro') or fontes[p].get('original') or 'igual ao ' + fontes[p]['igual'][0]})" for p in novos)
    tem, fora_do_nivel = niveis(classes, pod, dados, fontes)
    ruim = conferir(classes, pod, descricoes(a.jogo, l)) + fora_do_nivel + [(k, "", "kit que nenhum jogo comprado traz") for k, js in kits.items() if not js and k not in SO_NOSSOS]
    n = [x["como"] for d in classes.values() for x in d["linhas"]]
    print(f"{len(classes)} classes, {len(kits)} kits, {len(n)} caracteristicas de livro: " + ", ".join(f"{n.count(c)} {c}" for c in COMO) + f"; {len(ruim)} falta(s)")
    for x in ruim:
        print("  ", *x, sep=" | ")
    if a.md:
        a.md.write_text(tabela_md(classes, kits, extras, tem), encoding="utf8")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
