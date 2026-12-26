#!/usr/bin/env python3
"""areas_ligadas.py - da para chegar a cada area da saga? E as do caminho obrigatorio? (P82; univo-core, 26/12/2026). So leitura.

SAIDAS   toda passagem (regiao de viagem) de cada area: a area de destino existe, e nela existe a entrada de nome pedido. Entrada que falta = o grupo cai no canto errado do mapa.
CHEGADA  cada area tem pelo menos um jeito de entrar: passagem de outra area, mapa-mundi, ou um roteiro ou conversa que leva o grupo para la.
CAMINHO  com --lista: as areas obrigatorias dos arquivos DUET-CAMINHO-CRITICO (o nome da saga sai do numero do arquivo) existem, e ha caminho desde a primeira.
Uso: python3 areas_ligadas.py JOGO [--lista ARQUIVO.md ...]     ~20 s.  Saida 0 = nada faltando no caminho obrigatorio e nas saidas; 1 = ha falta; 2 = nao leu nada
Passagem que existe pode estar trancada pela historia: isso so jogando.
"""
import argparse
import re
import struct
import sys
from pathlib import Path

import corrente_capitulos

PREFIXO = {"1": "bg", "2": "", "3": "", "4": "", "5": "id", "6": "iw", "7": ""}  # numero do arquivo do Duet -> como a area AR se chama na saga


def txt(b):
    return b.split(b"\0")[0].decode("latin1").strip().lower()


def saidas(are):
    """[(passagem, destino, entrada, desligada?)] das regioes de viagem"""
    n, = struct.unpack_from("<H", are, 0x5A)
    o, = struct.unpack_from("<I", are, 0x5C)
    out = []
    for p in range(o, o + 0xC4 * n, 0xC4):
        if struct.unpack_from("<H", are, p + 0x20)[0] == 2:
            out.append((txt(are[p:p + 32]), txt(are[p + 0x38:p + 0x40]), txt(are[p + 0x40:p + 0x60]), bool(are[p + 0x61] & 1)))
    return out


def entradas(are):
    o, n = struct.unpack_from("<II", are, 0x68)
    return {txt(are[o + 104 * i:o + 104 * i + 32]) for i in range(n)}


def entre_aspas(bcs):
    """os nomes citados no roteiro compilado. Sem consumir as aspas: a que fecha um nome nao pode servir de abertura do vizinho e engolir o seguinte"""
    return set(re.findall(rb'"(?=([a-z#0-9][^"\r\n]{2,31})")', bcs))


def do_mapa(wmp):
    """areas dos mapas-mundi"""
    n, o = struct.unpack_from("<II", wmp, 8)
    out = set()
    for i in range(n):
        q, a = struct.unpack_from("<II", wmp, o + 184 * i + 0x20)
        out |= {txt(wmp[a + 240 * j:a + 240 * j + 8]) for j in range(q)}
    return out


def alcanca(inicio, vai, soltas):
    """todas as areas a que se chega: pelas passagens, e pelas soltas (mapa ou roteiro levam ate la)"""
    fila, visto = [inicio, *soltas], {inicio, *soltas}
    while fila:
        for z in vai.get(fila.pop(), ()):
            if z not in visto:
                visto.add(z)
                fila.append(z)
    return visto


def obrigatorias(md, n):
    """[area da saga] na ordem dos passos; so as linhas numeradas da tabela"""
    out = []
    for l in md.splitlines():
        if re.match(r"\|\s*\**[\w.]*\d", l):
            for pre, num in re.findall(r"\b(AR|BG|BD|ID|IW|OH)(\d{4})\b", l.split("](")[0] if "](" in l and n != "5" else l):
                z = (PREFIXO[n] or "ar") + num if pre == "AR" else (pre + num).lower()
                if z not in out:
                    out.append(z)
    return out


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("jogo", type=Path)
    a.add_argument("--lista", type=Path, nargs="*", default=[])
    o = a.parse_args(argv)
    s = corrente_capitulos.Saga(o.jogo.resolve())
    ares = {n: d for n, d in s.d["are"].items() if d[:4] == b"AREA"}
    if not ares:
        return 2
    ent = {n: entradas(d) for n, d in ares.items()}
    vai, ruins = {}, []
    nomes_em_roteiro = {z for d in s.baixo["bcs"].values() for z in entre_aspas(d)}
    liga = lambda nome: nome.encode("latin1") in nomes_em_roteiro  # noqa: E731  passagem desligada so conta se algum roteiro a cita (para liga-la)
    for n, d in ares.items():
        for nome, para, onde, desligada in saidas(d):
            if not para or desligada and not liga(nome):
                continue
            vai.setdefault(n, set()).add(para)
            if para not in ares:
                ruins.append((n, f"{n}: a passagem {nome} leva a {para}, que nao existe"))
            elif onde and onde not in ent[para]:
                ruins.append((n, f"{n}: a passagem {nome} pede a entrada '{onde}' de {para}, que nao existe"))
    import chave_jogo
    k = chave_jogo.K(o.jogo)
    import mapas_inteiros
    mapas_inteiros.TIPOS["wmp"] = 0x3F7
    mapa = set()
    for n in {n.lower() for n, t in k.r if t == 0x3F7} | {p.stem.lower() for p in (o.jogo / "override").iterdir() if p.suffix.lower() == ".wmp"}:
        mapa |= do_mapa(s.ler(n, "wmp"))
    citadas = {z for e in ("bcs", "dlg") for d in s.baixo[e].values() for z in (x.decode() for x in re.findall(rb'"([a-z]{2}[a-z0-9]{4,6})', d)) if z in ares}
    chega = {z for v in vai.values() for z in v}
    sem = sorted(set(ares) - chega - mapa - citadas)
    vivas = alcanca("bg2600", vai, (mapa | citadas) & set(ares))
    mortas = [z for n, z in ruins if n not in vivas]  # em area aonde ninguem vai
    ruins = [z for n, z in ruins if n in vivas]
    print(f"{len(ares)} areas, {sum(map(len, vai.values()))} ligacoes por passagem; {len(mapa & set(ares))} no mapa-mundi")
    print(*ruins, sep="\n")
    print(f"SAIDAS com defeito: {len(ruins)} (e {len(mortas)} em areas aonde ninguem chega)")
    print(f"CHEGADA: {len(sem)} areas sem passagem, mapa nem roteiro que as cite: {' '.join(sem)}")
    pior = bool(ruins)
    for f in o.lista:
        n = re.search(r"(\d)\.md$", f.name)[1]
        ob = obrigatorias(f.read_text(encoding="utf-8"), n)
        falta = [z for z in ob if z not in ares]
        por_porta = alcanca(ob[0], vai, (mapa & set(ares)))
        roteiro = [z for z in ob if z in ares and z not in por_porta]
        presas = [z for z in roteiro if z not in alcanca(ob[0], vai, mapa | citadas & set(ob))]
        pior |= bool(falta or presas)
        print(f"CAMINHO {f.stem}: {len(ob)} areas; nao existem: {' '.join(falta) or 'nenhuma'}; so se chega por roteiro: {' '.join(roteiro) or 'nenhuma'}; sem jeito de chegar: {' '.join(presas) or 'nenhuma'}")
    return int(pior)


if __name__ == "__main__":
    sys.exit(main())
