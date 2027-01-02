import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import arremesso_variantes as av


def make_itm_truncated(cat, enc, o, n, oe, effect_headers, effect_data, truncate_at):
    """Constrói ITM e trunca no offset dado."""
    d = bytearray(max(o + n * 0x38, oe + len(effect_data) * 0x30, truncate_at) + 16)
    d[:4] = b"ITM "
    struct.pack_into("<H", d, 0x1C, cat)
    struct.pack_into("<IIHI", d, 0x60, enc, o, n, oe)
    for idx, (op, p1, p2) in enumerate(effect_data):
        pos = oe + idx * 0x30
        struct.pack_into("<H2xiI", d, pos, op, p1, p2)
    for idx, (atk, q, k) in enumerate(effect_headers):
        pos = o + idx * 0x38
        d[pos] = atk
        struct.pack_into("<HH", d, pos + 0x1E, q, k)
    return bytes(d[:truncate_at])


class TestEstragos(unittest.TestCase):
    def test_estrago_limite_cabecalho_efeito(self):
        """Estragos 1 e 2: checagem p + 0x38 > len(d) vs >= vs 57.
        Cabeçalhos DEPOIS dos dados de efeito; buffer termina exatamente no fim do último cabeçalho.
        O 7º cabeçalho (i=6) tem o único elemento (fogo). Original lê; estragos param no 6º."""
        cat = 0x19  # machado (ARREMESSO)
        enc = 0
        n = 7
        oe = 200  # dados de efeito ANTES dos cabeçalhos
        o = 500   # cabeçalhos começam em 500
        # 7 blocos de efeito; só o último (índice 6) tem fogo
        effect_data = [(0, 0, 0)] * 6 + [(12, 0, 8 << 16)]  # 8 = fogo
        # 7 cabeçalhos; cada um aponta para seu bloco (q=1, k=i), ataque à distância (2)
        effect_headers = [(2, 1, i) for i in range(7)]
        # Trunca exatamente no fim do 7º cabeçalho: o + n*0x38 = 500 + 392 = 892
        truncate_at = o + n * 0x38
        itm = make_itm_truncated(cat, enc, o, n, oe, effect_headers, effect_data, truncate_at)
        self.assertEqual(av.variante(itm), ("machado", 0, ("fogo",)))

    def test_estrago_offset_negativo_no_loop_interno(self):
        """Estrego 3: e = oe - 0x30 * j em vez de oe + 0x30 * j.
        Um cabeçalho (n=1) com q=2, k=0; elemento no 2º bloco (j=1).
        Original lê em oe+48; estrago lê em oe-48 (lixo no cabeçalho)."""
        cat = 0x10  # adaga (ARREMESSO)
        enc = 1
        n = 1
        o = 200
        oe = 300
        # Um cabeçalho: q=2, k=0 → j=0 e j=1
        effect_headers = [(2, 2, 0)]
        # Dois blocos; só o segundo (j=1) tem eletricidade (4)
        effect_data = [(0, 0, 0), (12, 0, 4 << 16)]
        itm = make_itm_truncated(cat, enc, o, n, oe, effect_headers, effect_data, oe + 2 * 0x30)
        self.assertEqual(av.variante(itm), ("adaga", 1, ("eletricidade",)))


if __name__ == "__main__":
    unittest.main()
