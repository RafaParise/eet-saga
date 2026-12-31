#!/usr/bin/env python3
"""gerar_biografias.py [--conferir] - P360 a P367 e P383: leva os textos de docs/biografias (que o Rafael leu) para mods/univo_eet/biografias/NOME.bio, de onde o componente 2690 os instala (31/12/2026)

Por que: o 2690 lia o characters/NOME.bio do jogo, que ainda era o de 23/12, e o conferidor comparava o jogo com ele mesmo: a leva 18 ia sair com as biografias e os sobrenomes velhos, e com tudo em 0.
Sem docs/biografias/LIDAS.txt nada e escrito. Saida 0 = iguais; 1 = diferentes (com --conferir) ou sem a leitura dele.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import equipe_padrao as q  # noqa: E402

FICHAS = "OBBLADE OCTOTEMI ODSHADOW OEPRIEST OFSORCER OGBERSER".split()
MOD = Path(__file__).resolve().parent.parent / "mods/univo_eet/biografias"


def certos():
    """{ficha: bytes do .bio}, no desenho dos arquivos dele"""
    if not (q.NOVAS / "LIDAS.txt").exists():
        raise SystemExit("falta docs/biografias/LIDAS.txt: o Rafael ainda nao leu")
    return {n: q.biografia(q.NOVAS / f"{n}.chr") for n in FICHAS}


def main(argv):
    ruins = []
    for n, b in certos().items():
        p = MOD / f"{n}.bio"
        if not p.exists() or p.read_bytes() != b:
            ruins.append(n)
            if "--conferir" not in argv:
                MOD.mkdir(exist_ok=True)
                p.write_bytes(b)
    print("diferentes:" if "--conferir" in argv else "escritos:", *ruins or ["nenhum"])
    return int("--conferir" in argv and bool(ruins))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
