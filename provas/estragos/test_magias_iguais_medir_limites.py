#!/usr/bin/env python3
"""Testes para pegar estragos na função medir."""
import struct
import tempfile
import unittest
from pathlib import Path

import magias_iguais as g

def build_spl(effects=None, ability_offset=0x70, ability_count=1, fx_offset=0x200, min_level=1):
    """Constrói um arquivo mínimo válido em bytes."""
    header = bytearray(ability_offset)
    header[0:4] = b"SPL "
    header[4:8] = b"V1.0"
    struct.pack_into("<IH", header, 0x64, ability_offset, ability_count)
    struct.pack_into("<I", header, 0x6A, fx_offset)

    ability = bytearray(40 * ability_count)
    for i in range(ability_count):
        struct.pack_into("<H", ability, 0x10, min_level)
        struct.pack_into("<HH", ability, 0x1E, len(effects) if effects else 0, 0)

    ability_end = ability_offset + 40 * ability_count
    padding = bytearray(fx_offset - ability_end)

    effect_data = bytearray()
    for eff in (effects or []):
        op = eff.get("op", 0)
        alvo = eff.get("alvo", 0)
        po = eff.get("po", 0)
        p1 = eff.get("p1", 0)
        p2 = eff.get("p2", 0)
        quando = eff.get("quando", 0)
        r = eff.get("r", 0)
        dur = eff.get("dur", 0)
        pr1 = eff.get("pr1", 0)
        pr2 = eff.get("pr2", 0)
        res = eff.get("res", b"test\0\0\0\0")
        mx = eff.get("mx", eff.get("dados", 0))  # aceita mx ou dados
        mn = eff.get("mn", eff.get("lados", 0))  # aceita mn ou lados
        sv = eff.get("sv", 0)
        sb = eff.get("sb", 0)
        effect_data += struct.pack("<HBBiiBBiBB8siiii", op, alvo, po, p1, p2, quando, r, dur, pr1, pr2, res, mx, mn, sv, sb)
        esp = eff.get("esp", 0)
        effect_data += struct.pack("<I", esp)

    return bytes(header + ability + padding + effect_data)

class TestEstragosMedir(unittest.TestCase):
    """Cada test_ prova um estrago específico."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.pasta = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def _ler(self, nome, ext):
        if ext != "spl":
            return b""
        return (self.pasta / f"{nome}.spl").read_bytes()

    def _gravar_spl(self, nome, effects):
        spl = build_spl(effects=effects)
        (self.pasta / f"{nome}.spl").write_bytes(spl)

    # Estrago 1 (linha 147): '+' -> '-' no cálculo de quando
    def test_estrago_quando_duracao_negativa(self):
        """Efeito com quando in (3,4,5) e dur != 0: certo soma, estragado subtrai."""
        # op=12 (dano), quando=3, dur=10, dados=2, lados=6 -> certo: quando=10, estragado: quando=-10
        self._gravar_spl("quando_teste", [
            {"op": 12, "p1": 0, "p2": 3, "quando": 3, "dur": 10, "dados": 2, "lados": 6},
        ])
        m = g.medir(self._ler, "saga", "quando_teste", 1)
        # Código certo: quando = 0 + 10 = 10 -> dano no tempo 10
        # Estrago: quando = 0 - 10 = -10 -> dano no tempo -10
        tempos = set()
        for (dado_str, tipo), ts in m["dano"].items():
            tempos |= ts
        self.assertIn(10, tempos)
        self.assertNotIn(-10, tempos)

    # Estrago 2 (linha 159): p2 & 0xFFFF == 2 -> 3 no teste de cura "tudo"
    def test_estrago_cura_tudo_detecta_p2_igual_2(self):
        """Cura com p2&0xFFFF==2 e p1>=100 deve virar 'tudo'; estrago muda para ==3 e falha."""
        self._gravar_spl("cura_teste", [
            {"op": 17, "p1": 100, "p2": 2, "quando": 0, "dur": 0},  # cura total
        ])
        m = g.medir(self._ler, "saga", "cura_teste", 1)
        # Código certo: v = "tudo" porque p2&0xFFFF==2 e p1>=100
        # Estrago: compara com ==3, então cai no else e vira dado(0,0,100) = "100"
        self.assertIn("tudo", g.quantos(m["cura"]))

    # Estrago 3 (linha 161): 'and' -> 'or' no gate NUMEROS
    def test_estrago_numeros_fundo_alto_nao_processa(self):
        """Efeito NUMEROS com fundo >= 3 NÃO deve entrar em m['numeros']; estrago 'or' faz entrar."""
        # Cria cadeia de efeitos aninhados: 146 -> 146 -> 146 -> 146 -> 0 (CA)
        # Cada 146 aumenta o fundo em 1, então CA fica em fundo 4
        spl4 = build_spl(effects=[{"op": 0, "p1": 5, "p2": 1, "quando": 0, "dur": 0}])
        (self.pasta / "n4.spl").write_bytes(spl4)
        spl3 = build_spl(effects=[{"op": 146, "p1": 0, "p2": 0, "quando": 0, "dur": 0, "res": b"n4\0\0\0"}])
        (self.pasta / "n3.spl").write_bytes(spl3)
        spl2 = build_spl(effects=[{"op": 146, "p1": 0, "p2": 0, "quando": 0, "dur": 0, "res": b"n3\0\0\0"}])
        (self.pasta / "n2.spl").write_bytes(spl2)
        spl1 = build_spl(effects=[{"op": 146, "p1": 0, "p2": 0, "quando": 0, "dur": 0, "res": b"n2\0\0\0"}])
        (self.pasta / "n1.spl").write_bytes(spl1)
        spl_main = build_spl(effects=[{"op": 146, "p1": 0, "p2": 0, "quando": 0, "dur": 0, "res": b"n1\0\0\0"}])
        (self.pasta / "test.spl").write_bytes(spl_main)

        m = g.medir(self._ler, "saga", "test", 1)
        # Certo: m["numeros"] vazio (fundo 4 >= 3)
        # Estragado: m["numeros"] tem 'CA' com '+5'
        self.assertEqual(m["numeros"], {})

    # Estrago 4 (linha 168): 'not in' -> 'in' no gate ENFEITE
    def test_estrago_enfeite_nao_adiciona_resistencia(self):
        """Efeito com opcode em ENFEITE (ex.: 7 = draw) NÃO deve adicionar a m['resiste']; estrago 'in' adiciona."""
        # Opcode 7 está em ENFEITE['saga']. Com sv != 0, código certo NÃO adiciona resistência.
        # Estrago: 'op in ENFEITE' -> True, adiciona resistência indevida.
        self._gravar_spl("enfeite_teste", [
            {"op": 7, "p1": 0, "p2": 0, "quando": 0, "dur": 0, "sv": 4},  # draw com sv=Fortitude
        ])
        m = g.medir(self._ler, "saga", "enfeite_teste", 1)
        # Código certo: resiste vazio (op 7 é enfeite)
        # Estrago: resiste tem 'contra magia' (bit 1 de RESISTE['saga'])
        self.assertEqual(m["resiste"], set())

if __name__ == "__main__":
    unittest.main()
