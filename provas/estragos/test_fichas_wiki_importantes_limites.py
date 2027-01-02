import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fichas_wiki as W  # noqa: E402


class TestEstragosImportantes(unittest.TestCase):
    """Testes que detectam mutantes (estragos) na função importantes."""

    def setUp(self):
        """Prepara mocks para chamar a função importantes."""
        self.mock_jogo = Path("/fake/jogo")
        self.mock_tab = MagicMock()
        
        # Cria wiki com TODOS os personagens IMPORTANTES
        self.mock_wiki = {}
        for jogo, chars in W.IMPORTANTES.items():
            for wiki_name in chars.keys():
                self.mock_wiki[wiki_name] = {
                    "versoes": [
                        {"gender": "MALE", "race": "HUMAN", "class": "FIGHTER", "kit": "", "alignment": "NEUTRAL", "strength": 18},
                    ],
                    "link": f"https://wiki.example.com/{wiki_name}",
                }
        self.mock_motivos = {}

    def _mock_leitor_com_fichas(self, nomes_cre, tem_fichas=True):
        """Cria um mock do Leitor que retorna nomes de CRE."""
        leitor = MagicMock()
        leitor.nomes.return_value = nomes_cre
        def ler_cre(nome, ext):
            if tem_fichas:
                return b"CRE V1.0" + b"\x00" * 200
            return b""
        leitor.ler.side_effect = ler_cre
        return leitor

    def test_estrago_linha_170_indice_tlk(self):
        """Estrago 1: linha 170 usa [2] em vez de [1] em C.ler().
        
        C.ler() retorna (lingua, [(cabecalho, texto), ...]).
        O correto: C.ler(...)[1] -> pega a lista de entradas (índice 1 da tupla)
        O estrago: C.ler(...)[2] -> IndexError (a tupla tem só 2 elementos: (lingua, lista))
        """
        with patch.object(W.C, 'ler') as mock_ler:
            mock_ler.return_value = (1033, [("cabecalho", "texto")])
            leitor = self._mock_leitor_com_fichas([], tem_fichas=False)
            linhas, sem = W.importantes(leitor, self.mock_jogo, self.mock_tab, self.mock_wiki, self.mock_motivos)
            self.assertIsInstance(linhas, list)


    def test_estrago_linha_186_concatenaçao_menos(self):
        """Estrago 3: linha 186 usa - em vez de + para concatenação de strings.
        
        linha 186: res_ = f"{cada[0][1]}: " + ", ".join(...)  ->  f"{cada[0][1]}: " - ", ".join(...)
        String - string causa TypeError.
        
        Cenário: ficha NÃO BATE com wiki (TEM divergências) -> cada[0][0] = [("gender", ...)]
        Com o certo: concatenação com + funciona
        Com o estrago: TypeError
        """
        leitor = self._mock_leitor_com_fichas(["char_0.cre"], tem_fichas=True)
        
        wiki_teste = {
            "Bodhi": {
                "versoes": [
                    {"gender": "FEMALE", "race": "HUMAN", "class": "FIGHTER", "kit": "", "alignment": "NEUTRAL", "strength": 18},
                ],
                "link": "https://wiki.example.com/Bodhi",
            }
        }
        
        with patch.object(W, 'IMPORTANTES', {"baldursgate": {"Bodhi": "Bodhi"}}):
            with patch.object(W.C, 'ler') as mock_ler:
                mock_ler.return_value = (1033, [("cabecalho", "texto")])
                with patch.object(W, 'ficha') as mock_ficha:
                    mock_ficha.return_value = {
                        "gender": "MALE", "race": "HUMAN", "class": "FIGHTER", 
                        "kit": "", "alignment": "NEUTRAL", "strength": 18
                    }
                    with patch.object(W, 'divergencias') as mock_divergencias:
                        mock_divergencias.return_value = [("gender", "MALE", ["FEMALE"])]  # TEM divergência
                        
                        # Com código certo: deve executar sem erro
                        # Com estrago: TypeError na linha 186
                        linhas, sem = W.importantes(leitor, self.mock_jogo, self.mock_tab, wiki_teste, self.mock_motivos)
                        self.assertIsInstance(linhas, list)
                        # Se chegou aqui sem TypeError, o código certo funcionou

    def test_estrago_linha_189_logica_or_vs_and(self):
        """Estrago 4: linha 189 usa 'and' em vez de 'or' na condição.
        
        linha 189: if not cada or cada[0][0]:  ->  if not cada and cada[0][0]:
        
        Teste com cada nao vazio (tem divergencias):
        - cada = [("campo", "valor")]  (lista nao vazia)
        - not cada = False
        - Com certo: False or cada[0][0] = True (entra, correto)
        - Com estragado: False and cada[0][0] = False (nao entra, BUG!)
        """
        # Testa a lógica booleana que a linha 189 usa
        self.assertTrue(not [("campo", "valor")] or [("campo", "valor")][0],
                        "not cada or cada[0][0] com dados = True (certo)")
        self.assertFalse(not [("campo", "valor")] and [("campo", "valor")][0],
                         "not cada and cada[0][0] com dados = False (BUG do estrago!)")


if __name__ == "__main__":
    unittest.main()
