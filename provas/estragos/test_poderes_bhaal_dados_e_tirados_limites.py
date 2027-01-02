import struct
import unittest

import poderes_bhaal as b


def magia(*efs):
    d = bytearray(0x72 + 48 * len(efs))
    d[:4] = b"SPL "
    struct.pack_into("<I", d, 0x6A, 0x72)
    for i, (op, r) in enumerate(efs):
        struct.pack_into("<H", d, 0x72 + 48 * i, op)
        d[0x72 + 48 * i + 20:0x72 + 48 * i + 20 + len(r)] = r.encode()
    return bytes(d)


def cabecalho_minimo(assinatura, op, poder):
    d = bytearray(0x72)
    d[:4] = assinatura
    struct.pack_into("<I", d, 0x6A, 0x10)
    struct.pack_into("<H", d, 0x10, op)
    d[0x10 + 20:0x10 + 20 + len(poder)] = poder.encode()
    return bytes(d)


class TestesDadosETirados(unittest.TestCase):
    def test_aceita_spl_com_tamanho_igual_ao_cabecalho(self):
        dados = cabecalho_minimo(b"SPL ", 171, "SPIN101")
        self.assertEqual(b.dados_e_tirados(dados), ({"spin101"}, set()))

    def test_aceita_itm_de_114_bytes(self):
        dados = cabecalho_minimo(b"ITM ", 172, "SPIN649")
        self.assertEqual(b.dados_e_tirados(dados), (set(), {"spin649"}))

    def test_ignora_assinatura_invalida_com_tamanho_grande(self):
        dados = bytearray(magia((172, "SPIN101")))
        dados[:4] = b"CRE "
        self.assertEqual(b.dados_e_tirados(bytes(dados)), (set(), set()))

    def test_le_ultimo_efeito_no_limite_exato_do_arquivo(self):
        dados = magia((171, "SPIN822"))
        self.assertEqual(b.dados_e_tirados(dados), ({"spin822"}, set()))


if __name__ == "__main__":
    unittest.main()
