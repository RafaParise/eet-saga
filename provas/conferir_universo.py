#!/usr/bin/env python3
"""conferir_universo.py - o que a equipe e os convidados tem atravessa inteiro a ida e a volta de um Icewind Dale? (P281 e P25 do parise-linux; pc-linux, 29/12/2026)

So le os saves de uma partida de provar_ida_ao_vale.py (pastas antes, chegada e volta). A regra e a escolhida pelo Rafael: nada vai junto, tudo fica guardado e volta; a ficha e o diario seguem.
  chegada  nas maos so o que nao se larga; o que faltou nelas esta guardado na area de partida, com as mesmas cargas e marcas; experiencia, derrotas, inimigo mais forte e diario iguais
  volta    cada item de antes de novo com a pessoa, na equipe ou no bau de partida, com as mesmas cargas; as bolsas com o mesmo conteudo; nada do diario se perdeu, e experiencia e derrotas nao diminuiram
O ouro e de provar-ouro-da-viagem.py. Uso: python3 conferir_universo.py PASTA_DA_PARTIDA...      ~5 s
Saida 0 = inteiro; 1 = faltou ou mudou algo; 2 = sem saves
"""
import collections
import functools
import struct
import sys
from pathlib import Path

import provar_ida_ao_vale as t

C = collections.Counter


JOGO = Path.home() / "Jogos/EET-iwd/eet"  # as fichas dos itens; so lido
DIA = 0xFFFF  # carga que volta todo dia: o numero muda sozinho quando o dia vira (o anel ULRING da Dynaheir, 3 2 1 -> 3 3 3, 29/12), e nao diz nada da viagem


@functools.lru_cache(None)
def _leitor():
    return t.Leitor(JOGO)


@functools.lru_cache(None)
def do_dia(nome):
    """quais dos tres usos do item voltam todo dia (ficha, comportamento 3)"""
    b = _leitor().ler(nome.lower(), "itm")
    if not b:
        return (False,) * 3
    o, n = struct.unpack_from("<I", b, 0x64)[0], struct.unpack_from("<H", b, 0x68)[0]
    return tuple(i < n and struct.unpack_from("<H", b, o + 56 * i + 0x24)[0] == 3 for i in range(3))


def item(b):
    """(nome, cargas 1 a 3); a data de validade e a marca de identificado podem mudar sem perda"""
    nome = t.c.txt(b[:8]).upper()
    return (nome, *(DIA if d else k for k, d in zip(struct.unpack_from("<3H", b, 10), do_dia(nome))))


def de_cre(b):
    o, n = struct.unpack_from("<II", b, 0x2BC)
    return C(item(b[o + 20 * i:o + 20 * i + 20]) for i in range(n))


def de_are(b):
    """{recipiente: Counter}"""
    oc, nc, ni, oi = *struct.unpack_from("<IH", b, 0x70), *struct.unpack_from("<HI", b, 0x76)
    out = {}
    for k in range(nc):
        r = b[oc + 0xC0 * k:oc + 0xC0 * (k + 1)]
        a, n = struct.unpack_from("<II", r, 0x40)
        if n and a + n <= ni:
            out[t.c.txt(r[:32]).upper()] = C(item(b[oi + 20 * i:oi + 20 * i + 20]) for i in range(a, a + n))
    return out


def de_sto(b):
    o, n = struct.unpack_from("<II", b, 0x34)
    return C({(*item(b[o + 28 * i:o + 28 * i + 20]), struct.unpack_from("<I", b, o + 28 * i + 20)[0]): 1 for i in range(n)})


def ler(save):
    g = t.v.gam_de(save).read_bytes()
    s = t.vi.pas.ler_sav(t.vi.pas.arquivo(save, "baldur.sav").read_bytes())
    gente = {}
    for campo, equipe in ((0x20, True), (0x30, False)):
        o, n = struct.unpack_from("<II", g, campo)
        for i in range(n):
            r = g[o + 352 * i:o + 352 * (i + 1)]
            a, tam = struct.unpack_from("<II", r, 4)
            b = g[a:a + tam]
            nome = t.c.txt(b[0x280:0x2A0]).upper()
            if not equipe and nome not in t.dois.DOIS:
                continue
            chave = f"EQUIPE {struct.unpack_from('<H', r, 2)[0]}" if equipe else nome
            if chave in gente:
                continue
            gente[chave] = {"itens": de_cre(b), "xp": struct.unpack_from("<I", b, 0x18)[0], "feitos": (struct.unpack_from("<II", r, 0xE4), struct.unpack_from("<4I", r, 0xF8)), "area": t.c.txt(r[0x18:0x20]).upper()}
    nd, od = struct.unpack_from("<II", g, 0x4C)
    return {"gente": gente, "diario": C(struct.unpack_from("<I", g, od + 12 * i)[0] for i in range(nd)),
            "baus": {k: de_are(b) for k, b in s.items() if k.endswith(".ARE")}, "bolsas": {k: de_sto(b) for k, b in s.items() if k.endswith(".STO")}}


def soma(x):
    out = C()
    for z in x:
        out += z
    return out


def julgar(a, c, v):
    """linhas do que faltou ou mudou; a, c e v = ler() de antes, chegada e volta"""
    ruim = []
    casa = f"{a['gente']['EQUIPE 0']['area']}.ARE"
    bau = lambda s: soma(s["baus"].get(casa, {}).values())  # noqa: E731
    mao = lambda s: soma(x["itens"] for x in s["gente"].values())  # noqa: E731
    if falta := set(a["gente"]) - set(c["gente"]) | set(a["gente"]) - set(v["gente"]):
        ruim.append(f"SEM PROVA: faltou gente em alguma parada: {sorted(falta)}")
    tinha = mao(a) + bau(a)
    if some := tinha - (mao(c) + bau(c)):
        ruim.append(f"chegada: nem nas maos nem guardado: {dict(some)}")
    if some := tinha - (mao(v) + bau(v)):
        ruim.append(f"volta: nao voltou igual: {dict(some)}")
    if foi := C({i: k for i, k in (tinha - bau(c)).items() if i[0] not in t.PRESOS}):
        ruim.append(f"chegada: foi junto em vez de ficar guardado: {dict(foi)}")
    for q, x in a["gente"].items():
        y, z = c["gente"].get(q), v["gente"].get(q)
        if y and x["feitos"] != y["feitos"]:
            ruim.append(f"chegada: {q}: derrotas e inimigo mais forte {x['feitos']} -> {y['feitos']}")
        if y and y["xp"] != x["xp"]:
            ruim.append(f"chegada: {q}: experiencia {x['xp']} -> {y['xp']}")
        if z and z["xp"] < x["xp"]:
            ruim.append(f"volta: {q}: experiencia {x['xp']} -> {z['xp']}")
        if z and any(p < m for p, m in zip((z["feitos"][1]), x["feitos"][1])):
            ruim.append(f"volta: {q}: derrotas {x['feitos'][1]} -> {z['feitos'][1]}")
    for n, s in (("chegada", c), ("volta", v)):
        if some := a["diario"] - s["diario"]:
            ruim.append(f"{n}: {some.total()} pagina(s) do diario sumiram: {sorted(some)[:6]}")
    for k, x in a["bolsas"].items():
        if any(i[0] == k[:-4] for i in tinha) and v["bolsas"].get(k) != x:
            ruim.append(f"volta: a bolsa {k[:-4]} mudou: {dict(x)} -> {dict(v['bolsas'].get(k) or {})}")
    return ruim


def cobertura(a):
    """o que esta partida chegou a por a prova: sem carga, bolsa cheia ou item dos Vales, o 'inteiro' nao diz nada deles"""
    tudo = soma(x["itens"] for x in a["gente"].values())
    cheias = [i[0] for i in tudo if a["bolsas"].get(f"{i[0]}.STO")]
    return f"com mais de uma carga {sum(1 for i in tudo if any(1 < k < DIA for k in i[1:]))}, bolsas cheias com a equipe {len(cheias)}, com carga nos usos 2 ou 3 {sum(1 for i in tudo if any(0 < k < DIA for k in i[2:]))}"


def levou(a, c):
    """o que cada um ainda tinha nas maos na chegada"""
    return {q: sorted(i[0] for i in x["itens"]) for q, x in c["gente"].items() if x["itens"]}


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    saidas = []
    for d in map(Path, argv):
        d = d / "partida" if (d / "partida").is_dir() else d
        s = {n: t.v.ultimo(d / n) if (d / n).is_dir() else None for n in ("antes", "chegada", "volta")}
        if not all(s.values()):
            print(f"{d.parent.name}: SEM PROVA: faltam saves {[n for n, x in s.items() if not x]}")
            saidas.append(2)
            continue
        a, c, v = (ler(s[n]) for n in ("antes", "chegada", "volta"))
        ruim = julgar(a, c, v)
        n = soma(x["itens"] for x in a["gente"].values())
        print(f"{d.parent.name}: {len(a['gente'])} pessoas, {n.total()} pilhas de item, {len(a['bolsas'])} bolsas, {a['diario'].total()} paginas; na chegada ainda nas maos: {levou(a, c) or 'nada'}")
        print(f"   prova: {cobertura(a)}")
        print(*(f"   {x}" for x in ruim or ["inteiro na ida e na volta"]), sep="\n")
        saidas.append(2 if any(x.startswith("SEM PROVA") for x in ruim) else int(bool(ruim)))
    return 1 if 1 in saidas else max(saidas)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
