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
MEDIDAS = ("Monge", "Ladrao", "Mestre das Feras", "Adivinhador", "Guerreiro 2")  # --classe da prova dos chefes: entra no lugar do patrulheiro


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


def barrado(log):
    """{(quem bateu, quem levou, tipo do dano): [entrou, barrado, golpes]} dos golpes que a resistencia cortou: 31/12, o Isair barra metade do esmagamento, e a classe de punho ou de clava parecia fraca"""
    v = {}
    for li in log.splitlines():
        if m := re.search(r"UVREF DIARIO (.+?): Sofreu? (\d+) de dano (\S+) de ([^(]+?) \((\d+) de dano resistido\)", li):
            z = v.setdefault((m[4], m[1], m[3]), [0, 0, 0])
            z[0], z[1], z[2] = z[0] + int(m[2]), z[1] + int(m[5]), z[2] + 1
    return v


def jogadas(log):
    """{quem bate: [jogadas de ataque, segundo da primeira, segundo da ultima]} dos tres que batem: 7 jogadas em 82 s era fila em volta do chefe, e nao arma fraca (30/12)"""
    v, t = {q: [0, None, None] for q in PAPEIS[1:4]}, 0
    for li in log.splitlines():
        if re.search(r"UVREF luta\b", li):
            t += PASSO
        elif (m := re.search(r"UVREF DIARIO (.+?): Roll:.*SpecialAC", li)) and m[1] in (*v, *MEDIDAS):
            z = v.setdefault(m[1], [0, None, None])
            z[0], z[1], z[2] = z[0] + 1, t if z[1] is None else z[1], t
    return v


def tac0_do_grupo(gam):
    """{nome do papel: TAC0 da ficha} dos que entram na luta, do BALDUR.gam"""
    o, n = struct.unpack_from("<II", gam, 0x20)
    out = {}
    for i in range(n):
        r = gam[o + 352 * i:o + 352 * (i + 1)]
        onde, = struct.unpack_from("<I", r, 4)
        out[texto(r[0xC0:0xE0])] = struct.unpack_from("<b", gam, onde + 0x52)[0]
    return out


def ca_medida(log, tac0):
    """{alvo: [jogadas, acertos, CA mais alta possivel, CA mais baixa possivel, acertos com 20]}: o que as jogadas dizem da CA de verdade (31/12: a da ficha nao conta o que o Legado soma).
    Quem erra com total X diz que a CA e menor que TAC0 - X; quem acerta diz que e maior ou igual. O 1 e o 20 nao dizem nada. Limites cruzados = a CA mudou durante a luta"""
    v, alvo, aberta = {}, {}, {}

    def fecha(quem, acertou):
        if quem not in aberta:
            return
        dado, ca, z = aberta.pop(quem)
        z[1] += acertou
        if dado == 20:
            z[4] += 1
        elif dado > 1:
            if acertou:
                z[3] = ca if z[3] is None else max(z[3], ca)
            else:
                z[2] = ca - 1 if z[2] is None else min(z[2], ca - 1)
    for li in log.splitlines():
        if not (m := re.search(r"UVREF DIARIO ([^:]+): (.*)", li)) or m[1] not in tac0:
            continue
        quem, diz = m[1], m[2]
        if a := re.match(r"Atacando (.+)", diz):
            fecha(quem, False)
            alvo[quem] = a[1].strip()
        elif re.match(r"Roll:\d+.*SpecialAC", diz):
            fecha(quem, False)
            if quem in alvo:
                fora = re.sub(r"\([^)]*\)", "", diz)  # o que esta entre parenteses ja esta somado no Right
                z = v.setdefault(alvo[quem], [0, 0, None, None, 0])
                z[0] += 1
                aberta[quem] = int(re.match(r"Roll:(\d+)", diz)[1]), tac0[quem] - sum(int(x) for x in re.findall(r":(-?\d+)", fora)), z
        elif re.match(r"Roll:\d+.*(DamageMod|Strength)|Arma Sem Efeito", diz):
            fecha(quem, True)
    for q in list(aberta):
        fecha(q, False)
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
        for (autor, quem, tipo), (n, fora, golpes) in sorted(barrado((p / "jogo.log").read_text(encoding="utf-8", errors="replace")).items(), key=lambda x: -x[1][1]):
            if autor in PAPEIS + MEDIDAS and n + fora >= 40:
                print(f"   resistencia: {quem} barrou {fora} dos {n + fora} de {tipo} de {autor} ({100 * fora // (n + fora)}%, {golpes} golpes)")
        print("   jogadas de ataque:", "; ".join(f"{q} {n}" + (f" (de {a} a {b} s)" if n else "") for q, (n, a, b) in jogadas((p / "jogo.log").read_text(encoding="utf-8", errors="replace")).items()))
        print("   mortes:", "; ".join(f"{q} aos {s} s" for s, q in mortes) or "nenhuma")
        if gams := sorted((p / "s0").glob("*/BALDUR.gam"), key=lambda f: f.stat().st_mtime):
            for q, (n, bons, teto, piso, vinte) in ca_medida((p / "jogo.log").read_text(encoding="utf-8", errors="replace"), tac0_do_grupo(gams[-1].read_bytes())).items():
                print(f"   CA de {q} pelas jogadas: {bons} acertos em {n} ({vinte} no 20); " + ", ".join(x for x in (f"no maximo {teto}" if teto is not None else "", f"no minimo {piso}" if piso is not None else "") if x))
        saves = sorted((p / "s1").glob("*/BALDUR.SAV"), key=lambda f: f.stat().st_mtime)
        for nome, b in arquivos(saves[-1].read_bytes()) if saves else ():
            if nome.endswith(".are"):
                for ficha, interno, onde, vida, cheia, itens in criaturas(b):
                    print(f"   sobrou {interno} ({ficha}) em {onde}, vida {vida} de {cheia}: {' '.join(itens)}")
    return saida


if __name__ == "__main__":
    sys.exit(main())
