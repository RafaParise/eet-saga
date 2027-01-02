import cobertura_componentes as cc
import unittest

PROVAS = {"a": {"baldur.ids", "x.itm"}, "b": {"baldur.ids", "y.spl"}, "c": {"baldur.ids"}}


def um(arquivos, certas):
    return cc.cruzar([("MOD", 1, "nome", arquivos)], PROVAS, certas)[0]


class TestesMotivo(unittest.TestCase):
    def test_chave_exata_vazia_nao_usa_coringa_sem_match(self):
        """motivo com chave exata vazia nao deve cair no coringa '*' que nao faz match."""
        x = um({"z.cre"}, {})
        motivos = {"MOD:1": "", "X:*": "qualquer"}
        self.assertIsNone(cc.motivo(motivos, x))


if __name__ == "__main__":
    unittest.main()
