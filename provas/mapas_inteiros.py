#!/usr/bin/env python3
"""mapas_inteiros.py - mapa que pede ladrilho que nao existe: derruba o jogo ou mostra a area quebrada (P175; univo-core, 26/12/2026). So leitura.

Relato que gerou a conferencia: no EET, o BGGO misturou o desenho da AR1100 do BG1 (loja da Costa da Espada) com o da AR1100 do BG2 (Umar Hills) e explorar Umar Hills fechava o jogo
(forum Gibberlings3, topico 36946, pagina 43). Para cada area: o WED dela (dia e noite) existe, cada camada acha o TIS, nenhum ladrilho pedido passa do fim do TIS e cada pagina PVRZ existe.
Uso: python3 mapas_inteiros.py JOGO [--area AR1100]      Saida 0 = todos inteiros; 1 = ha mapa quebrado; 2 = nao leu nada
"""
import argparse
import struct
import sys
from pathlib import Path


def pedidos(wed):
    """[(nome do TIS, largura, altura, maior ladrilho pedido)] por camada usada. A noite e a porta aberta entram pelo ladrilho secundario"""
    n, _portas, o = struct.unpack_from("<III", wed, 8)
    out = []
    for i in range(n):
        p = o + 24 * i
        w, h = struct.unpack_from("<HH", wed, p)
        nome = wed[p + 4:p + 12].split(b"\0")[0].decode("latin1").lower()
        ot, oi = struct.unpack_from("<II", wed, p + 16)
        if not nome or not w or not h:
            continue
        maior = -1
        for z in range(w * h):
            ini, qtd, sec = struct.unpack_from("<HHH", wed, ot + 10 * z)
            if qtd:
                maior = max(maior, *struct.unpack_from(f"<{qtd}H", wed, oi + 2 * ini))
            if sec != 0xFFFF:
                maior = max(maior, sec)
        out.append((nome, w, h, maior))
    return out


def pagina(tis, n):
    """nome do PVRZ da pagina n: a 1a letra, do 3o em diante, e a pagina (AR1100 vira A110000; AR1100N vira A1100N00)"""
    return f"{tis[0]}{tis[2:]}{n:02d}"


def ladrilhos(tis):
    """(quantos ladrilhos, paginas pedidas ou None se for TIS de paleta). Do BIF vem sem cabecalho: ai o tamanho de cada um e que diz"""
    if tis[:4] == b"TIS ":
        n, tam, ini = struct.unpack_from("<III", tis, 8)
        corpo = tis[ini:]
    else:
        tam, corpo = (12 if len(tis) % 5120 else 5120), tis
        n = len(corpo) // tam
    if tam != 12:
        return min(n, len(corpo) // tam), None
    n = min(n, len(corpo) // 12)
    return n, {p for p in struct.unpack(f"<{3 * n}I", corpo[:12 * n])[::3] if p != 0xFFFFFFFF}


def problemas(area, ler, existe):
    """ler(nome, ext) -> bytes ou b''; existe(nome, ext) -> bool"""
    are = ler(area, "are")
    if are[:8] != b"AREAV1.0":
        return []
    base = are[8:16].split(b"\0")[0].decode("latin1").lower()
    out = []
    for w in (base, base + "n"):
        wed = ler(w, "wed") if w == base or existe(w, "wed") else b""
        if not wed:
            out += [f"sem {w}.wed"] if w == base else []
            continue
        for nome, larg, alt, maior in pedidos(wed):
            if not existe(nome, "tis"):
                out.append(f"{w}.wed pede {nome}.tis, que nao existe")
                continue
            n, pags = ladrilhos(ler(nome, "tis"))
            if maior >= n:
                out.append(f"{w}.wed pede o ladrilho {maior} de {nome}.tis, que so tem {n}")
            falta = [pagina(nome, p) for p in sorted(pags or ()) if not existe(pagina(nome, p), "pvrz")]
            if falta:
                out.append(f"{nome}.tis pede {len(falta)} pagina(s) que nao existe(m): {', '.join(falta[:3])}")
    return out


TIPOS = {"are": 0x3F2, "wed": 0x3E9, "tis": 0x3EB, "pvrz": 0x404}


def leitor(jogo, override=True):
    """leitura com o indice de cada BIF na memoria; o TIS mora numa tabela propria do BIF (20 bytes por conjunto, numero nos bits 14 a 19)"""
    sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
    import chave_jogo
    k = chave_jogo.K(jogo)
    over = {p.name.lower(): p for p in (Path(jogo) / "override").iterdir()} if override else {}
    chave = {(n.lower(), t): v for (n, t), v in k.r.items()}
    abertos = {}

    def bif(i):
        if i not in abertos:
            p = Path(jogo)
            for parte in k.bif[i].split("/"):
                p = p / parte if (p / parte).exists() else next(x for x in p.iterdir() if x.name.lower() == parte.lower())
            f = open(p, "rb")
            nf, nt, o = struct.unpack_from("<III", f.read(20), 8)
            f.seek(o)
            t = f.read(16 * nf + 20 * nt)
            arq = {v[0] & 0x3FFF: v[1:3] for v in struct.iter_unpack("<IIIHH", t[:16 * nf])}
            tis = {(v[0] >> 14) & 0x3F: (v[1], v[2] * v[3]) for v in struct.iter_unpack("<IIIIHH", t[16 * nf:])}
            abertos[i] = f, arq, tis
        return abertos[i]

    def existe(n, e):
        return f"{n}.{e}" in over or (n, TIPOS[e]) in chave

    def ler(n, e):
        if f"{n}.{e}" in over:
            return over[f"{n}.{e}"].read_bytes()
        if (n, TIPOS[e]) not in chave:
            return b""
        v = chave[n, TIPOS[e]]
        f, arq, tis = bif(v >> 20)
        o, tam = tis[(v >> 14) & 0x3F] if e == "tis" else arq[v & 0x3FFF]
        f.seek(o)
        return f.read(tam)
    return ler, existe, sorted({n for n, t in chave if t == TIPOS["are"]} | {x[:-4] for x in over if x.endswith(".are")})


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("jogo", type=Path)
    p.add_argument("--area")
    a = p.parse_args(argv)
    ler, existe, areas = leitor(a.jogo)
    ruins = 0
    vistas = [x for x in areas if not a.area or x == a.area.lower()]
    for x in vistas:
        for m in problemas(x, ler, existe):
            ruins += 1
            print(f"{x.upper()}: {m}")
    print(f"{len(vistas)} areas, {ruins} problema(s)")
    return 2 if not vistas else 1 if ruins else 0


if __name__ == "__main__":
    sys.exit(main())
