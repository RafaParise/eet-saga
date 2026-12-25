#!/usr/bin/env python3
"""listar_bolsas.py JOGO [--md ARQ] - P197: toda bolsa do jogo (item da categoria 36, com a loja de mesmo nome): tipo, capacidade, o que guarda e quantos itens ja traz. So le.

Saida 0 = toda bolsa tem a loja dela; 1 = bolsa sem loja (nao abre).
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
from chave_jogo import K  # noqa: E402

ITM, STO, BOLSA = 0x3ED, 0x3F6, 36


def ler_loja(s):
    """{tipo, capacidade, dentro, guarda} de um STO"""
    onde, n = struct.unpack_from("<II", s, 0x2C)
    return {"tipo": struct.unpack_from("<I", s, 8)[0], "capacidade": struct.unpack_from("<H", s, 0x22)[0], "dentro": struct.unpack_from("<I", s, 0x38)[0],
            "guarda": sorted(struct.unpack_from(f"<{n}I", s, onde))}


def bolsas(jogo):
    k, solto = K(jogo), {p.name.upper(): p for p in (Path(jogo) / "override").iterdir()}

    def le(nome, tipo, ext):
        if p := solto.get(f"{nome}.{ext}"):
            return p.read_bytes()
        return k.ler(nome, tipo) if (nome, tipo) in k.r else None
    nomes = {n for n, t in k.r if t == ITM} | {n[:-4] for n in solto if n.endswith(".ITM")}
    out = {}
    for n in sorted(nomes):
        b = le(n, ITM, "ITM")
        if b and len(b) >= 0x72 and struct.unpack_from("<H", b, 0x1C)[0] == BOLSA:
            s = le(n, STO, "STO")
            out[n] = ler_loja(s) if s else None
    return out


def main(argv=None):
    a = argv or sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    b = bolsas(a[0])
    linhas = [f"| {n} | " + (f"{x['capacidade']} | {x['dentro']} | {', '.join(map(str, x['guarda']))} |" if x else "SEM LOJA | | |") for n, x in b.items()]
    texto = "\n".join([f"# Bolsas do jogo ({len(b)})\n", "| Item | Capacidade | Já traz | Categorias que guarda |", "|---|---|---|---|", *linhas])
    print(texto)
    if "--md" in a:
        Path(a[a.index("--md") + 1]).write_text(texto + "\n", encoding="utf-8")
    return int(None in b.values())


if __name__ == "__main__":
    sys.exit(main())
