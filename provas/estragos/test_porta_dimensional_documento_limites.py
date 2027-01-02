"""Testes que pegam estragos na função documento."""
import unittest

import porta_dimensional as pd


def item_base(**sobre):
    """Cria um item mínimo para documento; sobrescreve o que for passado."""
    base = {
        "area": "AR0001",
        "de": [100, 100],
        "para": [200, 200],
        "casas": 10,
        "partida": 10,
        "descansa": True,
        "porta": [],
        "abre": False,
        "tem": {},
    }
    base.update(sobre)
    return base


def roda_documento(itens):
    """Chama documento e devolve a string completa."""
    return pd.documento(itens, len(itens), [])


class TestDocumentoEstragos(unittest.TestCase):
    """Cada teste prova um estrago: passa no correto, falha no estragado."""

    def test_estrago_linha_222_casas_igual_partida_com_porta(self):
        """
        Estrago 1: linha 222 troca <= por < em x["casas"] <= x["partida"] para a lista 'porta'.
        Entrada: item com casas == partida E porta não-vazia.
        Correto: entra em 'porta'. Estragado: fica de fora (pois 10 < 10 é falso).
        """
        itens = [
            item_base(casas=10, partida=10, porta=["Porta1"]),
        ]
        saida = roda_documento(itens)
        self.assertIn("## Por porta presa (1)", saida)
        self.assertIn("AR0001", saida)
        self.assertIn("Porta1", saida)

    def test_estrago_linha_223_preso_com_saida_sem_descansa(self):
        """
        Estrago 2: linha 223 troca 'and' por 'or' em not tem_saida(x) and not x["descansa"].
        Entrada: item COM saida (tem_saida=True) mas SEM descansa (descansa=False).
        Correto: NÃO entra em 'preso' (tem saida). Estragado: ENTRA em 'preso' (pois not descansa é True).
        """
        itens = [
            item_base(descansa=False, tem={"saida": ["AR0002>Saida1"]}),
        ]
        saida = roda_documento(itens)
        self.assertRegex(saida, r"descansar[^\n]*: 0\b")

    def test_estrago_linha_223_preso_sem_saida_com_descansa(self):
        """
        Estrago 2 (variante): item SEM saida mas COM descansa.
        Correto: NÃO entra em 'preso' (pode descansa). Estragado: ENTRA em 'preso' (pois not tem_saida é True).
        """
        itens = [
            item_base(descansa=True, tem={}),
        ]
        saida = roda_documento(itens)
        self.assertRegex(saida, r"descansar[^\n]*: 0\b")

    def test_estrago_linha_227_filtro_tem_entrada_invertido(self):
        """
        Estrago 3: linha 227 troca 't != "entrada"' por 't == "entrada"'.
        Entrada: item com tem contendo "entrada" E outro tipo (ex.: "gente") E porta não-vazia.
        Correto: tabela mostra "gente" e NÃO mostra "entrada".
        Estragado: tabela mostra "entrada" e NÃO mostra "gente".
        """
        itens = [
            item_base(casas=10, partida=10, porta=["Porta1"], tem={"entrada": ["Entrada1"], "gente": ["NPC1"]}),
        ]
        saida = roda_documento(itens)
        linhas_tabela = [l for l in saida.split("\n") if l.startswith("| AR0001 |")]
        self.assertEqual(len(linhas_tabela), 1)
        linha = linhas_tabela[0]
        self.assertNotIn("entrada", linha.lower(), "tabela não deve mostrar tipo 'entrada'")
        self.assertIn("gente", linha.lower(), "tabela deve mostrar tipo 'gente'")


if __name__ == "__main__":
    unittest.main()
