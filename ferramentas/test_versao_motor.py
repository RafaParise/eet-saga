"""Testes do versao_motor.py com um ELF mínimo montado aqui (nenhum arquivo de jogo)."""
import os
import struct
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import versao_motor  # noqa: E402


def elf(simbolos, bss=("Hotfix",)):
    """ELF64 com .data (valores), .bss, .symtab, .strtab, .shstrtab. simbolos: {campo: valor}."""
    data_addr, bss_addr = 0x1000, 0x2000
    data = b"".join(struct.pack("<i", v) for c, v in simbolos.items() if c not in bss)
    strtab, syms, pos = b"\0", [b"\0" * 24], 0
    for c in simbolos:
        nome = ("_ZN7CChitin%d%sE" % (len("m_nVersion" + c), "m_nVersion" + c)).encode()
        if c in bss:
            shndx, val = 2, bss_addr
        else:
            shndx, val = 1, data_addr + pos
            pos += 4
        syms.append(struct.pack("<IBBHQQ", len(strtab), 0x11, 0, shndx, val, 4))
        strtab += nome + b"\0"
    symtab = b"".join(syms)
    shstr = b"\0.data\0.bss\0.symtab\0.strtab\0.shstrtab\0"
    off_data = 64
    off_sym = off_data + len(data)
    off_str = off_sym + len(symtab)
    off_shs = off_str + len(strtab)
    off_sh = off_shs + len(shstr)
    sh = [b"\0" * 64,
          struct.pack("<IIQQQQIIQQ", 1, 1, 3, data_addr, off_data, len(data), 0, 0, 4, 0),
          struct.pack("<IIQQQQIIQQ", 7, 8, 3, bss_addr, off_sym, 4, 0, 0, 4, 0),
          struct.pack("<IIQQQQIIQQ", 12, 2, 0, 0, off_sym, len(symtab), 4, 1, 8, 24),
          struct.pack("<IIQQQQIIQQ", 20, 3, 0, 0, off_str, len(strtab), 0, 0, 1, 0),
          struct.pack("<IIQQQQIIQQ", 28, 3, 0, 0, off_shs, len(shstr), 0, 0, 1, 0)]
    cab = b"\x7fELF\x02\x01\x01" + b"\0" * 9 + struct.pack(
        "<HHIQQQIHHHHHH", 2, 62, 1, 0, 0, off_sh, 0, 64, 0, 0, 64, len(sh), 5)
    return cab + data + symtab + strtab + shstr + b"".join(sh)


class TesteVersao(unittest.TestCase):
    def gravar(self, conteudo):
        f = tempfile.NamedTemporaryFile(delete=False)
        f.write(conteudo)
        f.close()
        self.addCleanup(os.unlink, f.name)
        return f.name

    def test_versao_273_com_hotfix_em_bss(self):
        p = self.gravar(elf({"Major": 2, "Minor": 7, "Patch": 3, "Hotfix": 9}))
        self.assertEqual(versao_motor.ler_versao(p), "2.7.3.0")

    def test_versao_266_com_hotfix_em_data(self):
        p = self.gravar(elf({"Major": 2, "Minor": 6, "Patch": 6, "Hotfix": 1}, bss=()))
        self.assertEqual(versao_motor.ler_versao(p), "2.6.6.1")

    def test_sem_simbolos_falha(self):
        p = self.gravar(elf({"Major": 2}))
        with self.assertRaises(ValueError):
            versao_motor.ler_versao(p)

    def test_exe_do_windows_falha(self):
        p = self.gravar(b"MZ" + b"\0" * 200)
        with self.assertRaises(ValueError):
            versao_motor.ler_versao(p)

    def test_main_devolve_1_com_erro(self):
        p = self.gravar(b"MZ" + b"\0" * 200)
        self.assertEqual(versao_motor.main([p]), 1)


if __name__ == "__main__":
    unittest.main()
