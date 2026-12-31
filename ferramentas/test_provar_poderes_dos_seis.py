"""O save guarda a vida sem o bonus de Constituicao: a prova tem de somar antes de julgar."""
import provar_poderes_dos_seis as q

TABELA = "2DA V1.0\n0\n    OTHER WARRIOR MIN_ROLL\n18  2  4  1\n19  2  5  1\n"


def test_guerreira_viva_com_um():
    assert q.vida_na_tela({"vida": -4, "con": 19, "classe": 2, "nivel": 1}, TABELA) == 1


def test_monge_morta():
    assert q.vida_na_tela({"vida": -2, "con": 18, "classe": 11, "nivel": 1}, TABELA) == 0


def test_o_que_cada_um_tem_em_cada_nivel():
    assert [len(q.esperado(i, 2)) for i in range(1, 7)] == [1, 1, 2, 1, 2, 2] and all(len(q.esperado(i, 3)) == 2 for i in range(1, 7))
