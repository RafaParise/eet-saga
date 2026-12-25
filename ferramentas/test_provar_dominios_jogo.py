"""Sem jogo: numero do kit, leitura do log da criacao e prazo do efeito gravado."""
import struct
import tempfile
import unittest
from pathlib import Path

import provar_dominios_jogo as d

TAB = "\n".join(["2DA V1.0", "*", " ROWNAME LOWER"] + [f"{40 + i}  {kit}  1 2 3 X 9 0x1 3 0x1" for i, kit in enumerate(d.k.KITS)])


class Prova(unittest.TestCase):
    def test_os_quinze_kits_com_classe_e_numero(self):
        t = d.casos(TAB)
        self.assertEqual(len(t), 15)
        self.assertEqual({x[0]: x[2] for x in t if x[0] in ("OHILMATER", "PL_HELM", "DARK_MOON")}, {"OHILMATER": 3, "PL_HELM": 6, "DARK_MOON": 20})
        self.assertEqual(t[0][3], 40)

    def test_kit_recusado_reprova(self):
        t = [("OHILMATER", 1, 3, 42), ("TALOS", 1, 3, 19), ("HELM", 1, 3, 20)]
        bom = "UVREF OFERECE {0} classe 3 sim: 3\nUVREF OFERECE {0} kit {1} sim: 19 42\nUVREF CRIADO {0} <<x>>"
        self.assertEqual(d.conferir_criacao(t, [bom.format(0, 42), bom.format(1, 19).replace("kit 19 sim", "kit 19 nao"), "nada"]),
                         [("OHILMATER", None), ("TALOS", "nao ofereceu kit 19"), ("HELM", "nao ofereceu classe 3, kit 20")])

    def test_prazo_da_ficha(self):
        ficha = bytearray(0x2D4 + 264)
        struct.pack_into("<II", ficha, 0x2C4, 0x2D4, 1)
        struct.pack_into("<I", ficha, 0x2D4 + 0x20, (1000 + 177) * 15)
        ficha[0x2D4 + 0x8C:0x2D4 + 0x93] = b"UVW214\0"
        self.assertEqual(d.duracoes(bytes(ficha), 1000, ("UVW214", "SPWI214")), {"UVW214": 177})
        self.assertEqual(d.duracoes(bytes(ficha), 1000, ("UVW231", "SPWI231")), {})

    def test_o_par_sai_da_instalacao_e_nao_de_numero_fixo(self):
        """25/12/2026: a Forca do Touro ganhou versao de sacerdote e a uvw214 sumiu; o numero muda a cada instalacao"""
        def spl(p1, p11, hostil=0, alvo=1):
            b = bytearray(0x72 + 80 + 96)
            struct.pack_into("<I", b, 0x18, hostil)
            struct.pack_into("<IHI", b, 0x64, 0x72, 2, 0x72 + 80)
            for i, (nv, pz) in enumerate(((1, p1), (11, p11))):
                b[0x72 + 40 * i + 0xC] = alvo
                struct.pack_into("<H", b, 0x72 + 40 * i + 0x10, nv)
                struct.pack_into("<HH", b, 0x72 + 40 * i + 0x1E, 1, i)
                struct.pack_into("<I", b, 0x72 + 80 + 48 * i + 0xE, pz)
            return bytes(b)
        magias = {"uvw231.spl": spl(60, 660), "uvw512.spl": spl(540, 660), "uvw116.spl": spl(60, 6000, hostil=0x400), "uvw411.spl": spl(60, 6000, alvo=4),
                  "uvw405.spl": spl(60, 84), "spwi999.spl": spl(60, 9000), "uvwm01.spl": spl(60, 9000)}
        with tempfile.TemporaryDirectory() as t:
            for n, b in magias.items():
                (Path(t) / n).write_bytes(b)
            solto = {x.name: x for x in Path(t).iterdir()}
            self.assertEqual(d.par(solto), ("UVW231", "SPWI231"))
            self.assertIsNone(d.par({n: x for n, x in solto.items() if n not in ("uvw231.spl", "uvw512.spl")}))


if __name__ == "__main__":
    unittest.main()
