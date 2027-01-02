"""python3 -m pytest -q test_save_na_versao_2.py"""
import save_na_versao_2 as s

A = [b"", b"a espada do rei de ontem", b"outra fala comprida aqui", b"curto"]


def test_texto_acrescentado_e_corrigido_passa():
    assert s.textos(A, A + [b"novo"]) == ([], 0)
    assert s.textos(A, [b"", b"a espada do rei de hoje!", *A[2:]]) == ([], 1)


def test_texto_que_andou_reprova():
    r, _ = s.textos(A, [b"", b"uma fala nova no meio", *A[1:]])
    assert len(r) == 2 and "texto 1 foi para o 2" in r[0]


def test_texto_a_menos_reprova():
    assert s.textos(A, A[:3])[0]


def test_ids_le_hexa_decimal_e_apelido():
    assert s.ids("IDS V1.0\n0x10 UM\n16 OUTRO\n3 TRES") == {16: {"UM", "OUTRO"}, 3: {"TRES"}}


def test_numero_trocado_ou_sumido_reprova():
    a = {1: {"UM"}, 2: {"DOIS"}}
    assert s.numeros("x", a, {1: {"UM", "APELIDO"}, 2: {"DOIS"}, 3: {"TRES"}}) == []
    assert len(s.numeros("x", a, {1: {"OUTRO"}})) == 2


K = "2DA V1.0\n*\n ROWNAME KITIDS\n0 RESERVE *\n1 BERSERKER 0x4001\n"


def test_kit_no_fim_passa_e_no_meio_reprova():
    a = s.tabela(K)[1]
    assert s.linhas("k", a, s.tabela(K + "2 NOVO 0x4002\n")[1], ("ROWNAME", "KITIDS")) == []
    assert s.linhas("k", a, s.tabela(K.replace("BERSERKER", "NOVO"))[1], ("ROWNAME",)) == ["k 1: ROWNAME BERSERKER -> NOVO"]
    assert s.linhas("k", a, {}, ()) == ["k: a linha 0 sumiu", "k: a linha 1 sumiu"]


def test_sumido_so_conta_o_que_o_save_cita():
    a = {"x.itm": 1, "y.lua": 1, "z.cre": 1, "w.spl": 1}
    assert s.sumidos(a, {"z.cre": 1}, {"w.spl"}) == ["x.itm"]
