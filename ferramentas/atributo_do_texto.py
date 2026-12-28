#!/usr/bin/env python3
"""atributo_do_texto.py JOGO [--todos] - o atributo que a descricao do item diz e o que o motor exige sao o mesmo? So le (28/12/2026).

Le "Requer: N Forca" (e os outros cinco atributos) do texto identificado, ou do comum quando ele falta, em TODOS os itens. Reprova so o que chega ao jogador,
pela decisao do decidir_itens.py (~10 s a mais); --todos mostra tambem os internos, de criatura. Saida 0 = nenhum; 1 = algum.
"""
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from auditar_itens_texto import ATR  # noqa: E402
from gerar_objetos import textos  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

NOMES = "|".join(ATR)


def pedidos(texto):
    """[(atributo, numero)] do trecho Requer:, nas duas ordens em que os mods escrevem"""
    if "Requer:" not in texto:
        return []
    t = re.split(r"\n\s*\n", texto.split("Requer:", 1)[1])[0]
    return [(a or d, int(n or m)) for n, a, d, m in re.findall(rf"(?:(\d+)\s+({NOMES})\b)|(?:({NOMES})[: ]+(\d+))", t)]


def diferentes(b, texto):
    return [(a, n, b[ATR[a]]) for a, n in pedidos(texto) if b[ATR[a]] != n]


def main(argv=None):
    a = argv if argv is not None else sys.argv[1:]
    if not a or a[0].startswith("-"):
        print(__doc__)
        return 2
    l, le = Leitor(a[0]), textos(a[0])
    ruim = []
    for n in l.nomes("itm"):
        b = l.ler(n, "itm")
        if b and len(b) >= 0x72:
            i, c = struct.unpack_from("<I", b, 0x54)[0], struct.unpack_from("<I", b, 0x50)[0]
            ruim += [(n, *x) for x in diferentes(b, le(i if i < 2**31 else c if c < 2**31 else -1))]
    if "--todos" not in a and ruim:
        import decidir_itens as d  # noqa: PLC0415
        fora = internos(d, a[0])
        ruim = [x for x in ruim if x[0].lower() not in fora]
    print(f"{len(ruim)} item(ns) com atributo diferente do texto", *(f"  {n}: {at} diz {q}, pede {t}" for n, at, q, t in ruim), sep="\n")
    return int(bool(ruim))


def internos(d, jogo):
    import tempfile  # noqa: PLC0415
    import contextlib  # noqa: PLC0415
    import io  # noqa: PLC0415
    with tempfile.NamedTemporaryFile(suffix=".tsv") as t, contextlib.redirect_stdout(io.StringIO()):
        d.main([jogo, "--lista", t.name])
        texto = Path(t.name).read_text(encoding="utf-8")
    # ha nome de item com quebra de linha (wwering): do comeco da linha ate a decisao
    return {m[1].lower() for m in re.finditer(r"^(\S+)\t[^\t]*\t(?:INTERNO|MOTIVO)\t", texto, re.M)}


if __name__ == "__main__":
    sys.exit(main())
