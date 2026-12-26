#!/usr/bin/env python3
"""encapuzados.py - em Athkatla, item que dispara magia sozinho nao chama mais os Magos Encapuzados (P178; univo-core, 26/12/2026)

O roteiro da cidade pergunta SpellCast([PC],0), e a magia de mago que um ITEM lanca (146, 148, 232, 341) conta como lancada pela pessoa. Provado em jogo (provar_magos.py): o Anel de Controle do Ar chama; com a magia inata, nao.
Conserto, o mesmo do autor do EE Fixpack (escrito e ainda nao publicado): o item passa a lancar uma COPIA da magia, inata e presa ao nivel que ele usava. A magia do livro nao muda.
  entra   golpe, tiro e efeito passivo ou de critico, em item que se pode carregar: ninguem escolheu lancar magia
  entra   poder ativado que esta na lista do autor (o anel, o cinto, a capa...)
  fica    pergaminho, varinha comum e os outros poderes ativados: usar magia na rua sem licenca chama, e e a regra da cidade
Uso: python3 encapuzados.py medir JOGO [--lista]     quantos itens ainda chamam sem querer (saida 0 = nenhum; 1 = ha)
     python3 encapuzados.py montar JOGO PASTA        escreve em PASTA os itens e as copias, para um COPY do WeiDU. DEPOIS de tudo que mexe em item ou magia
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))

LANCA, MAGO, INATA, PERGAMINHO = {146, 148, 232, 341}, 1, 4, 11
SOZINHO = {1, 2, 4}  # habilidade de perto, de longe e de lancador; 3 e a que se ativa
# do autor (bulk_spl_cowleds_fixes_*.tph): item -> nivel da magia
AUTOR = {"blun26": 1, "blun27": 10, "blun29": 10, "chan20": 10, "ohdmask": 10, "ohdsw03": 10, "ohnwand1": 10, "ohrbelt2": 20, "ohrboot1": 1, "ohrclck4": 20, "ring27": 1, "ring28": 1, "ring29": 10,
         "rods06": 10, "staf13": 10, "staf17": 10, "sw1h51": 10, "sw2h07": 10, "wand16": 10, "shld08p": 10, "bdamul06": 10, "bdbow02": 10, "bdclck03": 10, "bdshld02": 10, "bdstaf03": 10, "bdsw1h20": 10}
SI_MESMA = {206, 318, 321, 324}  # efeitos que citam uma magia pelo nome: a copia tem de valer para ela tambem


def nome(b):
    return b.split(b"\0")[0].decode("latin1").lower()


def efeitos(item):
    """[(lugar no arquivo, sozinho?, operacao, magia, nivel escrito)] de todo efeito que lanca magia"""
    o, h = struct.unpack_from("<IH", item, 0x64)
    fo, g, gn = struct.unpack_from("<IHH", item, 0x6A)
    grupos = [(True, g, gn)]
    for k in range(h):
        n, j = struct.unpack_from("<HH", item, o + 56 * k + 0x1E)
        grupos.append((item[o + 56 * k] in SOZINHO, j, n))
    out = []
    for so, j, n in grupos:
        for z in range(fo + 48 * j, fo + 48 * (j + n), 48):
            op, = struct.unpack_from("<H", item, z)
            if op in LANCA and nome(item[z + 20:z + 28]):
                out.append((z, so, op, nome(item[z + 20:z + 28]), struct.unpack_from("<i", item, z + 4)[0]))
    return out


def tipo(spl):
    return struct.unpack_from("<H", spl, 0x1C)[0] if spl and len(spl) >= 0x72 else None


def trocas(item, quem, ler):
    """[(lugar, magia, nivel)] do que neste item chama os Magos sem o jogador querer"""
    if len(item) < 0x72 or struct.unpack_from("<H", item, 0x1C)[0] == PERGAMINHO or not (struct.unpack_from("<I", item, 0x18)[0] & 4 or quem in AUTOR):
        return []
    return [(z, m, AUTOR.get(quem) or (n if op == 146 and n > 0 else 10)) for z, so, op, m, n in efeitos(item) if (so or quem in AUTOR) and tipo(ler(m, "spl")) == MAGO]


def copia(spl, velho, novo, nivel):
    """a magia inata, so com a forma que vale no nivel dado, e com os efeitos que citam a si mesma repetidos para o nome novo"""
    b = spl
    oh, nh, fo, g, gn = struct.unpack_from("<IHIHH", b, 0x64)
    cab = bytearray(b[:0x72])
    struct.pack_into("<H", cab, 0x1C, INATA)
    if not struct.unpack_from("<I", cab, 8)[0]:  # nome 0 e a primeira linha do texto do jogo ("<NO TEXT>"); sem nome e -1
        struct.pack_into("<i", cab, 8, -1)

    def bloco(j, n):
        es = []
        for z in range(fo + 48 * j, fo + 48 * (j + n), 48):
            e = b[z:z + 48]
            es.append(e)
            if struct.unpack_from("<H", e, 0)[0] in SI_MESMA and nome(e[20:28]) == velho:
                es.append(e[:20] + novo.upper().encode().ljust(8, b"\0") + e[28:])
        return es

    globais, formas = bloco(g, gn), [oh + 40 * i for i in range(nh)]
    serve = [z for z in formas if struct.unpack_from("<H", b, z + 0x10)[0] <= nivel] or formas[:1]
    cabs, efs = b"", list(globais)
    if serve:
        h = bytearray(b[serve[-1]:serve[-1] + 40])
        n, j = struct.unpack_from("<HH", h, 0x1E)
        meus = bloco(j, n)
        struct.pack_into("<H", h, 0x10, 1)
        struct.pack_into("<HH", h, 0x1E, len(meus), len(globais))
        cabs, efs = bytes(h), efs + meus
    struct.pack_into("<IHIHH", cab, 0x64, 0x72, 1 if cabs else 0, 0x72 + len(cabs), 0, len(globais))
    return bytes(cab) + cabs + b"".join(efs)


def montar(nomes, ler, existe):
    """{arquivo: bytes}"""
    copias, out = {}, {}
    for n in sorted(nomes):
        b = ler(n, "itm")
        ts = trocas(b, n.lower(), ler) if b else []
        if not ts:
            continue
        b = bytearray(b)
        for z, m, nivel in ts:
            if (m, nivel) not in copias:
                novo = f"uvmenc{len(copias):02}"
                assert len(copias) < 100 and not existe(novo), f"{novo}.spl ja existe"
                copias[m, nivel] = novo
                out[novo + ".spl"] = copia(ler(m, "spl"), m, novo, nivel)
            b[z + 20:z + 28] = copias[m, nivel].upper().encode().ljust(8, b"\0")
        out[n.lower() + ".itm"] = bytes(b)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("acao", choices=["medir", "montar"])
    ap.add_argument("jogo", type=Path)
    ap.add_argument("pasta", type=Path, nargs="?")
    ap.add_argument("--lista", action="store_true")
    a = ap.parse_args(argv)
    from lojas_itens import Leitor
    k = Leitor(a.jogo)

    def ler(n, t):
        try:
            return k.ler(n, t)
        except (FileNotFoundError, KeyError):
            return b""
    itens = list(k.nomes("itm"))
    if a.acao == "medir":
        ruins = {n.lower(): sorted({m for _, m, _ in t}) for n in itens if (b := ler(n, "itm")) and (t := trocas(b, n.lower(), ler))}
        if a.lista:
            for n, ms in sorted(ruins.items()):
                print(f"{n} [{k.txt(struct.unpack_from('<I', ler(n, 'itm'), 12)[0]) or k.txt(struct.unpack_from('<I', ler(n, 'itm'), 8)[0]) or ''}]: {' '.join(ms)}")
        print(f"{len(ruins)} itens que chamam os Magos Encapuzados sem o jogador lancar magia")
        return int(bool(ruins))
    if not a.pasta:
        ap.error("montar pede a PASTA")
    a.pasta.mkdir(parents=True, exist_ok=True)
    if any(a.pasta.iterdir()):
        ap.error(f"{a.pasta} nao esta vazia")
    out = montar(itens, ler, lambda n: bool(ler(n, "spl")))
    for n, b in out.items():
        (a.pasta / n).write_bytes(b)
    print(f"{sum(n.endswith('.itm') for n in out)} itens e {sum(n.endswith('.spl') for n in out)} copias de magia em {a.pasta}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
