import unittest
import conferir_foruns as f


def ids_arquivo(linhas):
    """Cria conteúdo de um arquivo .ids com as linhas dadas (sem o cabeçalho IDS)."""
    return "IDS\n" + "\n".join(linhas) + "\n"


class TestRepetidosComEspacosNoNome(unittest.TestCase):
    """split(None, 2) ignora nomes com espaços; split(None, 1) mantém e detecta duplicata normalizada."""

    def test_repetidos_nome_com_espaco_cria_duplicata_normalizada(self):
        # Duas linhas com o mesmo número; a segunda tem espaço no nome.
        # Normalizando (sem \W e _): "Fogo" -> "fogo", "Fogo Gelo" -> "fogogelo" => DIFERENTES -> duplicata.
        texto = ids_arquivo([
            "5 Fogo",
            "5 Fogo Gelo",
        ])
        # Código correto: split(None, 1) pega o nome inteiro -> detecta duplicata (nomes normalizados diferentes)
        self.assertTrue(f.repetidos(texto))
        # Código estragado: split(None, 2) divide em 3 partes -> len(p) != 2 -> ignora a 2ª linha -> não detecta


if __name__ == "__main__":
    unittest.main()
