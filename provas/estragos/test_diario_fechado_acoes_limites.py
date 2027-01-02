"""Provas de mutacao para acoes() do modulo alvo."""
import struct
import unittest

import diario_fechado as df


def montar(estados):
    """Monta bytes de um .dlg com ns estados.

    estados: lista de (de, n, [(fl, string), ...]).
    de = primeira acao do estado na tabela global; n = quantas acoes.
    """
    ns = len(estados)
    n_total = sum(n for _, n, _ in estados)
    os_ = 52
    ot = os_ + 16 * ns
    oa = ot + 32 * n_total
    # Header lido por acoes: 10 uint32 no offset 8
    header = b"DLG V1.0" + struct.pack("<10I", ns, os_, 0, ot, 0, 0, 0, 0, oa, 0)
    header = header.ljust(os_, b"\x00")
    # Tabela de estados: ns entradas de 16 bytes; acoes le de,n em +4
    state_table = b""
    for de, n, _ in estados:
        state_table += struct.pack("<4I", 0, de, n, 0)
    # Tabela de acoes: n_total entradas de 32 bytes; acoes le 5 uint32 no inicio
    action_table = b""
    ac = 0
    for _de, _n, lista in estados:
        for fl, s in lista:
            action_table += struct.pack("<5I", fl, 0, 0, 0, ac) + b"\x00" * 12
            ac += 1
    # Tabela offset/tamanho: n_total entradas de 8 bytes
    off_tam = b""
    corpo = b""
    ini = oa + 8 * n_total
    for _de, _n, lista in estados:
        for _fl, s in lista:
            b_str = s.encode("latin1")
            off_tam += struct.pack("<II", ini, len(b_str))
            corpo += b_str
            ini += len(b_str)
    return header + state_table + action_table + off_tam + corpo


class TestAcoesContraEstragos(unittest.TestCase):
    def test_segundo_estado(self):
        # A resposta conta de 0 em cada estado (k - de) e cada estado ocupa 16 bytes.
        dados = montar([(0, 2, [(4, "A"), (4, "B")]), (2, 1, [(4, "C")])])
        self.assertEqual(df.acoes(dados), [(0, 0, "A"), (0, 1, "B"), (1, 0, "C")])

    def test_acao_sem_bit_4_nao_aparece(self):
        # Só o bit 4 diz que a resposta tem ação; o bit 1 sozinho, não.
        dados = montar([(0, 1, [(1, "X")])])
        self.assertEqual(df.acoes(dados), [])


if __name__ == "__main__":
    unittest.main()
