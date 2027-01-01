#!/usr/bin/env python3
"""provar_folha_racas.py - P119, P126, P134, P143, numa COPIA: as racas lado a lado no mapa, homem e mulher, com CADA tipo de item que o jogo desenha no corpo.

Na equipe so cabem seis: aqui cada corpo e uma criatura de prova (UVFnnnn.CRE), neutra e sem roteiro, ja com o item na mao, na cabeca ou no braco. Uma foto por grupo de 4 tipos.
Tipo = as duas letras do ITM (0x22). Entra um item por tipo, o primeiro dos jogos de origem; armadura entra pelo nivel (2A, 3A, 4A). Manto (2W a 4W) so existe em corpo de mago: provas cria-manto.
Quem diz se falta desenho e o cobertura_bonecos.py; esta e a folha para OLHAR. Saida 0 = todas as fotos sairam e todas as criaturas nasceram.
Uso: python3 provar_folha_racas.py COPIA DESTINO --base SAVE --equipe SAVE [--sexos m,f] [--racas 0,16,17] [--so-folha] [--listar]
--racas = os numeros do gerar_aparencias.RACAS, na ordem da foto; sem ele, as 15 de antes da leva 19. As novas: 15 pixie, 16 homem-lagarto, 17 minotauro.
"""
import argparse
import re
import struct
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
ITM = 0x3ED
AREA, MEIO = "BG3200", (1184, 2440)  # campo aberto: 64x34 casas livres no mapa de passagem
PASSO_X, LINHAS = 50, (-122, -61, 61, 122)  # o protagonista fica na linha do meio; com 56 e 140 o canto de cima caia fora da vista dele (25/12)
ORDEM = (0, 1, 2, 4, 3, 5, 6, 7, 9, 10, 11, 12, 13, 8, 14)  # gnomo ao lado do anao (P119)
VERDE, OGRO, PELO, AZUL = (104, 128, 60), (150, 120, 70), (140, 95, 55), (80, 110, 160)
PELE = {5: VERDE, 6: VERDE, 7: VERDE, 8: OGRO, 9: OGRO, 13: OGRO, 10: PELO, 11: PELO, 12: PELO, 14: AZUL}
ELMO, ARMADURA, ESCUDO, ARMA = 0, 1, 2, 9
VAGA = {7: ELMO, 2: ARMADURA, 12: ESCUDO}
MUNICAO, ALJAVA = {15: "AROW01", 27: "BOLT01", 18: "BULL01"}, 13  # sem ela o motor guarda o arco e a foto sai de mao vazia (25/12)
NAO_E_CORPO = {5, 14, 31, 0, 1, 3, 4, 6, 8, 9, 10, 11, 13, 28, 32}  # flecha, bala, virote, aneis, livros, cintos, luvas...
COMUM = re.compile(r"^(SW1H|SW2H|DAGG|AX1H|HAMM|BLUN|STAF|SPER|HALB|BOW|XBOW|SLNG|SHLD|HELM|LEAT|CHAN|PLAT|DART)\d+$")


def tipos(k):
    """[(letras, item, vaga)]: um item por par de letras, dos arquivos do jogo"""
    achou = {}
    nomes = {n for n, t in k.r if t == ITM} | {n[:-4] for n in k.ov if n.endswith(".ITM")}
    for n in sorted(nomes, key=lambda n: (not COMUM.match(n), n)):
        b = k.pega(n, ITM)
        if not b or len(b) < 0x72 or b[:4] != b"ITM ":
            continue
        cat, letras = struct.unpack_from("<H", b, 0x1C)[0], b[0x22:0x24].decode("latin1").upper().strip("\0 ")
        if len(letras) == 2 and letras[1] != "W" and cat not in NAO_E_CORPO and struct.unpack_from("<I", b, 0x18)[0] & 4:  # so o que o jogador pode largar
            achou.setdefault(letras, (letras, n, VAGA.get(cat, ARMA)))
    return sorted(achou.values(), key=lambda t: (t[2], t[0]))


def veste(ficha, itens):
    """ficha sem itens + [(item, vaga)], a tabela nova no fim"""
    b = bytearray(ficha)
    vagas = struct.unpack_from("<I", b, 0x2B8)[0]
    struct.pack_into("<II", b, 0x2BC, len(b), len(itens))
    for i, (nome, vaga) in enumerate(itens):
        struct.pack_into("<h", b, vagas + 2 * vaga, i)
        b += struct.pack("<8sHHHHI", nome.encode(), 0, 1, 1, 1, 1)
    struct.pack_into("<HH", b, vagas + 76, 0, 0)  # empunha a primeira arma
    return bytes(b)


def criatura(ficha, nome, numero, sexo, cor, itens):
    b = bytearray(ficha)
    struct.pack_into("<I", b, 0x28, numero)
    b[0x237] = b[0x275] = sexo + 1
    b[0x238] = b[0x23C] = 18
    if cor is not None:
        b[0x2F] = cor
    b[0x248:0x270] = bytes(40)  # sem roteiro
    b[0x270] = 128  # neutra
    b[0x280:0x2A0] = nome.encode().ljust(32, b"\0")
    b[0x2CC:0x2D4] = bytes(8)
    return veste(bytes(b), itens)


def grade(ts):
    return [ts[i:i + len(LINHAS)] for i in range(0, len(ts), len(LINHAS))]


def passo(n):
    """com menos racas na foto elas ficam mais longe uma da outra: o minotauro e largo"""
    return PASSO_X if n >= 15 else min(100, 700 // max(n - 1, 1))


def nome_de(foto, linha, coluna):
    return f"UVF{foto * 100 + linha * 20 + coluna:04d}"


def fases(quantas, primeira, n=len(ORDEM)):
    from provar_reforma import eval_
    x, y = MEIO
    out = [(14000, f"uvA('') game:SelectAll() uvC:MoveToArea('{AREA}')"), (2500, eval_(f"ActionOverride(Player1,JumpToPoint([{x}.{y}]))") + " " + eval_(f"MoveViewPoint([{x}.{y + 60}],INSTANT)"))]
    for f in range(primeira, primeira + quantas):
        for ln, dy in enumerate(LINHAS):
            out.append((900, " ".join(eval_(f'CreateCreature("{nome_de(f, ln, c)}",[{x + passo(n) * (2 * c - n + 1) // 2}.{y + dy}],0)') for c in range(n))))
        out += [(1500, eval_(f"MoveViewPoint([{x}.{y + 60}],INSTANT)")), (3500, f"uvLog('grupo {f}.')")]
        out.append((900, " ".join(eval_(f'ActionOverride("{nome_de(f, ln, c)}",DestroySelf())') for ln in range(len(LINHAS)) for c in range(n))))
    return out + [(500, "uvLog('acabou')")]


def folha(destino, sexos, grupos, racas, ordem=ORDEM):
    """uma folha por sexo: cada grupo com o nome das racas em cima e o do item ao lado"""
    corte, falta = (190, 0, 1090, 500), []
    for s, sexo in enumerate("mf"):
        if sexo not in sexos:
            continue
        o = Image.new("RGB", (1350, 750 * len(grupos)))
        for g, ts in enumerate(grupos):
            p = destino / sexo / f"grupo{g}.png"
            if not p.is_file():
                falta.append(str(p))
                continue
            o.paste(Image.open(p).convert("RGB").crop(corte).resize((1350, 750), Image.LANCZOS), (0, 750 * g))
            d = ImageDraw.Draw(o)
            d.text((6, 750 * g + 4), f"{sexo} {g}: " + " | ".join(f"{t[0]} {t[1]}" for t in ts) + "   racas: " + ", ".join(racas[r][s] for r in ordem), fill="yellow")
        o.save(destino / f"folha-{sexo}.png")
        print(destino / f"folha-{sexo}.png")
    print(*(f"SEM FOTO: {f}" for f in falta), sep="\n")
    return int(bool(falta))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--sexos", default="m,f")
    ap.add_argument("--grupos", type=int, help="so os N primeiros, para calibrar")
    ap.add_argument("--tipos", type=lambda s: s.split(","), help="so estes pares de letras (ex.: BS,CB,SL)")
    ap.add_argument("--racas", type=lambda s: tuple(map(int, s.split(","))), default=ORDEM)
    ap.add_argument("--so-folha", action="store_true")
    ap.add_argument("--listar", action="store_true")
    ap.add_argument("--juntos", type=int, default=1)
    a = ap.parse_args(argv)
    import gerar_aparencias as ga
    from chave_jogo import K
    if max(a.racas) >= len(ga.RACAS):
        ap.error(f"--racas vai de 0 a {len(ga.RACAS) - 1}")
    k = K(a.copia)
    k.pega("ANIMATE", 0x3F0)
    ts = tipos(k)
    grupos = grade([t for t in ts if t[0] in a.tipos] if a.tipos else ts)[:a.grupos]
    if a.listar:
        print(len(ts), "tipos:", *(f"{t[0]}={t[1]}@{t[2]}" for t in ts))
        return 0
    sexos = a.sexos.split(",")
    if a.so_folha:
        return folha(a.destino, sexos, grupos, ga.RACAS, a.racas)
    if not a.copia.resolve().name.startswith("_prova"):
        sys.exit("so roda numa copia chamada _prova-*: poe criaturas no override")
    import folga
    import gerar_corpos as gc
    import prova_rapida as p
    import provar_classes as pc
    import provar_corpos as co
    import provar_progressao as g
    import provar_volta as v
    graus = ga.degrades(ga.Fonte(a.copia))
    molde = next(z for z in v.criados(v.gam_de(a.equipe).read_bytes()) if z[1][0x273] == 2)[1]
    b = bytearray(pc.nua(molde, 2, 0, (10, 1)))
    g.sem_memorizadas(b)
    struct.pack_into("<HH", b, 0x24, 90, 90)
    cor = {r: co.perto(graus, c) for r, c in PELE.items()} | {16: gc.PELE_DA_FOLHA["lagarto"], 17: gc.PELE_DA_FOLHA["minotauro"]}
    postos, n = {}, len(grupos)
    for s, sexo in enumerate("mf"):
        if sexo not in sexos:
            continue
        for f, linha in enumerate(grupos):
            for ln, (_, item, vaga) in enumerate(linha):
                bala = MUNICAO.get(struct.unpack_from("<H", k.pega(item, ITM), 0x1C)[0])
                itens = [(item, vaga)] + ([("SW1H01", ARMA)] if vaga != ARMA else [(bala, ALJAVA)] if bala else [])
                for c, r in enumerate(a.racas):
                    nome = nome_de(f + n * s, ln, c)
                    postos[a.copia / f"override/{nome}.CRE"] = criatura(bytes(b), nome, ga.numero(r, s, 1), s, cor.get(r), itens)
    if ja := [x for x in postos if x.exists()]:
        sys.exit(f"ja existe {ja[0]}: outra prova na copia")
    casos = {x: fases(n, n * "mf".index(x), len(a.racas)) for x in sexos}
    passos = {x: " ".join(f"log:UVREF.grupo.{f + n * 'mf'.index(x)}[.] log:UVREF.grupo.{f + n * 'mf'.index(x)}[.] espera:0.8 foto:grupo{f}" for f in range(n)) + " log:UVREF.acabou" for x in sexos}
    try:
        for f, d in postos.items():
            f.write_bytes(d)
        saidas = folga.rodar(p, a.copia, a.destino, casos, passos, base=a.base)
    finally:
        for f in postos:
            f.unlink(missing_ok=True)
    erros = [x for linhas in saidas.values() for x in linhas if x.startswith("ERRO")]
    print(*erros, sep="\n")
    return folha(a.destino, sexos, grupos, ga.RACAS, a.racas) or int(bool(erros))


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
