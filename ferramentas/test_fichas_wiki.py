import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fichas_wiki as W  # noqa: E402

TXT = """{{infobox companion
|gender = Male
|race = [[Half-elf|Half-elf]]
|class = Fighter / Cleric
|kit = None
|strength = 18/<br />93
|alignment = {{alignment|lawful_good = no|true_neutral = yes}}
}} resto"""
G = {"gender": "MALE", "race": "HALF_ELF", "class": "CLERIC_FIGHTER", "kit": "", "alignment": "NEUTRAL", "strength": 18}


def test_le_a_caixa():
    v = W.dados(W.caixas(TXT)[0])
    assert v["race"] == "Half-elf" and v["alignment"] == ["true_neutral"] and v["strength"] == "18/ 93"


def test_igual_e_diferente():
    v = [W.dados(W.caixas(TXT)[0])]
    assert W.divergencias(G, v) == []
    assert [d[0] for d in W.divergencias({**G, "strength": 17, "alignment": "LAWFUL_GOOD", "kit": "BERSERKER", "race": "HUMAN"}, v)] == ["race", "kit", "alignment", "strength"]


def test_kit():
    assert W.kit_wiki("MAGESCHOOL_NECROMANCER") == "necromancer"
    assert W.kit_wiki("FERALAN") == "archer"
