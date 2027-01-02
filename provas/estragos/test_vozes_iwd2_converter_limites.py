import struct
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vozes_iwd2 as W


def _arquivo_wavc_valido(r, quer_val=5000):
    """Cria um arquivo WAVC valido em tempfile com 'quer' no offset 8."""
    p = r / "entrada.wavc"
    dados = bytearray(60)
    dados[0:4] = b"WAVC"
    dados[4:8] = struct.pack("<I", len(dados))
    dados[8:12] = struct.pack("<I", quer_val)
    dados[12:20] = b"\x00" * 8
    dados[20:26] = struct.pack("<HHH", 1, 16, 22050)
    p.write_bytes(bytes(dados))
    return p


class TestEstragosConversor(unittest.TestCase):
    """Um teste por estrago em converter(). Cada um usa uma entrada que faz
    a linha certa e a linha estragada darem resultado diferente."""

    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.addCleanup(self.t.cleanup)
        self.r = Path(self.t.name)

    def test_estrago_1_header_igualdade_invertida(self):
        """Linha 137: != vira ==. Com WAVC valido, a certa passa a verificacao e a estragada levanta SystemExit."""
        p = _arquivo_wavc_valido(self.r, quer_val=5000)
        with patch('vozes_iwd2.subprocess.run') as mock_run:
            mock_run.return_value.stdout = b"x" * 7000
            try:
                W.converter((p, self.r / "saida.ogg"))
                levantou = False
            except SystemExit:
                levantou = True
            self.assertFalse(levantou, "WAVC valido nao deve levantar SystemExit na linha 137")

    def test_estrago_2_offset_quer_8_para_9(self):
        """Linha 139: offset 8 vira 9. Com quer8=6000 e quer9=23, len(pcm)=1000 levanta SystemExit so na certa."""
        p = _arquivo_wavc_valido(self.r, quer_val=6000)
        d = p.read_bytes()
        quer8 = struct.unpack_from("<I", d, 8)[0]
        quer9 = struct.unpack_from("<I", d, 9)[0]
        self.assertGreater(quer8, 5410)
        self.assertLessEqual(quer9, 5410)
        with patch('vozes_iwd2.subprocess.run') as mock_run:
            mock_run.return_value.stdout = b"x" * 1000
            try:
                W.converter((p, self.r / "saida.ogg"))
                levantou = False
            except SystemExit:
                levantou = True
            self.assertTrue(levantou, "quer8=6000 faz 1000 < 1590 ser True e levantar SystemExit")

    def test_estrago_3_input_d28_para_d29(self):
        """Linha 140: d[28:] vira d[29:]. O input do primeiro ffmpeg deve ser d[28:], nao d[29:]."""
        p = _arquivo_wavc_valido(self.r, quer_val=5000)
        d = p.read_bytes()
        with patch('vozes_iwd2.subprocess.run') as mock_run:
            mock_run.return_value.stdout = b"x" * 7000
            try:
                W.converter((p, self.r / "saida.ogg"))
            except SystemExit:
                pass
            primeiro_call = mock_run.call_args_list[0]
            input_passed = primeiro_call.kwargs.get('input')
            self.assertEqual(input_passed, d[28:], "O input do primeiro ffmpeg deve ser d[28:], nao d[29:]")

    def test_estrago_4_menos_para_mais(self):
        """Linha 141: quer - 4410 vira quer + 4410. Com len(pcm)=1000 e quer=5000, a certa nao levanta e a estragada levanta."""
        p = _arquivo_wavc_valido(self.r, quer_val=5000)
        with patch('vozes_iwd2.subprocess.run') as mock_run:
            mock_run.return_value.stdout = b"x" * 1000
            try:
                W.converter((p, self.r / "saida.ogg"))
                levantou = False
            except SystemExit:
                levantou = True
            self.assertFalse(levantou, "1000 < 5000-4410=590 e False, nao deve levantar SystemExit")


if __name__ == "__main__":
    unittest.main()
