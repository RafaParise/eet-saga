import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import balanco_armas as b  # noqa: E402


def arma(p, dano, nome):
    return {"pericia": p, "enc": 1, "larga": True, "nome": nome, "golpes": [{"dano": dano}]}


def test_piso():
    ps = [p for p in b.PERICIAS if p not in b.MIRA]
    armas = {f"a{p}_{i}": arma(p, 3 if p == 101 else 8, f"n{p}{i}") for p in ps for i in range(5)}
    armas |= {f"forte{i}": arma(101, 9, f"maca {i}") for i in range(4)} | {"copia": arma(101, 9, "maca 0")}
    m = {"armas": armas, "alcance": {j: [] for j in b.JOGOS} | {"BG1": [n for n in armas if n[0] == "a"]}}
    [(jogo, corte, notas)] = b.piso(m)
    assert jogo == "BG1" and corte == 6.4 and [n for n, (x, _) in notas.items() if x < corte] == ["maca"]
    dep = b.piso(m, {"BG1": ["forte0", "forte1", "forte2", "forte3"]})[0][2]["maca"]
    assert dep == (7.8, 9)
    assert b.piso(m, {"BG1": ["forte0", "copia"]})[0][2]["maca"][1] == 6  # mesmo nome conta uma vez


def test_sorteio_e_loja_de_teste():
    """a arma do tesouro sorteado so entra com sorteio=True, linha dentro de linha tambem; a loja de depuracao nunca entrega nada"""
    import struct

    are = bytearray(0x200)
    are[:8] = b"AREAV1.0"
    struct.pack_into("<IH", are, 0x54, 0, 0)
    struct.pack_into("<HI", are, 0x76, 2, 0x150)
    are[0x94:0x9C] = b"BG2600\0\0"
    are[0x150:0x158], are[0x164:0x16C] = b"sorte1\0\0", b"certa\0\0\0"
    arq = {("bg2600", "are"): bytes(are), ("bg2600", "bcs"): b'"test"', ("rndtres", "2da"): b"2DA V1.0\n*\n  1 2\nsorte1 besta*2 sorte2\nsorte2 funda *\n"}

    class L:
        def nomes(self, e):
            return {"itm": ["certa", "besta", "funda", "demo"], "are": ["bg2600"], "sto": ["test"], "bcs": ["bg2600"]}.get(e, [])

        def ler(self, n, e):
            assert (n, e) != ("test", "sto")
            return arq.get((n, e), b"2DA V1.0\n*\n 1\n" if e == "2da" else b"")
    j = b.jogo_da_area("bg2600")
    assert b.alcance(L())[j]["itm"] == {"certa"}
    assert b.alcance(L(), True)[j]["itm"] == {"certa", "besta", "funda"}
