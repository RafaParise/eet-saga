import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kits_saga as q  # noqa: E402

KL = [["0", "RESERVE"], ["1", "BERSERKER"], ["2", "Blackguard"], ["3", "PL_HELM"]]


def lista(*ks):
    t = "2DA V1.0\n*\n KIT\n" + "\n".join(f"{i} {k}" for i, k in enumerate(ks))
    return {f"k_f_{r}": t for r in q.RACAS}


def test_tudo_na_tabela_e_na_criacao():
    assert q.faltas({"BG1": ["RESERVE", "BERSERKER", "BLACKGUARD"], "IWD2": ["PL_HELM"]}, KL, lista(1, 2, 3)) == []


def test_kit_fora_da_tabela():
    assert q.faltas({"BG2": ["KENSAI"]}, KL, lista(1, 2, 3)) == [("KENSAI", ["BG2"], "fora da KITLIST")]


def test_kit_fora_da_criacao_mesmo_que_so_a_saga_o_tenha():
    assert [x[0] for x in q.faltas({"BG1": ["BERSERKER"]}, KL, lista(1, 2))] == ["PL_HELM"]


def test_uma_raca_sem_o_kit_aparece():
    ls = lista(1, 2, 3)
    ls["k_f_d"] = "2DA V1.0\n*\n KIT\n0 1\n1 2"
    assert q.faltas({}, KL, ls) == [("PL_HELM", ["so na saga"], "fora da criacao: d")]


def test_nomes_do_iwd2():
    assert q.kits_iwd2("a\nb\nc\nCLERIC_GODMASK 0\nWIZARD_ABJURER 1\nWIZARD_EVOKER 1\n") == ["OHMASK", "ABJURER", "INVOKER"]


def test_kit_pessoal_do_montaron_fica_fora_da_criacao_sem_ser_falta():
    assert q.faltas({}, [["1", "BERSERKER"], ["2", "UVMONT"]], lista(1)) == []
