import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import arremesso_variantes as av  # noqa: E402


def vestidos_por_res(res_name):
    """Função vestidos: mapeia res do item para efeitos 120 (p1, p2)."""
    tabela = {
        "itm1234": [(3, 0)],  # pede = 4
        "itm5678": [(2, 0)],  # pede = 3
    }
    return tabela.get(res_name, ())


def cre_v1(effects=None, equipped_items=None):
    """CRE V1.0: efeitos de 48 bytes, itens equipados.
    effects: lista de (op, p1, p2) - cada um tem 48 bytes a partir de 0x2D4
    equipped_items: lista de (res, [(op, p1, p2)]) - cada um 20 bytes a partir de itens_off"""
    if effects is None:
        effects = []
    if equipped_items is None:
        equipped_items = []
    # offsets
    o_fx = 0x2D4
    slots_off = o_fx + 48 * len(effects)
    itens_off = slots_off + 76
    # tamanho total: precisa caber itens_off + 20 * len(equipped_items)
    total = max(0x2D4 + 48 * len(effects), itens_off + 20 * len(equipped_items))
    d = bytearray(total)
    d[:8] = b"CRE V1.0"
    d[0x270] = 200  # EA hostil
    # Efeitos na ficha: offset 0x2C4, count, cada efeito 48 bytes a partir de 0x2D4
    struct.pack_into("<II", d, 0x2C4, o_fx, len(effects))
    for i, (op, p1, p2) in enumerate(effects):
        p = o_fx + i * 48
        struct.pack_into("<H2xiI", d, p, op, p1, p2)
    # Slots e itens: slots em 0x2B8 (38 slots * 2 bytes = 76 bytes), itens a seguir
    struct.pack_into("<II", d, 0x2B8, slots_off, itens_off)
    # Preenche slots com índices dos itens equipados (slot k tem índice k)
    for k in range(len(equipped_items)):
        if slots_off + 2 * k < len(d):
            struct.pack_into("<h", d, slots_off + 2 * k, k)
    # Itens equipados (cada um 20 bytes: 8 res + 12 padding)
    for i, (res_name, _) in enumerate(equipped_items):
        p = itens_off + 20 * i
        d[p:p+8] = res_name.ljust(8, b"\0")[:8]
    return bytes(d)


def cre_v2(effects=None, equipped_items=None):
    """CRE V2.0: efeitos de 264 bytes, itens equipados.
    effects: lista de (op, p1, p2) - cada um tem 264 bytes a partir de 0x2D4
    equipped_items: lista de (res, [(op, p1, p2)]) - cada um 20 bytes a partir de itens_off"""
    if effects is None:
        effects = []
    if equipped_items is None:
        equipped_items = []
    # offsets
    o_fx = 0x2D4
    slots_off = o_fx + 264 * len(effects)
    itens_off = slots_off + 76
    # tamanho total
    total = max(0x2D4 + 264 * len(effects), itens_off + 20 * len(equipped_items))
    d = bytearray(total)
    d[:8] = b"CRE V1.0"
    d[0x270] = 200  # EA hostil
    d[0x33] = 1  # v2 = True
    # Efeitos na ficha: offset 0x2C4, count, cada efeito 264 bytes a partir de 0x2D4
    struct.pack_into("<II", d, 0x2C4, o_fx, len(effects))
    for i, (op, p1, p2) in enumerate(effects):
        p = o_fx + i * 264  # ESTRAGO 1: seria i * 265
        struct.pack_into("<I", d, p + 8, op)  # ESTRAGO 2: seria p + 9
        struct.pack_into("<iI", d, p + 0x14, p1, p2)  # p1, p2 em p+20
    # Slots e itens: slots em 0x2B8 (38 slots * 2 bytes = 76 bytes), itens a seguir
    struct.pack_into("<II", d, 0x2B8, slots_off, itens_off)
    # Preenche slots com índices dos itens equipados
    for k in range(len(equipped_items)):
        if slots_off + 2 * k < len(d):
            struct.pack_into("<h", d, slots_off + 2 * k, k)
    # Itens equipados (cada um 20 bytes: 8 res + 12 padding)
    for i, (res_name, _) in enumerate(equipped_items):
        p = itens_off + 20 * i
        d[p:p+8] = res_name.ljust(8, b"\0")[:8]
    return bytes(d)


class T(unittest.TestCase):
    # --- Estrago 1: linha 143 - offset de efeito V2: 264 -> 265 ---
    def test_exige_v2_segundo_efeito_opcode_120(self):
        """V2 com 2 efeitos: o segundo (i=1) tem opcode 120.
        Correto: p = o + 1*264 lê o opcode 120.
        Estragado: p = o + 1*265 lê lixo (não 120), não soma."""
        # efeito 0: opcode 99 (ignorado)
        # efeito 1: opcode 120, p1=2, p2=0 -> pede = max(0, 2+1) = 3
        d = cre_v2(effects=[(99, 0, 0), (120, 2, 0)], equipped_items=[])
        self.assertEqual(av.exige(None, d, None), 3)

    # --- Estrago 2: linha 146 - leitura do opcode V2: p+8 -> p+9 ---
    def test_exige_v2_opcode_em_p_mais_8_diferente_de_p_mais_9(self):
        """V2 com 1 efeito: opcode 120 em p+8.
        Correto: lê p+8 = 120, processa -> pede = 2.
        Estragado: lê p+9 = 99, ignora -> pede = 0."""
        d = cre_v2(effects=[(120, 1, 0)], equipped_items=[])
        self.assertEqual(av.exige(None, d, None), 2)

    # --- Estrago 3: linha 149 - offset de itens: 0x2BC (700) -> 701 ---
    def test_exige_v1_itens_offset_700_diferente_de_701(self):
        """V1: byte em 0x2BC (700) = 1 (tem 1 item), byte em 701 = 0.
        Correto: lê 0x2BC = 1, processa item equipado -> pede = 4.
        Estragado: lê 701 = 0, acha que não tem itens -> pede = 0."""
        # Cria CRE V1 com 1 item equipado com efeito 120 p1=3 p2=0 -> pede = 4
        d = cre_v1(effects=[], equipped_items=[(b"itm1234", [(120, 3, 0)])])
        self.assertEqual(av.exige(None, d, vestidos_por_res), 4)

    # --- Estrago 4: linha 152 - boundary check: slots + 2*k -> slots - 2*k ---
    def test_exige_v1_slot_1_com_item(self):
        """V1: o item de índice 0 está nas vagas 0 e 1, com efeito 120 p1=2 p2=0 -> pede = 3."""
        d = cre_v1(effects=[], equipped_items=[(b"itm5678", [(120, 2, 0)])])
        d_list = list(d)
        slot1_offset = 0x2D4 + 2   # a vaga 1; as vagas começam em 0x2D4
        d_list[slot1_offset] = 0  # byte baixo = 0 (índice 0)
        d_list[slot1_offset + 1] = 0  # byte alto = 0
        d = bytes(d_list)
        self.assertEqual(av.exige(None, d, vestidos_por_res), 3)


if __name__ == "__main__":
    unittest.main()
