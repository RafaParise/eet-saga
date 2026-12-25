#!/usr/bin/env python3
"""ponteiro_x.py - poe na foto a seta do mouse que o jogo entregou ao servidor grafico (25/12/2026, P106).
A foto do gamescope nunca traz a seta. Aqui ela vem do proprio X (XFixes): e a imagem que o jogador ve, no lugar dela.
Uso, na mesma tela do jogo (DISPLAY): python3 ponteiro_x.py FOTO.png     troca a foto pela foto com a seta e grava FOTO.seta.png so com ela
Saida 0 = posta; 1 = o X nao tem seta visivel; 2 = uso errado. Quem chama e o passo ponteiro:NOME do foto_jogo.py."""
import ctypes as C
import sys
from pathlib import Path


class Seta(C.Structure):
    _fields_ = [("x", C.c_short), ("y", C.c_short), ("largura", C.c_ushort), ("altura", C.c_ushort), ("px", C.c_ushort), ("py", C.c_ushort),
                ("serie", C.c_ulong), ("pontos", C.POINTER(C.c_ulong)), ("atomo", C.c_ulong), ("nome", C.c_char_p)]


def ler():
    """(largura, altura, x do canto, y do canto, [pontos ARGB]) da seta que esta na tela agora"""
    x11, fixes = C.CDLL("libX11.so.6"), C.CDLL("libXfixes.so.3")
    x11.XOpenDisplay.restype = C.c_void_p
    fixes.XFixesGetCursorImage.restype = C.POINTER(Seta)
    fixes.XFixesGetCursorImage.argtypes = [C.c_void_p]
    tela = x11.XOpenDisplay(None)
    if not tela:
        return None
    p = fixes.XFixesGetCursorImage(tela)
    if not p:
        return None
    s = p.contents
    return s.largura, s.altura, s.x - s.px, s.y - s.py, [s.pontos[i] & 0xFFFFFFFF for i in range(s.largura * s.altura)]


def imagem(largura, altura, pontos):
    """a seta em RGBA; o X guarda a cor ja multiplicada pela transparencia"""
    from PIL import Image
    im = Image.new("RGBA", (largura, altura))
    im.putdata([(0, 0, 0, 0) if not (a := v >> 24) else tuple(min(255, (v >> d & 255) * 255 // a) for d in (16, 8, 0)) + (a,) for v in pontos])
    return im


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1 or not Path(argv[0]).is_file():
        print(__doc__)
        return 2
    from PIL import Image
    s = ler()
    if not s or not any(v >> 24 for v in s[4]):
        print("sem seta visivel")
        return 1
    seta = imagem(s[0], s[1], s[4])
    seta.save(Path(argv[0]).with_suffix(".seta.png"))
    foto = Image.open(argv[0]).convert("RGBA")
    foto.alpha_composite(seta, (max(0, s[2]), max(0, s[3])), (max(0, -s[2]), max(0, -s[3])))
    foto.convert("RGB").save(argv[0])
    print(f"seta {s[0]}x{s[1]} em {s[2]},{s[3]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
