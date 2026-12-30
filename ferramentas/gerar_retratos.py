#!/usr/bin/env python3
"""gerar_retratos.py - P99: desenha retratos novos NESTE computador (stable-diffusion.cpp no video integrado); nada sai para a internet (24/12/2026).

Le uma lista (docs/retratos-amostra.json): nome, pedido em ingles, retrato que a pessoa divide hoje; por item, se quiser, semente, estilo (troca o ESTILO) e fora (soma ao FORA). O retrato do jogo so entra na folha de comparacao, nunca no gerador.
Uso: python3 ferramentas/gerar_retratos.py LISTA.json DESTINO [--jogo COPIA] [--semente N] [--so-folha]
  --jogo: poe o retrato atual ao lado do novo na folha.png. Retoma: o que ja existe em DESTINO nao e refeito.
Gerador e modelos em ~/Jogos/_gerador-retratos (fora do git): sd-cli, DreamShaper 8 e a LoRA LCM.
Saida 0 = todos desenhados; 2 = falta o gerador ou algum falhou.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

from PIL import Image, ImageDraw

CASA = Path.home() / "Jogos/_gerador-retratos"
ESTILO = ("<lora:lcm:1>head and shoulders portrait, single character, {}, looking at viewer, oil painting, muted earthy colors, dramatic side light, "
          "late 1990s fantasy role playing game character portrait, painterly brush strokes, detailed face")
FORA = "photo, 3d render, anime, cartoon, text, watermark, signature, frame, border, two people, extra limbs, deformed eyes, blurry, nude"
LARG, ALT = 512, 768


def arquivo(nome):
    s = unicodedata.normalize("NFKD", nome).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def comando(item, destino, semente):
    return [str(CASA / "pacote/sd-cli"), "-m", str(CASA / "modelos/dreamshaper8.safetensors"), "--lora-model-dir", str(CASA / "modelos"),
            "-p", item.get("estilo", ESTILO).format(item["pedido"]), "-n", ", ".join(x for x in (FORA, item.get("fora")) if x), "--sampling-method", "lcm", "--steps", "8", "--cfg-scale", "1.8",
            "-W", str(LARG), "-H", str(ALT), "-s", str(item.get("semente", semente)), "--vae-tiling", "-o", str(destino)]


def antigo(jogo, nome):
    """o retrato grande que a pessoa usa hoje: solto no override ou dentro dos .bif"""
    from lojas_itens import Leitor  # noqa: PLC0415
    import io  # noqa: PLC0415
    b = Leitor(jogo).ler(nome, "bmp")
    return Image.open(io.BytesIO(b)).convert("RGB") if b else None


def folha(itens, destino, jogo):
    w, h = 210, 330
    im = Image.new("RGB", (len(itens) * (w + 10), (h + 20) * (2 if jogo else 1)), "black")
    for i, x in enumerate(itens):
        pares = [Image.open(destino / f"{arquivo(x['nome'])}.png")] + ([antigo(jogo, x["antigo"])] if jogo else [])
        for j, p in enumerate(pares):
            if p:
                im.paste(encaixar(p).resize((w, h), Image.LANCZOS), (i * (w + 10), j * (h + 20) + 15))
        ImageDraw.Draw(im).text((i * (w + 10) + 4, 2), f"{x['tipo']}: {x['nome']}".encode("ascii", "replace").decode(), fill="white")
    im.save(destino / "folha.png")


def encaixar(p):
    """corta para a proporcao do jogo (210x330), tirando dos lados ou de baixo"""
    w, h = p.size
    alvo = min(w, round(h * 210 / 330))
    x = (w - alvo) // 2
    return p.crop((x, 0, x + alvo, min(h, round(alvo * 330 / 210))))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("lista", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--jogo", type=Path)
    ap.add_argument("--semente", type=int, default=11)
    ap.add_argument("--so-folha", action="store_true")
    a = ap.parse_args(argv)
    itens = json.loads(a.lista.read_text(encoding="utf-8"))
    a.destino.mkdir(parents=True, exist_ok=True)
    if not a.so_folha and not (CASA / "modelos/pronto").is_file():
        print(f"falta o gerador ou o modelo em {CASA}")
        return 2
    for x in itens:
        d = a.destino / f"{arquivo(x['nome'])}.png"
        if d.is_file() or a.so_folha:
            continue
        r = subprocess.run(comando(x, d, a.semente), env={**os.environ, "LD_LIBRARY_PATH": str(CASA / "pacote")}, capture_output=True, text=True, errors="replace")
        if not d.is_file():
            print(f"{x['nome']}: falhou\n{(r.stdout + r.stderr)[-1500:]}")
            return 2
        print(f"{x['nome']}: {d}", flush=True)
    folha(itens, a.destino, a.jogo)
    print(a.destino / "folha.png")
    return 0


if __name__ == "__main__":
    sys.exit(main())
