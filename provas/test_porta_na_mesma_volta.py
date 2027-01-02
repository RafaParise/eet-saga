"""python3 -m pytest -q test_porta_na_mesma_volta.py"""
import porta_na_mesma_volta as p

G = p.numeros("0x0024 Trigger(I:TriggerNum*)\n0x0070 Clicked(O:Object*)\n0x4076 OpenState(O:Object*,I:Open*BOOLEAN)\n")
A = p.numeros("30 SetGlobal(S:Name*)\n36 Continue()\n143 OpenDoor(O:Object*)\n144 CloseDoor(O:Object*)\n")
NADA = '0 0 0 0 0 0 0 0 0 0 0 0 ""OB\n'


def gatilho(n, parametro=0, porta=""):
    return f'TR\n{n} {parametro} 0 0 0 "" "" OB\n{NADA.replace(chr(34) * 2, chr(34) + porta + chr(34))}TR\n'


def acao(n, porta=""):
    return f'AC\n{n}OB\n{NADA}OB\n{NADA.replace(chr(34) * 2, chr(34) + porta + chr(34))}OB\n{NADA}0 0 0 0 0"" "" AC\n'


def bcs(*blocos):
    return "SC\n" + "".join(f"CR\nCO\n{''.join(g)}CO\nRS\nRE\n100{''.join(a)}RE\nRS\nCR\n" for g, a in blocos) + "SC\n"


FECHA = [gatilho(0x24)], [acao(144, "Lever2"), acao(36)]
COMECA = [gatilho(0x70), gatilho(0x24), gatilho(0x4076, 0, "Lever2")], [acao(30)]


def test_sinal_que_fecha_e_pede_fechada_na_mesma_volta():
    """o caso da 61PWRLEV"""
    assert p.suspeitos(bcs(FECHA, COMECA), G, A) == [(0, 1, "lever2")]


def test_o_que_nao_e_o_defeito():
    sem_continuar = [gatilho(0x24)], [acao(144, "Lever2")]
    estado_antigo = [gatilho(0x24), gatilho(0x4076, 1, "Lever2")], [acao(30)]
    outra_porta = [gatilho(0x24), gatilho(0x4076, 0, "Lever3")], [acao(30)]
    sem_evento = [gatilho(0x4076, 0, "Lever2")], [acao(30)]  # este roda na volta seguinte
    outro_sinal = [gatilho(0x24, 1), gatilho(0x4076, 0, "Lever2")], [acao(30)]
    assert p.suspeitos(bcs(sem_continuar, COMECA), G, A) == []
    for b in (estado_antigo, outra_porta, sem_evento, outro_sinal):
        assert p.suspeitos(bcs(FECHA, b), G, A) == []
    assert p.suspeitos(bcs(COMECA, FECHA), G, A) == []  # quem pede vem antes


def test_o_estado_da_porta_como_ultimo_gatilho_tambem_se_le():
    """a primeira versao perdia o ultimo gatilho do bloco, e lia o nome da porta no lugar errado: 0 suspeitos em 11 mil roteiros, nem a alavanca doente"""
    assert p.nome_do_objeto('144OB\n0 0 ""OB\nOB\n0 0 "AR6102_Lever2"OB\n') == "ar6102_lever2"
    assert p.suspeitos(bcs(FECHA, ([gatilho(0x4076, 0, "Lever2"), gatilho(0x24)], [acao(30)])), G, A) == [(0, 1, "lever2")]
