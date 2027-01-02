import unittest
import struct
import unicos_repetidos as u

class TestUnicosRepetidos(unittest.TestCase):
    def test_textos_dlg_offset_plus1(self):
        # o=1000, n=2
        # entry 0 at o+0=1000: p=2000, t=5 -> "hello" at 2000
        # entry 1 at o+8=1008: p=200, t=256 -> "A"*256 at 200
        # estrago +1 reads entry 1 at o+9=1009: p'=0, t'=1 -> "D" at offset 0
        ba = bytearray(3000)
        ba[0:8] = b'DLG V1.0'
        ba[0x28:0x2C] = struct.pack('<I', 1000)
        ba[0x2C:0x30] = struct.pack('<I', 2)
        ba[1000:1004] = struct.pack('<I', 2000)
        ba[1004:1008] = struct.pack('<I', 5)
        ba[1008:1012] = struct.pack('<I', 200)
        ba[1012:1016] = struct.pack('<I', 256)
        ba[2000:2005] = b'hello'
        ba[200:456] = b'A' * 256
        result = u.textos_dlg(bytes(ba))
        self.assertEqual(result, "hello\n" + "A" * 256)

    def test_textos_dlg_offset_minus1(self):
        # o=1000, n=2
        # entry 0 at o+0=1000: p=2000, t=5 -> "hello" at 2000
        # entry 1 at o+8=1008: p=200, t=256 -> "A"*256 at 200
        # estrago -1 reads entry 1 at o-8=992: p'=2100, t'=5 -> "world" at 2100
        ba = bytearray(3000)
        ba[0:8] = b'DLG V1.0'
        ba[0x28:0x2C] = struct.pack('<I', 1000)
        ba[0x2C:0x30] = struct.pack('<I', 2)
        ba[1000:1004] = struct.pack('<I', 2000)
        ba[1004:1008] = struct.pack('<I', 5)
        ba[1008:1012] = struct.pack('<I', 200)
        ba[1012:1016] = struct.pack('<I', 256)
        ba[2000:2005] = b'hello'
        ba[200:456] = b'A' * 256
        ba[992:996] = struct.pack('<I', 2100)
        ba[996:1000] = struct.pack('<I', 5)
        ba[2100:2105] = b'world'
        result = u.textos_dlg(bytes(ba))
        self.assertEqual(result, "hello\n" + "A" * 256)

if __name__ == "__main__":
    unittest.main()
