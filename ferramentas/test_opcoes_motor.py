import subprocess
import shutil
import unittest

import iwd2_menus
import opcoes_motor as o


class Opcoes(unittest.TestCase):
    def test_textos_completos(self):
        self.assertEqual(o.faltas_dos_textos(), [])

    def test_uma_opcao_tem_um_destino_so(self):
        nomes = [t[1] for t in o.TELA]
        self.assertEqual([n for n in nomes if n in o.FORA or n in o.NATIVAS], [])
        self.assertEqual([n for n in o.FORA if n in o.NATIVAS], [])

    def test_opcao_desconhecida_e_oculta(self):
        d = dict(secao="Game Options", campo=0x7d00, usa={"X::Y"})
        self.assertEqual(o.onde("Opção Nova do Motor", d, "")[0], "OCULTA")
        self.assertEqual(o.onde("Opção Nova do Motor", {**d, "usa": set()}, "")[0], "fora")

    def test_na_tabela_mas_fora_do_jogo_e_oculta(self):
        d = dict(secao="Game Options", campo=1, usa={"X"})
        self.assertEqual(o.onde("Show AOE", d, "")[0], "OCULTA")
        self.assertEqual(o.onde("Show AOE", d, "'OPTIONS_UVTODAS' 'Show AOE'")[0], "tela")

    def test_pagina_nasce_da_tabela(self):
        m = iwd2_menus.menus()
        jogo = m["OPTIONS_GAMEPLAY"]
        for t in o.TELA:
            self.assertIn(f"'{t[1]}'", jogo)
        self.assertNotIn("ui2Dif", "".join(m.values()))
        self.assertIn("OPTIONS_UVTODAS", m["ESC_MENU"])
        self.assertIn("OPTIONS_UVTODAS", m["START_OPTIONS"])
        self.assertIn("flushDeferredOptions() Infinity_ShutdownGame()", m["ESC_MENU"])

    @unittest.skipUnless(shutil.which("luajit"), "sem luajit")
    def test_lua_compila(self):
        trecho = iwd2_menus.OPCOES_LUA.strip().strip("`")
        self.assertEqual(subprocess.run(["luajit", "-e", "assert(loadstring(io.read('*a')))"], input=trecho, text=True, capture_output=True).stderr, "")


if __name__ == "__main__":
    unittest.main()
