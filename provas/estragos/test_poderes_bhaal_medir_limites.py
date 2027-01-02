import struct
import unittest

import poderes_bhaal as b


def acao(n, num=0, nome=""):
    v = "0 0 0 0 0 0 0 0 0 0 0 0 0 \"\"OB\n"
    return f"AC\n{n}OB\n{v}OB\n{v}OB\n{v}{num} 0 0 0 0\"{nome}\" \"\" AC\n"


def bloco(acoes, cond="16399 1 0 0 0 \"GLOBALX\" \"\" OB\n"):
    return f"CR\nCO\nTR\n{cond}TR\nCO\nRS\nRE\n100{acoes}RE\nRS\nCR\n"


def magia(*efs):
    d = bytearray(0x72 + 48 * len(efs))
    d[:4] = b"SPL "
    struct.pack_into("<I", d, 0x6A, 0x72)
    for i, (op, r) in enumerate(efs):
        struct.pack_into("<H", d, 0x72 + 48 * i, op)
        d[0x72 + 48 * i + 20:0x72 + 48 * i + 20 + len(r)] = r.encode()
    return bytes(d)


class Leitor:
    """Leitor mínimo em memória: nomes de recurso sem extensao, bytes por arquivo."""

    def __init__(self, arquivos):
        self.a = {k.lower(): v for k, v in arquivos.items()}

    def nomes(self, ext):
        return sorted({n[: -len(ext) - 1] for n in self.a if n.endswith("." + ext)})

    def ler(self, nome, ext):
        v = self.a.get(f"{nome.lower()}.{ext}", b"")
        if ext == "bcs" and isinstance(v, str):
            return v.encode("latin-1")
        return v


def jogo(**arquivos):
    return Leitor(arquivos)


class TestMedirEstragos(unittest.TestCase):
    def test_linha97_and_torna_ler_vazio_e_esvazia_magias(self):
        # ler(n, ext) and b"" sempre devolve b"": magias fica vazio e dao perde quem da o poder
        l = jogo(**{"m.spl": magia((171, "SPIN101")), "x.bcs": bloco(acao(31, 0, "m"))})
        achados, dao = b.medir(l)
        self.assertEqual(achados, [])
        self.assertEqual(dao["spin101"], ["x"])

    def test_linha98_and_deixa_magia_que_so_tira_fora_de_magias(self):
        # d[0] and d[1]: magia que so tira (172) nao entra em magias, julgar nao acha nada
        l = jogo(**{"m.spl": magia((172, "SPIN101")), "bg2600.bcs": bloco(acao(31, 0, "m"))})
        achados, dao = b.medir(l)
        self.assertEqual(achados, [("bg2600 lanca m", {"spin101"}, "AVULSA")])
        self.assertEqual(dao["spin101"], [])

    def test_linha107_x_diferente_p_polui_dao_com_outro_poder(self):
        # a in DAR and x != p: quem da spin822 entra em dao["spin101"]
        l = jogo(**{"x.bcs": bloco(acao(279, 0, "spin822"))})
        achados, dao = b.medir(l)
        self.assertEqual(achados, [])
        self.assertEqual(dao["spin101"], [])

    def test_linha107_nao_dar_polui_dao_com_qualquer_acao(self):
        # a not in DAR and x == p: lancar spin101 entra em dao["spin101"]
        l = jogo(**{"x.bcs": bloco(acao(31, 0, "spin101"))})
        achados, dao = b.medir(l)
        self.assertEqual(achados, [])
        self.assertEqual(dao["spin101"], [])


if __name__ == "__main__":
    unittest.main()
