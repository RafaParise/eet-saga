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


def test_o_nome_que_ficou_herda_a_fonte_do_que_saiu():
    from fontes_classes import com_o_nome_que_ficou
    f = {"GA_UVBM10": {"livro": "a"}, "GA_UVRN15": {"livro": "b"}, "GA_SPDM108": {"livro": "c"}}
    assert com_o_nome_que_ficou(f, {"uvbm10": "uvrn15", "spdm108": "spin106", "uvsemfonte": "uvxx01"}) == f | {"GA_SPIN106": {"livro": "c"}}


def test_sem_fonte_olha_os_nomes_que_o_enxuga_juntou():
    from fontes_classes import sem_fonte
    saga, orig = {"clabmo02": {"GA_SPIN106": [7]}}, {"BG2": {"clabmo02": {"GA_SPDM108": [7]}}}
    assert sem_fonte(saga, orig, {}) == [("clabmo02", "GA_SPIN106", [7], "sem fonte")]
    assert sem_fonte(saga, orig, {}, velhos={"SPIN106": ["SPDM108"]}) == []
