import struct
import sys
from pathlib import Path

for p in (Path.home() / "Projetos-locais/Enhanced Edition Trilogy (EET)/ferramentas", Path(__file__).resolve().parent):
    sys.path.insert(0, str(p))
import auditar_itens_texto as t


def item():
    b = bytearray(0x72 + 0x38)
    struct.pack_into("<H", b, 0x1C, 20)
    struct.pack_into("<IH", b, 0x64, 0x72, 1)
    struct.pack_into("<H", b, 0x26, 19)
    for o, v, vizinho in ((0x2A, 9, 2), (0x2C, 18, 0x80), (0x2E, 13, 2), (0x30, 16, 0x5E)):  # como em WANDTRP, NPCHAN, HARP e NPSW04
        b[o], b[o + 1] = v, vizinho
    struct.pack_into("<H", b, 0x32, 17)
    struct.pack_into("<I", b, 0x4C, 300)
    return bytes(b)


def test_atributo_de_um_byte_nao_leva_o_campo_vizinho():
    d = t.dado(item())
    assert [d[n] for n in ("Força", "Inteligência", "Destreza", "Sabedoria", "Constituição", "Carisma")] == [19, 9, 18, 13, 16, 17]
    assert d["Peso"] == 300


def test_dano_da_arma_de_disparo():
    """26/12: "Dano: +2 (projétil)" não era lido, e nenhum arco, besta ou funda foi conferido."""
    assert t.texto("Dano: +2 (projétil)")["Dano"] == (0, 0, 2)
    assert t.texto("Dano: 1d6+2 (projétil)")["Dano"] == (1, 6, 2)
    assert "Dano" not in t.texto("Dano: +2 contra trolls")  # condição: não é o golpe comum
    assert "Dano" not in t.texto("Dano: +1d6 de fogo")
