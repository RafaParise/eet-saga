import struct
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import molde_personagens as mp  # noqa: E402
from test_origem_override import jogo_falso  # noqa: E402


def cre(itens, prof, v2=True, nivel=None):
    """itens: {posicao: (item, quantidade)}; prof: {tipo: pontos}; nivel: lista de 3 bytes."""
    d = bytearray(0x2D4)
    d[:8] = b"CRE V1.0"
    d[0x33] = 1 if v2 else 0
    if nivel is None:
        nivel = (3, 1, 1)
    d[0x234:0x237] = bytes(nivel)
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


class LinhasEstragos(unittest.TestCase):
    def test_estrago_linha_133_nivel_todos_zero_mostra_zero(self):
        """Linha 133: join vazio + or '0' deve dar '0'; estragado (and '0') dá ''."""
        with tempfile.TemporaryDirectory() as t:
            jogo = Path(t) / "jogo"
            # CRE com nivel (0, 0, 0) -> join vazio
            c = cre({}, {90: 1}, nivel=(0, 0, 0))
            jogo_falso(jogo, [("IMOEN", 0x3F1, c)])
            (jogo / "override").mkdir()
            (jogo / "lang" / "pt_BR").mkdir(parents=True)
            (jogo / "lang" / "pt_BR" / "dialog.tlk").write_bytes(
                b"TLK V1  " + struct.pack("<HII", 0, 0, 18)
            )
            leitor = mp.Leitor(jogo)
            m = leitor.molde()
            texto = "\n".join(mp.linhas(m, leitor))
            # Original: "nv 0", Estragado: "nv " (vazio)
            self.assertIn("nv 0", texto)

    def test_estrago_linha_136_prof_mudada_mostra_marcador_certo(self):
        """Linha 136: antes != prof -> ' (prof. MUDADA)'; estragado (==) -> ' (prof. original)'."""
        with tempfile.TemporaryDirectory() as t:
            jogo = Path(t) / "jogo"
            # Original no .bif: prof {90: 1}
            # Override: prof {90: 3} -> diferente
            velho = cre({}, {90: 1})
            novo = cre({}, {90: 3})
            jogo_falso(jogo, [("KHALID", 0x3F1, velho)])
            (jogo / "override").mkdir()
            (jogo / "override" / "Khalid.CRE").write_bytes(novo)
            (jogo / "lang" / "pt_BR").mkdir(parents=True)
            (jogo / "lang" / "pt_BR" / "dialog.tlk").write_bytes(
                b"TLK V1  " + struct.pack("<HII", 0, 0, 18)
            )
            leitor = mp.Leitor(jogo)
            m = leitor.molde()
            texto = "\n".join(mp.linhas(m, leitor))
            # Original: " (prof. MUDADA)", Estragado: " (prof. original)"
            self.assertIn(" (prof. MUDADA)", texto)
            self.assertNotIn(" (prof. original)", texto)


if __name__ == "__main__":
    unittest.main()
