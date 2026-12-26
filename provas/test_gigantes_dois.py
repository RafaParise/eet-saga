"""O efeito 219 do motor vale sempre 2: o mod das sub-racas nao pode prometer 4 (provado em jogo por provar_inimigos_raca.py, 25/12/2026)."""
import re
import struct
from pathlib import Path

import gerar_base_subracas as g

MOD = Path(__file__).resolve().parent / "univo_subracas"


def test_o_arquivo_escreve_dois():
    linhas = re.findall(r"^\s*219 .* (\d+)$", (MOD / "lib/base.tpa").read_text(), re.M)
    assert linhas == ["2", "2"]  # anao dourado e duergar


def test_o_texto_diz_dois():
    for f in ("base", "setup"):
        assert re.findall(r"\+(\d+) na Classe de Armadura contra gigantes", (MOD / f"tra/{f}.tra").read_text(encoding="utf-8")) == ["2", "2"]


def test_gerar_de_novo_nao_devolve_o_quatro():
    b = bytearray(0x72 + 0x28 + 48)
    struct.pack_into("<IHI", b, 0x64, 0x72, 1, 0x9A)
    struct.pack_into("<HH", b, 0x72 + 0x1E, 1, 0)
    struct.pack_into("<HBBiIBBIBB", b, 0x9A, 219, 2, 1, 5, 3, 9, 0, 0, 100, 0)
    struct.pack_into("<I", b, 0x9A + 0x1C + 16, 4)
    assert g.tabela(bytes(b), lambda op, p1, p2: p2) == ["219 1 5 3 9 0 - 2"]
