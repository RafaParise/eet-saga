import struct
import unittest

import unicos_repetidos as u

OBJ = 'OB\n0 0 0 0 0 0 0 0 0 0 0 0 ""OB\n' * 3


def acao(n, a="", b=""):
    return f'AC\n{n}{OBJ}1 0 0 0 0"{a}" "{b}" AC\n'


class Teste(unittest.TestCase):
    def test_bcs_so_o_que_entrega(self):
        t = acao(82, "HELM01") + acao(169, "sw1h01") + acao(363, "loja", "ring02") + acao(116, "amul01")
        self.assertEqual(u.entregas_bcs(t), {"helm01", "ring02"})

    def test_bcs_objeto_com_nome_nao_confunde(self):
        t = 'AC\n82OB\n0 0 0 0 0 0 0 0 0 0 0 0 "Dorn"OB\n' + 'OB\n0 0 0 0 0 0 0 0 0 0 0 0 ""OB\n' * 2 + '1 0 0 0 0"HELM01" "" AC\n'
        self.assertEqual(u.entregas_bcs(t), {"helm01"})

    def test_bcs_passagem_entre_jogos_nao_conta(self):
        b1 = 'CR\nCO\nTR\n16399 1 0 0 0 "GLOBALBD_SOD_IMPORT_01" "" OB\nCO\n' + acao(82, "BDSW1H06")
        self.assertEqual(u.entregas_bcs(b1 + "CR\nCO\n" + acao(82, "ring02")), {"ring02"})

    def test_saco_de_comeco_avulso(self):
        self.assertTrue(all(u.RE_SACO_AVULSO.match(n) for n in ("bag19", "bag27a", "bag30")))
        self.assertFalse(any(u.RE_SACO_AVULSO.match(n) for n in ("bag02_", "bag16", "bag31", "bag190")))

    def test_dlg(self):
        t = 'GiveItemCreate("SW1H25",LastTalkedToBy,1,0,0)\nTakePartyItem("misc01")\nAddStoreItem("rib","AX1H10",1,0)'
        self.assertEqual(u.entregas_dlg(t), {"sw1h25", "ax1h10"})

    def test_dlg_le_so_a_tabela_de_acoes(self):
        texto = b'CreateItem("a1",0,0,0)'
        d = bytearray(0x38)
        d[:8] = b"DLG V1.0"
        struct.pack_into("<II", d, 0x28, 0x30, 1)
        struct.pack_into("<II", d, 0x30, 0x38, len(texto))
        self.assertEqual(u.textos_dlg(bytes(d) + texto + b'CreateItem("a2",0,0,0)'), texto.decode())

    def test_cre_item_que_nao_cai(self):
        d = bytearray(0x2D4 + 40)
        d[0x280:0x286] = b"DRIZZT"
        struct.pack_into("<II", d, 0x2BC, 0x2D4, 2)
        d[0x2D4:0x2DA] = b"sw1h15"
        d[0x2E8:0x2EE] = b"sw1h16"
        struct.pack_into("<I", d, 0x2E8 + 0x10, 8)
        self.assertEqual(u.itens_cre(bytes(d)), ([("sw1h15", True), ("sw1h16", False)], "drizzt"))

    def test_agrupa_copias_e_separa_black_pits(self):
        itens = {"a": {"nome": "Varscona +2", "enc": 2, "critico": False}, "b": {"nome": "Varscona  +2", "enc": 2, "critico": False}}
        f = {"a": {("saga", "cre", "x")}, "b": {("saga", "loja", "y"), ("blackpits", "loja", "z")}}
        g = u.agrupar(itens, f)
        self.assertEqual(len(g), 1)
        self.assertEqual(g["varscona +2"]["saga"], ["cre:x", "loja:y"])
        self.assertEqual(g["varscona +2"]["blackpits"], ["loja:z"])


if __name__ == "__main__":
    unittest.main()
