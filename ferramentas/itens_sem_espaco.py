#!/usr/bin/env python3
"""itens_sem_espaco.py - item posto na ficha da criatura sem nenhum espaco do corpo nao cai quando ela morre (01/01/2027)

Relato do G3 (35016): a chave do Davaeorn (MISC83) nao caia porque nenhum dos 40 espacos da ficha apontava para ela. O motor so olha os espacos.
Le todas as fichas do jogo (pasta override e arquivos compactados) e so le. Uso: python3 ferramentas/itens_sem_espaco.py JOGO [--original PASTA]... [--tudo]     (~5 s)
Conta so item que existe e pode cair (sem o bit de "nao cai" na ficha e com o de "pode largar" no item).
O jogo original tambem tem centenas deles: sobra de molde (o Andris traz a lista inteira do Davaeorn, sem espaco), que nunca caiu. Por isso, com --original, so acusa o que MUDOU:
"perdeu" = na ficha original ele tinha espaco; "posto sem espaco" = nao estava na ficha original. Ficha que o original nao tem sai como "ficha nova". --tudo mostra o resto.
Saida 0 = nenhum; 1 = ha algum.
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from chave_jogo import K  # noqa: E402

CRE, ITM = 0x3f1, 0x3ed
NAO_CAI, LARGAVEL = 8, 4
# lido um a um, sem chave nem item de missao: nao conserta nem acusa
ESCRITOS = {("MALAVONS", "MISC50")}
# lido em 01/01/2027 na leva 21: arma comum da lista de que o mod sorteia a da criatura (a escolhida vai para o espaco), flecha comum, armadura comum trocada, ouro
COMUNS = set("AX1H04 BOW05 SW1H04 SW2H01 HAMM01 AROW01 AROW08 AROW09 AROW10 LEAT01 LEAT04 MISC07".split())


def soltos(d):
    """[(item, bits, lugar na lista)] da ficha (CRE V1.0) que nenhum espaco aponta"""
    if d[:8] != b"CRE V1.0" or len(d) < 0x2d4:
        return []
    esp, its, n = struct.unpack_from("<III", d, 0x2b8)
    if not n or its + 20 * n > len(d) or esp + 76 > len(d):
        return []
    usados = set(struct.unpack_from("<38h", d, esp))
    sai = []
    for i in range(n):
        if i not in usados:
            nome = d[its + 20 * i:its + 20 * i + 8].split(b"\0")[0].decode("latin1").upper()
            sai.append((nome, struct.unpack_from("<I", d, its + 20 * i + 16)[0], i))
    return sai


def com_espaco(d):
    """nomes dos itens da ficha que algum espaco aponta"""
    if d[:8] != b"CRE V1.0" or len(d) < 0x2d4:
        return set()
    esp, its, n = struct.unpack_from("<III", d, 0x2b8)
    if esp + 76 > len(d) or its + 20 * n > len(d):
        return set()
    return {d[its + 20 * i:its + 20 * i + 8].split(b"\0")[0].decode("latin1").upper() for i in struct.unpack_from("<38h", d, esp) if 0 <= i < n}


def sem_espaco_em(d):
    """posicoes da lista que nenhum espaco aponta"""
    if d[:8] != b"CRE V1.0" or len(d) < 0x2d4:
        return set()
    esp, its, n = struct.unpack_from("<III", d, 0x2b8)
    return set(range(n)) - set(struct.unpack_from("<38h", d, esp)) if esp + 76 <= len(d) else set()


def julga(item, lugar, originais, atual):
    """originais = fichas de mesmo nome nos jogos originais; None = nao e novidade nossa. O EET troca nomes (SHLD13 virou SHLD13A), por isso vale tambem a posicao na lista"""
    if item in com_espaco(atual):
        return None  # ha outro igual num espaco: esse cai
    if not originais:
        return "ficha nova"
    if any(lugar in sem_espaco_em(o) or item in [x for x, _, _ in soltos(o)] for o in originais):
        return None
    return "perdeu" if any(item in com_espaco(o) for o in originais) else "posto sem espaco"


def pega(k, n, t):
    try:
        return k.pega(n, t) or b""
    except (KeyError, StopIteration, FileNotFoundError):
        return b""


def abre(pasta):
    k = K(pasta)
    if not (k.j / "override").is_dir():
        k.ov = {}
    return k


def de_fabrica(k, n):
    """a ficha do arquivo comprado e a da pasta override: a pasta do original tambem pode ter mod"""
    try:
        bif = k.ler(n, CRE) or b""
    except (KeyError, StopIteration, FileNotFoundError):
        bif = b""
    return [bif, pega(k, n, CRE)]


def faz_falta(item, bits):
    """item = bytes do .itm ou None"""
    return bool(item) and not bits & NAO_CAI and bool(struct.unpack_from("<I", item, 0x18)[0] & LARGAVEL)


def fichas(k):
    return sorted({n for n, t in k.r if t == CRE} | {p[:-4] for p in getattr(k, "ov", None) or [x.name.upper() for x in (k.j / "override").iterdir()] if p.endswith(".CRE")})


def main(a):
    orig = [abre(a[i + 1]) for i, x in enumerate(a) if x == "--original"]
    k = abre(a[0])
    conta = {}
    for n in fichas(k):
        d = pega(k, n, CRE)
        for item, bits, lugar in soltos(d):
            if not faz_falta(pega(k, item, ITM) if item else None, bits):
                que = "sem importancia"
            elif orig:
                que = julga(item, lugar, [o for z in orig for o in de_fabrica(z, n) if o], d) or "igual ao original"
            else:
                que = "sem espaco"
            if (n, item) in ESCRITOS:
                que = "escrito"
            if item in COMUNS and que in ("perdeu", "posto sem espaco"):
                que = "comum"
            conta[que] = conta.get(que, 0) + 1
            if "--tudo" in a or que not in ("sem importancia", "igual ao original", "comum", "escrito"):
                print(f"{que:18} {n}: {item}")
    print(conta)
    return 1 if set(conta) - {"sem importancia", "igual ao original", "ficha nova", "comum", "escrito"} else 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1:]))
