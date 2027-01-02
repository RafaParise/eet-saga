"""Provas de mutacao para componentes: cada estrago tem um test_ que reprova."""
import cobertura_componentes as cc
import tempfile
import unittest
from pathlib import Path


def montar_jogo(tmp_path, linhas_log, registros=None):
    """Jogo falso: WeiDU.log + tp2 com BACKUP e pastas de componente. Retorna Path do jogo."""
    jogo = tmp_path / "jogo"
    jogo.mkdir()
    (jogo / "WeiDU.log").write_text("\n".join(linhas_log) + "\n", encoding="utf-8")
    if registros:
        for tp2, backup_rel, nums in registros:
            partes = tp2.replace("\\", "/").split("/")
            p = jogo
            for parte in partes[:-1]:
                p = p / parte
                p.mkdir(exist_ok=True)
            (p / partes[-1]).write_text(f"BACKUP ~{backup_rel}~\n", encoding="utf-8")
            for n in nums:
                (jogo / backup_rel / str(n)).mkdir(parents=True, exist_ok=True)
    return jogo


class TestComponentesMutantes(unittest.TestCase):

    def test_numero_do_componente_vem_do_grupo_numero_nao_do_nome(self):
        # estrago linha 75: int(m[3]) leria o nome "42" como numero do componente
        with tempfile.TemporaryDirectory() as d:
            jogo = montar_jogo(Path(d), ["~MOD~ #0 #5 // 42"])
            resultado = cc.componentes(jogo)
            self.assertEqual(resultado, [("MOD", 5, "42", set())])

    def test_registro_eh_preenchido_antes_de_procurar_pasta(self):
        # estrago linha 76: `if tp2 in pastas` nunca preenche e levanta KeyError
        with tempfile.TemporaryDirectory() as d:
            jogo = montar_jogo(Path(d), ["~MOD~ #0 #5 // Nome"])
            resultado = cc.componentes(jogo)
            self.assertEqual(len(resultado), 1)

    def test_pasta_do_componente_usa_igualdade_nao_diferenca(self):
        # estrago linha 78: `x.name != str(n)` pega a pasta errada e seus arquivos
        with tempfile.TemporaryDirectory() as d:
            jogo = montar_jogo(Path(d), ["~MOD~ #0 #5 // Nome"], [("MOD", "backup", [5, 99])])
            (jogo / "backup" / "99" / "MAPPINGS.5").write_text("override/x.itm\n", encoding="utf-8")
            resultado = cc.componentes(jogo)
            self.assertEqual(resultado[0][3], set())

    def test_mod_usa_primeiro_segmento_do_tp2(self):
        # estrago linha 79: split("/")[1] pegaria o segundo segmento ("SUB")
        with tempfile.TemporaryDirectory() as d:
            jogo = montar_jogo(Path(d), ["~MOD/sub~ #0 #5 // Nome"], [("MOD/sub", "backup", [5])])
            resultado = cc.componentes(jogo)
            self.assertEqual(resultado[0][0], "MOD")


if __name__ == "__main__":
    unittest.main()
