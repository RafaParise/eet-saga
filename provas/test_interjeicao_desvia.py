import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import interjeicao_desvia as i  # noqa: E402


def dlg(estados):
    """[[(texto, acao, encerra, conversa, estado)]] -> bytes de um .dlg"""
    st, tr, ac, tx = b"", b"", [], []
    for saidas in estados:
        st += struct.pack("<4I", 1, len(tr) // 32, len(saidas), 0xFFFFFFFF)
        for texto, acao, fim, conversa, est in saidas:
            f = (texto is not None) | (4 if acao else 0) | (8 if fim else 0)
            tr += struct.pack("<5I8sI", f, texto or 0, 0, 0, len(ac) if acao else 0, conversa.encode(), est)
            if acao:
                ac.append(acao.encode())
    os_ = 0x30
    ot = os_ + len(st)
    oa = ot + len(tr)
    o, tab, corpo = oa + 8 * len(ac), b"", b""
    for x in ac:
        tab += struct.pack("<2I", o + len(corpo), len(x))
        corpo += x
    return b"DLG V1.0" + struct.pack("<10I", len(estados), os_, len(tr) // 32, ot, 0, 0, 0, 0, oa, len(ac)) + tab[:0] + st + tr + tab + corpo


DONA = [[(10, 'SetGlobal("Q","GLOBAL",2)', False, "dona", 1), (11, "", True, "", 0), (None, 'SetGlobal("W","GLOBAL",1)', False, "amigo", 1)], [(12, "", True, "", 0)]]


def achados(resposta, dona=DONA):
    return i.desvios({"dona": i.abrir(dlg(dona)), "amigo": i.abrir(dlg([[(99, "", True, "", 0)], [resposta, (11, "", True, "", 0)]]))})


def test_o_cabecalho_e_lido_inteiro():
    lido = i.abrir(dlg(DONA))
    assert lido[0][0] == (10, ('setglobal("q","global",2)',), False, "dona", 1)
    assert lido[0][2][0] is None and lido[0][2][3:] == ("amigo", 1) and lido[1] == [(12, (), True, "", 0)]
    assert i.abrir(b"CRE V1.0" + bytes(60)) == []


def test_resposta_igual_nao_acusa_nem_escrita_de_outro_jeito():
    assert achados((10, 'SETGLOBAL("Q", "GLOBAL",2) // nota', False, "dona", 1)) == []


def test_encerrar_onde_a_dona_seguia_e_desvio():
    (z,) = achados((10, 'SetGlobal("Q","GLOBAL",2)', True, "", 0))
    assert z == ("DESTINO", "dona", 0, "amigo", 1, 10, "dona 1", "encerra", "")


def test_outro_estado_e_desvio_e_acao_que_falta_e_dita():
    (z,) = achados((10, "", False, "dona", 0))
    assert z[0] == "DESTINO" and z[6:8] == ("dona 1", "dona 0") and z[8] == 'falta setglobal("q","global",2)'
    (z,) = achados((10, "", False, "dona", 1))
    assert z[0] == "ACOES" and z[8] == 'falta setglobal("q","global",2)'


def test_a_mesma_resposta_com_duas_condicoes_vale_por_qualquer_uma():
    dona = [[*DONA[0], (10, "", True, "", 0)], DONA[1]]
    assert achados((10, "", True, "", 0), dona) == []


def test_a_marca_de_alinhamento_leva_o_nome_de_quem_fala():
    marca = 'IncrementGlobalOnceEx("GLOBALUVA_B_%s","GLOBALUVVIRT",%d)'
    dona = [[(10, marca % ("DONA", 1), False, "dona", 1), DONA[0][2]], DONA[1]]
    assert achados((10, marca % ("AMIGO", 1), False, "dona", 1), dona) == []
    assert achados((10, marca % ("AMIGO", -2), False, "dona", 1), dona)[0][0] == "ACOES"  # o valor tem de ser o mesmo
