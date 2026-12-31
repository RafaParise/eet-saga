#!/usr/bin/env python3
"""ver_luta.py - por que a luta acabou assim? Le a pasta de uma luta da provar_chefes_armas.py (univo-core, 30/12/2026)

Do jogo.log (linhas UVREF DIARIO): dano que cada um levou, por segundo, e quem morreu quando. Do ultimo save de s1: cada criatura que sobrou na area, onde, com quanta vida, com que itens.
O relogio e o das linhas 'UVREF luta', uma a cada 2 s.
Uso: python3 ver_luta.py PASTA...      Saida 0 = leu; 2 = pasta sem jogo.log
"""
import re
import struct
import sys
import zlib
from pathlib import Path

PASSO = 2
PAPEIS = ("Clerigo", "Guerreiro", "Patrulheiro", "Paladino", "Mago 1", "Mago 2")  # os da tatica_legado.py


def texto(b):
    return b.split(b"\0")[0].decode("latin1")


def diario(log):
    """({alvo: [dano, golpes, primeiro segundo, ultimo segundo]}, [(segundo, quem morreu)], segundos de luta)"""
    levou, mortes, t = {}, [], 0
    for li in log.splitlines():
        if re.search(r"UVREF luta\b", li):
            t += PASSO
        if "UVREF DIARIO " not in li:
            continue
        li = li.split("DIARIO ", 1)[1].strip()
        if m := re.match(r"(.+?): Sofreu? (\d+) de dano", li):
            quem, n = m[1], int(m[2])
        elif m := re.search(r"causou (\d+) de dano em (.+)", li):
            quem, n = m[2], int(m[1])
        else:
            if m := re.match(r"(.+?): Mor(?:reu|ta?)\b", li):
                mortes.append((t, m[1]))
            continue
        z = levou.setdefault(quem, [0, 0, t, t])
        z[0], z[1], z[3] = z[0] + n, z[1] + 1, t
    return levou, mortes, t


def autores(log):
    """{quem bateu: {quem levou: dano}}"""
    v = {}
    for li in log.splitlines():
        if m := re.search(r"UVREF DIARIO (.+?): Sofreu? (\d+) de dano \S+ de ([^(]+)", li):
            quem, n, autor = m[1], int(m[2]), m[3].strip()
        elif m := re.search(r"([^:]+) causou (\d+) de dano em (.+)", li):
            quem, n, autor = m[3].strip(), int(m[2]), m[1].strip()
        else:
            continue
        z = v.setdefault(autor, {})
        z[quem] = z.get(quem, 0) + n
    return v


def jogadas(log):
    """{quem bate: [jogadas de ataque, segundo da primeira, segundo da ultima]} dos tres que batem: 7 jogadas em 82 s era fila em volta do chefe, e nao arma fraca (30/12)"""
    v, t = {q: [0, None, None] for q in PAPEIS[1:4]}, 0
    for li in log.splitlines():
        if re.search(r"UVREF luta\b", li):
            t += PASSO
        elif (m := re.search(r"UVREF DIARIO (.+?): Roll:.*SpecialAC", li)) and m[1] in v:
            z = v[m[1]]
            z[0], z[1], z[2] = z[0] + 1, t if z[1] is None else z[1], t
    return v


def arquivos(sav):
    """[(nome, bytes)] de um BALDUR.SAV"""
    o = 8
    while o < len(sav):
        n, = struct.unpack_from("<I", sav, o)
        nome, o = texto(sav[o + 4:o + 4 + n]).lower(), o + 4 + n
        _, c = struct.unpack_from("<II", sav, o)
        yield nome, zlib.decompress(sav[o + 8:o + 8 + c])
        o += 8 + c


def criaturas(are):
    """[(ficha, nome interno, (x, y), vida, vida cheia, [itens])] das que o save guarda inteiras"""
    o, = struct.unpack_from("<I", are, 0x54)
    out = []
    for i in range(struct.unpack_from("<H", are, 0x58)[0]):
        a = are[o + 0x110 * i:o + 0x110 * (i + 1)]
        onde, tam = struct.unpack_from("<II", a, 0x88)
        if tam:
            c = are[onde:onde + tam]
            oi, ni = struct.unpack_from("<II", c, 0x2BC)
            out.append((texto(a[0x80:0x88]), texto(c[0x280:0x2A0]), struct.unpack_from("<HH", a, 0x20), *struct.unpack_from("<hH", c, 0x24), [texto(c[oi + 20 * k:oi + 20 * k + 8]) for k in range(ni)]))
    return out


def main(argv=None):
    saida = 0
    for p in map(Path, argv if argv is not None else sys.argv[1:]):
        print("==", p.name)
        if not (p / "jogo.log").is_file():
            print("   sem jogo.log")
            saida = 2
            continue
        levou, mortes, t = diario((p / "jogo.log").read_text(encoding="utf-8", errors="replace"))
        print(f"   {t} s de luta")
        for quem, (n, golpes, a, b) in sorted(levou.items(), key=lambda x: -x[1][0]):
            print(f"   {quem}: {n} de dano em {golpes} golpes, de {a} a {b} s ({n / max(b - a, PASSO):.1f} por segundo)")
        for autor, v in sorted(autores((p / "jogo.log").read_text(encoding="utf-8", errors="replace")).items(), key=lambda x: -sum(x[1].values())):
            print(f"   de {autor}: " + ", ".join(f"{n} em {q}" for q, n in sorted(v.items(), key=lambda x: -x[1])) + ("   FOGO AMIGO" if autor in PAPEIS and set(v) & set(PAPEIS) else ""))
        print("   jogadas de ataque:", "; ".join(f"{q} {n}" + (f" (de {a} a {b} s)" if n else "") for q, (n, a, b) in jogadas((p / "jogo.log").read_text(encoding="utf-8", errors="replace")).items()))
        print("   mortes:", "; ".join(f"{q} aos {s} s" for s, q in mortes) or "nenhuma")
        saves = sorted((p / "s1").glob("*/BALDUR.SAV"), key=lambda f: f.stat().st_mtime)
        for nome, b in arquivos(saves[-1].read_bytes()) if saves else ():
            if nome.endswith(".are"):
                for ficha, interno, onde, vida, cheia, itens in criaturas(b):
                    print(f"   sobrou {interno} ({ficha}) em {onde}, vida {vida} de {cheia}: {' '.join(itens)}")
    return saida


if __name__ == "__main__":
    sys.exit(main())
