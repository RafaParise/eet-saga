import sys
import struct
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import versao_motor  # noqa: E402


def make_elf(simbolos, bss=("Hotfix",), byte6=1, tipo_sec=2, sh_entsize_header=24, shndx_ok=True):
    """ELF64 com .data (valores), .bss, .symtab, .strtab, .shstrtab. simbolos: {campo: valor}.
    byte6: byte 6 do cabeçalho ELF (para testar linha 26).
    tipo_sec: tipo da seção .symtab (para testar linha 37).
    sh_entsize_header: sh_entsize da seção .symtab (para testar linha 37).
    shndx_ok: se True, shndx válido; se False, shndx = 0 (para testar linha 44)."""
    data_addr, bss_addr = 0x1000, 0x2000
    data = b"".join(struct.pack("<i", v) for c, v in simbolos.items() if c not in bss)
    strtab, syms, pos = b"\0", [b"\0" * 24], 0
    for c in simbolos:
        nome = ("_ZN7CChitin%d%sE" % (len("m_nVersion" + c), "m_nVersion" + c)).encode()
        if c in bss:
            shndx, val = 2, bss_addr
        else:
            shndx, val = (1 if shndx_ok else 0), data_addr + pos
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
          struct.pack("<IIQQQQIIQQ", 12, tipo_sec, 0, 0, off_sym, len(symtab), 4, 1, 8, sh_entsize_header),
          struct.pack("<IIQQQQIIQQ", 20, 3, 0, 0, off_str, len(strtab), 0, 0, 1, 0),
          struct.pack("<IIQQQQIIQQ", 28, 3, 0, 0, off_shs, len(shstr), 0, 0, 1, 0)]
    cab = b"\x7fELF\x02\x01\x01" + b"\0" * 9 + struct.pack(
        "<HHIQQQIHHHHHH", 2, 62, 1, 0, 0, off_sh, 0, 64, 0, 0, 64, len(sh), 5)
    cab = bytearray(cab)
    cab[6] = byte6
    return bytes(cab) + data + symtab + strtab + shstr + b"".join(sh)


class TesteVersao(unittest.TestCase):
    def gravar(self, conteudo):
        p = Path(tempfile.mkstemp(suffix=".elf")[1])
        p.write_bytes(conteudo)
        self.addCleanup(p.unlink)
        return str(p)

    def test_estraga_linha26_byte6_diferente_de_1(self):
        # Linha 26: d[5] != 1 -> d[6] != 1
        # Entrada: byte5=1 (original passa), byte6=0 (estragada levanta ValueError)
        p = self.gravar(make_elf({"Major": 2, "Minor": 7, "Patch": 3, "Hotfix": 9}, byte6=0))
        self.assertEqual(versao_motor.ler_versao(p), "2.7.3.0")

    def test_estraga_linha37_tipo_2_entsize_0(self):
        # Linha 37: tipo != 2 or not entsize -> tipo != 2 and not entsize
        # Entrada: tipo=2 (válido), sh_entsize_header=0 -> original pula (True), estragada processa (False)
        p = self.gravar(make_elf({"Major": 2, "Minor": 7, "Patch": 3, "Hotfix": 9}, tipo_sec=2, sh_entsize_header=0))
        with self.assertRaises(ValueError):
            versao_motor.ler_versao(p)

    def test_estraga_linha44_nome_em_nomes_com_shndx_invalido(self):
        # Linha 44: nome in NOMES and 0 < shndx < len(secs) -> nome in NOMES or 0 < shndx < len(secs)
        # Entrada: nome em NOMES, shndx=0 -> original nao processa (ValueError), estragada processa
        p = self.gravar(make_elf({"Major": 2, "Minor": 7, "Patch": 3, "Hotfix": 9}, shndx_ok=False))
        with self.assertRaises(ValueError):
            versao_motor.ler_versao(p)

    def test_estraga_linha47_apenas_3_campos_sem_hotfix(self):
        # Linha 47: CAMPOS[:3] -> CAMPOS[:4]
        # Entrada: so Major, Minor, Patch -> original passa, estragada levanta ValueError
        p = self.gravar(make_elf({"Major": 2, "Minor": 7, "Patch": 3}, bss=()))
        self.assertEqual(versao_motor.ler_versao(p), "2.7.3.0")


if __name__ == "__main__":
    unittest.main()
