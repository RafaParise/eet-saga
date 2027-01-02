"""Provas de mutacao para a funcao painel."""
import io
import shlex
import unittest
from unittest.mock import patch

import terminais as t


class _Pare(Exception):
    """sinal para interromper o painel depois de observar a chamada"""


class TestPainelContraEstragos(unittest.TestCase):

    def _executa(self, entrada, fs, colunas=80, tela="tela\n"):
        fake_stdin = io.StringIO(entrada)
        chamadas_roda = []
        chamadas_subprocess = []
        saida = io.StringIO()

        def falso_roda(cmd, maquina=None, espera=12):
            chamadas_roda.append(cmd)
            return "saida"

        class _Resultado:
            returncode = 0
            stdout = ""

        def falso_subprocess(cmd, **kwargs):
            chamadas_subprocess.append(cmd)
            if len(chamadas_subprocess) >= 1:
                raise _Pare()
            return _Resultado()

        with patch('terminais.os.get_terminal_size') as m_gt:
            m_gt.return_value.columns = colunas
            with patch('terminais.frentes', return_value=fs):
                with patch('terminais.tela_de', return_value=tela):
                    with patch('terminais.select.select',
                               return_value=([fake_stdin], [], [])):
                        with patch('sys.stdin', fake_stdin):
                            with patch('sys.stdout', saida):
                                with patch('terminais.roda', side_effect=falso_roda):
                                    with patch('terminais.subprocess.run',
                                               side_effect=falso_subprocess):
                                        try:
                                            resultado = t.painel()
                                        except _Pare:
                                            resultado = None
                                        return resultado, chamadas_roda, chamadas_subprocess, saida.getvalue()

    def test_painel_retorna_zero_quando_usuario_digita_s(self):
        # estrago na linha 104: return 0 vira return 1
        resultado, _, _, _ = self._executa("s\n", [])
        self.assertEqual(resultado, 0)

    def test_painel_entra_na_frente_escolhida(self):
        # estrago na linha 106: fs[int(r) - 1] vira fs[int(r) - 2]
        fs = [
            {"maquina": None, "tmux": ["tmux"], "sessao": "zero",
             "pasta": "/p/zero", "titulo": "t"},
            {"maquina": None, "tmux": ["tmux"], "sessao": "um",
             "pasta": "/p/um", "titulo": "t"},
        ]
        _, chamadas_roda, chamadas_subprocess, _ = self._executa("1\n", fs)
        # A primeira chamada e o bind-key (linha 108 via roda)
        self.assertEqual(len(chamadas_roda), 1)
        # A segunda chamada e o attach (linha 109 via subprocess.run)
        self.assertEqual(len(chamadas_subprocess), 1)
        # Verifica que o attach foi para a sessao "zero" (indice 0)
        cmd_str = shlex.join(chamadas_subprocess[0])
        self.assertIn("zero", cmd_str)
        self.assertNotIn("um", cmd_str)

    def test_painel_corta_nome_na_largura_certa(self):
        # estrago na linha 91: larg = columns - 1 vira columns + 1
        # com 80 colunas o nome para em 63 letras (larg 79 - 16); o deste caso tem 72
        inteiro = "PC · " + "p" * 24 + " · " + "z" * 40
        fs = [{"maquina": None, "tmux": ["tmux"], "sessao": "sessao", "pasta": "/p/" + "p" * 24, "titulo": "z" * 40}]
        _, _, _, saida = self._executa("s\n", fs, colunas=80)
        self.assertIn(inteiro[:63], saida)
        self.assertNotIn(inteiro[:64], saida)

    def test_painel_corta_resumo_na_largura_certa(self):
        # estrago na linha 96: resumo[:larg-4] vira resumo[:larg+4]
        # Com colunas=80: certa larg=79, estragada larg=81
        # resumo[:larg-4]: certa=[:75], estragada=[:77]
        # Resumo com 76 caracteres: certa corta em 75, estragada mostra 76
        resumo_longo = "b" * 76
        tela = resumo_longo + "\n"
        fs = [
            {"maquina": None, "tmux": ["tmux"], "sessao": "sessao",
             "pasta": "/p/x", "titulo": "t"},
        ]
        _, _, _, saida = self._executa("s\n", fs, colunas=80, tela=tela)
        # O resumo deve ser cortado em 75 caracteres (larg-4 = 79-4 = 75)
        self.assertIn(resumo_longo[:75], saida)
        self.assertNotIn(resumo_longo[:76], saida)


if __name__ == "__main__":
    unittest.main()
