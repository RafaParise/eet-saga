import struct
import sys
from pathlib import Path

import pytest

import provar_bodil_na_conversa as P

EET = Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"


def tudo(**muda):
    """as linhas de uma rodada em que toda condicao acerta; muda = {partida_momento_condicao: valor}"""
    return {p: [f"{m} {k} {muda.get(f'{p}_{m}_{k}', P.QUER[m])}" for m in ms for k in P.CONDICOES] + ["comeca", "fim"] for p, ms in P.MOMENTOS.items()}


def test_a_primeira_condicao_manda_na_saida():
    assert P.julgar(tudo())[1] == 0
    assert P.julgar(tudo(sexta_morta_a=1))[1] == 1
    textos, s = P.julgar(tudo(sexta_morta_c=1))
    assert s == 0 and textos[2].startswith("ERRADA") and "morta achou (ERRO)" in textos[2]


def test_conversa_que_nao_abriu_nao_e_resposta():
    assert P.julgar(tudo(sem_ausente_a=0))[1] == 2
    assert P.julgar({})[1] == 2


@pytest.mark.skipif(not EET.is_dir(), reason="sem a EET nesta maquina")
def test_a_conversa_le_de_volta_igual():
    sys.path.append(str(EET))
    from despedidas_do_tob import dialogo
    for c in P.CONDICOES.values():
        um, dois = dialogo(P.conversa(c, "UVBODX"))
        assert um[0] == c + "\r\n" and dois[0] == "True()\r\n"
        assert [e[2][0][1] for e in (um, dois)] == [f'SetGlobal("UVBODX","GLOBAL",{n})\r\n' for n in (1, 2)]
        assert um[2][0][2] is None and len(um[2]) == len(dois[2]) == 1


def test_morador_fica_sem_roteiro_e_com_a_conversa():
    b = P.morador(bytes([7]) * 0x2D4, "uvboda")
    assert b[0x248:0x270] == bytes(40) and b[0x270] == 128 and b[0x2CC:0x2D4] == b"uvboda\0\0" and len(b) == 0x2D4


def test_so_mata_na_partida_dela_em_sexto():
    f = {p: " ".join(x for _, x in P.fases(lambda a: f"[{a}]", p)) for p in P.MOMENTOS}
    assert "Kill(" in f["sexta"] and "Kill(" not in f["heroi"] + f["sem"]
    assert f["sexta"].index("viva c") < f["sexta"].index("Kill(") < f["sexta"].index("morta a")


def test_longe_leva_a_bodil_ao_canto_e_depois_para_fora():
    f = " ".join(x for _, x in P.fases(lambda a: f"[{a}]", "longe"))
    assert f.index("JumpToPoint(") < f.index("canto a") < f.index("MoveBetweenAreas(") < f.index("fora a") and "Kill(" not in f
    assert P.julgar(tudo(longe_fora_a=1))[1] == 1


def test_rodada_parcial_julga_so_a_partida_dela():
    so = {"longe": tudo()["longe"]}
    assert P.julgar(so)[1] == 2 and P.julgar(so, ("longe",))[1] == 0


def test_posto_a_posto_pergunta_pelos_seis_e_so_exige_dela():
    linhas = P.CONDICOES["a"].split("\r\n")
    assert linhas[0] == "OR(6)" and linhas[1:7] == [f"Specifics(Player{i},236)" for i in range(1, 7)]
    assert linhas[7:10] == ["OR(2)", "!Specifics(Player1,236)", "IsValidForPartyDialogue(Player1)"] and linhas.count("OR(2)") == 6 and len(linhas) == 25
    assert "[PC" not in P.CONDICOES["a"]
