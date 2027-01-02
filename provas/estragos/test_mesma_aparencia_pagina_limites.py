import unittest

import mesma_aparencia as m


def f(ficha, nome, jogo, corpo, raca="GOLEM"):
    return ficha, nome, jogo, corpo, (0,) * 7, raca, "", ()


def _pagina(fichas):
    return m.pagina(fichas, m.julgar(fichas, {}), "/x/copia")


class TestesMutantes(unittest.TestCase):

    def test_pagina_golem_agrupa_por_nome_nao_por_jogo(self):
        # Estrago linha 171: chave de agrupamento usa f[2] (jogo) em vez de f[1] (nome na tela).
        # Duas fichas com mesmo jogo, mesmo corpo, mesmo nome de raça, mas nomes de tela diferentes.
        # Certa: duas linhas (uma por nome). Estragada: uma linha (mesmo jogo+corpo).
        fichas = [
            f("g1", "Golem de Argila", "BG2", "GOLEM_CLAY", "GOLEM"),
            f("g2", "Golem de Barro", "BG2", "GOLEM_CLAY", "GOLEM"),
        ]
        x = _pagina(fichas)
        self.assertIn("| Golem de Argila | BG2 | GOLEM_CLAY |", x)
        self.assertIn("| Golem de Barro | BG2 | GOLEM_CLAY |", x)

    def test_pagina_golem_ordena_por_nome_nao_por_id_da_ficha(self):
        # Estrago linha 172: ordena por chave do id da ficha (x[1][0][0]) em vez do nome da tela (x[0][0]).
        # "Abacaxi Golem" (id z) deve ficar antes de "Zebra Golem" (id a) quando ordenado pelo nome.
        fichas = [
            f("z", "Abacaxi Golem", "BG2", "GOLEM_CLAY", "GOLEM"),
            f("a", "Zebra Golem", "BG2", "GOLEM_IRON", "GOLEM"),
        ]
        x = _pagina(fichas)
        self.assertLess(x.index("Abacaxi Golem"), x.index("Zebra Golem"))

    def test_pagina_raca_separador_com_sete_colunas(self):
        # Estrago linha 184: separador da tabela de raça usa len(JOGOS)-2 (seis blocos) em vez de -1 (sete).
        # Certa: separador com sete blocos "|---|". Estragada: apenas seis.
        fichas = [
            f("t1", "Troll", "BG2", "TROLL", "GIANT"),
            f("t2", "Troll", "IWD1", "TROLL_IWD", "GIANT"),
        ]
        x = _pagina(fichas)
        self.assertIn("|---|---|---|---|---|---|---|", x)

    def test_pagina_raca_linha_com_seis_jogos(self):
        # Estrago linha 189: linha de raça usa JOGOS[:-2] (cinco jogos) em vez de JOGOS[:-1] (seis).
        # Certa: a linha termina com a coluna do sexto jogo (IWD2), vazia, ou seja "| - |".
        # Estragada: a linha termina no quinto jogo, sem o "| - |" final.
        fichas = [
            f("t1", "Troll", "BG2", "TROLL", "GIANT"),
            f("t2", "Troll", "IWD1", "TROLL_IWD", "GIANT"),
        ]
        x = _pagina(fichas)
        self.assertTrue(x.rstrip().endswith("| - |"))


if __name__ == "__main__":
    unittest.main()
