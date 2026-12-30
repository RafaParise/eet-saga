"""Sem jogo: imagens falsas, um jogo de mentira e a lista em Lua."""
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from PIL import Image

import retratos_racas as r


def desenho(k):
    im = Image.new("RGB", (512, 768))
    im.putdata([((x * (k + 2)) % 256, (y * (k + 3)) % 256, (x * y >> k) % 256) for y in range(768) for x in range(512)])
    return im


class RetratosDasRacas(unittest.TestCase):
    def setUp(self):
        self.t = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.t)
        self.png, self.jpg, self.mod = self.t / "png", self.t / "jpg", self.t / "mod"
        self.png.mkdir()
        self.mod.mkdir()
        for k, x in enumerate(r.itens()):
            desenho(k).save(self.png / f"{r.arquivo(x['nome'])}.png")

    def jogo(self):
        r.guardar(self.png, self.jpg)
        r.montar(self.mod, self.jpg)
        ov = self.t / "jogo/override"
        ov.mkdir(parents=True)
        for p in (self.mod / "dados/retratos/bmp").iterdir():
            shutil.copy2(p, ov)
        acrescimo = re.search(r"^APPEND ~M_ZZRET\.lua~ ~(.*)~$", (self.mod / "dados/retratos/lista.tpa").read_text(), re.M | re.S)[1]
        (ov / "M_ZZRET.lua").write_text("portraits =\n{\n\t{'BERSE', 2},\n}\n" + acrescimo + "\n")
        (self.t / "jogo/WeiDU.log").write_text("~UNIVO_APARENCIA/UNIVO_APARENCIA.TP2~ #0 #4 // Retratos\n")
        return self.t / "jogo"

    def test_um_homem_e_uma_mulher_de_cada_raca_com_nome_que_cabe(self):
        xs = r.itens()
        self.assertEqual(sorted(x["sexo"] for x in xs), [1, 1, 1, 2, 2, 2])
        self.assertEqual(len({x["base"] for x in xs}), 6)
        self.assertTrue(all(len(x["base"]) <= 7 for x in xs))  # sobra uma letra para o S, M ou L

    def test_instalado_confere(self):
        self.assertEqual(r.conferir(self.jogo()), [])

    def test_falta_de_desenho_nao_grava_nada(self):
        next(self.png.iterdir()).unlink()
        with self.assertRaises(SystemExit):
            r.guardar(self.png, self.jpg)
        self.assertFalse(self.jpg.exists())
        with self.assertRaises(SystemExit):
            r.montar(self.mod, self.jpg)

    def test_aponta_lista_tamanho_e_rosto_repetido(self):
        j = self.jogo()
        ov = j / "override"
        Image.new("RGB", (10, 10)).save(ov / "UVRTPFS.bmp")
        shutil.copy2(ov / "UVRTMML.bmp", ov / "BERSEL.bmp")
        (ov / "M_ZZRET.lua").write_text((ov / "M_ZZRET.lua").read_text().replace("{'UVRTLM', 1}, ", ""))
        f = "\n".join(r.conferir(j))
        for parte in ("UVRTPFS.bmp falta", "mesmo rosto que BERSE", "UVRTLM aparece 0"):
            self.assertIn(parte, f)

    @unittest.skipUnless(shutil.which("lua") or shutil.which("luajit"), "sem lua")
    def test_a_lista_roda_em_lua(self):
        t = (self.jogo() / "override/M_ZZRET.lua").read_text() + "\nprint(#portraits, portraits[7][1], portraits[7][2])"
        p = subprocess.run([shutil.which("lua") or shutil.which("luajit"), "-"], input=t, capture_output=True, text=True)
        self.assertEqual(p.stdout.split(), ["7", "UVRTMF", "2"], p.stderr)


if __name__ == "__main__":
    unittest.main()
