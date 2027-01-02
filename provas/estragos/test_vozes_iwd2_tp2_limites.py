import unittest
from pathlib import Path

import vozes_iwd2 as W


def montar_plano_simples():
    """Plano com uma voz nova (41 falas) e uma voz antiga (16 falas)."""
    falas_nova = [(l, f"I2M{l:04d}", Path(f"som_{l}.wav"), f"chave_{l}") for l in range(9, 50)]
    falas_velha = [(l, f"IWM{l:04d}", Path(f"velha_{l}.wav"), f"velha_{l}") for l in range(9, 25)]
    plano = [
        ("IWMALE1", False, falas_velha),
        ("I2MMONK", True, falas_nova),
    ]
    return plano


class TesteMutante(unittest.TestCase):
    def setUp(self):
        self.plano = montar_plano_simples()

    def test_n_inicia_em_1000_para_contar_falas_corretamente(self):
        """Prova que n=1000 está certo: se fosse 1001, os numeros das falas novas comecariam em 1001."""
        resultado = W.tp2(self.plano)
        linhas = resultado.splitlines()
        # A primeira fala nova deve ter r1000, a segunda r1001, etc.
        # Se n=1001, a primeira seria r1001 (estragado)
        self.assertTrue(any("OUTER_SET r1000 = RESOLVE_STR_REF(@1000)" in l for l in linhas))

    def test_numero_usa_f0_para_mapear_linha_corretamente(self):
        """Prova que f[0] (linha) está certo: se f[1] (som), o mapeamento seria errado."""
        resultado = W.tp2(self.plano)
        linhas = resultado.splitlines()
        # A voz velha tem falas nas linhas 9-24, que devem mapear para @1000-1015
        # Se usasse f[1] (o nome do som), o mapeamento seria aleatorio
        # Verifica que a linha 9 da voz velha vira @1000
        self.assertTrue(any("SET_2DA_ENTRY_LATER ~falas~ $lin(~9~) $col(~IWMALE1~) ~%r1000%~" in l for l in linhas))

    def test_numero_nao_decresce(self):
        """Prova que n + i está certo: se fosse n - i, os numeros seriam decrescentes."""
        resultado = W.tp2(self.plano)
        linhas = resultado.splitlines()
        # Para a voz nova, as linhas 9,10,11... vao para @1000,1001,1002...
        # Se fosse n - i, seria @1000, 999, 998... (impossivel para WeiDU)
        # A voz nova usa APPEND_COL com numeros sequenciais crescentes
        self.assertTrue(any("APPEND_COL ~charsnd.2da~ ~$ $ I2MMONK -1 -1 -1 -1 -1 -1 -1 -1 %r1016%" in l for l in linhas))
        self.assertTrue(any("%r1017%" in l for l in linhas))


if __name__ == "__main__":
    unittest.main()
