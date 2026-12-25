#!/usr/bin/env python3
"""transcrever_vozes.py - legenda em ingles das falas de jogador do Icewind Dale 2 (P10), transcrita NESTE PC: nada sai dele.

O IWD2 nao traz o texto dessas falas. Converte os sons (Icewind Dale 2/Sounds) para ~/Jogos/_vozes-iwd2/wav e transcreve com o whisper-cli.
Saida: ~/Jogos/_vozes-iwd2/legendas.json {"Male_Bard_1__07": "texto"} (fora do git). Retoma de onde parou.
Uso: python3 ferramentas/transcrever_vozes.py [--modelo ARQ] [--limite N] [--so-novas]   (--so-novas: so as que o vozes_iwd2.py usa; as outras tem texto oficial)
"""
import argparse
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SONS = RAIZ / "Icewind Dale 2/Sounds"
PASTA = Path.home() / "Jogos/_vozes-iwd2"
MODELO = Path.home() / "Projetos/ferramentas/llama/modelos/ggml-medium.en-q5_0.bin"
WHISPER = "/home/linuxbrew/.linuxbrew/bin/whisper-cli"


def converter(f):
    o = PASTA / "wav" / f"{f.parent.name}__{f.stem[-2:]}.wav"
    if not o.exists():
        d = f.read_bytes()
        acm = d[:4] == b"WAVC"  # ACM atras de um cabecalho de 28 bytes
        t = o.with_suffix(".tmp")
        subprocess.run(["ffmpeg", "-v", "quiet", "-y", "-threads", "1", *(["-f", "acm"] if acm else []), "-i", "pipe:0", "-ac", "1", "-ar", "16000", "-af", "apad=pad_dur=0.4", "-f", "wav", str(t)],
                       input=d[28:] if acm else d, check=True)
        t.rename(o)
    return o


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--modelo", type=Path, default=MODELO)
    ap.add_argument("--limite", type=int)
    ap.add_argument("--so-novas", action="store_true")
    a = ap.parse_args(argv)
    (PASTA / "wav").mkdir(parents=True, exist_ok=True)
    fs = sorted(f for f in SONS.rglob("*") if f.suffix.lower() == ".wav")
    with ThreadPoolExecutor(4) as e:
        wavs = list(e.map(converter, fs))
    if a.so_novas:
        from vozes_iwd2 import planejar
        usa = {f[3] for p in planejar(SONS, json.loads((PASTA / "pares.json").read_text(encoding="utf-8"))) for f in p[2]}
        wavs = [w for w in wavs if w.stem in usa]
    arq = PASTA / "legendas.json"
    leg = json.loads(arq.read_text(encoding="utf-8")) if arq.is_file() else {}
    faltam = [w for w in wavs if w.stem not in leg][:a.limite]
    print(f"{len(wavs)} sons, {len(faltam)} por transcrever", flush=True)
    for i in range(0, len(faltam), 40):
        lote = faltam[i:i + 40]
        # -ac 512: ~10 s de contexto, bastante para falas curtas e bem mais rapido
        subprocess.run([WHISPER, "-m", str(a.modelo), "-l", "en", "-t", "6", "-ac", "512", "-nt", "-np", "-otxt", *map(str, lote)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        for w in lote:
            t = Path(str(w) + ".txt")
            leg[w.stem] = " ".join(t.read_text(encoding="utf-8", errors="replace").split())
            t.unlink()
        n = arq.with_suffix(".tmp")
        n.write_text(json.dumps(leg, ensure_ascii=False, indent=0), encoding="utf-8")
        n.replace(arq)
        print(f"{i + len(lote)}/{len(faltam)}", flush=True)
    print("fim")
    return 0


if __name__ == "__main__":
    sys.exit(main())
