"""Confere cada .bif listado no chitin.key de cada jogo da pasta: existe, tamanho igual ao registrado e cabeçalho BIFF/BIFC.
Só lê. Uso: python3 ferramentas/conferir_bif.py PASTA   (PASTA = a que tem uma subpasta por jogo, cada uma com chitin.key)
Sai 1 se algum .bif tem problema. Testes: ferramentas/test_conferir_bif.py (chitin.key falso, sem arquivo do jogo).
Achado de 19/12/2026 (474 .bif conferidos): 7 patch*.bif MAIORES que o registrado vêm da instalação, não da cópia [Provável]."""
import struct
import sys
from pathlib import Path

CABECALHOS = (b"BIFF", b"BIFC", b"BIF ")


def conferir_jogo(jogo, key):
    """(ok, total, com_problema) de um jogo; imprime cada .bif com problema."""
    d = key.read_bytes()
    if d[:8] != b"KEY V1  " or len(d) < 24:
        print("  RUIM ", jogo.name, "chitin.key sem a assinatura KEY V1")
        return 0, 0, 1
    nbif, _, obif, _ = struct.unpack_from("<IIII", d, 8)
    arquivos = {p.relative_to(jogo).as_posix().lower(): p for p in jogo.rglob("*") if p.is_file()}
    ok = ruins = 0
    for i in range(nbif):
        tam, onome, lnome, _ = struct.unpack_from("<IIHH", d, obif + 12 * i)
        nome = d[onome:onome + lnome].rstrip(b"\0").decode("latin-1").replace("\\", "/").lstrip("/").lower()
        p = arquivos.get(nome)
        if p is None:
            print("  FALTA", jogo.name, nome)
            ruins += 1
            continue
        with p.open("rb") as f:
            cab = f.read(4)
        if p.stat().st_size != tam or cab not in CABECALHOS:
            print("  RUIM ", jogo.name, nome, p.stat().st_size, tam, cab)
            ruins += 1
        else:
            ok += 1
    return ok, nbif, ruins


def conferir(raiz):
    """{nome do jogo: (ok, total, com_problema)} para cada subpasta com chitin.key."""
    resultado = {}
    for key in sorted(Path(raiz).glob("*/chitin.key")):
        ok, total, ruins = conferir_jogo(key.parent, key)
        print(f"{key.parent.name}: {ok} de {total} .bif ok, {ruins} com problema")
        resultado[key.parent.name] = (ok, total, ruins)
    return resultado


def principal(argv):
    if len(argv) != 1:
        print(__doc__)
        return 2
    return 1 if any(r for _, _, r in conferir(argv[0]).values()) else 0


if __name__ == "__main__":
    sys.exit(principal(sys.argv[1:]))
