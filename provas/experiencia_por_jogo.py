#!/usr/bin/env python3
"""experiencia_por_jogo.py - quanto de experiencia cada jogo da saga tem para dar a cada um da equipe de seis (P113, P375; univo-core, 31/12/2026). So leitura.

Mortes: inimigos (EA 200 ou mais) ja postos nos mapas, com a experiencia da ficha, divididos por 6. Quem nasce por roteiro ou emboscada NAO entra.
Missoes: AddexperienceParty (dividida por 6) e AddXP2DA (inteira para cada um), nas conversas e roteiros de quem esta nos mapas; valor repetido no mesmo arquivo conta uma vez.
E o que HA no jogo, nao o que se ganha: ninguem mata tudo nem faz toda missao, e respostas que se excluem somam as duas.
Legado de Bhaal (padrao; --normal tira): cada morte paga 2 vezes a ficha mais 1000. Medido em 31/12 nos diarios das provas: Diarmid 3001 -> 7002, Tazok 4000 -> 9000, Balthazar 40000 -> 81000.
A soma comeca do que a equipe do Rafael tinha ao sair das Black Pits (214458 cada, lido do save) e leva so uma PARTE do que ha em cada jogo (--parte, 0.5: suposicao).
Uso: python3 experiencia_por_jogo.py JOGO [--equipe 6] [--parte 0.5] [--normal] [--json]     ~10 s.  Saida 0 = leu; 2 = nao achou area
"""
import argparse
import collections
import json
import re
import struct
import sys
from pathlib import Path

from armas_de_longe import Leitor
from origem_dos_itens import ORDEM, jogo_da_area

INIMIGO = 200
ENTRADA = 214458  # o menor dos seis no fim das Black Pits 1, no save dele
txt = lambda b: b.split(b"\0")[0].decode("latin-1").strip().lower()  # noqa: E731
FALA = re.compile(rb'AddexperienceParty\(\s*(\d+)\s*\)|AddXP2DA\(\s*"([^"]+)"\s*\)', re.I)


def atores(a):
    """[ficha] de quem a area ja traz"""
    o, n = struct.unpack_from("<IH", a, 0x54)
    return [txt(a[o + 0x110 * i + 0x80:o + 0x110 * i + 0x88]) for i in range(n)]


def roteiros_da_ficha(f):
    """(conversa, [roteiros]) de uma CRE V1"""
    return txt(f[0x2CC:0x2D4]), [x for i in range(5) if (x := txt(f[0x248 + 8 * i:0x250 + 8 * i])) not in ("", "none")]


def premios(texto, bcs, acoes):
    """{('party', n)} e {('2da', linha)} de uma conversa (acao em texto) ou de um roteiro compilado; acoes = {numero: 'party' | '2da'}"""
    if not bcs:
        return {("party", int(m[1])) if m[1] else ("2da", m[2].decode("latin-1").upper()) for m in FALA.finditer(texto)}
    out = set()
    for bloco in re.findall(rb"AC\r?\n(.*?)AC\r?\n", texto, re.S):
        m = re.match(rb"\s*(\d+)\s*OB", bloco)
        if not m or int(m[1]) not in acoes:
            continue
        fim = bloco.rsplit(b"OB", 1)[1]
        if acoes[int(m[1])] == "party":
            out.add(("party", int(re.match(rb"\s*(-?\d+)", fim)[1])))
        elif s := re.search(rb'"([^"]+)"', fim):
            out.add(("2da", s[1].decode("latin-1").upper()))
    return out


def por_pessoa(premio, lista, equipe):
    """a linha P_n da XPLIST e da equipe toda; o numero puro e de cada um"""
    tipo, v = premio
    if tipo == "party":
        return max(0, v) / equipe
    v = lista.get(v, "0")
    return int(v[2:]) / equipe if v.startswith("P_") and v[2:].isdigit() else int(v) if v.isdigit() else 0


def no_legado(xp):
    return 2 * xp + 1000 if xp else 0


def caminho(r, parte, entrada=ENTRADA):
    """{jogo: experiencia de cada um no FIM dele}, na ordem da saga"""
    out, t = {}, entrada
    for j in ORDEM:
        if j in r:
            t += r[j]["soma"] * parte
            out[j] = round(t)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--equipe", type=int, default=6)
    ap.add_argument("--parte", type=float, default=0.5)
    ap.add_argument("--normal", action="store_true")
    ap.add_argument("--json", action="store_true")
    o = ap.parse_args(argv)
    l = Leitor(o.jogo.resolve())
    lista = {p[0].upper(): p[2].upper() for x in l.ler("xplist", "2da").decode("latin-1").splitlines()[3:] if len(p := x.split()) > 2}
    acoes = {}
    for x in l.ler("action", "ids").decode("latin-1").splitlines():
        if m := re.match(r"\s*(\d+)\s+(AddexperienceParty|AddXP2DA)\(", x, re.I):
            acoes[int(m[1])] = "party" if m[2].lower() == "addexperienceparty" else "2da"
    morte, falam, quantos = collections.Counter(), collections.defaultdict(set), collections.Counter()
    fichas = {}
    for n in l.nomes("are"):
        j, a = jogo_da_area(n), l.ler(n, "are")
        if not j or len(a) < 0x9C:
            continue
        falam[j].add((txt(a[0x94:0x9C]), "bcs"))
        for c in atores(a):
            if c not in fichas:
                f = l.ler(c, "cre") or b""
                fichas[c] = (f[0x270] >= INIMIGO, struct.unpack_from("<I", f, 0x14)[0], *roteiros_da_ficha(f)) if len(f) >= 0x2D4 else None
            if not fichas[c]:
                continue
            mau, xp, conversa, rot = fichas[c]
            falam[j] |= {(conversa, "dlg")} | {(r, "bcs") for r in rot}
            if mau:
                morte[j] += xp if o.normal else no_legado(xp)
                quantos[j] += 1
    if not quantos:
        return 2
    dono = collections.Counter(x for s in falam.values() for x in s)  # roteiro comum a varios jogos nao e premio de missao de nenhum
    r = {}
    for j in quantos:
        m = sum(por_pessoa(p, lista, o.equipe) for n, t in falam[j] if n and dono[n, t] == 1 for p in premios(l.ler(n, t) or b"", t == "bcs", acoes))
        r[j] = {"inimigos": quantos[j], "mortes": round(morte[j] / o.equipe), "missoes": round(m), "soma": round(morte[j] / o.equipe + m)}
    fim = caminho(r, o.parte)
    for j in fim:
        r[j]["no_fim"] = fim[j]
    r = {j: r[j] for j in fim}
    if o.json:
        print(json.dumps(r, ensure_ascii=False, indent=1))
    else:
        for j, v in r.items():
            print(f"{j:5} {v['inimigos']:5} inimigos | por pessoa: mortes {v['mortes']:>9,} | missoes {v['missoes']:>9,} | soma {v['soma']:>9,} | no fim dele, com {o.parte:.0%}: {v['no_fim']:>9,}".replace(",", "."))
    return 0


if __name__ == "__main__":
    sys.exit(main())
