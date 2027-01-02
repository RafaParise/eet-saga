"""Testes mutantes para a funcao texto do modulo de cobertura"""
import unittest
import cobertura_componentes as cc


def montar_componentes(arquivos, provas, certas):
    """Cria lista de componentes com estrutura correta para a funcao texto"""
    return cc.cruzar([("MOD", 1, "nome", arquivos)], provas, certas)


def montar_resultado(componentes, provas, certas, motivos=None):
    """Helper: gera o texto de saida da funcao texto()"""
    return cc.texto(componentes, provas, certas, motivos or {})


class TestEstragoLinha89MinusNoFinal(unittest.TestCase):
    """Prova que o sinal de adicao no final da string de provas nao pode virar subtracao"""
    
    def test_provas_com_sufixo_mais(self):
        """Se houver mais de 4 provas, o sufixo deve ser adicionado"""
        # Cada prova abre um arquivo unico do componente
        provas = {
            "a": {"x1.itm"},
            "b": {"x2.itm"},
            "c": {"x3.itm"},
            "d": {"x4.itm"},
            "e": {"x5.itm"},
            "f": {"x6.itm"},
        }
        certas = {"a": True, "b": True, "c": True, "d": True, "e": True, "f": True}
        arquivos = {"x1.itm", "x2.itm", "x3.itm", "x4.itm", "x5.itm", "x6.itm"}
        componentes = montar_componentes(arquivos, provas, certas)
        
        resultado = montar_resultado(componentes, provas, certas)
        # O sufixo "e mais 2" deve aparecer (provas 5 e 6 alem das 4 primeiras)
        self.assertIn("e mais 2", resultado)


class TestEstragoLinha89MinusNoPrimeiro(unittest.TestCase):
    """Prova que o sinal de subtracao no lugar do sinal de adicao na montagem de ps quebra a string"""
    
    def test_formato_provas_com_numeros(self):
        """Verifica que o formato de provas funciona sem sinal de subtracao"""
        provas = {
            "prova1": {"x1.itm"},
            "prova2": {"x2.itm"},
        }
        certas = {"prova1": True, "prova2": True}
        arquivos = {"x1.itm", "x2.itm"}
        componentes = montar_componentes(arquivos, provas, certas)
        
        resultado = montar_resultado(componentes, provas, certas)
        # O resultado deve conter provas formatadas
        self.assertIn("prova1", resultado)
        self.assertIn("prova2", resultado)
        # Nao deve haver separador "-" entre as provas no formato final
        self.assertNotIn("prova1 - prova2", resultado)


class TestEstragoLinha89CondicaoMaior(unittest.TestCase):
    """Prova que a condicao > 4 nao pode virar > 5"""
    
    def test_exatamente_5_provas_com_sufixo(self):
        """Com exatamente 5 provas, o sufixo 'e mais 1' deve aparecer"""
        provas = {
            "a": {"x1.itm"},
            "b": {"x2.itm"},
            "c": {"x3.itm"},
            "d": {"x4.itm"},
            "e": {"x5.itm"},
        }
        certas = {"a": True, "b": True, "c": True, "d": True, "e": True}
        arquivos = {"x1.itm", "x2.itm", "x3.itm", "x4.itm", "x5.itm"}
        componentes = montar_componentes(arquivos, provas, certas)
        
        resultado = montar_resultado(componentes, provas, certas)
        # Com 5 provas, o sufixo deve ser "e mais 1"
        self.assertIn("e mais 1", resultado)


class TestEstragoLinha91MinusNoRetorno(unittest.TestCase):
    """Prova que o sinal de adicao no final do return nao pode virar subtracao"""
    
    def test_texto_termina_com_nova_linha(self):
        """O texto retornado deve terminar com nova linha"""
        provas = {"a": {"x.itm"}}
        certas = {"a": True}
        arquivos = {"x.itm"}
        componentes = montar_componentes(arquivos, provas, certas)
        
        resultado = montar_resultado(componentes, provas, certas)
        self.assertTrue(resultado.endswith("\n"))


if __name__ == "__main__":
    unittest.main()
