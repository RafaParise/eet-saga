"""O conferente da morte subita e o leitor dos chefes separam defeito de falta de prova"""
from folga_das_esperas import folgas
import chefes_morte_subita as c
import provar_morte_subita as m

LOG = "UVREF antes 1\nUVREF lancadas\nUVREF depois %d\nUVREF fim\n"


def test_julgar():
    assert m.julgar("poquelin-morte", LOG % 0, "ID1100", {})[0] == 0
    assert m.julgar("poquelin-morte", LOG % 0, "ID8013", {})[0] == 1
    assert m.julgar("poquelin-morte", LOG % 1, "ID8013", {})[0] == 2
    assert m.julgar("poquelin-morte", LOG.replace("antes 1", "antes 0") % 0, "ID8013", {})[0] == 2
    assert m.julgar("irenicus-desintegrar", LOG % 1, "AR2900", {})[0] == 0
    assert m.julgar("irenicus-desintegrar", LOG % 0, "AR2900", {})[0] == 1
    cena = "UVREF antes 1\nINFO: sAchieveID=NONE,m_sGlobalName=%s,m_nValue=1\n"  # a cena toma a tela e o UVREF fim nao sai
    assert m.julgar("irenicus-desintegrar", cena % "SOA_COMPLETE", None, {})[0] == 0
    assert m.julgar("irenicus-desintegrar", cena % "DEFEATEDJON", None, {})[0] == 2
    assert m.julgar("isair-desintegrar", cena % "SOA_COMPLETE", None, {})[0] == 2


def test_prendeu_so_com_a_magia_lancada_e_o_prazo_inteiro():
    meio, passou = "UVREF antes 1\nUVREF magia 0\n", "nao veio no log: UVREF.lancadas\n"
    assert m.julgar("poquelin-morte", meio + passou, None, {})[0] == 1
    assert m.julgar("poquelin-morte", meio, None, {})[0] == 2  # a prova foi encerrada, o prazo nao passou
    assert m.julgar("poquelin-morte", "nao veio no log: UVREF.chegou\n", None, {})[0] == 2  # nem houve magia
    assert m.julgar("irenicus-desintegrar", meio + passou, None, {})[0] == 2
    assert m.julgar("poquelin-morte", meio + "nao veio no log: UVREF.fim (o jogo morreu)\n", None, {}) == (1, "o jogo CAIU")


def test_a_espera_sobra_mesmo_com_a_maquina_cheia():
    for caso in m.CASOS:
        f = folgas(m.fases(caso), m.PASSOS)
        assert list(f) == ["lancadas", "espera a cena", "fim"] and min(f.values()) > 2.5, (caso, f)


OBJ = b'0 0 0 0 0 0 0 0 0 0 0 0 ""OB\n'
EU = b'0 0 0 0 0 0 0 1 0 0 0 0 ""OB\n'


def bloco(gat, *acoes):
    return b"CR\nCO\nTR\n" + gat + b"TR\nCO\nRS\nRE\n100" + b"".join(b"AC\n%dOB\n" % n + OBJ + b"OB\n" + OBJ + b"OB\n" + OBJ + b'1 0 0 0 0"%s" "" AC\n' % s for n, s in acoes) + b"RE\nRS\nCR\n"


def test_cena_direta_e_variavel_lida_por_outro():
    baixa = b'16402 8 0 0 0 "" "" OB\n' + EU
    assert c.cenas(b"SC\n" + bloco(baixa, (194, b"HELLJON2"), (30, b"GLOBALDefeatedJon")) + b"SC\n", {120}, {"defeatedjon": {"ar2900"}}, "hellslay") == [(8, False, "marca defeatedjon")]
    assert c.cenas(b"SC\n" + bloco(baixa, (30, b"GLOBALDefeatedJon")) + b"SC\n", {120}, {"defeatedjon": {"hellslay"}}, "hellslay") == []  # so ele mesmo le
    assert c.cenas(b"SC\n" + bloco(baixa, (30, b"LOCALSDefeatedJon")) + b"SC\n", {120}, {"defeatedjon": {"ar2900"}}, "hellslay") == []
    assert c.cenas(b"SC\n" + bloco(baixa, (120, b"LDPOQUEC")) + b"SC\n", {120}) == [(8, False, "cena")]


def test_morte_lida_em_roteiro_e_em_conversa():
    assert c.mortes_lidas([b'TR\n16465 0 0 0 0 "ICASARACHT" "" OB\n'], {16465}) == {"icasaracht"}
    assert c.mortes_lidas([b'"GLOBALSPRITE_IS_DEADYXUNOMEI" "" OB', b'Dead("Bodhi")'], {16465}) == {"yxunomei", "bodhi"}
