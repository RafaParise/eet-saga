#!/usr/bin/env python3
"""Testes de mutação para preconceito.conferir - pega estragos nas linhas 295, 296, 298, 302."""
import unittest
import sys
from io import StringIO

import preconceito as p


class JogoMock:
    """Mock de Jogo que devolve bytes controlados para CRE e DLG."""
    def __init__(self, cre_data=None, dlg_data=None, bcs_data=None, cre_names=None, dlg_names=None):
        self._cre = cre_data or {}
        self._dlg = dlg_data or {}
        self._bcs = bcs_data or {"UVPREC.BCS": b"BCS V1.0\0\0\0\0"}  # uvprec.bcs existe
        self._cre_names = cre_names or list(self._cre.keys())
        self._dlg_names = dlg_names or list(self._dlg.keys())

    def nomes(self, tipo):
        if tipo == "CRE":
            return self._cre_names
        if tipo == "DLG":
            return self._dlg_names
        return []

    def dado(self, nome):
        if nome.endswith(".CRE"):
            return self._cre.get(nome)
        if nome.endswith(".DLG"):
            return self._dlg.get(nome)
        if nome == "UVPREC.BCS":
            return self._bcs.get("UVPREC.BCS")
        return None


def cre_com_uvprec(lugar="override"):
    """Cria bytes de CRE V1.0 com 'UVPREC' no lugar indicado."""
    offsets = {"general": 0x260, "race": 0x258, "class": 0x250, "override": 0x248, "default": 0x268}
    o = offsets[lugar]
    b = bytearray(b"CRE V1.0" + b"\0" * (o - 8))
    b[o:o+8] = b"UVPREC\0\0"
    return bytes(b)


def cre_sem_uvprec():
    """Cria bytes de CRE V1.0 sem UVPREC em nenhum lugar."""
    b = bytearray(b"CRE V1.0" + b"\0" * 0x300)
    return bytes(b)


class TestConferirMutacoes(unittest.TestCase):
    """Testes que passam no código certo e reprovam com os estragos."""

    def test_linha295_inverte_condicao_uvprec(self):
        """Linha 295: == 'UVPREC' vira != 'UVPREC' - conta quem NÃO tem o roteiro."""
        # 1 CRE COM uvprec, 1 SEM uvprec
        # Código certo: fichas = 1 (só o COM tem uvprec)
        # Código estragado: fichas = 1 (só o SEM NÃO tem uvprec) - MESMO RESULTADO!
        # Precisa: 2 COM uvprec, 1 SEM -> certo=2, estragado=1
        original_pessoas = p.pessoas
        def mock_pessoas(j):
            return [], {}
        p.pessoas = mock_pessoas
        try:
            j = JogoMock(
                cre_data={
                    "UV1.CRE": cre_com_uvprec("override"),
                    "UV2.CRE": cre_com_uvprec("race"),
                    "SEMUV.CRE": cre_sem_uvprec(),
                },
                cre_names=["UV1.CRE", "UV2.CRE", "SEMUV.CRE"],
            )
            # Captura stdout para ver a contagem
            old_stdout = sys.stdout
            sys.stdout = StringIO()
            try:
                p.conferir(j, None)
                output = sys.stdout.getvalue()
            finally:
                sys.stdout = old_stdout
            # Código certo imprime "2 fichas com o roteiro"
            self.assertIn("2 fichas com o roteiro", output)
            # Código estragado (!=) imprime "1 fichas com o roteiro"
        finally:
            p.pessoas = original_pessoas

    def test_linha296_dobra_contagem_fichas(self):
        """Linha 296: fichas += 1 vira += 2 - dobra a contagem."""
        # 2 CREs COM uvprec
        # Código certo: fichas = 2
        # Código estragado: fichas = 4
        original_pessoas = p.pessoas
        def mock_pessoas(j):
            return [], {}
        p.pessoas = mock_pessoas
        try:
            j = JogoMock(
                cre_data={
                    "UV1.CRE": cre_com_uvprec("override"),
                    "UV2.CRE": cre_com_uvprec("race"),
                },
                cre_names=["UV1.CRE", "UV2.CRE"],
            )
            old_stdout = sys.stdout
            sys.stdout = StringIO()
            try:
                p.conferir(j, None)
                output = sys.stdout.getvalue()
            finally:
                sys.stdout = old_stdout
            # Código certo imprime "2 fichas com o roteiro"
            self.assertIn("2 fichas com o roteiro", output)
            # Código estragado (+=2) imprime "4 fichas com o roteiro"
        finally:
            p.pessoas = original_pessoas

    def test_linha298_subtrai_string_causa_erro(self):
        """Linha 298: f + '.CRE' vira f - '.CRE' - TypeError em string."""
        original_pessoas = p.pessoas
        def mock_pessoas(j):
            return [("FULANO", "humano", "override")], {}
        p.pessoas = mock_pessoas
        try:
            j = JogoMock(
                cre_data={"FULANO.CRE": cre_sem_uvprec()},  # sem uvprec
                cre_names=["FULANO.CRE"],
            )
            ruim = p.conferir(j, None)
            self.assertIn("FULANO: sem o roteiro", ruim)
        finally:
            p.pessoas = original_pessoas

    def test_linha298_com_uvprec_ok(self):
        """Linha 298: com uvprec no lugar certo, não há erro."""
        original_pessoas = p.pessoas
        def mock_pessoas(j):
            return [("FULANO", "humano", "override")], {}
        p.pessoas = mock_pessoas
        try:
            j = JogoMock(cre_data={"FULANO.CRE": cre_com_uvprec("override")}, cre_names=["FULANO.CRE"])
            ruim = p.conferir(j, None)
            self.assertEqual(ruim, [])
        finally:
            p.pessoas = original_pessoas

    def test_linha302_detecta_dlg_mudado(self):
        """Linha 302: != vira == - acha conversas IGUAIS em vez de diferentes."""
        original_Jogo = p.Jogo
        original_pessoas = p.pessoas
        def mock_pessoas(j):
            return [], {}
        p.pessoas = mock_pessoas
        try:
            antes_mock = JogoMock(
                dlg_data={"TOWN.DLG": b"DLG V1.0\0\0\0\0"},
                bcs_data={"UVPREC.BCS": b"BCS V1.0\0\0\0\0"},
                dlg_names=["TOWN.DLG"]
            )
            p.Jogo = lambda caminho: antes_mock
            j_depois = JogoMock(
                dlg_data={"TOWN.DLG": b"DLG V1.0\0\0\0\1"},
                bcs_data={"UVPREC.BCS": b"BCS V1.0\0\0\0\0"},
                dlg_names=["TOWN.DLG"]
            )
            ruim = p.conferir(j_depois, "qualquer_coisa")
            self.assertIn("TOWN.DLG: a conversa mudou", ruim)
        finally:
            p.Jogo = original_Jogo
            p.pessoas = original_pessoas

    def test_linha302_nao_acha_dlg_igual(self):
        """Linha 302: DLG igual entre antes e depois NÃO entra em 'mudou'."""
        original_Jogo = p.Jogo
        original_pessoas = p.pessoas
        def mock_pessoas(j):
            return [], {}
        p.pessoas = mock_pessoas
        try:
            antes_mock = JogoMock(
                dlg_data={"TOWN.DLG": b"DLG V1.0\0\0\0\0"},
                bcs_data={"UVPREC.BCS": b"BCS V1.0\0\0\0\0"},
                dlg_names=["TOWN.DLG"]
            )
            p.Jogo = lambda caminho: antes_mock
            j_depois = JogoMock(
                dlg_data={"TOWN.DLG": b"DLG V1.0\0\0\0\0"},
                bcs_data={"UVPREC.BCS": b"BCS V1.0\0\0\0\0"},
                dlg_names=["TOWN.DLG"]
            )
            ruim = p.conferir(j_depois, "qualquer_coisa")
            self.assertNotIn("TOWN.DLG: a conversa mudou", ruim)
        finally:
            p.Jogo = original_Jogo
            p.pessoas = original_pessoas


if __name__ == "__main__":
    unittest.main()
