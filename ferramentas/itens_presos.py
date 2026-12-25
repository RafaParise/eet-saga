#!/usr/bin/env python3
"""itens_presos.py - P196 do EET: item que entra na mochila do jogador e nao sai, nao se ve ou nao existe (so le, nunca escreve no jogo).

Olha tudo o que chega a mao do jogador: chao e bau, loja, roteiro, conversa, efeito que poe na mochila, ficha de recrutavel e o que inimigo deixa cair,
com as linhas de sorteio abertas ate o fim. Acusa:
  PRESO       o item nao tem a marca de mover (bit 2 do campo 0x18) ou a vaga da ficha tem a marca de nao largar (bit 3)
  MALDITO     maldito de verdade (bit 4) cuja descricao nao avisa
  INVISIVEL   sem icone, ou com icone que nao existe: ocupa a vaga e ninguem ve
  SEM NOME    sem nome e que nao e linha de sorteio
  FANTASMA    sorteio, bau, loja ou roteiro cita item que nao existe
Inimigo com item preso nao conta: o motor nao o deixa cair, e o furto tambem o pula (CGameSprite::PickPockets testa o bit 2 do item e o 3 da vaga; lido em 25/12/2026).
Uso: python3 itens_presos.py JOGO [--md ARQ]     saida 1 = achado sem motivo em docs/itens-presos-motivos.json
"""
import argparse
import collections
import json
import re
import struct
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import medir_recrutaveis as mr  # noqa: E402
from itens_orfaos import de_efeitos, sorteios  # noqa: E402
from lojas_itens import Leitor, ler_itm, res  # noqa: E402
from unicos_repetidos import entregas_bcs, entregas_dlg, itens_cre, textos_dlg  # noqa: E402

MOTIVOS = AQUI.parent / "docs/itens-presos-motivos.json"
TABELAS = {"rndtres", "rndtreas"}
# rndequip01 = 1a linha de rndequip.2da; o motor escolhe a linha pelo numero e pela campanha
POR_NUMERO = {"rndmag": "rndmagic", "rndscr": "rndscrol", "rndwep": "rndwep", "rndequ": "rndequip", "rndtre": "rndtreas"}
NADA = re.compile(r"^(gold\w*|dw#blank|none|high\w*|low\w*|\d+)$")


def linhas_de_sorteio(l):
    """{linha: itens} das tabelas por nome; as por numero viram 'tabela:linha'."""
    out = {}
    for t in TABELAS:
        out.update(sorteios(l.ler(t, "2da").decode("latin-1")))
    for t in POR_NUMERO.values():
        out.update({f"{t}:{k}": v for k, v in sorteios(l.ler(t, "2da").decode("latin-1")).items()})
    return out


def abrir(item, linhas):
    """os itens que `item` pode virar: ele mesmo, ou tudo o que a linha de sorteio dele alcanca"""
    vistos, fila, fim = set(), [item], set()
    while fila:
        x = fila.pop()
        if x in vistos:
            continue
        vistos.add(x)
        t = None if x in linhas else next((v for k, v in POR_NUMERO.items() if re.fullmatch(k + r"\d\d", x)), None)
        filhos = set().union(*(v for k, v in linhas.items() if k.startswith(f"{t}:"))) if t else linhas.get(x)
        if filhos:
            fila += filhos
        else:
            fim.add(x)
    return fim


def vagas(d, onde, quantos, passo, marcas):
    for k in range(quantos):
        p = onde + passo * k
        yield res(d[p:p + 8]), bool(struct.unpack_from("<I", d, p + marcas)[0] & 8)


def fontes(l, movel):
    """({item: fontes}, {(item, fonte) com a vaga presa}). movel(item): bit de mover; inimigo so entrega o que cai."""
    f, presas = collections.defaultdict(set), set()

    def poe(item, fonte, presa=False):
        if item:
            f[item].add(fonte)
            if presa:
                presas.add((item, fonte))
    for n in l.nomes("are"):
        d = l.ler(n, "are")
        if d[:8] == b"AREAV1.0":
            for i, p in vagas(d, struct.unpack_from("<I", d, 0x78)[0], struct.unpack_from("<H", d, 0x76)[0], 20, 16):
                poe(i, "are:" + n, p)
    for n in l.nomes("sto"):
        d = l.ler(n, "sto")
        if d[:8] == b"STORV1.0":
            for i, p in vagas(d, *struct.unpack_from("<II", d, 0x34), 28, 16):
                poe(i, "sto:" + n, p)
    for n in l.nomes("bcs"):
        for i in entregas_bcs(l.ler(n, "bcs").decode("latin-1")):
            poe(i, "bcs:" + n)
    for n in l.nomes("dlg"):
        for i in entregas_dlg(textos_dlg(l.ler(n, "dlg"))):
            poe(i, "dlg:" + n)
    for t in ("spl", "itm", "eff"):
        for n in l.nomes(t):
            for i in de_efeitos(l.ler(n, t), t)[1]:
                poe(i, f"{t}:{n}")
    recrutas = {c for _, c, _, _ in mr.fichas(l)}
    for n in l.nomes("cre"):
        d = l.ler(n, "cre")
        if d[:8] == b"CRE V1.0":
            for i, cai in itens_cre(d)[0]:
                if n in recrutas:
                    poe(i, "recruta:" + n, not cai)
                elif cai and movel(i):
                    poe(i, "cre:" + n)
    return f, presas


def julgar(itens, f, presas, linhas, icones):
    """[(classe, item, fontes)]; itens = {arquivo: {flags, nome, icone, avisa}}"""
    chega = collections.defaultdict(set)
    for i, onde in f.items():
        for x in abrir(i, linhas):
            so_cai = {o for o in onde if not (o.startswith("cre:") and x in itens and not itens[x]["flags"] & 4)}
            if so_cai:
                chega[x] |= so_cai
    out = []
    for i, onde in chega.items():
        x = itens.get(i)
        if x is None:
            if not NADA.match(i) and i not in linhas:
                out.append(("FANTASMA", i, onde))
            continue
        if not x["flags"] & 4:
            out.append(("PRESO", i, onde))
        elif x["flags"] & 0x10 and not x["avisa"]:
            out.append(("MALDITO", i, onde))
        if x["flags"] & 4 and x["nome"] and x["icone"] not in icones:
            out.append(("INVISIVEL", i, onde))
        if x["flags"] & 4 and not x["nome"] and i not in linhas and not any(re.fullmatch(k + r"\d\d", i) for k in POR_NUMERO):
            out.append(("SEM NOME", i, onde))
    juntas = collections.defaultdict(set)
    for i, o in presas:
        juntas[i].add(o)
    # linha de sorteio que cita fantasma sem ninguem usar a linha: ainda e defeito da tabela
    for k, v in linhas.items():
        for i in v:
            if i not in itens and i not in linhas and i not in chega and not NADA.match(i) and not any(re.fullmatch(q + r"\d\d", i) for q in POR_NUMERO):
                out.append(("FANTASMA", i, {"2da:" + k}))
    return sorted([(c, i, sorted(o)) for c, i, o in out] + [("PRESO", i, sorted(o)) for i, o in juntas.items() if itens.get(i, {}).get("flags", 0) & 4])


def motivo(classe, item, motivos):
    return next((m["motivo"] for m in motivos if m["classe"] == classe and re.fullmatch(m["item"], item)), None)


def ler_itens(l):
    out = {}
    for n in l.nomes("itm"):
        d = l.ler(n, "itm")
        if d[:4] == b"ITM " and len(d) >= 0x72:
            i = ler_itm(d)
            texto = " ".join(l.txt(struct.unpack_from("<i", d, p)[0]) for p in (0x50, 0x54))
            out[n] = {"flags": i["flags"], "nome": l.txt(i["ident"]) or l.txt(i["geral"]), "icone": res(d[0x3A:0x42]), "avisa": bool(re.search(r"maldi", texto, re.I))}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--md", type=Path)
    a = ap.parse_args(argv)
    l = Leitor(a.jogo)
    itens = ler_itens(l)
    motivos = json.loads(MOTIVOS.read_text(encoding="utf-8")) if MOTIVOS.exists() else []
    f, presas = fontes(l, lambda i: i not in itens or itens[i]["flags"] & 4)
    v = [(c, i, o, motivo(c, i, motivos)) for c, i, o in julgar(itens, f, presas, linhas_de_sorteio(l), set(l.nomes("bam")))]
    ruins = [x for x in v if not x[3]]
    for c, i, o, _ in ruins:
        print(f"{c:9} {i:10} {itens.get(i, {}).get('nome', '')[:40]:40} {len(o)} fonte(s): {', '.join(o[:4])}")
    malditos = sorted(i for i in f if i in itens and itens[i]["flags"] & 0x14 == 0x14)
    print(f"{len(itens)} itens, {len(f)} com fonte; {len(v)} achados, {len(v) - len(ruins)} com motivo escrito, {len(ruins)} sem; {len(malditos)} malditos de verdade")
    if a.md:
        m = ["# Itens que não saem da mochila (P196)", "", "Gerado por `ferramentas/itens_presos.py JOGO --md`. Não editar à mão; os motivos moram em `docs/itens-presos-motivos.json`.", "",
             f"{len(itens)} itens olhados, {len(f)} com alguma fonte. {len(ruins)} por consertar.", "", "| Achado | Item | Nome | Situação |", "|---|---|---|---|"]
        m += [f"| {c.lower()} | {i} | {itens.get(i, {}).get('nome', '')} | {q or '**a consertar**'} |" for c, i, _, q in v]
        m += ["", f"## Malditos de verdade: {len(malditos)}", "", "Saem com Remover Maldição, como no original.", "", "| Item | Nome | A descrição avisa |", "|---|---|---|"]
        m += [f"| {i} | {itens[i]['nome']} | {'sim' if itens[i]['avisa'] else 'não'} |" for i in malditos]
        a.md.write_text("\n".join(m) + "\n", encoding="utf-8")
    return int(bool(ruins))


if __name__ == "__main__":
    sys.exit(main())
