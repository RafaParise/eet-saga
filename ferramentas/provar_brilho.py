#!/usr/bin/env python3
"""provar_brilho.py - P343, em partida, numa COPIA: o elemento por cima do brilho da escola, em foto.

Poe na override (e tira no fim) o desenho de brilho_elemental.py, o projetil dele e duas magias de prova: uvbri0, igual a original, e uvbri1, com o efeito 140 na conjuracao; as duas demoram 9 para dar tempo de fotografar.
O heroi lanca uma e depois a outra; saem fotos de cada uma e uma folha com os recortes (em cima sem o elemento, embaixo com ele).
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_brilho.py COPIA DESTINO [magia] [escola] [elemento]     (padrao spwi304 ev fg)
"""
import re
import struct
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from devolve import devolve, lembra  # noqa: E402
import brilho_elemental as b  # noqa: E402
import prova_rapida as p  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

E = p.r.eval_
DEMORA, FOTOS = 9, 6


def com_efeito(d, projetil, demora):
    """a magia com mais um efeito de conjuracao (os que ela ja tem ficam): 140 no conjurador, pelo tempo de conjurar, em tiques.
    O numero e o do projectl.ids SEM somar 1, ao contrario do IESDP: o motor soma (CGameEffectCastingGlow::ApplyEffect; com +1 nada aparece, visto em 29/12)"""
    d = bytearray(d)
    o, n, f, ini, q = struct.unpack_from("<IHIHH", d, 0x64)
    if ini:
        raise ValueError("efeito de conjuracao fora do comeco da tabela: o motor ignora o indice 0x6E e le do 0")
    novo = struct.pack("<HBBIIBBIBB8sIIIII", 140, 1, 0, projetil, 0, 10, 0, demora * 10 + 4, 100, 0, b"", 0, 0, 0, 0, 0)
    d[f + 48 * q:f + 48 * q] = novo
    struct.pack_into("<H", d, 0x70, q + 1)
    for h in range(n):
        i = o + 40 * h + 0x20
        struct.pack_into("<H", d, i, struct.unpack_from("<H", d, i)[0] + 1)
    return bytes(d)


def demorada(d, demora):
    """a magia com esse tempo de conjurar e sem fazer mais nada"""
    d = bytearray(d)
    o, n = struct.unpack_from("<IH", d, 0x64)
    for h in range(n):
        struct.pack_into("<H", d, o + 40 * h + 0x12, demora)
        struct.pack_into("<H", d, o + 40 * h + 0x1E, 0)  # sem efeito nenhum no alvo: a Bola de Fogo em si mesmo matava o heroi e a prova nao acabava
        struct.pack_into("<H", d, o + 40 * h + 0x26, 1)
    return bytes(d)


def arquivos(l, magia, escola, elemento):
    ids = l.ler("projectl", "ids").decode("latin-1")
    livre = max(int(m, 0) for m in re.findall(r"(?m)^\s*(0x[0-9A-Fa-f]+|\d+)\s+\S", ids)) + 1
    nome = f"uvcg{escola}{elemento}"
    pro = bytearray(l.ler(b.ESCOLAS[escola], "pro"))
    pro[0x104:0x10C] = nome.encode().ljust(8, b"\0")
    lenta = demorada(l.ler(magia, "spl"), DEMORA)
    return {f"{nome}.bam": b.fazer(l, escola, elemento)[0], f"{nome}.pro": bytes(pro), "projectl.ids": (ids.rstrip() + f"\r\n{livre} {nome.upper()}\r\n").encode("latin-1"),
            "uvbri0.spl": lenta, "uvbri1.spl": com_efeito(lenta, livre, DEMORA)}


def main():
    copia, destino = Path(sys.argv[1]), Path(sys.argv[2])
    magia, escola, elemento = (sys.argv[3:] + ["spwi304", "ev", "fg"][len(sys.argv) - 3:])[:3]
    if not copia.name.startswith("_prova-"):
        sys.exit("so numa copia _prova-*")
    novos = arquivos(Leitor(copia), magia, escola, elemento)
    antes = {n: next((q for q in (copia / "override").glob("*") if q.name.lower() == n), None) for n in novos}
    guarda = {n: (q, lembra(q)) for n, q in antes.items() if q}
    fases = [(1500, "")] + [(9000, E(f'ActionOverride(Player1,ForceSpellRES("uvbri{i}",Myself))')) for i in (0, 1)] + [(500, "")]
    passos = ""
    for i in (0, 1):
        passos += f" log:UVREF.fase.{i + 2}[.] espera:0.5 " + " ".join(f"foto:b{i}-{k} espera:0.2" for k in range(FOTOS))
    try:
        for n, d in novos.items():
            (guarda[n][0] if n in guarda else copia / "override" / n).write_bytes(d)
        saida = p.rodar(copia, destino, {"brilho": fases}, {"brilho": passos.strip()})
    finally:
        for n in novos:
            if n in guarda:
                devolve(*guarda[n])
            else:
                (copia / "override" / n).unlink(missing_ok=True)
    print(*saida["brilho"][-8:], sep="\n")
    fotos = sorted(destino.rglob("b[01]-*.png"))
    W = Image.new("RGB", (FOTOS * 300, 600))
    for q in fotos:
        i, k = map(int, re.match(r"b(\d)-(\d)", q.name).groups())
        im = Image.open(q).convert("RGB")
        x, y = im.width // 2, im.height // 2
        W.paste(im.crop((x - 75, y - 95, x + 75, y + 55)).resize((300, 300)), (k * 300, i * 300))
    W.save(destino / "folha.png")
    print(len(fotos), "fotos;", destino / "folha.png")
    return int(len(fotos) != 2 * FOTOS)


if __name__ == "__main__":
    sys.exit(main())
