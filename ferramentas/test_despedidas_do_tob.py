"""a conta da despedida no ToB (despedidas_do_tob.py), sem copia do jogo"""
import despedidas_do_tob as d

FICA = ("", "JoinParty()", None, 1)
ABRE = 'Global("KickedOut","LOCALS",0)'
CAP = 'GlobalLT("chapter","GLOBAL",19)'


def sai(saidas, cap=21, area="AR5500", mais=()):
    estados = {"x": [(ABRE, 1, saidas), *mais]}
    (_, v, c), = d.despedidas(estados.get, "x", cap, area)
    return v, c


def test_a_mazzy_do_bg2_prende_no_tob_e_solta_no_bg2():
    mazzy = [FICA, (CAP + ' Dead("Shadel")', "", ("x", 1), 1), (CAP + ' !Dead("Shadel")', "", ("x", 1), 1)]
    fim = [("", 1, [("", "EscapeArea()", None, -1)])]
    assert sai(mazzy, 21, mais=fim)[0] is False
    assert sai(mazzy, 15, mais=fim)[0] is True  # morto ou vivo, uma das duas vale


def test_resposta_que_depende_da_partida_diz_de_que():
    assert sai([FICA, ('Dead("Shadel")', "LeaveParty()", None, 1)]) == (None, {'Dead("Shadel")'})


def test_outro_lugar_outra_resposta():
    so_fora = [FICA, ('!AreaCheck("AR4500")', "LeaveParty()", None, 1)]
    assert sai(so_fora)[0] is True
    assert sai(so_fora, area="AR4500")[0] is False


def test_conversa_em_volta_sem_saida_prende():
    assert sai([FICA, ("", "", ("x", 1), 1)], mais=[("", 1, [("", "", ("x", 0), 1)])])[0] is False


def test_or_e_negacao():
    g = f'OR(2) {CAP} AreaCheck("AR5500")'
    assert d.vale(g, 21, "AR5500")[0] is True
    assert d.vale(g, 21, "AR4500")[0] is False
    assert d.vale(f"!{CAP}", 21, "AR5500")[0] is True
    assert d.vale(f'{CAP} Dead("a")', 21, "AR5500")[0] is False  # falso ganha do desconhecido


def test_os_de_sod_e_a_hexxat_guardam_ao_contrario():
    for g in ('GlobalGT("bd_joined","locals",0)', 'Global("OHH_hexxatjoined","LOCALS",1)'):
        estados = {"x": [(g, 1, [FICA]), (g.replace("GlobalGT", "Global").replace(",1)", ",0)"), 1, [FICA])]}
        assert [(i, v) for i, v, _ in d.despedidas(estados.get, "x", 21, "AR5500")] == [(0, False)]


def test_chamar_outra_pessoa_de_volta_nao_conta():
    assert d.VOLTA.search("JoinParty()")
    assert not d.VOLTA.search('ActionOverride("Khalid",JoinParty())')
