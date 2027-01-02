"""O save guarda a vida sem o bonus de Constituicao: a prova tem de somar antes de julgar."""
import provar_poderes_dos_seis as q

TABELA = "2DA V1.0\n0\n    OTHER WARRIOR MIN_ROLL\n18  2  4  1\n19  2  5  1\n"


def test_guerreira_viva_com_um():
    assert q.vida_na_tela({"vida": -4, "con": 19, "classe": 2, "nivel": 1}, TABELA) == 1


def test_monge_morta():
    assert q.vida_na_tela({"vida": -2, "con": 18, "classe": 11, "nivel": 1}, TABELA) == 0


def test_o_que_cada_um_tem_em_cada_nivel():
    assert [len(q.esperado(i, 2)) for i in range(1, 7)] == [1, 1, 2, 1, 2, 2] and all(len(q.esperado(i, 3)) == 2 for i in range(1, 7))


def test_o_golpe_do_gatilho_bate_uma_vez_so():
    """o 232 volta a cada rodada: sem o 206 contra si, o segundo golpe de 500 matava a Bodil depois da protecao. Ele vai por ultimo, senao barra os outros efeitos da mesma magia"""
    efs = q.TESTE["UVTDEP"]
    assert efs[-1][0] == 206 and efs[-1][5] == "UVTDEP" and [e[0] for e in efs].count(206) == 1
    assert efs[-1][4] > 60 and q.magia(efs).count(b"UVTDEP\0\0") == 1


def _bodil(estado, vida, *efs):
    nada = {"efs": [], "vida": 400, "estado": 0, "con": 19, "classe": 2, "nivel": 3, "sabe": [], "pronto": [], "spec": 0}
    eq = [dict(nada) for _ in range(6)]
    eq[q.L] = nada | {"vida": -6, "estado": 0x800, "classe": 11, "con": 18}
    eq[q.B] = nada | {"vida": vida, "estado": estado, "efs": list(efs)}
    vazio = {"equipe": [dict(nada) for _ in range(6)], "area": {}}
    return [ok for ok, txt in q.julgar([vazio] * 4 + [{"equipe": eq, "area": {}}], "", "Ogro", TABELA) if txt.startswith("Levanta ou Morre")]


def test_bodil_morta_e_erro_e_nao_falta_de_prova():
    chegou, dia = (91, 0, 0, "", "UVTDEP", ""), (206, -1, 0, "UVS6V", "UVS6V", "")
    assert _bodil(0, -14, chegou, dia) == [True]
    assert _bodil(0x800, -15) == [False]  # a morte apaga as marcas
    assert _bodil(0, 90) == [None]        # o golpe nem chegou
