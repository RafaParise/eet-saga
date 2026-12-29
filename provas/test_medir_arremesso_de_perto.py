"""medir_arremesso_de_perto.py: a conta, sem abrir o jogo"""
import medir_arremesso_de_perto as p

CERTO = [c[5] or 2 for c in p.CASOS]


def test_conta_so_a_rolagem_de_ataque_de_quem_interessa_entre_os_saves():
    r = "INFO: LUA: UVREF REG  // ^0xffbed7d7Kensai^-: ^0xffbed7d7Roll:{} +Luck:0 +SpecialAC:0^- // ^0xffbed7d7Kensai^-: ^0xffbed7d7Roll:3  +DamageMod:0^- // Ogro: Roll:5 +Luck:0"
    log = "\n".join([r.format(9), "UVREF salvo1.", r.format(18), r.format(1), "UVREF salvo2.", r.format(7)])
    assert p.rolagens(log, ["Kensai", "Lobo"]) == {"Kensai": 2, "Lobo": 0}


def test_controle_certo_e_controle_errado():
    s = 10 * p.m.RODADA
    assert p.relata([[c, c] for c in CERTO], [c * 10 for c in CERTO], s)[1:] == (0, 0)
    assert p.relata([[2, 2] for _ in CERTO], [20 for _ in CERTO], s)[2] == sum(c[5] not in (None, 2) for c in p.CASOS)


def test_sem_leitura_ou_sem_tempo_e_falta():
    assert p.relata([[None, 1]] * len(CERTO), [10] * len(CERTO), 60)[1] == len(CERTO)
    assert p.relata([[1, 1]] * len(CERTO), [10] * len(CERTO), 0)[1] == len(CERTO)


def test_um_nome_por_heroi():
    assert len(p.CASOS) <= len(p.g.NOMES) and len(p.CASOS) <= len(p.m.LUGARES)
