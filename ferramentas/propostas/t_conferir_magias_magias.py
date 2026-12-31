from funcao import magias

class MockL:
    def __init__(self, data_map, names, txt_map):
        self.data_map = data_map
        self.names_list = names
        self.txt_map = txt_map
    def nomes(self, ext):
        return self.names_list
    def ler(self, n, ext):
        return self.data_map.get(n, b"")
    def txt(self, index):
        return self.txt_map.get(index, "")

# 1. Empty list
assert magias(MockL({}, [], {})) == {}

# 2. Invalid name (regex)
assert magias(MockL({}, ["spwi001"], {})) == {}

# 3. Valid name, invalid header
assert magias(MockL({"spwi101": b"FAIL"}, ["spwi101"], {})) == {}

# 4. Valid name, valid header, too short
assert magias(MockL({"spwi101": b"SPL " + b"A" * 10}, ["spwi101"], {})) == {}

# 5. Valid name, valid header, valid length, empty txt
data = b"SPL " + b"\x00" * 110
assert magias(MockL({"spwi101": data}, ["spwi101"], {0: ""})) == {}

# 6. Valid case (wizard)
# offset 8: 100 (little endian int) = b"d\x00\x00\x00"
# offset 0x1C: 1 (little endian short) = b"\x01\x00"
# offset 0x34: 5 (little endian int) = b"\x05\x00\x00\x00"
# offset 0x1E: 0 (little endian int) = b"\x00\x00\x00\x00"
data = bytearray(114)
data[0:4] = b"SPL "
data[8:12] = b"d\x00\x00\x00"
data[0x1C:0x1E] = b"\x01\x00"
data[0x34:0x38] = b"\x05\x00\x00\x00"
data[0x1E:0x22] = b"\x00\x00\x00\x00"
expected = {"spwi101": (1, 5, "Fireball", 0)}
assert magias(MockL({"spwi101": bytes(data)}, ["spwi101"], {100: "Fireball"})) == expected

# 7. Another valid case (priest)
# offset 8: 200 = b"\xc8\x00\x00\x00"
# offset 0x1C: 2 = b"\x02\x00"
# offset 0x34: 3 = b"\x03\x00\x00\x00"
# offset 0x1E: 1 = b"\x01\x00\x00\x00"
data2 = bytearray(114)
data2[0:4] = b"SPL "
data2[8:12] = b"\xc8\x00\x00\x00"
data2[0x1C:0x1E] = b"\x02\x00"
data2[0x34:0x38] = b"\x03\x00\x00\x00"
data2[0x1E:0x22] = b"\x01\x00\x00\x00"
expected2 = {"sppr101": (2, 3, "Heal", 1)}
assert magias(MockL({"sppr101": bytes(data2)}, ["sppr101"], {200: "Heal"})) == expected2

print("CERTO")
