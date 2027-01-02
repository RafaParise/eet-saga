"""test_novo.py - prova que pega os estragos em varrer (linhas 50 e 51)"""
import struct
import tempfile
import unittest
from pathlib import Path

import cores_que_fecham as c


def _chitin_key_vazio():
    """chitin.key mínimo: 0 bifs, 0 recursos."""
    return b"KEY V1  " + struct.pack("<IIII", 0, 0, 20, 20)


def _tlk_vazio():
    """TLK V1 mínimo: 0 strings."""
    return b"TLK V1  " + struct.pack("<HII", 0, 0, 18)


def _bmp_gradientes(n):
    """BMP mínimo com altura n (gradientes). 54 bytes."""
    # BITMAPFILEHEADER (14 bytes) + BITMAPINFOHEADER (40 bytes)
    # offset 0x16 (22) = altura (signed int)
    return (
        b"BM" + struct.pack("<IHHI", 54, 0, 0, 54)  # file header (14 bytes)
        + struct.pack("<IiiHHIIIIII", 40, 1, n, 1, 8, 0, 0, 0, 0, 0, 0)  # info header (40 bytes)
    )


def _item_com_efeitos(efeitos):
    """Cria ITM com lista de efeitos [(op, a, b), ...]. Cada efeito = 48 bytes."""
    num = len(efeitos)
    tamanho = 0x72 + 48 * num
    d = bytearray(tamanho)
    d[:8] = b"ITM V1  "
    struct.pack_into("<I", d, 0x6A, 0x72)  # offset da tabela de efeitos
    for i, (op, a, b) in enumerate(efeitos):
        p = 0x72 + 48 * i
        # <HBBII = opcode(u16), target(u8), power(u8), param1(u32), param2(u32)
        struct.pack_into("<HBBII", d, p, op, 1, 2, a, b)
    return bytes(d)


class TestVarrerEstragos(unittest.TestCase):
    def _criar_jogo_temporario(self, arquivos_override):
        """Cria pasta de jogo temporária com chitin.key, TLK, BMP e override."""
        tmp = Path(tempfile.mkdtemp())
        # chitin.key
        (tmp / "chitin.key").write_bytes(_chitin_key_vazio())
        # TLK
        (tmp / "lang" / "pt_BR").mkdir(parents=True)
        (tmp / "lang" / "pt_BR" / "dialog.tlk").write_bytes(_tlk_vazio())
        # BMP com 100 gradientes
        (tmp / "override").mkdir(parents=True)
        (tmp / "override" / "mpal256.bmp").write_bytes(_bmp_gradientes(100))
        # arquivos de teste na override
        for nome, conteudo in arquivos_override.items():
            (tmp / "override" / nome).write_bytes(conteudo)
        return tmp

    def test_linha_50_or_vs_and_detecta_efeito_ruim_em_arquivo_valido(self):
        """Linha 50: 'or b\"\"' correto vs 'and b\"\"' estragado.
        Cria arquivo ITM com efeito de cor ruim (opcode 7, lugar inválido).
        Correto: lê arquivo, acha efeito ruim → achados não vazio.
        Estragado: passa b\"\" para efeitos() → lista vazia → achados vazio.
        """
        # Efeito ruim: opcode 7 (gradiente), cor 50, lugar 0x77 (inválido, não está em LUGARES)
        itm_ruim = _item_com_efeitos([(7, 50, 0x77)])

        pasta = self._criar_jogo_temporario({"teste_ruim.itm": itm_ruim})
        g, vistos, achados = c.varrer(pasta)

        # Correto: 100 gradientes lidos, 1 efeito de cor visto, 1 arquivo com defeito
        self.assertEqual(g, 100)
        self.assertEqual(vistos, 1)
        self.assertIn(("teste_ruim", "itm"), achados)
        self.assertEqual(len(achados[("teste_ruim", "itm")]), 1)
        op, cor, lugar = achados[("teste_ruim", "itm")][0]
        self.assertEqual((op, cor, lugar & 0xFF), (7, 50, 0x77))

    def test_linha_51_in_vs_not_in_conta_apenas_efeitos_de_cor(self):
        """Linha 51: 'in COR' correto vs 'not in COR' estragado.
        Cria arquivo ITM com 2 efeitos de cor (opcodes 7 e 8) + 1 não-cor (opcode 99).
        Correto: vistos = 2 (conta só opcodes en COR).
        Estragado: vistos = 1 (conta só opcode 99 que NÃO está em COR).
        """
        # 2 efeitos de cor válidos (lugar 0 = corpo, dentro de LUGARES; cor < 100 gradientes)
        # 1 efeito não-cor (opcode 99)
        itm_misto = _item_com_efeitos([
            (7, 10, 0),   # cor: gradiente, lugar válido
            (8, 20, 0),   # cor: cor sólida, lugar válido
            (99, 0, 0),   # não-cor
        ])
        pasta = self._criar_jogo_temporario({"teste_misto.itm": itm_misto})
        g, vistos, achados = c.varrer(pasta)

        # Correto: 100 gradientes, 2 efeitos de cor vistos, nenhum ruim
        self.assertEqual(g, 100)
        self.assertEqual(vistos, 2)
        self.assertEqual(achados, {})


if __name__ == "__main__":
    unittest.main()
