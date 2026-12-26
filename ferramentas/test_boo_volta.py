import boo_volta as b

SOME = 'SG("WWBooGone",4)\r\nLeaveParty()\r\nGivePartyAllEquipment()\r\nEscapeArea()'
VOLTA = 'SG("WWBooGone",4)\nLeaveParty()\nGivePartyAllEquipment()\nSetGlobal("KickedOut","LOCALS",1)\nEscapeAreaMove("AR0406",1178,1386,S)'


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
