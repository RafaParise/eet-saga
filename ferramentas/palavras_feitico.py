#!/usr/bin/env python3
"""palavras_feitico.py - P220: o que se ouve em cada som de conjuracao, transcrito NESTE PC por dois modelos, sem dica nenhuma (teste cego).

Pacotes: "dele" = os 105 sons de 2004 (JOGO/override, P16); "jogo" = os que o jogo trazia (JOGO/.vozes-antes). Som repetido (mesmo SHA-256) transcreve-se uma vez.
O ffmpeg nao le o ACM do pacote de 2004: usa o acmtool (github.com/markokr/libacm) em ~/Jogos/_vozes-feitico/bin.
Uso: python3 ferramentas/palavras_feitico.py JOGO [--fios 4]     saida: ~/Jogos/_vozes-feitico/ouvido.json {pacote: {som: {modelo: texto}}} (fora do git); retoma de onde parou
"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

PASTA = Path.home() / "Jogos/_vozes-feitico"
MODELOS = Path.home() / "Projetos/ferramentas/llama/modelos"
WHISPER = "/home/linuxbrew/.linuxbrew/bin/whisper-cli"
# (nome, arquivo, lingua): o medio so sabe ingles; o grande ouve como latim
OUVIDOS = [("medio", "ggml-medium.en-q5_0.bin", "en"), ("grande", "ggml-large-v3-turbo-q5_0.bin", "la")]
SOM = re.compile(r"(cha_[fms][mp]|cas_)\w+\.wav$", re.I)


def limpo(texto):
    """so as palavras: sem marca de ruido entre colchetes ou parenteses, sem pontuacao"""
    return " ".join(re.findall(r"[^\W\d_]+", re.sub(r"\[[^\]]*\]|\([^)]*\)|\*[^*]*\*", " ", texto).lower()))


def sons(jogo):
    """{pacote: {nome: arquivo}}"""
    return {p: {f.stem.upper(): f for f in sorted((jogo / d).iterdir()) if SOM.match(f.name)} for p, d in (("dele", "override"), ("jogo", ".vozes-antes"))}


def converter(f, saida):
    d = f.read_bytes()
    if d[:4] == b"WAVC":
        t, w = saida.with_suffix(".acm"), saida.with_suffix(".22.wav")
        t.write_bytes(d[28:])
        subprocess.run([PASTA / "bin/acmtool", "-d", "-q", "-m", "-o", w, t], check=True, stdout=subprocess.DEVNULL)
        t.unlink()
    else:
        w = f
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", w, "-ac", "1", "-ar", "16000", "-af", "apad=pad_dur=0.5", saida], check=True)
    if w != f:
        w.unlink()


def ouvir(modelo, lingua, wavs, fios):
    subprocess.run(["nice", "-n", "15", WHISPER, "-t", str(fios), "-m", MODELOS / modelo, "-l", lingua, "-nt", "-np", "-otxt", *wavs], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return {w: Path(f"{w}.txt").read_text(encoding="utf-8").strip() for w in wavs}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--fios", type=int, default=4)
    a = ap.parse_args(argv)
    (PASTA / "cego").mkdir(parents=True, exist_ok=True)
    cache_arq = PASTA / "cego.json"
    cache = json.loads(cache_arq.read_text(encoding="utf-8")) if cache_arq.exists() else {}
    todos = {p: {n: (hashlib.sha256(f.read_bytes()).hexdigest()[:16], f) for n, f in x.items()} for p, x in sons(a.jogo).items()}
    unicos = {h: f for x in todos.values() for h, f in x.values()}
    for h, f in unicos.items():
        if not (w := PASTA / "cego" / f"{h}.wav").exists():
            converter(f, w)
    for nome, modelo, lingua in OUVIDOS:
        if not (MODELOS / modelo).exists():
            print(f"falta o modelo {modelo}: passo pulado", file=sys.stderr)
            continue
        fila = [h for h in unicos if nome not in cache.get(h, {})]
        for i in range(0, len(fila), 12):
            for w, t in ouvir(modelo, lingua, [PASTA / "cego" / f"{h}.wav" for h in fila[i:i + 12]], a.fios).items():
                cache.setdefault(w.stem, {})[nome] = t
            cache_arq.write_text(json.dumps(cache, ensure_ascii=False, indent=1), encoding="utf-8")
    saida = {p: {n: {**cache.get(h, {}), "som": h} for n, (h, _) in x.items()} for p, x in todos.items()}
    (PASTA / "ouvido.json").write_text(json.dumps(saida, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{sum(map(len, todos.values()))} sons, {len(unicos)} diferentes")
    return 0 if all(len(cache.get(h, {})) == len(OUVIDOS) for h in unicos) else 1


if __name__ == "__main__":
    sys.exit(main())
