#!/usr/bin/env python3
"""Testes que expõem os 4 estragos na função colher."""
import struct
import tempfile
import unittest
from pathlib import Path

import magias_iguais as g


def make_spl_header(nivel=1, fx=0x88, habilidade_off=0x64, n_habilidades=1):
    """Cria um cabeçalho .SPL V2.0 mínimo (256 bytes)."""
    d = bytearray(0x100)
    d[0:4] = b"SPL "
    d[4:8] = b"V2.0"
    struct.pack_into("<i", d, 0x08, 1)      # strref do nome
    struct.pack_into("<H", d, 0x0C, nivel)  # nível
    struct.pack_into("<I", d, 0x64, habilidade_off)  # offset das habilidades
    struct.pack_into("<H", d, 0x68, n_habilidades)   # qtd de habilidades
    struct.pack_into("<I", d, 0x6A, fx)              # offset dos efeitos
    struct.pack_into("<H", d, 0x6E, 0)               # qtd de efeitos (não usado em spl)
    return d


def make_ability(d, offset, nivel_min=1, n_efeitos=0, i_efeito=0):
    """Escreve uma habilidade no offset dado (40 bytes)."""
    struct.pack_into("<H", d, offset + 0x10, nivel_min)
    struct.pack_into("<HH", d, offset + 0x1E, n_efeitos, i_efeito)


def make_effect(d, offset, op=12, alvo=2, p1=0, p2=0, quando=0, dur=0, pr1=100, pr2=1, res=b"", dados=0, lados=0, sv=0, sb=0, esp=0):
    """Escreve um efeito (48 bytes) no offset dado. esp em offset+0x2C."""
    struct.pack_into("<HBBiiBBiBB8siiii", d, offset,
                     op, alvo, 0, p1, p2, quando, 0, dur, pr1, pr2, res.ljust(8, b"\0")[:8], dados, lados, sv, sb)
    struct.pack_into("<I", d, offset + 0x2C, esp)


def make_eff_v2(op=12, alvo=2, p1=0, p2=0, quando=0, dur=0, res=b"", dados=0, lados=0, sv=0, sb=0, esp=0, pr1=100, pr2=1):
    """Cria um arquivo .EFF V2.0 mínimo (256 bytes), offsets conforme efeito_eff()."""
    d = bytearray(0x100)
    d[0:4] = b"EFF "
    d[4:8] = b"V2.0"
    struct.pack_into("<i", d, 0x08, 1)  # strref
    struct.pack_into("<I", d, 0x10, op)  # op
    struct.pack_into("<I", d, 0x14, alvo)  # alvo
    struct.pack_into("<I", d, 0x1C, p1)  # p1
    struct.pack_into("<I", d, 0x20, p2)  # p2
    struct.pack_into("<Ii", d, 0x24, quando, dur)  # quando, dur
    struct.pack_into("<H", d, 0x28, pr1)  # pr1
    struct.pack_into("<H", d, 0x2A, pr2)  # pr2
    d[0x30:0x38] = res.ljust(8, b"\0")[:8]  # res (8 bytes)
    struct.pack_into("<i", d, 0x38, dados)  # dados (signed int)
    struct.pack_into("<i", d, 0x3C, lados)  # lados (signed int)
    struct.pack_into("<I", d, 0x40, sv)  # sv
    struct.pack_into("<I", d, 0x44, sb)  # sb
    struct.pack_into("<I", d, 0x48, esp)  # esp
    return d


def make_itm_header(n_abilities=1, abilities_off=0x64, n_equip=0, i_equip=0):
    """Cria um cabeçalho .ITM V2.0 mínimo (256 bytes)."""
    d = bytearray(0x100)
    d[0:4] = b"ITM "
    d[4:8] = b"V2.0"
    struct.pack_into("<i", d, 0x08, 1)           # strref
    struct.pack_into("<IH", d, 0x64, abilities_off, n_abilities)  # habilidades
    struct.pack_into("<HH", d, 0x6E, i_equip, n_equip)            # efeitos enquanto equipada
    return d


def make_ability_itm(d, offset, tipo=0, lados=0, dados=0, bonus=0, n_efeitos=0, i_efeito=0):
    """Escreve uma habilidade de item no offset dado."""
    struct.pack_into("<B", d, offset + 0x16, lados)
    struct.pack_into("<B", d, offset + 0x18, dados)
    struct.pack_into("<hH", d, offset + 0x1A, bonus, tipo)
    struct.pack_into("<HH", d, offset + 0x1E, n_efeitos, i_efeito)


class TestEstragoLinha88(unittest.TestCase):
    """Estrago linha 88: fx = struct.unpack_from('<I', d, 0x6A)[0] if ext == 'eff' else 0
    Original: para .eff, fx=0; para .spl/.itm, lê do arquivo.
    Estragado: para .eff, lê do arquivo; para .spl/.itm, fx=0.
    Prova: arquivo .eff com fx != 0 no offset 0x6A, efeitos nesse offset.
    """

    def test_colher_eff_com_fx_nao_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)

            # Cria .eff com formato EFF V2.0 válido (op=12, dano 5d6)
            # mas com lixo no offset 0x6A = 0x80
            eff_data = make_eff_v2(op=12, p1=5, dados=5, lados=6, res=b"test", esp=0)
            struct.pack_into("<I", eff_data, 0x6A, 0x80)
            # Em 0x80, coloca um efeito SPL diferente (op=17, cura 10)
            make_effect(eff_data, 0x80, op=17, p1=10)

            eff_file = tmp / "test.eff"
            eff_file.write_bytes(eff_data)

            def ler(nome, ext):
                if ext == "eff":
                    return eff_file.read_bytes()
                return b""

            # Original: usa efeito_eff -> op=12, dano 5d6
            # Estragado: lê fx=0x80, lê efeito SPL em 0x80 -> op=17, cura 10
            fx = g.colher(ler, "saga", "test", 1, ext="eff")

            self.assertEqual(len(fx), 1)
            self.assertEqual(fx[0]["op"], 12)
            self.assertEqual(fx[0]["dados"], 5)
            self.assertEqual(fx[0]["lados"], 6)


class TestEstragoLinha95(unittest.TestCase):
    """Estrago linha 95: lados, dados = d[o - 0x16], d[o + 0x18]
    Original: lados = d[o + 0x16], dados = d[o + 0x18]
    Estragado: lados = d[o - 0x16] (offset negativo!), dados = d[o + 0x18]
    Prova: item com habilidade onde o+0x16 tem valor conhecido, o-0x16 tem outro.
    """

    def test_colher_itm_lados_dados_corretos(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)

            itm_data = make_itm_header(n_abilities=1, abilities_off=0x64)
            make_ability_itm(itm_data, 0x64, lados=7, dados=8, bonus=1, tipo=1, n_efeitos=0)

            # Coloca lixo em 0x4E (o-0x16) = 99
            itm_data[0x4E] = 99

            itm_file = tmp / "test.itm"
            itm_file.write_bytes(itm_data)

            def ler(nome, ext):
                if ext == "itm":
                    return itm_file.read_bytes()
                return b""

            fx = g.colher(ler, "saga", "test", 1, ext="itm")

            arma = [e for e in fx if e["op"] == "arma"]
            self.assertEqual(len(arma), 1)
            self.assertEqual(arma[0]["lados"], 7)
            self.assertEqual(arma[0]["dados"], 8)
            self.assertEqual(arma[0]["p1"], 1)
            self.assertEqual(arma[0]["p2"], 1)


class TestEstragoLinha102(unittest.TestCase):
    """Estrago linha 102: fx + 49 * (i + z) em vez de fx + 48 * (i + z)
    Original: stride 48 bytes por efeito (tamanho correto de efeito SPL)
    Estragado: stride 49 bytes
    Prova: item com múltiplos efeitos "enquanto equipada" (q>0 em 0x6E).
    """

    def test_colher_itm_efeitos_enquanto_equipada_stride(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)

            itm_data = make_itm_header(n_abilities=0, n_equip=2, i_equip=0)
            struct.pack_into("<I", itm_data, 0x6A, 0x80)

            # Efeito 0 em 0x80: op=12, dano 3d6
            make_effect(itm_data, 0x80, op=12, p1=3, dados=3, lados=6)
            # Efeito 1 em 0xB0 (0x80 + 48): op=17, cura 5
            make_effect(itm_data, 0xB0, op=17, p1=5)

            itm_file = tmp / "test.itm"
            itm_file.write_bytes(itm_data)

            def ler(nome, ext):
                if ext == "itm":
                    return itm_file.read_bytes()
                return b""

            fx = g.colher(ler, "saga", "test", 1, ext="itm")

            ops = [e["op"] for e in fx]
            self.assertEqual(ops.count(12), 1)
            self.assertEqual(ops.count(17), 1)


class TestEstragoLinha116(unittest.TestCase):
    """Estrago linha 116: if segue or e["res"]: em vez de if segue and e["res"]:
    Original: segue efeito externo SOMENTE se tem segue (op em SEGUE) E tem res (nome do recurso)
    Estragado: segue se tem segue OU tem res
    Prova: efeito com res mas sem segue (op não está em SEGUE) -> não deve seguir.
    """

    def test_colher_nao_segue_sem_segue_mesmo_com_res(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)

            # Cria "test.spl" com efeito que tem res, mas op=12 não está em SEGUE["saga"]
            spl_data = make_spl_header(fx=0x88, habilidade_off=0x64, n_habilidades=1)
            make_ability(spl_data, 0x64, nivel_min=1, n_efeitos=1, i_efeito=0)
            # Efeito em 0x88: op=12, res="testb" (op=12 NÃO está em SEGUE["saga"])
            make_effect(spl_data, 0x88, op=12, p1=10, dados=1, lados=6, res=b"testb")

            spl_file = tmp / "test.spl"
            spl_file.write_bytes(spl_data)

            # Cria "testb.spl" com um efeito que só deve ser lido se segue for True
            splb_data = make_spl_header(fx=0x88, habilidade_off=0x64, n_habilidades=1)
            make_ability(splb_data, 0x64, nivel_min=1, n_efeitos=1, i_efeito=0)
            # Efeito em 0x88: op=999, res="testb" (op=999 não está em SEGUE["saga"], mas tem res)
            make_effect(splb_data, 0x88, op=999, p1=999, res=b"testb")

            splb_file = tmp / "testb.spl"
            splb_file.write_bytes(splb_data)

            def ler(nome, ext):
                if ext == "spl":
                    if nome == "test":
                        return spl_file.read_bytes()
                    elif nome == "testb":
                        return splb_file.read_bytes()
                return b""

            fx = g.colher(ler, "saga", "test", 1, ext="spl")

            ops = [e["op"] for e in fx]
            self.assertEqual(ops, [12])  # Não segue testb porque op=12 não está em SEGUE
            self.assertNotIn(999, ops)  # Não deve ler o arquivo testb.spl


if __name__ == "__main__":
    unittest.main()
