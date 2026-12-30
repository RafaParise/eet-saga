#!/usr/bin/env python3
"""encolher_fotos.py PASTA... [--fora PASTA...] [--aplicar] [--mais-velho MIN]: regrava os PNG no lugar com compressao maxima, sem perder um pixel. Univo-core, 29/12/2026

Por que existe: as fotos das provas (~/Jogos/_fotos-provas) saem do jogo quase sem compressao, 2,6 MB cada; em 29/12 foram 10 GB numa noite
e o disco chegou a 5 GB livres no meio de uma leva. Mesmo nome, mesmo modo (RGBA continua RGBA) e mesma data; a foto nova e aberta de volta e
comparada com a antiga antes da troca. Pula a foto que mudou ha menos de MIN minutos (padrao 10) e a que nao encolhe 5%.
Sem --aplicar mede numa amostra de 20 e diz o ganho esperado. Saida 0 = tudo certo; 1 = alguma foto nao abriu ou nao bateu (fica como estava).
"""
import argparse, os, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image


def encolhe(f, aplicar=True):
    """(antes, depois, erro); sem aplicar, so mede"""
    f = Path(f); novo = f.with_name(f".{f.name}.encolhe")
    try:
        st = f.stat()
        with Image.open(f) as i:
            if i.format != "PNG" or getattr(i, "n_frames", 1) > 1:
                return st.st_size, st.st_size, None
            i.load(); modo, tam, dados = i.mode, i.size, i.tobytes()
            extra = {k: i.info[k] for k in ("transparency", "gamma", "dpi", "icc_profile") if k in i.info}
            i.save(novo, format="PNG", compress_level=9, **{k: v for k, v in extra.items() if k != "gamma"})
        with Image.open(novo) as j:
            j.load()
            if (j.mode, j.size) != (modo, tam) or j.tobytes() != dados:
                return st.st_size, st.st_size, f"{f}: a copia nao bateu"
        n = novo.stat().st_size
        if n > st.st_size * 0.95:
            return st.st_size, st.st_size, None
        if aplicar:
            if f.stat().st_mtime_ns != st.st_mtime_ns:
                return st.st_size, st.st_size, None  # regravada enquanto isso
            os.chmod(novo, st.st_mode & 0o777); os.utime(novo, ns=(st.st_atime_ns, st.st_mtime_ns)); os.replace(novo, f)
        return st.st_size, n, None
    except Exception as e:
        return 0, 0, f"{f}: {e}"
    finally:
        novo.unlink(missing_ok=True)


def lista(pastas, minutos, fora=()):
    fora = [Path(x).resolve() for x in fora]
    corte = time.time() - minutos * 60
    return sorted((f for p in pastas for f in Path(p).rglob("*.png") if f.is_file() and not f.is_symlink() and not any(f.resolve().is_relative_to(x) for x in fora) and f.stat().st_mtime < corte and f.stat().st_size > 200_000),
                  key=lambda f: -f.stat().st_size)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pastas", nargs="+", type=Path); ap.add_argument("--aplicar", action="store_true")
    ap.add_argument("--fora", nargs="*", type=Path, default=[], help="pastas que ficam como estao (prova em curso)")
    ap.add_argument("--mais-velho", type=float, default=10); ap.add_argument("--processos", type=int, default=3)
    a = ap.parse_args(); os.nice(10)
    fs = lista(a.pastas, a.mais_velho, a.fora); total = sum(f.stat().st_size for f in fs)
    print(f"{len(fs)} fotos, {total/1e9:.2f} GB", flush=True)
    alvo = fs if a.aplicar else fs[::max(1, len(fs) // 20)][:20]
    antes = depois = 0; erros = []
    with ProcessPoolExecutor(a.processos) as ex:
        for k, (x, y, e) in enumerate(ex.map(encolhe, alvo, [a.aplicar] * len(alvo), chunksize=4), 1):
            antes += x; depois += y
            if e: erros.append(e); print("ERRO", e, flush=True)
            if k % 500 == 0: print(f"{k} de {len(alvo)}: {(antes-depois)/1e9:.2f} GB a menos", flush=True)
    if a.aplicar: print(f"feito: {(antes-depois)/1e9:.2f} GB a menos, {len(erros)} erro(s)")
    elif antes: print(f"simulacao em {len(alvo)}: {1-depois/antes:.0%} a menos, uns {total*(1-depois/antes)/1e9:.1f} GB")
    return bool(erros)


if __name__ == "__main__":
    sys.exit(main())
