#!/usr/bin/env python3
"""mapa.py - P8: o mapa-mundi grande (BP-BGT-Worldmap 13.1.1: Norte, Costa da Espada e Amn num mapa so), sem perder nada do mapa do jogo.

O mod refaz o mapa inteiro e, no nosso jogo, sai com nomes em ingles, sem O Bosque (AR2700, do Almateria) e com 44 ligacoes a menos.
Aqui o mapa ANTIGO fica inteiro (areas, nomes em pt-BR, ligacoes, tempos, encontros e o que ja nasce visivel) e do novo so entram o desenho,
os icones e a posicao de cada area. Pode ser instalado depois do EET_end: ele so usa o mapa para converter saves antigos.

Uso: python3 ferramentas/mapa.py JOGO [--aplicar | --conferir | --desfazer]     (~1 min; sem opcao: diz se esta instalado)
Saida 0 = certo; 1 = defeito no mapa; 2 = nao instalado. O mapa mora no save: partida ja comecada continua com o antigo.
"""
import argparse
import struct
import subprocess
import sys
import zipfile
from pathlib import Path

ZIP = Path(__file__).resolve().parent.parent / "downloads/worldmap-v13.1.1.zip"
MOD = "bp-bgt-worldmap"
TP2 = f"{MOD}/setup-{MOD}.tp2"
SEM_LUGAR = {"AR2700": (1800, 4060)}  # areas que o mod nao conhece: O Bosque, na Floresta de Tethir, a oeste de Suldanessellar
AREA, LIGACAO = 0xF0, 0xD8


def nome(b):
    return b.split(b"\0")[0].decode("latin-1").upper()


def areas(d):
    """{area: deslocamento} do primeiro mapa do WMP"""
    mo, = struct.unpack_from("<I", d, 0x0C)
    n, ao = struct.unpack_from("<II", d, mo + 0x20)
    return {nome(d[ao + AREA * i:ao + AREA * i + 8]): ao + AREA * i for i in range(n)}


def juntar(antigo, novo, sem_lugar=SEM_LUGAR):
    """o WMP antigo com o tamanho, o desenho, os icones e as posicoes do novo"""
    d, a, b = bytearray(antigo), areas(antigo), areas(novo)
    mo, = struct.unpack_from("<I", antigo, 0x0C)
    mn, = struct.unpack_from("<I", novo, 0x0C)
    d[mo:mo + 0x10] = novo[mn:mn + 0x10]
    d[mo + 0x18:mo + 0x20] = novo[mn + 0x18:mn + 0x20]
    d[mo + 0x30:mo + 0x38] = novo[mn + 0x30:mn + 0x38]
    perdidas = [n for n in a if n not in b and n not in sem_lugar]
    if perdidas:
        raise ValueError(f"areas sem lugar no mapa novo: {perdidas}")
    for n, o in a.items():
        if n in b:
            d[o + 0x34:o + 0x40] = novo[b[n] + 0x34:b[n] + 0x40]
        else:
            struct.pack_into("<II", d, o + 0x38, *sem_lugar[n])
    return bytes(d)


def defeitos(antigo, agora):
    """[o que esta errado] no mapa instalado, contra o de antes do mod"""
    a, b = areas(antigo), areas(agora)
    if list(a) != list(b) or len(antigo) != len(agora):
        return ["as areas ou as ligacoes nao sao as do mapa de antes"]
    mo, = struct.unpack_from("<I", agora, 0x0C)
    w, h = struct.unpack_from("<II", agora, mo + 8)
    fora = []
    for n, o in b.items():
        x, y = struct.unpack_from("<II", agora, o + 0x38)
        if not (0 < x < w and 0 < y < h):
            fora.append(f"{n} fora do mapa ({x},{y} em {w}x{h})")
        if antigo[o + 0x40:o + AREA] != agora[o + 0x40:o + AREA] or antigo[o + 0x30:o + 0x34] != agora[o + 0x30:o + 0x34]:
            fora.append(f"{n} com nome, ligacao ou marca diferente")
    lo, nl = struct.unpack_from("<II", agora, mo + 0x28)
    if antigo[lo:lo + LIGACAO * nl] != agora[lo:lo + LIGACAO * nl]:
        fora.append("a tabela de ligacoes mudou")
    return fora


def arquivo(pasta, relativo):
    """o caminho sem ligar para maiusculas no nome do arquivo; None se nao ha"""
    p = pasta / relativo
    return next((x for x in p.parent.iterdir() if x.name.lower() == p.name.lower()), None) if p.parent.is_dir() else None


def instalado(jogo):
    log = arquivo(jogo, "WeiDU.log")
    return bool(log) and any(x.upper().startswith(f"~{TP2.upper()}~") for x in log.read_text(errors="replace").splitlines())


def weidu(jogo, *args):
    p = subprocess.run(["./weidu", TP2, "--game", ".", "--noautoupdate", "--no-exit-pause", "--skip-at-view", "--use-lang", "pt_BR", "--language", "0", *args],
                       cwd=jogo, stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="replace", timeout=600)
    (jogo.parent / f"weidu-mapa-{jogo.name}.log").write_text(p.stdout + p.stderr)
    return p.returncode


def preparar(jogo):
    if not (jogo / TP2).exists():
        with zipfile.ZipFile(ZIP) as z:
            z.extractall(jogo, [n for n in z.namelist() if n.lower().startswith(MOD + "/")])
    # no Linux o mod procura o conversor com outra caixa e falha: a imagem vai convertida antes
    mbc = jogo / MOD / "language/english/mbc"
    if not (mbc / "worldmap_large.mos").exists():
        conv = jogo / MOD / "tools/tileconv/unix/x86_64/tileconv"
        conv.chmod(0o755)
        subprocess.run([str(conv), "-s", "-q", "4", "-o", str(mbc / "worldmap_large.mos"), str(mbc / "worldmap_large.mbc")], check=True, timeout=300)


def conferir(jogo):
    if not instalado(jogo):
        print("mapa grande nao instalado")
        return 2
    ruins = defeitos(arquivo(jogo, f"{MOD}/backup/0/worldmap.wmp").read_bytes(), arquivo(jogo, "override/worldmap.wmp").read_bytes())
    ruins += [f"falta override/{n}" for n in ("worldmap.mos", "bpbgtmap.bam") if not arquivo(jogo, f"override/{n}")]
    for r in ruins:
        print("DEFEITO:", r)
    print(f"mapa grande: {len(areas(arquivo(jogo, 'override/worldmap.wmp').read_bytes()))} areas, {len(ruins)} defeito(s)")
    return int(bool(ruins))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    g = ap.add_mutually_exclusive_group()
    for o in ("--aplicar", "--conferir", "--desfazer"):
        g.add_argument(o, action="store_true")
    a = ap.parse_args(argv)
    jogo = a.jogo.expanduser().resolve()
    if a.desfazer:
        return weidu(jogo, "--force-uninstall", "0") if instalado(jogo) else 0
    if a.aplicar:
        if not instalado(jogo):
            preparar(jogo)
            weidu(jogo, "--force-install", "0")
            if not instalado(jogo):
                print("o WeiDU nao instalou o mapa: ver weidu-mapa-*.log ao lado do jogo")
                return 1
        antigo, agora = arquivo(jogo, f"{MOD}/backup/0/worldmap.wmp"), arquivo(jogo, "override/worldmap.wmp")
        agora.write_bytes(juntar(antigo.read_bytes(), agora.read_bytes()))
    return conferir(jogo)


if __name__ == "__main__":
    sys.exit(main())
