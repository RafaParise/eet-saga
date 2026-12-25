import struct
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import molde_personagens as mp  # noqa: E402
from test_origem_override import jogo_falso  # noqa: E402


def cre(itens, prof, v2=True):
    """itens: {posicao: (item, quantidade)}; prof: {tipo: pontos}."""
    d = bytearray(0x2D4)
    d[:8] = b"CRE V1.0"
    d[0x33] = 1 if v2 else 0
    d[0x234:0x237] = bytes((3, 1, 1))
    slots, corpo = [-1] * 40, b""
    for i, (pos, (item, qtd)) in enumerate(itens.items()):
        slots[mp.POSICOES.index(pos)] = i
        corpo += struct.pack("<8sHHHHI", item.encode(), 0, qtd, 0, 0, 0)
    efeitos = b""
    for tipo, pontos in prof.items():
        e = bytearray(264 if v2 else 48)
        if v2:
            struct.pack_into("<I", e, 0x08, 233)
            struct.pack_into("<iI", e, 0x14, pontos, tipo)
        else:
            struct.pack_into("<H", e, 0, 233)
            struct.pack_into("<iI", e, 4, pontos, tipo)
        efeitos += e
    osl = len(d)
    oit = osl + 80
    struct.pack_into("<5I", d, 0x2B8, osl, oit, len(itens), oit + len(corpo), len(prof))
    return bytes(d) + struct.pack("<40h", *slots) + corpo + efeitos


class Molde(unittest.TestCase):
    def test_le_itens_e_proficiencias_nas_duas_versoes_de_efeito(self):
        for v2 in (True, False):
            r = mp.ler_cre(cre({"arma1": ("SW1H41", 0), "aljava2": ("AROW08", 80)}, {104: 2, 90: 3}, v2))
            self.assertEqual(r["itens"], {"arma1": ("sw1h41", 0), "aljava2": ("arow08", 80)})
            self.assertEqual(r["prof"], {104: 2, 90: 3})
            self.assertEqual(r["nivel"], [3, 1, 1])

    def test_recusa_o_que_nao_e_cre(self):
        with self.assertRaises(ValueError):
            mp.ler_cre(b"ITM V1  " + bytes(800))

    def test_molde_diz_o_que_mudou_e_acha_o_nome_com_sublinhado_do_eet(self):
        with tempfile.TemporaryDirectory() as t:
            jogo = Path(t) / "jogo"
            velho, novo = cre({}, {90: 1}), cre({"arma1": ("SW1H41", 0)}, {90: 3})
            jogo_falso(jogo, [("KHALID", 0x3F1, velho), ("KHALID2", 0x3F1, velho), ("VICONI6_", 0x3F1, velho)])
            (jogo / "override").mkdir()
            (jogo / "override" / "Khalid.CRE").write_bytes(novo)
            (jogo / "lang" / "pt_BR").mkdir(parents=True)
            (jogo / "lang" / "pt_BR" / "dialog.tlk").write_bytes(b"TLK V1  " + struct.pack("<HII", 0, 0, 18))
            leitor = mp.Leitor(jogo)
            m = leitor.molde()
            self.assertTrue(m["Khalid"]["khalid"]["mudado"])
            self.assertFalse(m["Khalid"]["khalid2"]["mudado"])
            self.assertIn("viconi6_", m["Viconia"])
            texto = "\n".join(mp.linhas(m, leitor))
            self.assertIn("prof. MUDADA", texto)
            self.assertIn("ITEM NAO EXISTE", texto)


if __name__ == "__main__":
    unittest.main()
