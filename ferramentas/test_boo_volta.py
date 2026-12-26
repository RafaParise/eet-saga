import boo_volta as b

SOME = 'SG("WWBooGone",4)\r\nLeaveParty()\r\nGivePartyAllEquipment()\r\nEscapeArea()'
VOLTA = 'ChangeAIScript("",DEFAULT)\nSetGlobal("KickedOut","LOCALS",1)\nSG("WWBooGone",4)\nLeaveParty()\nGivePartyAllEquipment()\nEscapeAreaMove("AR0406",1178,1386,S)'


def test_reprova_quem_some_e_aceita_quem_espera():
    assert "some para sempre" in b.julgar({"minscj": [SOME]})[0]
    assert b.julgar({"minscj": [VOLTA]}) == []


def test_ferido_nao_cita_a_variavel_e_conta():
    assert b.julgar({"minscj": ["GivePartyAllEquipment()\nEscapeArea()"]})


def test_acao_partida_dentro_de_outra():  # a 1a versao do 1440 fez isto com a Aerie
    t = VOLTA + '\nActionOverride("Aerie",SetInterrupt(TRUE)\nEscapeAreaMove("AR0406",1178,1386,S))'
    assert any("malformada" in x for x in b.julgar({"minscj": [t]}))


def test_saida_de_outra_missao_nao_e_daqui():
    assert b.julgar({"aeriej": ["LeaveParty()\nEscapeArea()"], "korganj": ["GivePartyAllEquipment()\nEscapeArea()"]}) == []


def test_protecao_antes_dos_outros_efeitos_reprova():  # visto em jogo em 26/12: o 206 em primeiro barra o item, a forca e o resto
    certo = [(321, "wwnoboo"), (321, "wwfboo"), (122, "misc84"), (206, "wwboo")]
    assert b.julgar_magia("wwboo", certo) == []
    assert "barra" in b.julgar_magia("wwboo", certo[-1:] + certo[:-1])[0]
    assert any("nao cria" in x for x in b.julgar_magia("wwboo", [(321, "wwnoboo"), (206, "wwboo")]))


def test_roteiro_sai_antes_de_largar_a_equipe():  # visto em jogo em 26/12: o DPLAYER2 abria "quer que permaneçamos no grupo?" no meio da despedida
    tarde = 'SG("WWBooGone",4)\r\nLeaveParty()\r\nGivePartyAllEquipment()\r\nChangeAIScript("",DEFAULT)\r\nSetGlobal("KickedOut","LOCALS",1)\r\nEscapeAreaMove("AR0406",1178,1386,S)'
    assert "roteiro que reabre" in b.julgar({"minscj": [tarde]})[0]
    outro = 'SG("WWBooGone",5)\nActionOverride("Minsc",ChangeAIScript("",DEFAULT))\nActionOverride("Minsc",LeaveParty())\nGivePartyAllEquipment()\nActionOverride("Minsc",SetGlobal("KickedOut","LOCALS",1))\nActionOverride("Minsc",EscapeAreaMove("AR0406",1178,1386,S))'
    assert b.julgar({"mazzyj": [outro]}) == []
    assert b.julgar({"mazzyj": [outro.replace('ActionOverride("Minsc",ChangeAIScript("",DEFAULT))\n', "")]})


def test_largar_a_equipe_duas_vezes_perde_a_fila():  # MINSCJ 366 (a terceira queixa): ficava parado, com as armas do grupo
    t = VOLTA.replace("\nLeaveParty()", '\nActionOverride("Minsc",LeaveParty())\nLeaveParty()')
    assert any("duas vezes" in x for x in b.julgar({"minscj": [t]}))


def test_quem_fala_manda_em_si_mesmo():  # MINSCJ 318 (a confissao): nem ele nem a Aerie largavam a equipe
    t = 'ActionOverride("Aerie",LeaveParty())\n' + VOLTA
    aerie = 'ActionOverride("Aerie",ChangeAIScript("",DEFAULT))\n'
    assert b.julgar({"minscj": [aerie + t]}) == []
    assert any("resto da fila" in x for x in b.julgar({"minscj": [aerie + t.replace("\nLeaveParty()", '\nActionOverride("Minsc",LeaveParty())')]}))
    assert any("resto da fila" in x for x in b.julgar({"minscj": [aerie + VOLTA + '\nActionOverride("Aerie",LeaveParty())']}))
