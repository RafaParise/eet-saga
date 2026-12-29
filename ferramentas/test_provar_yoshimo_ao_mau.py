import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_yoshimo_ao_mau as y  # noqa: E402


def test_juiz():
    c = ["MISCBU"]
    assert y.julgar(c, ["U!SBOOK2", "U!SWAKIZ"])[0] == 0
    assert y.julgar(c, [])[0] == 1 and y.julgar(c, ["U!SWAKIZ"])[0] == 1 and y.julgar(c, ["U!SBOOK2", "U!SBOOK2", "U!SWAKIZ"])[0] == 1
    assert y.julgar(c, c)[0] == y.julgar([], [])[0] == y.julgar(None, [])[0] == 2


def test_cada_caso_escolhe_um_ramo_so():
    a, b = (str(y.fases(c)) for c in y.CASOS)
    assert "Que prova mais" in a and "julga r" not in a and "julga r" in b and "Que prova mais" not in b
