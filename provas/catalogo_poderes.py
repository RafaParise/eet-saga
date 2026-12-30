#!/usr/bin/env python3
"""catalogo_poderes.py - P317: o catalogo em portugues de tudo o que se pode dar a um personagem pelo EEKeeper (so le o jogo).

Entra: poder que alguma criatura lanca, o que classe, kit ou outro poder da ao personagem, e feitico de mago ou de sacerdote que se aprende (pergaminho, ou lista de sacerdote do jogo).
Cada linha: codigo, nome (o mesmo texto que o EEKeeper mostra: ele le o nome dentro do .spl), tipo, nivel, o que faz (a primeira frase da descricao do jogo) e quem usa.
Fica de fora o que nao se lanca sozinho: peca chamada por outro feitico, o que so o roteiro aplica, o que ninguem usa, e o feitico incompleto que so cena, porta ou armadilha lanca
(roteiro que nao esta na ficha de criatura nenhuma). A pagina diz quantos.
Uso: python3 catalogo_poderes.py JOGO [--guardar] [--md ARQ] [--json ARQ]
  --guardar  escreve ~/.cache/catalogo-saga/PODERES.html (com busca, sem internet). Tem os textos do jogo comprado: fica no PC. O --md so tem codigos e contas.
Saida 0 = toda linha completa e lancavel; 1 = falta nome, texto ou botao em alguma; 2 = nao leu
"""
import argparse
import collections
import html
import json
import re
import struct
import sys
from pathlib import Path

import poderes_atribuiveis as pa
import poderes_textos as pt

CASA = Path.home() / ".cache/catalogo-saga"
TIPO = ("especial", "mago", "sacerdote", "psiônico", "nato", "canção")
CABECA = re.compile(r"^\s*(\(|(Nível|Tipo|Escola|Esfera|Alcance|Duração|Tempo de (Lançamento|Conjuração)|Área( de Efeito)?|Jogada de Salvamento|Componentes?|Requer|Raio)\b[^.]{0,120}$)", re.I)


def o_que_faz(nome, desc):
    """a primeira frase que nao e titulo nem cabecalho"""
    for x in re.split(r"[\r\n]+", desc):
        x = x.strip()
        if len(x) > 12 and x.lower() != nome.lower() and not CABECA.match(x):
            f = re.match(r".{12,}?[.!?](?=\s|$)", x)
            return (f[0] if f else x)[:220]
    return ""


def das_classes(l):
    """{feitico: {quem o ganha}} das tabelas de classe e de kit (GA_ = ganha o poder)"""
    dono = {}
    for x in l.ler("kitlist", "2da").decode("latin1").splitlines()[3:]:
        p = x.split()
        if len(p) > 5:
            nome = l.txt(int(p[3])).strip() if p[3].lstrip("-").isdigit() else ""
            dono[p[5].lower()] = nome or p[1]
    out = collections.defaultdict(set)
    for n in l.nomes("2da"):
        if n.startswith(("clab", "luabbr")) or n in dono:
            for s in re.findall(r"\bGA_([\w#!\-]+)", l.ler(n, "2da").decode("latin1")):
                out[s.lower()].add(dono.get(n, f"tabela {n}"))
    return out


def dos_efeitos(J, op):
    """{feitico citado pelo efeito `op`: {quem o traz}} em feiticos e itens"""
    out = collections.defaultdict(set)
    for n, s in J["S"].items():
        for e in pt.todos(s):
            if e.op == op and e.r in J["S"]:
                out[e.r].add(f"poder {s['nome'] or n}")
    l = J["l"]
    for n in l.nomes("itm"):
        d = l.ler(n, "itm")
        if d[:4] == b"ITM " and len(d) >= 0x72:
            o, = struct.unpack_from("<I", d, 0x6A)
            for z in range(o, len(d) - 47, 48):
                r = d[z + 20:z + 28].split(b"\0")[0].decode("latin1").lower()
                if struct.unpack_from("<H", d, z)[0] == op and r in J["S"]:
                    out[r].add("pergaminho" if op == 147 else f"item {n}")
    return out


def roteiros_de_gente(l):
    """os roteiros que alguma ficha usa (cinco lugares por criatura): o resto e cena, armadilha, porta ou area"""
    out = set()
    for n in l.nomes("cre"):
        d = l.ler(n, "cre")
        if d[:8] == b"CRE V1.0":
            out |= {d[o:o + 8].split(b"\0")[0].decode("latin1").lower() for o in range(0x248, 0x270, 8)}
    return out - {"", "none"}


def engrenagem(n, efeitos):
    """o pacote de Contingencia, Gatilho ou Sequenciador do SCS (lanca outros, tira a si mesmo e se devolve: dado a alguem, seria magia sem fim) e a marca que so aplica um efeito com o proprio nome"""
    es = list(efeitos)
    volta = {e.op for e in es if e.r == n} >= {171, 172} and all(e.op in (146, 171, 172) for e in es)
    return volta or bool(es) and all(e.op == 177 and e.r == n for e in es)


def montar(J):
    """[(codigo, nome, tipo, nivel, faz, quem, defeitos)], {motivo de ficar fora: quantos}"""
    ficha = collections.defaultdict(set)
    for n, (nome, sabe) in J["C"].items():
        for s in sabe:
            ficha[s].add(nome or n)
    classe, dado, ensina = das_classes(J["l"]), dos_efeitos(J, 171), dos_efeitos(J, 147)
    try:
        bams = set(J["l"].nomes("bam"))
    except KeyError:
        bams = set()
    dono_da_copia = {c: n for n, c in pa.COPIAS.items()}
    linhas, fora, gente = [], collections.Counter(), roteiros_de_gente(J["l"])
    for n, s in sorted(J["S"].items()):
        quem = [*sorted(classe.get(n, ())), *sorted(dado.get(n, ())), *sorted(ensina.get(n, ()))]
        if s["tipo"] == 2 and re.fullmatch(r"sppr[1-7]\d\d", n) and 1 <= s["nivel"] <= 7:
            quem.append("lista de sacerdote")
        if pa.COPIAS.get(n) in J["S"]:
            fora["tem cópia própria para dar"] += 1
            continue
        if n in dono_da_copia:
            quem.append(f"cópia de {dono_da_copia[n]}, para dar")
        tipo = pt.classificar(J, n)[0]
        if tipo != "poder" and not quem:
            fora[{"peca": "peça de outro feitiço", "roteiro": "só aplicado por roteiro", "item": "nome de item, criatura ou fala", "ninguem": "ninguém usa"}[tipo]] += 1
            continue
        if not s["h"]:
            fora["sem forma de lançar"] += 1
            continue
        if engrenagem(n, pt.todos(s)):
            fora["pacote que se recarrega ou marca escondida de mod"] += 1
            continue
        quem += sorted(ficha.get(n, ())) or (["roteiro de combate"] if tipo == "poder" and not quem else [])
        z = pa.julgar(J, n, bams)
        ruim = [k for k in ("BOTAO", "TIPO", "ICONE") if k in z] + ["NOME"] * (not s["nome"]) + ["TEXTO"] * (not o_que_faz(s["nome"], s["desc"]))
        if ruim and quem == ["roteiro de combate"] and not {b for b, a in J["rot"][n] if a in pt.LANCA} & gente:
            fora["cena, porta ou armadilha, sem ficha de feitiço"] += 1
            continue
        linhas.append((n, s["nome"], TIPO[min(s["tipo"], 5)], s["nivel"], o_que_faz(s["nome"], s["desc"]), quem, ruim))
    return linhas, fora


PAGINA = """<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Poderes que se podem dar</title>
<style>:root{color-scheme:light dark}body{font:15px system-ui;margin:1rem}table{border-collapse:collapse;width:100%%}td,th{border-bottom:1px solid #8886;padding:.3rem .5rem;text-align:left;vertical-align:top}
th{position:sticky;top:0;background:Canvas}td:first-child{font-family:monospace;white-space:nowrap}input,select{font:inherit;padding:.4rem;margin:0 .5rem .8rem 0}</style>
<h1>Poderes que se podem dar a um personagem</h1><p>%s</p><input id="q" size="34" placeholder="nome, código, quem usa" autofocus><select id="t"><option value="">todos os tipos</option>%s</select><b id="n"></b>
<table><thead><tr><th>Código<th>Nome<th>Tipo<th>Nível<th>O que faz<th>Quem usa</thead><tbody id="b"></tbody></table><script>const D=%s,$=i=>document.getElementById(i),
c=s=>s.normalize("NFD").replace(/[\\u0300-\\u036f]/g,"").toLowerCase(),I=D.map(x=>c(x.join(" ")));function m(){const p=c($("q").value).split(/\\s+/),t=$("t").value,b=$("b");b.textContent="";let n=0;
D.forEach((x,i)=>{if((t&&x[2]!=t)||!p.every(y=>I[i].includes(y)))return;if(n++>=400)return;const r=b.insertRow();x.forEach(y=>r.insertCell().textContent=y)});$("n").textContent=n+(n>400?" (mostro 400)":"")}
$("q").oninput=$("t").onchange=m;m()</script></html>"""


def pagina(linhas, frase):
    curto = lambda q: ", ".join(q[:6]) + (f" e mais {len(q) - 6}" if len(q) > 6 else "")  # noqa: E731
    dados = json.dumps([[n, nome, t, str(v), faz, curto(q)] for n, nome, t, v, faz, q, _ in linhas], ensure_ascii=False).replace("</", "<\\/")
    return PAGINA % (html.escape(frase), "".join(f"<option>{t}</option>" for t in TIPO), dados)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--guardar", action="store_true")
    ap.add_argument("--md", type=Path)
    ap.add_argument("--json", type=Path)
    o = ap.parse_args(argv)
    linhas, fora = montar(pt.ler(o.jogo))
    if not linhas:
        print("nao leu nenhum poder")
        return 2
    conta = collections.Counter(k for x in linhas for k in x[6])
    tipos = collections.Counter(x[2] for x in linhas)
    frase = f"{len(linhas)} poderes: " + ", ".join(f"{t} {q}" for t, q in tipos.most_common()) + ". De fora: " + ", ".join(f"{m} {q}" for m, q in fora.most_common()) + "."
    print(frase, "Falta: " + (", ".join(f"{k} {q}" for k, q in conta.most_common()) or "nada"), sep="\n")
    if o.guardar:
        CASA.mkdir(parents=True, exist_ok=True)
        (CASA / "PODERES.html").write_text(pagina(linhas, frase), encoding="utf-8")
    if o.json:
        o.json.write_text(json.dumps([dict(zip(("codigo", "nome", "tipo", "nivel", "faz", "quem", "falta"), x)) for x in linhas], ensure_ascii=False, indent=0), encoding="utf-8")
    if o.md:
        ruins = [x for x in linhas if x[6]]
        o.md.write_text("\n".join(["# Catálogo dos poderes que se podem dar (P317)", "", "Gerado por `catalogo_poderes.py JOGO --guardar --md`. A página com busca (`~/.cache/catalogo-saga/PODERES.html`) fica só no PC, porque traz os textos do jogo.", "",
                                   frase, "", f"## Incompletos: {len(ruins)}", "", *(["| Código | Tipo | Falta |", "|---|---|---|"] + [f"| {x[0]} | {x[2]} | {', '.join(x[6])} |" for x in ruins] if ruins else ["Nenhum."])]) + "\n", encoding="utf-8")
    return int(bool(conta))


if __name__ == "__main__":
    sys.exit(main())
