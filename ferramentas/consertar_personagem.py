#!/usr/bin/env python3
"""consertar_personagem.py - conserta, numa COPIA do save, o personagem criado que voltou quebrado a equipe (P32).

Compara cada criado com ele mesmo em outros saves, no MESMO nivel e com os mesmos atributos (docs/EQUIPE-CRIADA.md):
- especial de classe (SPCL) a mais: volta ao menor numero ja visto nesse nivel; poder de historia ou de raca (SPIN) nunca e mexido;
- vida maxima base menor: volta a maior ja vista nesse nivel. Diferenca acima de 5 pontos = outra pessoa com o mesmo nome (ele recria a equipe): nao compara.
Sem outro save dele no mesmo nivel, nao mexe e avisa. O save original e so lido.
Uso: python3 ferramentas/consertar_personagem.py PASTA_DE_SAVES                            procura em todos e lista os quebrados (sai 0)
     python3 ferramentas/consertar_personagem.py SAVE PASTA_DE_SAVES [--aplicar DESTINO]
Sai 0 se nao ha o que consertar ou consertou; 3 se ha e foi so simulacao; 2 se o pedido esta errado. Desfazer: apagar o DESTINO.
"""
import argparse
import os
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comparar_personagem as C  # noqa: E402

OUTRA_PESSOA = 5  # vida base que difere mais que isto no mesmo nivel = personagem recriado com o mesmo nome (o defeito tira 1 por volta)


def gam_de(pasta):
    return next((x for x in Path(pasta).iterdir() if x.name.lower() == "baldur.gam"), None)


def fichas(g):
    """[(nome, inicio da ficha no arquivo, tamanho, ficha lida)] dos criados, na equipe ou fora"""
    out = []
    for off in (0x20, 0x30):
        o, n = struct.unpack_from("<II", g, off)
        for r in range(o, o + 352 * n, 352):
            co, ct = struct.unpack_from("<II", g, r + 4)
            nome = C.txt(g[r + 0xC0:r + 0xE0])
            if nome and ct:
                out.append((nome, co, ct, C.ler_cre(g[co:co + ct])))
    return out


def defeitos(f, outras):
    """(especiais a tirar {nome: quantos}, vida a devolver), pelas fichas do mesmo personagem; None se nao ha com que comparar"""
    iguais = [x for x in outras if x["niveis"] == f["niveis"] and x["atributos"] == f["atributos"]
              and abs(x["vida max"] - f["vida max"]) <= OUTRA_PESSOA]
    if not iguais:
        return None
    tirar = {}
    for k, n in f["memo"].items():
        certo = min(x["memo"][k] for x in iguais)
        if k.startswith("SPCL") and n > certo:
            tirar[k] = n - certo
    return tirar, max(0, max(x["vida max"] for x in iguais) - f["vida max"])


def consertar(c, tirar, vida):
    """a ficha consertada, do MESMO tamanho: a tabela encolhe no lugar e nada depois dela muda de posicao"""
    c, tirar = bytearray(c), dict(tirar)
    atual, maxima = struct.unpack_from("<HH", c, 0x24)
    struct.pack_into("<HH", c, 0x24, atual + vida, maxima + vida)
    io, qi = struct.unpack_from("<II", c, 0x2A8)
    mo, mn = struct.unpack_from("<II", c, 0x2B0)
    grupos = []
    for i in range(qi):
        ini, n = struct.unpack_from("<II", c, io + 16 * i + 8)
        fica = []
        for j in reversed(range(ini, ini + n)):  # os repetidos entraram por ultimo
            e = bytes(c[mo + 12 * j:mo + 12 * j + 12])
            nome = C.txt(e[:8]).upper()
            if tirar.get(nome):
                tirar[nome] -= 1
            else:
                fica.insert(0, e)
        grupos.append(fica)
    if any(tirar.values()):
        raise ValueError(f"especial fora da tabela de memorizacao: {tirar}")
    pos = 0
    nova = b""
    for i, fica in enumerate(grupos):
        struct.pack_into("<II", c, io + 16 * i + 8, pos, len(fica))
        pos += len(fica)
        nova += b"".join(fica)
    if len(nova) > 12 * mn:
        raise ValueError("tabela de memorizacao com trechos sobrepostos")
    c[mo:mo + 12 * mn] = nova.ljust(12 * mn, b"\0")
    struct.pack_into("<I", c, 0x2B4, pos)
    return bytes(c)


def procurar(saves):
    """[(pasta do save, nome, especiais a tirar, vida a devolver)] de todos os saves da pasta"""
    lidos = [(Path(r), fichas((Path(r) / x).read_bytes())) for r, _, arqs in os.walk(saves) for x in arqs if x.lower() == "baldur.gam"]
    out = []
    for i, (pasta, fs) in enumerate(lidos):
        for nome, _, _, f in fs:
            d = defeitos(f, [y for j, (_, ys) in enumerate(lidos) if j != i for n, _, _, y in ys if n == nome])
            if d and any(d):
                out.append((pasta.relative_to(saves), nome, *d))
    return len(lidos), out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("save")
    ap.add_argument("saves", nargs="?")
    ap.add_argument("--aplicar", metavar="DESTINO")
    a = ap.parse_args(argv)
    if not a.saves:
        pasta = Path(a.save).expanduser()
        if a.aplicar or not pasta.is_dir():
            print("para consertar, diga o SAVE e a PASTA_DE_SAVES" if a.aplicar else f"pasta nao existe: {pasta}")
            return 2
        quantos, achados = procurar(pasta)
        for onde, nome, tirar, vida in achados:
            print(f"{onde}\n    {nome}: especiais a mais {tirar or 'nenhum'}; vida perdida {vida}")
        print(f"{quantos} saves lidos, {len(achados)} ficha(s) quebrada(s)")
        return 0 if quantos else 2
    save, saves = Path(a.save).expanduser().resolve(), Path(a.saves).expanduser()
    alvo = gam_de(save) if save.is_dir() else None
    if not alvo or not saves.is_dir():
        print("SAVE precisa ter o BALDUR.gam e PASTA_DE_SAVES precisa existir")
        return 2
    destino = Path(a.aplicar).expanduser().resolve() if a.aplicar else None
    if destino and (destino.exists() or save in destino.parents):
        print(f"destino ja existe ou fica dentro do save: {destino}")
        return 2
    outras = {}
    for r, _, arqs in os.walk(saves):
        for x in arqs:
            if x.lower() == "baldur.gam" and (Path(r) / x).resolve() != alvo:
                for nome, _, f in C.ler_gam((Path(r) / x).read_bytes()):
                    outras.setdefault(nome, []).append(f)
    g, mudou = bytearray(alvo.read_bytes()), False
    for nome, co, ct, f in fichas(g):
        d = defeitos(f, outras.get(nome, []))
        if d is None:
            print(f"{nome}: sem outro save no mesmo nivel, nao mexi")
        elif not d[0] and not d[1]:
            print(f"{nome}: inteiro")
        else:
            print(f"{nome}: tirar {d[0] or 'nada'}; vida maxima {f['vida max']} -> {f['vida max'] + d[1]}")
            g[co:co + ct] = consertar(g[co:co + ct], *d)
            mudou = True
    if not mudou:
        return 0
    if not destino:
        print("simulacao: nada gravado (use --aplicar DESTINO)")
        return 3
    shutil.copytree(save, destino)
    (destino / alvo.name).write_bytes(g)
    print(f"copia consertada em {destino}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
