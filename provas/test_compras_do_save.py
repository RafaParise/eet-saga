import collections
import struct
from pathlib import Path

import compras_do_save as c


def test_novos_so_conta_o_que_aumentou():
    assert c.novos(collections.Counter(A=2, B=1), collections.Counter(A=5, B=1, C=1)) == {"A": 3, "C": 1}


def test_ordem_e_numerica():
    assert sorted(map(Path, ["10a Luta", "0 - Inicio", "9a Luta"]), key=c.ordem) == [Path("0 - Inicio"), Path("9a Luta"), Path("10a Luta")]


def test_loja_lista_os_itens():
    b = bytearray(0x9C)
    struct.pack_into("<II", b, 0x34, 0x9C, 2)
    assert c.vende(bytes(b) + b"boot01".ljust(28, b"\0") + b"wand10".ljust(28, b"\0")) == {"BOOT01", "WAND10"}


def test_pasta_com_dois_saves_usa_o_mais_adiantado_no_relogio_do_jogo(tmp_path):
    for n, h in (("a", 900), ("b", 5)):
        (tmp_path / n).mkdir()
        (tmp_path / n / "baldur.gam").write_bytes(struct.pack("<8sI", b"GAMEV2.0", h))
    assert c.mais_novo(tmp_path).parent.name == "a" and c.mais_novo(tmp_path / "x") is None
