import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import auditar_fichas as af  # noqa: E402


def itm(cat, nao=0, icone="i", ataque=1, desenho="H1", nome_item="nome_item"):
    d = bytearray(0x72 + 0x38)
    d[:8] = b"ITM V1  "
    struct.pack_into("<HI", d, 0x1C, cat, nao)
    d[0x22:0x24] = desenho.encode()
    d[0x3A:0x3A + len(icone)] = icone.encode()
    struct.pack_into("<IH", d, 0x64, 0x72, 1)
    d[0x72] = ataque
    d[0x08:0x08+8] = nome_item.encode().ljust(8, b"\0")
    return af.ler_item(bytes(d))


ITENS = {
    "espada": itm(0x14, 1 << 18),
    "elmo": itm(0x07),
    "arco": itm(0x0F, 4),
    "arcomag": itm(0x0F, 2),
    "flecha": itm(0x05),
    "garra": itm(0x14, icone="", nome_item="garra"),
    "santo": itm(0x14, 2),
    "anao": itm(0x07, 1 << 27),
}


class LeitorFalso:
    """Leitor mínimo que lê de um dicionário {nome: bytes}."""

    def __init__(self, arquivos):
        self._arqs = {}
        for k, v in arquivos.items():
            self._arqs[k.lower()] = v

    def nomes(self, ext):
        return [n for n in self._arqs if n.endswith("." + ext)]

    def ler(self, nome, ext):
        return self._arqs.get((nome + "." + ext).lower(), b"")


class TestLevantarKitlist(unittest.TestCase):
    """Testes que pegam estragos na leitura do kitlist.2da (linhas 183-184)."""

    def test_kitlist_linha_com_exatos_10_campos(self):
        """Linha com exatamente 10 campos: original aceita, estrago 1 (>) rejeita."""
        kitlist = (
            "2DA V1.0\n"
            "*\n"
            " 1 2 3 4 5 6 7 8 9\n"
            "1 KIT1 0 0 0 0 0 0x4 0 0\n"
        )
        l = LeitorFalso({"kitlist.2da": kitlist.encode("latin-1")})
        itens, fichas = af.levantar(l)
        self.assertIn(1, af.KITS)
        self.assertEqual(af.KITS[1], 0x4)

    def test_kitlist_segundo_campo_nao_e_numero(self):
        """Segundo campo não numérico: original usa x[0], estrago 3 (x[1]) falha."""
        kitlist = (
            "2DA V1.0\n"
            "*\n"
            " 1 2 3 4 5 6 7 8 9\n"
            "5 NOME_KIT 0 0 0 0 0 0x8 0 0\n"
        )
        l = LeitorFalso({"kitlist.2da": kitlist.encode("latin-1")})
        itens, fichas = af.levantar(l)
        self.assertIn(5, af.KITS)
        self.assertEqual(af.KITS[5], 0x8)


class TestLevantarItemFormato(unittest.TestCase):
    """Testes que pegam estrago na leitura de itens (linha 187)."""

    def test_item_nao_itm_tamanho_grande_original_rejeita(self):
        """Arquivo não-ITM com tamanho >= 0x72: original rejeita, estrago 4 (or) aceita."""
        # Arquivo com 0x80 bytes, não começa com "ITM "
        nao_itm = bytearray(0x80)
        nao_itm[:4] = b"XXXX"
        l = LeitorFalso({"lixo.itm": bytes(nao_itm)})
        itens, fichas = af.levantar(l)
        # Original: d[:4] == b"ITM " and len(d) >= 0x72 -> False (rejeita)
        # Estrago 4: d[:4] == b"ITM " or len(d) >= 0x72 -> True (aceita)
        self.assertEqual(len(itens), 0)

    def test_item_itm_tamanho_pequeno_original_rejeita(self):
        """Arquivo ITM com tamanho < 0x72: original rejeita, estrago 4 (or) aceita."""
        itm_pequeno = bytearray(0x50)
        itm_pequeno[:4] = b"ITM "
        l = LeitorFalso({"pequeno.itm": bytes(itm_pequeno)})
        itens, fichas = af.levantar(l)
        # Original: d[:4] == b"ITM " and len(d) >= 0x72 -> False (rejeita)
        # Estrago 4: d[:4] == b"ITM " or len(d) >= 0x72 -> True (aceita)
        self.assertEqual(len(itens), 0)


class TestLevantarIntegracaoKitlist(unittest.TestCase):
    """Teste de integração focado em kitlist."""




if __name__ == "__main__":
    unittest.main()
