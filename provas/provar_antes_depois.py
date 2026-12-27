#!/usr/bin/env python3
"""provar_antes_depois.py - P134, numa COPIA: cada raca com o corpo original do jogo e com o corpo novo, no mesmo lugar e com os mesmos itens (pc-linux, 27/12/2026)

Usa o provar_corpos.py da EET com casos proprios: oN = corpos de fabrica (continuam no jogo), nN = os novos, na mesma ordem.
Uso: ~/.cache/eet-vaga.sh python3 provar_antes_depois.py COPIA DESTINO --base SAVE --equipe SAVE [--so-folha]
Saida 0 = as fotos sairam; a qualidade, so olhando DESTINO/antes-depois.png (parado e em luta, de cima para baixo: antes, depois).
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
import provar_corpos as c  # noqa: E402

PARES = {  # nome: (corpo de fabrica, corpo novo, cor da pele)
    "1": [("orc", 0xE800, 0x61C0, c.VERDE), ("goblin", 0xE400, 0x61C2, c.VERDE), ("ogro", 0x9000, 0x61C4, c.OGRO), ("hobgoblin", 0x8100, 0x61C6, c.OGRO), ("kobold", 0x8200, 0x61C8, c.PELO)],
    "2": [("gnoll", 0x8000, 0x61CA, c.PELO), ("bugbear", 0xE267, 0x61CC, c.PELO), ("meio-ogro", 0x7000, 0x61CE, c.OGRO), ("ogro mago", 0x2200, 0x61D0, c.AZUL), ("meio-orc (BG1)", 0x5631, 0x6105, c.VERDE)],
}


def casos():
    return {f"{q}{n}": [(z[0], z[1 + k], 1, c.FERRO, z[3]) for z in g] for n, g in PARES.items() for k, q in enumerate("on")}


def comparar(destino):
    corte, W, H = (430, 170, 890, 470), 920, 600
    o = Image.new("RGB", (W * 4, H * 2))
    for i, n in enumerate(PARES):
        for k, q in enumerate("on"):
            for m, foto in enumerate(("parado", "luta2")):
                x, y = W * (2 * i + m), H * k
                o.paste(Image.open(destino / f"{q}{n}" / f"{foto}.png").convert("RGB").crop(corte).resize((W, H), 0), (x, y))
                ImageDraw.Draw(o).text((x + 8, y + 8), ("ANTES: " if k == 0 else "DEPOIS: ") + ", ".join(z[0] for z in PARES[n]), fill="yellow")
    o.save(destino / "antes-depois.png")
    print(destino / "antes-depois.png")


if __name__ == "__main__":
    if len(sys.argv) < 3 or "-h" in sys.argv:
        sys.exit(print(__doc__) or 2)
    c.CASOS, c.JUNTOS = casos(), 1
    s = c.main([*sys.argv[1:], "--sem-inventario", "--casos", ",".join(c.CASOS)])
    comparar(Path(sys.argv[2]))
    sys.exit(s)
