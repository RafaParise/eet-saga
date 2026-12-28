import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_bastarda2m as m  # noqa: E402


def test_julgar():
    certo = {"recebeu": [("a", False)], "duas": [("b", True)], "uma": [("a", True)], "outra": [("b", True)]}
    assert m.julgar(certo, "a", "b") == []
    assert m.julgar({**certo, "duas": [("a", True), ("b", True)]}, "a", "b")  # duplicou
    assert m.julgar({**certo, "uma": [("a", False)]}, "a", "b")  # voltou sem identificar
    assert m.julgar({**certo, "outra": [("a", True)]}, "a", "b")  # so funcionou uma vez


def test_fases():
    fs = m.fases("a", "b")
    assert sum("SaveGame" in x for _, x in fs) == 4 and sum("UseItemSlotAbility" in x for _, x in fs) == 3
