import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import triar_criaturas as t

TPH = """COPY_EXISTING ~ANTES.cre~ ~override~
  WRITE_BYTE 0x52 1
//BLOCK IWD1 CREATURES
OUTER_SET percent = 40
COPY_EXISTING ~ACCALIA.cre~ ~override~
\tSET xp_val = 350 * percent / 100
\tWRITE_SHORT 0x26 54
COPY_EXISTING ~UM.cre~ ~override~
              ~DOIS.cre~ ~override~
\tWRITE_BYTE  0x52 17
"""


def test_valores_escritos_a_mao():
    e = t.escritos(TPH)
    assert e == {"ACCALIA": {0x14: 140, 0x26: 54}, "UM": {0x52: 17}, "DOIS": {0x52: 17}}   # ANTES fica fora: outro bloco


def test_arredondamento_da_experiencia():
    assert [t.arredonda(x) for x in (0, 4, 168, 512, 1234, 5678)] == [0, 6, 165, 510, 1200, 5600]


def test_quem_mudou_e_quem_so_passou():
    h = t.historia([("original", {"vida": 25, "CA": 5}), ("iwd1_eet", {"vida": 54, "CA": 5}), ("SCS", {"vida": 54, "CA": 5}), ("cdtweaks", {"vida": 60, "CA": 5})])
    assert h == {"vida": {"original": 25, "hoje": 60, "passos": [["iwd1_eet", 25, 54], ["cdtweaks", 54, 60]]}}


def test_componente_anterior_ao_iwd1_eet_nao_conta(tmp_path):
    for m, n in (("ub", 1), ("iwd1_eet", 1), ("scs", 5)):
        (tmp_path / m / "backup" / str(n)).mkdir(parents=True)
        (tmp_path / m / f"{m}.tp2").write_text(f"BACKUP ~{m}/backup~\n")
        (tmp_path / m / "backup" / str(n) / "orc.CRE").write_bytes(b"x")
    (tmp_path / "WeiDU.log").write_text("~UB/UB.TP2~ #0 #1 // ub\n~IWD1_EET/IWD1_EET.TP2~ #0 #1 // iwd\n~SCS/SCS.TP2~ #0 #5 // IA: 35\n")
    c = t.componentes(tmp_path)
    assert [(q, list(p)) for q, p in c] == [("scs #5 IA: 35", ["ORC"])]


def test_item_renomeado_nao_e_diferenca():
    iwd = {"RING95", "IMMUNE1", "IDOL"}
    assert [t.item(x, iwd) for x in ("IDRING95", "IDIMMUN1", "IDOL", "S1-8", "IDNOVO")] == ["RING95", "IMMUNE1", "IDOL", "S1-8", "IDNOVO"]


def test_ficha_le_vida_maxima_e_arma_na_mao():
    b = bytearray(0x2D4 + 100 + 20)
    struct.pack_into("<HH", b, 0x24, 3, 30)
    struct.pack_into("<3I", b, 0x2B8, 0x2D4, 0x2D4 + 100, 1)
    struct.pack_into("<40h", b, 0x2D4, *([-1] * 40))
    struct.pack_into("<h", b, 0x2D4 + 0x12, 0)
    b[0x2D4 + 100:0x2D4 + 104] = b"S1-8"
    f = t.ficha(bytes(b))
    assert f["vida"] == 30 and f["armas"] == ["S1-8"] and f["outros itens"] == []


def test_renomeado_por_haver_homonimo_no_bg():
    tph = "COPY ~iwd1_eet/creatures/QUINN.cre~ ~override/IDQUINN.cre~\nCOPY ~iwd1_eet/creatures/ORRICK.cre~ ~override~\nCOPY ~iwd1_eet/creatures/VERA.cre~ ~override/vera.cre~\n"
    assert t.renomeados(tph) == {"QUINN": "IDQUINN"}
