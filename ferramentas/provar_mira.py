#!/usr/bin/env python3
"""provar_mira.py - P158: mira uma magia de area numa COPIA (_prova-*) e fotografa o circulo da area e o MEDE contra o raio do projetil.

  python3 ferramentas/provar_mira.py COPIA DESTINO [--magias SPWI304,SPWI628,SPWI712] [--passos "..."]
A partida e a de um mago pronto, com a magia memorizada trocada (so na copia temporaria do save). Uma partida por magia, 3 juntas (~40 s).
Sem --passos: abre o livro, escolhe a magia, leva o mouse a dois pontos da estrada e fotografa `mira` (e `pulso1` a `pulso7`) e `mira2`.
O desenho pulsa: ~5 unidades para fora do raio e de volta em ~1,3 s (medido em 27/12); vale o MENOR dos oito quadros.
O motor so desenha o circulo com o cursor de "pode lancar aqui" (RenderAOE exige o estado 0x14): em parede ou mato fechado ele some.
Saida 0 = todo circulo com o raio da explosao (folga de 3); cone e linha so se fotografam (olhar).
"""
import argparse
import re
import shutil
import struct
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

import prova_rapida as p  # noqa: E402
from chave_jogo import K  # noqa: E402

SAVE = Path.home() / "Jogos/_fotos-provas/iwd2ui-apar-manto7/save/000000007-(prova)-Prologue Start"
PRO = 0x3FD
MIRA_X = 760
ZOOM = 720 / 768  # 1280x720; conferido em 25/12 pela posicao do personagem no save contra a da tela
PASSOS = "espera:2 clique:485,556 espera:1 clique:190,556 espera:1 aponta:760,410 espera:1 foto:mira " + "".join(f"foto:pulso{i} " for i in range(1, 8)) + "aponta:905,290 espera:1 foto:mira2"  # botao de feiticos e o 1o da lista, na interface do IWD2 em 1280x720


def raio(jogo, magia):
    """[(nivel minimo, projetil, raio do gatilho, raio da explosao, graus do cone)] de cada habilidade; raio None = projetil sem area"""
    k = K(jogo)
    k.EXT = {**K.EXT, PRO: "pro"}
    nomes = {}
    for m in re.finditer(r"(?m)^\s*(0x[0-9A-Fa-f]+|\d+)\s+(\S+)", k.pega("PROJECTL", 0x3F0).decode("latin1")):
        nomes.setdefault(int(m[1], 0), m[2])
    s = k.pega(magia, 0x3EE)
    o, n = struct.unpack_from("<IH", s, 0x64)
    saida = []
    for i in range(n):
        nivel, proj = (struct.unpack_from("<H", s, o + i * 40 + d)[0] for d in (0x10, 0x26))
        nome = nomes.get(proj - 1, "?")
        try:
            d = k.pega(nome, PRO)
        except KeyError:
            d = None
        saida.append((nivel, nome, *((*struct.unpack_from("<HH", d, 0x204), struct.unpack_from("<H", d, 0x224)[0]) if d and struct.unpack_from("<H", d, 8)[0] == 3 else (None, None, 0))))
    return saida


def medir(pasta):
    """o menor raio dos quadros da mesma mira (o desenho pulsa para fora); None = nada desenhado em algum"""
    raios = [medir_quadro(pasta, q.stem) for q in (pasta / "mira.png", *sorted(pasta.glob("pulso*.png")))]
    return None if None in raios else min(raios)


def medir_quadro(pasta, quadro):
    """raio em unidades do jogo: do ponto mirado ate a borda esquerda da area, que esta no quadro e nao em `mira2`; None = nada desenhado"""
    a, b = (np.asarray(Image.open(pasta / f"{n}.png").convert("RGB")).astype(int)[:515] for n in (quadro, "mira2"))
    d = a - b
    cor = np.zeros(d.shape[:2], bool)
    for i in range(3):
        cor |= d[..., i] - np.maximum(d[..., (i + 1) % 3], d[..., (i + 2) % 3]) > 60
    xs = np.nonzero(cor)[1]
    return (MIRA_X - int(xs.min())) / ZOOM if len(xs) > 200 else None


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--magias", default="SPWI304,SPWI628,SPWI712")
    ap.add_argument("--passos", default=PASSOS)
    a = ap.parse_args(argv)
    magias = a.magias.upper().split(",")
    for m in magias:
        for x in dict.fromkeys(y[1:] for y in raio(a.copia, m)):
            print("%s projetil %s gatilho %s explosao %s cone %s" % (m, *x))
    ruim = 0
    with tempfile.TemporaryDirectory(prefix="uvmira-", dir=Path.home() / ".cache") as t:
        bases = {}
        for m in magias:
            bases[m] = Path(t) / m / SAVE.name
            shutil.copytree(SAVE, bases[m])
            g = bases[m] / "BALDUR.gam"
            antes, velha = g.read_bytes(), b"SPWI123\0"
            if velha not in antes:
                sys.exit("o save do mago mudou: sem a SPWI123 memorizada")
            g.write_bytes(antes.replace(velha, m.encode().ljust(8, b"\0")))
        for m, linhas in p.rodar(a.copia, a.destino, {m: [(500, "uvLog('pronto')")] for m in magias}, {m: a.passos for m in magias}, bases).items():
            erros = [x for x in linhas if x.startswith("ERRO")]
            ruim |= bool(erros) or not linhas
            print(f"== {m}", *erros, sep="\n")
            if a.passos == PASSOS and not erros:
                quer, tem = raio(a.copia, m)[0][3], medir(a.destino / m)
                cone = raio(a.copia, m)[0][4]
                certo = tem is not None and (cone or (quer and abs(tem - quer) <= 3))
                print("desenhado:", tem and round(tem), "| projetil:", quer, "| CONE, olhar a foto" if cone else "| certo" if certo else "| ERRADO")
                ruim |= not certo
    return int(ruim)


if __name__ == "__main__":
    sys.exit(main())
