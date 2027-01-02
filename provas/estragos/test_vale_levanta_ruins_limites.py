import unittest
import vale_levanta as v

OB = '0 0 0 0 0 0 0 %d 0 0 0 0 ""OB\n'


def escreve(quem, valor, por=0):
    return "AC\n157OB\n" + OB % por + "OB\n" + OB % (1 if por else quem) + "OB\n" + OB % 0 + f'{valor} 0 0 0 0"" "" AC\n'


def bcs(*blocos):
    return ("SC\n" + "".join("CR\nCO\n" + "".join(c) + "CO\nRS\nRE\n100" + "".join(a) + "RE\nRS\nCR\n" for c, a in blocos) + "SC\n").encode()


class TestEstragosLinha30(unittest.TestCase):
    def test_limite_inferiro_rejeita_jogador_21(self):
        # linha certa processa p=21; estragada (22 <= p) pula e devolve []
        resultado = v.ruins(bcs(([], [escreve(21, 0)])))
        self.assertEqual(resultado, [(1, 1, "corre com ele morto"), (1, 1, "apaga o 236 da Bodil")])

    def test_limite_superior_aceita_jogador_27(self):
        # linha certa pula p=27 e devolve []; estragada (p <= 27) processa e devolve itens
        resultado = v.ruins(bcs(([], [escreve(27, 0)])))
        self.assertEqual(resultado, [])


if __name__ == "__main__":
    unittest.main()
