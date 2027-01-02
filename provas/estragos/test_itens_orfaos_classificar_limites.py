import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import itens_orfaos as io_  # noqa: E402


def itm(nome, cat=0x10, flags=0, geral=None, ident=None):
    """Cria um .itm mínimo válido (>= 0x72, começa com ITM)."""
    d = bytearray(0x72)
    d[:8] = b"ITM V1  "
    ident = ident if ident is not None else nome
    geral = geral if geral is not None else nome
    struct.pack_into("<ii", d, 8, ident, geral)
    struct.pack_into("<IH", d, 0x18, flags, cat)
    struct.pack_into("<I", d, 0x60, 0)
    struct.pack_into("<IH", d, 0x64, 0x72, 0)
    return bytes(d)


def itm_curto(nome, cat=0x10):
    """Cria um .itm que começa com ITM mas tem tamanho < 0x72."""
    d = bytearray(0x50)
    d[:8] = b"ITM V1  "
    struct.pack_into("<ii", d, 8, nome, nome)
    struct.pack_into("<IH", d, 0x18, 0, cat)
    return bytes(d)


def itm_longo_sem_itm(nome, cat=0x10):
    """Cria um arquivo >= 0x72 que NÃO começa com ITM."""
    d = bytearray(0x80)
    d[:8] = b"XXXXXXXX"
    struct.pack_into("<ii", d, 8, nome, nome)
    struct.pack_into("<IH", d, 0x18, 0, cat)
    return bytes(d)


class Falso:
    def __init__(self, arq, tlk):
        self.arq, self.tlk = arq, tlk

    def nomes(self, ext):
        return sorted(n[:-4] for n in self.arq if n.endswith("." + ext))

    def ler(self, nome, ext):
        return self.arq[f"{nome}.{ext}"]

    def txt(self, i):
        return self.tlk[i] if 0 <= i < len(self.tlk) else ""


class TestMutantes(unittest.TestCase):
    """Testes que pegam os estragos."""

    def test_linha122_and_vira_or_rejeita_itm_curto(self):
        """Linha 122: 'and' virou 'or' - itm curto (<0x72) com 'ITM ' deve ser rejeitado."""
        tlk = ["Curto", "Valido"]
        arq = {
            "curto.itm": itm_curto(0),   # ITM mas < 0x72: certo rejeita, estragado aceita
            "valido.itm": itm(1),        # ITM válido e >= 0x72
        }
        v = {n: c for c, n, *_ in io_.classificar(Falso(arq, tlk))}
        self.assertNotIn("curto", v, "itm curto deve ser rejeitado pelo tamanho")
        self.assertEqual(v.get("valido"), "OCULTO")

    def test_linha122_and_vira_or_rejeita_sem_itm(self):
        """Linha 122: 'and' virou 'or' - arquivo longo sem 'ITM ' deve ser rejeitado."""
        tlk = ["LongoSemITM", "Valido"]
        arq = {
            "longo.itm": itm_longo_sem_itm(0),  # >= 0x72 mas não começa com ITM
            "valido.itm": itm(1),
        }
        v = {n: c for c, n, *_ in io_.classificar(Falso(arq, tlk))}
        self.assertNotIn("longo", v, "arquivo sem ITM deve ser rejeitado")
        self.assertEqual(v.get("valido"), "OCULTO")

    def test_linha124_in_vira_not_in_inverte_equip(self):
        """Linha 124: 'in EQUIPAMENTO' virou 'not in' - inverte flag de equipamento."""
        tlk = ["Adaga", "Dardo", "Valido"]
        arq = {
            "adaga.itm": itm(0, cat=0x10),   # 0x10 IN EQUIPAMENTO
            "dardo.itm": itm(1, cat=0x18),   # 0x18 NOT IN EQUIPAMENTO
            "valido.itm": itm(2),
        }
        v = {n: (c, e) for c, n, _nm, e, _q in io_.classificar(Falso(arq, tlk))}
        self.assertTrue(v["adaga"][1], "adaga (cat 0x10) deve ser equipamento")
        self.assertFalse(v["dardo"][1], "dardo (cat 0x18) NÃO deve ser equipamento")

    def test_linha124_or_vira_and_nome_so_ident(self):
        """Linha 124: 'or' virou 'and' - nome só no ident deve ser usado (certo) vs vazio (estragado)."""
        tlk = ["NomeIdent", "Valido"]
        arq = {
            "soident.itm": itm(0, ident=0, geral=-1),  # ident=0 (tem nome), geral=-1 (inválido)
            "valido.itm": itm(1),
        }
        v = {n: c for c, n, *_ in io_.classificar(Falso(arq, tlk))}
        self.assertEqual(v.get("soident"), "OCULTO", "item com nome só no ident deve ser classificado")

    def test_linha124_or_vira_and_nome_so_geral(self):
        """Linha 124: 'or' virou 'and' - nome só no geral deve ser usado (certo) vs vazio (estragado)."""
        tlk = ["NomeGeral", "Valido"]
        arq = {
            "sogeral.itm": itm(0, ident=-1, geral=0),  # ident=-1 (inválido), geral=0 (tem nome)
            "valido.itm": itm(1),
        }
        v = {n: c for c, n, *_ in io_.classificar(Falso(arq, tlk))}
        self.assertEqual(v.get("sogeral"), "OCULTO", "item com nome só no geral deve ser classificado")


if __name__ == "__main__":
    unittest.main()
