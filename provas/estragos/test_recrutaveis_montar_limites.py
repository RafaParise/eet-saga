#!/usr/bin/env python3
"""Testes que pegam as corrupções em montar()."""
import unittest

import recrutaveis as r


def mod(nome="Gavin NPC", jogos=("BG2EE", "EET"), sinais=("Quality mod",), categoria="npc", urls=None):
    if urls is None:
        urls = ["https://x/" + nome]
    return {"nome": nome, "jogos": list(jogos), "sinais": list(sinais), "categoria": categoria, "urls": urls, "texto": ""}


class MontarCorrupcoes(unittest.TestCase):
    """Cada teste prova uma corrupção: entrada que faz linha certa e errada divergem."""

    def test_montar_filtra_por_decisao_nao_por_motivo(self):
        """Corrupção 1: x[1]==d vira x[2]==d (compara motivo com decisão).
        Cria mod com decisão 'sim' e motivo que NÃO é 'sim' -> correto mostra, corrupção esconde."""
        mods = [mod(nome="Teste Sim", jogos=["BG2EE", "EET"])]  # decisão=sim, motivo="candidato: falta ler o instalador"
        texto, n = r.montar(mods)
        self.assertIn("| Teste Sim |", texto, "mod com decisão 'sim' deve aparecer na seção Sim")
        self.assertIn("## Sim (1)", texto)

    def test_montar_filtra_igualdade_nao_diferenca(self):
        """Corrupção 2: x[1]==d vira x[1]!=d (mostra o oposto).
        Cria mod 'sim' e mod 'nao' -> correto separa, corrupção mistura."""
        mods = [
            mod(nome="Sim Mod", jogos=["BG2EE", "EET"]),
            mod(nome="Nao Mod", jogos=["BG2EE", "EET"], sinais=["Mod to avoid or obsolete"]),
        ]
        texto, n = r.montar(mods)
        self.assertIn("| Sim Mod |", texto)
        self.assertIn("| Nao Mod |", texto)
        secao_nao = texto.split("## Não")[1].split("## ")[0] if "## Não" in texto else ""
        self.assertNotIn("Sim Mod", secao_nao, "mod 'sim' não deve vazar para seção Não")
        secao_sim = texto.split("## Sim")[1].split("## ")[0] if "## Sim" in texto else ""
        self.assertNotIn("Nao Mod", secao_sim, "mod 'nao' não deve vazar para seção Sim")

    def test_montar_prefere_url_github(self):
        """Corrupção 3: 'github.com' in u vira 'github.com' not in u (pega NÃO-github).
        Mod com URL github e não-github -> correto pega github, corrupção pega o outro."""
        mods = [mod(nome="Dual URL", urls=["https://github.com/autor/mod", "https://site.com/mod"])]
        texto, n = r.montar(mods)
        self.assertIn("github.com/autor/mod", texto, "deve preferir URL do GitHub")
        self.assertNotIn("site.com/mod", texto, "não deve usar URL não-GitHub quando GitHub existe")


if __name__ == "__main__":
    unittest.main()
