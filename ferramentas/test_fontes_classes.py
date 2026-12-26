import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fontes_classes as f  # noqa: E402

TAB = "2DA V1.0\n****\n 1 2 3\nA1 AP_NOVO **** GA_VELHO\n"


def test_so_reprova_o_que_nao_tem_fonte():
    saga = {"clabx": f.poderes(TAB)}
    assert saga["clabx"] == {"AP_NOVO": [1], "GA_VELHO": [3]}
    orig = {"IWD1": {"clabx": {"GA_VELHO": [2]}, "claby": {"AP_DELE": [1]}}}
    assert [x[1] for x in f.sem_fonte(saga, orig, {})] == ["AP_NOVO"]
    assert not f.sem_fonte(saga, orig, {"AP_NOVO": {"livro": "SRD"}})
    assert not f.sem_fonte(saga, orig, {"AP_NOVO": {"igual": ["IWD1", "AP_DELE"]}})
    assert f.sem_fonte({"clabx": {"AP_NOVO": [2]}}, orig, {"AP_NOVO": {"igual": ["IWD1", "AP_DELE"]}})  # nivel diferente
    assert f.sem_fonte(saga, orig, {"AP_NOVO": {"o_que": "x"}})  # linha vazia nao vale
    assert not f.sem_fonte({"kitnovo": {"AP_DELE": [1]}}, orig, {}, {"kitnovo": "claby"})  # o kit herda da classe
    assert f.sem_fonte({"kitnovo": {"AP_DELE": [2]}}, orig, {}, {"kitnovo": "claby"})
