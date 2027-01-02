import json
import tempfile
import unittest
from pathlib import Path

import consertar_musica_eet as cm


class TestDesfazerMutantes(unittest.TestCase):
    """Testes que pegam os mutantes na funcao desfazer."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.eet = base / "eet"
        self.musica = self.eet / "music"
        self.musica.mkdir(parents=True)
        (self.eet / "chitin.key").write_bytes(b"KEY V1  ")
        self.reg = self.musica / cm.REGISTRO

    def tearDown(self):
        self.tmp.cleanup()

    def _escrever_registro(self, lotes):
        self.reg.write_text(json.dumps(lotes, indent=1, ensure_ascii=False))

    def test_desfazer_retorna_zero_sem_registro(self):
        """Mutante linha 123: return 0 virou return 1. Sem registro, desfazer deve retornar 0."""
        # Nao cria o arquivo de registro: atinge o 'if not reg.exists(): return 0'
        resultado = cm.desfazer(self.eet)
        self.assertEqual(resultado, 0, "desfazer sem registro deve retornar 0")

    def test_desfazer_nao_remove_pasta_nao_vazia(self):
        """Mutante linha 130: 'and not any' virou 'or not any'.
        Correto: remove pasta so se for diretorio E estiver vazia.
        Mutante: remove se for diretorio OU vazia -> remove pasta nao-vazia.
        """
        pasta_com_arquivo = self.musica / "bf3"
        pasta_com_arquivo.mkdir()
        (pasta_com_arquivo / "bf3a1.acm").write_bytes(b"conteudo")

        self._escrever_registro([{
            "quando": "2027-01-01 12:00:00",
            "bgee": "/tmp/bgee",
            "foto": None,
            "renomeados": [],
            "copiados": [],
            "pastas_criadas": ["bf3"]
        }])

        self.assertTrue(pasta_com_arquivo.exists())
        self.assertTrue((pasta_com_arquivo / "bf3a1.acm").exists())

        cm.desfazer(self.eet)

        self.assertTrue(pasta_com_arquivo.exists(), "pasta nao-vazia nao deve ser removida")
        self.assertTrue((pasta_com_arquivo / "bf3a1.acm").exists(), "arquivo dentro nao deve ser apagado")

    def test_desfazer_nao_renomeia_se_destino_ja_existe(self):
        """Mutante linha 133: 'and not exists(de)' virou 'or not exists(de)'.
        Correto: renomeia 'para' -> 'de' so se 'para' existe E 'de' nao existe.
        Mutante: renomeia se 'para' existe OU 'de' nao existe -> sobrescreve 'de'.
        """
        arquivo_de = self.musica / "BF3.mus"
        arquivo_para = self.musica / "bf3.mus"
        arquivo_de.write_text("original")
        arquivo_para.write_text("consertado")

        self._escrever_registro([{
            "quando": "2027-01-01 12:00:00",
            "bgee": "/tmp/bgee",
            "foto": None,
            "renomeados": [["BF3.mus", "bf3.mus"]],
            "copiados": [],
            "pastas_criadas": []
        }])

        self.assertTrue(arquivo_de.exists())
        self.assertTrue(arquivo_para.exists())
        self.assertEqual(arquivo_de.read_text(), "original")
        self.assertEqual(arquivo_para.read_text(), "consertado")

        cm.desfazer(self.eet)

        self.assertTrue(arquivo_de.exists(), "arquivo 'de' nao deve ser apagado")
        self.assertTrue(arquivo_para.exists(), "arquivo 'para' nao deve ser movido")
        self.assertEqual(arquivo_de.read_text(), "original", "conteudo de 'de' nao deve mudar")
        self.assertEqual(arquivo_para.read_text(), "consertado", "conteudo de 'para' nao deve mudar")


if __name__ == "__main__":
    unittest.main()
