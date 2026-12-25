import struct
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import triar_itens as t


@pytest.mark.parametrize("args,quem", [
    ((1, 3, 1, 1, True, "IWD1"), "arquivo"),          # o mod mudou o arquivo; original, ingles e texto concordam
    ((4, 0, 4, 4, True, "BG2"), "duvida"),            # outro mod mexeu num item do BG: talvez de proposito
    ((10, 8, 10, None, True, "IWD2"), "duvida"),      # conversao de edicao
    ((4, 3, 3, 3, True, "BG1"), "texto"),
    ((15, 5, 5, 5, False, "IWD1"), "nenhum"),         # item de criatura nao manda no texto dos outros
    ((4, 3, 3, 3, True, "BG1", ("SHLD07",)), "duvida"),  # texto dividido com item de outro valor
    ((8, 5, 5, 8, True, "BG2"), "duvida"),            # original e ingles discordam: ninguem escolhe
    ((6, 4, None, 6, True), "duvida"),
])
def test_quem_errou(args, quem):
    assert t.julga(*args)[0] == quem


def test_exigencia_nao_e_efeito():
    assert "Força" not in t.valores("Habilidades Equipadas:\n- Força: 19\n\nPeso: 2")
    assert t.valores("Habilidades:\n- Força: 19\n\nRequer:\n  8 Força\n\nPeso: 2")["Força"] == 8
    assert t.valores(t.ptiza("Requires:\n 13 Strength\n\nWeight: 3")) == {"Força": 13, "Peso": 3}


def test_leitura_enganosa():
    b = bytearray(0x72 + 56 + 48)
    struct.pack_into("<IHI", b, 0x64, 0x72, 1, 0x72 + 56)
    struct.pack_into("<HH", b, 0x72 + 0x1E, 1, 0)
    struct.pack_into("<H", b, 0x72 + 56, 12)
    struct.pack_into("<i", b, 0x72 + 56 + 4, 3)
    struct.pack_into("<II", b, 0x72 + 56 + 0x1C, 1, 6)
    assert "efeito" in t.leitura_enganosa("Dano", (1, 6, 3), (0, 0, 0), "Dano: 1d6+3 (mágico)", bytes(b))
    assert t.leitura_enganosa("Dano", (1, 6, 4), (0, 0, 0), "Dano: 1d6+4 (mágico)", bytes(b)) is None
    assert "mais de um dano" in t.leitura_enganosa("Dano", (10, 4, 10), (1, 4, 3), "Dano: 10d4+10 de frio\nDano: 1d4+3 (perfuração)", bytes(b))
    assert "sinal" in t.leitura_enganosa("Acerto", 3, -3, "PACA0: -3", bytes(b))
    assert t.leitura_enganosa("Acerto", 3, -3, "PACA0: +3", bytes(b)) is None   # bonus no texto e penalidade no arquivo e defeito


@pytest.mark.parametrize("texto,campo,novo,certo", [
    ("PACA0: +2\nDano: 1d6+2 (mágico)\nPeso: 3", "Dano", (1, 6, 0), "Dano: 1d6 (mágico)"),
    ("Requer:\n\n 3 Força\n\nPeso: 15", "Força", 13, "13 Força"),
    ("PACA0: +2", "Acerto", 1, "PACA0: +1"),
])
def test_corrige_so_o_numero(texto, campo, novo, certo):
    assert t.corrige(texto, campo, novo)[1] == certo


def test_duas_linhas_iguais_nao_se_corrige():
    assert t.corrige("Peso: 1\nPeso: 2", "Peso", 3) is None


def test_saida_dentro_de_repositorio_e_recusada(tmp_path, capsys):
    (tmp_path / ".git").mkdir()
    assert t.main([str(tmp_path), str(tmp_path / "x/s.json")]) == 2 and "RECUSADO" in capsys.readouterr().out
