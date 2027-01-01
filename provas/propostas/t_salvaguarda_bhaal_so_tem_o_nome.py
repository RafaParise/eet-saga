from funcao import so_tem_o_nome

class K:
    def __init__(self, dlg_map):
        self.dlg_map = dlg_map
    def ler(self, nome, tipo):
        if nome not in self.dlg_map:
            raise FileNotFoundError
        return self.dlg_map[nome]

# caso comum: hostil (255) -> True
b = bytearray(0x2D4)
b[0x270] = 255
assert so_tem_o_nome(b, K({})) is True

# limite inferior do hostil: 254 -> nao hostil, segue para conversa
b = bytearray(0x2D4)
b[0x270] = 254
b[0x2CC:0x2D4] = b"a.dlg\0"
assert so_tem_o_nome(b, K({"a.dlg": b"joinparty"})) is False

# limite superior do hostil: 255 (ja testado acima), 0 -> nao hostil
b = bytearray(0x2D4)
b[0x270] = 0
b[0x2CC:0x2D4] = b"a.dlg\0"
assert so_tem_o_nome(b, K({"a.dlg": b"joinparty"})) is False

# conversa vazia (d vazio) -> False
b = bytearray(0x2D4)
b[0x270] = 0
b[0x2CC:0x2D4] = b"\0"
assert so_tem_o_nome(b, K({})) is False

# conversa "none" (case insensitive) -> False
b = bytearray(0x2D4)
b[0x270] = 0
b[0x2CC:0x2D4] = b"NONE\0"
assert so_tem_o_nome(b, K({})) is False

# conversa existe mas tem joinparty -> False
b = bytearray(0x2D4)
b[0x270] = 0
b[0x2CC:0x2D4] = b"a.dlg\0"
assert so_tem_o_nome(b, K({"a.dlg": b"JOINPARTY"})) is False

# conversa existe, sem joinparty -> True
b = bytearray(0x2D4)
b[0x270] = 0
b[0x2CC:0x2D4] = b"a.dlg\0"
assert so_tem_o_nome(b, K({"a.dlg": b"outro texto"})) is True

# FileNotFoundError na leitura -> conversa None -> False
b = bytearray(0x2D4)
b[0x270] = 0
b[0x2CC:0x2D4] = b"x.dlg\0"
assert so_tem_o_nome(b, K({})) is False

# KeyError na leitura -> conversa None -> False
class KKeyError:
    def ler(self, nome, tipo):
        raise KeyError
b = bytearray(0x2D4)
b[0x270] = 0
b[0x2CC:0x2D4] = b"a.dlg\0"
assert so_tem_o_nome(b, KKeyError()) is False

# joinparty em minusculo -> False
b = bytearray(0x2D4)
b[0x270] = 0
b[0x2CC:0x2D4] = b"a.dlg\0"
assert so_tem_o_nome(b, K({"a.dlg": b"joinparty"})) is False

# joinparty misturado -> False
b = bytearray(0x2D4)
b[0x270] = 0
b[0x2CC:0x2D4] = b"a.dlg\0"
assert so_tem_o_nome(b, K({"a.dlg": b"JoinParty"})) is False

print("CERTO")
