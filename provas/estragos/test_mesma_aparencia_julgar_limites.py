import unittest

import mesma_aparencia as m


def f(ficha, nome, jogo, corpo, raca="GOLEM"):
    return ficha, nome, jogo, corpo, (0,) * 7, raca, "", ()


class TestMesmaAparenciaEstragos(unittest.TestCase):
    """Cada teste prova um estrago: entrada em que certo e estragado diferem."""

    def test_estrago_1_duas_racas_de_quatro_nao_ignora_grupo(self):
        # Linha 104: 2* > len virou 3* > len.
        # 4 fichas, 2 de raça de gente, 2 jogos diferentes: certo processa, estragado ignora.
        caso = [
            f("a", "Ogro", "BG1", "OGRE", "HUMAN"),
            f("b", "Ogro", "IWD1", "OGRE_IWD", "HUMAN"),
            f("c", "Ogro", "BG1", "TROLL", "GOLEM"),
            f("d", "Ogro", "IWD1", "TROLL_IWD", "GOLEM"),
        ]
        grupos, _, _, _ = m.julgar(caso, {})
        self.assertEqual(grupos, 1)

    def test_estrago_2_dois_jogos_mesmo_corpo_nao_ignora(self):
        # Linha 104: f[2] (jogo) virou f[3] (corpo) na primeira condição.
        # 2 jogos diferentes, 1 corpo só: certo processa (2 jogos >= 2), estragado ignora (1 corpo < 2).
        caso = [
            f("a", "Goblin", "BG1", "GOBLIN_AXE", "GOLEM"),
            f("b", "Goblin", "IWD1", "GOBLIN_AXE", "GOLEM"),
        ]
        grupos, _, _, _ = m.julgar(caso, {})
        self.assertEqual(grupos, 1)

    def test_estrago_3_um_jogo_dois_corpos_ignora(self):
        # Linha 104: conta corpos não-mod em vez de jogos não-mod.
        # 1 jogo, 2 corpos diferentes: certo ignora (1 jogo), estragado processa (2 corpos).
        caso = [
            f("a", "Goblin", "BG1", "GOBLIN_AXE", "GOLEM"),
            f("b", "Goblin", "BG1", "GOBLIN_BOW", "GOLEM"),
        ]
        grupos, _, _, _ = m.julgar(caso, {})
        self.assertEqual(grupos, 0)

    def test_estrago_4_sem_base_reporta_primeiro_nome(self):
        # Linha 110: fs[0][1] virou fs[1][1] no nome de sem_base.
        # 2 fichas sem base, nomes diferentes na tela mesma chave: certo reporta o primeiro.
        caso = [
            f("a", "Goblin", "IWD1", "GOBLIN_AXE", "GOLEM"),
            f("b", "goblin (velho)", "IWD2", "GOBLIN_BOW", "GOLEM"),
        ]
        _, _, _, sem_base = m.julgar(caso, {})
        self.assertEqual([n for n, _ in sem_base], ["Goblin"])


if __name__ == "__main__":
    unittest.main()
