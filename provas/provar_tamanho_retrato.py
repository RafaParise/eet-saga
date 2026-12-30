#!/usr/bin/env python3
"""provar_tamanho_retrato.py - P373 da EET: qual arquivo de retrato (S, M ou L) o jogo desenha em cada tela? (parise-linux, 30/12/2026)

Troca numa COPIA de prova os retratos de dois da equipe por cor lisa: S vermelho, M verde, L azul. O primeiro (OGBERSER) fica com a ficha como e (campo pequeno = M);
o segundo (OCTOTEMI) ganha o S no campo pequeno. Joga os dois pelo provar_equipe.py da EET (fotos: jogo, ficha, inventario) e conta as cores de cada foto. No fim devolve tudo.
Com --mapa a cor de cada ponto diz de onde ele veio (vermelho = quanto da largura, verde = quanto da altura): mostra o pedaco do retrato que a barra desenha e se ela espreme.
Com --novos ou --estreita entram os retratos de verdade (retratos_da_equipe.py) nos dois, os dois com o S no campo pequeno, para olhar as fotos: --novos = o S esticado na barra de hoje;
--estreita = o S sem esticar e a caixa da barra na proporcao do arquivo (o ui.menu da copia muda e volta).
Uso: python3 provar_tamanho_retrato.py COPIA DESTINO [--mapa | --novos | --estreita]     (a copia tem de ser sua e estar parada)
Saida 0 = mediu os dois e devolveu a copia; 2 = nao mediu
"""
import re
import shutil
import struct
import subprocess
import sys
from pathlib import Path

from PIL import Image

import retratos_da_equipe as r
from retratos_da_equipe import TAMANHOS, bmp

EET = Path.home() / "Projetos-locais/Enhanced Edition Trilogy (EET)/ferramentas/provar_equipe.py"
CORES = {"S": (255, 0, 0), "M": (0, 255, 0), "L": (0, 0, 255)}
QUEM = {"OGBERSER": "BERSE", "OCTOTEMI": "TOTEM"}


BARRA = (770, 527, 815, 576)  # o primeiro retrato da barra na foto de 1280x720, medido pela prova das cores


def graduada(t):
    w, h = TAMANHOS[t]
    im = Image.new("RGB", (w, h))
    im.putdata([(round(255 * x / (w - 1)), round(255 * y / (h - 1)), 0) for y in range(h) for x in range(w)])
    return im


def mapa(foto):
    """{canto da caixa: (% da largura, % da altura) do retrato que aparece ali}; pontos longe das letras de vida e dos icones"""
    im = Image.open(foto).convert("RGB")
    e, c, d, b = BARRA
    pontos = {"esquerda meio": (e + 1, (c + b) // 2), "direita meio": (d - 2, (c + b) // 2), "meio": ((e + d) // 2, (c + b) // 2), "alto direita": (d - 2, c + 1), "baixo meio": ((e + d) // 2, b - 2), "baixo direita": (d - 2, b - 2)}
    return {n: tuple(round(v / 2.55) for v in im.getpixel(p)[:2]) for n, p in pontos.items()}


def cores(foto):
    """{S, M, L: (pontos, caixa)} dos pontos de cor quase pura"""
    im = Image.open(foto).convert("RGB")
    out = {}
    for t, c in CORES.items():
        k = c.index(255)
        faixas = [b.point(lambda v, dentro=i == k: 255 * (v > 200 if dentro else v < 60)) for i, b in enumerate(im.split())]
        m = Image.merge("RGB", faixas).convert("L").point(lambda v: 255 * (v > 250))
        if caixa := m.getbbox():
            out[t] = (m.histogram()[255], caixa)
    return out


def estreitar(menu):
    """(ui.menu com a caixa de cada retrato da barra na proporcao do arquivo, sem sair do centro; quantas mudou)"""
    def troca(m):
        x, y, w, h = map(int, m.group(2).split())
        n = round(h * TAMANHOS["S"][0] / TAMANHOS["S"][1])
        return f"{m.group(1)}{x + (w - n) // 2} {y} {n} {h}{m.group(3)}"
    return re.subn(r"(\n\tbutton\s*\{[^{}]*?\barea )(\d+ \d+ \d+ \d+)([^{}]*?\n\s*portrait [0-5]\s*\n)", troca, menu)


def main():
    modo = next((a for a in sys.argv if a in ("--mapa", "--novos", "--estreita")), "")
    ver, reais = modo == "--mapa", modo in ("--novos", "--estreita")
    if modo:
        sys.argv.remove(modo)
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    jogo, destino = (Path(x).expanduser().resolve() for x in sys.argv[1:])
    if not jogo.name.startswith("_prova-") or (jogo / "override/M_UVREF.lua").exists():
        print("so numa copia _prova-*, e sem outra prova nela")
        return 2
    arqs = {p.name.lower(): p for d in ("override", "characters") for p in (jogo / d).iterdir()}
    muda = {arqs[f"{b}{t}.bmp".lower()]: bmp(graduada(t) if ver else Image.new("RGB", TAMANHOS[t], CORES[t])) for b in QUEM.values() for t in CORES}
    if modo == "--estreita":
        r.MOSTRA["S"] = TAMANHOS["S"]
        menu, n = estreitar(arqs["ui.menu"].read_bytes().decode("latin-1"))
        if n not in (6, 8):  # 8 com os dois convidados
            print(f"a barra tem {n} retratos no ui.menu, esperava 6 ou 8")
            return 2
        muda[arqs["ui.menu"]] = menu.encode("latin-1")
    if reais:
        muda.update({arqs[f"{b}{t}.bmp".lower()]: bmp(r.desenhar(r.abrir(b, r.ORIGINAIS), r.ROSTOS[b], t)) for b in QUEM.values() for t in CORES})
    for nome, base in QUEM.items() if reais else [("OCTOTEMI", "TOTEM")]:
        ficha = arqs[f"{nome.lower()}.chr"]
        d = bytearray(ficha.read_bytes())
        o, = struct.unpack_from("<I", d, 0x28)
        d[o + 0x34:o + 0x3C] = f"{base}S".encode().ljust(8, b"\0")
        muda[ficha] = bytes(d)
    destino.mkdir(parents=True, exist_ok=True)
    guarda = destino / "guarda"
    guarda.mkdir()
    for p in muda:
        shutil.copy2(p, guarda / p.name)
    try:
        for p, b in muda.items():
            p.write_bytes(b)
        subprocess.run([sys.executable, str(EET), str(jogo), str(destino / "fotos"), *QUEM], cwd=EET.parent.parent, timeout=1500)
    finally:
        for p in muda:
            shutil.copy2(guarda / p.name, p)
    fotos = sorted((destino / "fotos").rglob("*.png"))
    for p in fotos:
        print(p.relative_to(destino / "fotos"), Image.open(p).size, "" if reais else mapa(p) if ver else cores(p))
    return 0 if len(fotos) >= 2 * 3 else 2


if __name__ == "__main__":
    sys.exit(main())
