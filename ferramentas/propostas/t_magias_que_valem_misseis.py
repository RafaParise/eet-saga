from funcao import misseis


class MockLer:
    def __init__(self, data_map):
        self.data_map = data_map

    def ler(self, key, tipo):
        return self.data_map.get(key, b"")


class MockIds:
    def __init__(self, id_map):
        self.id_map = id_map

    def get(self, key, default):
        return self.id_map.get(key, default)


# ===== IF 69 <= p <= 78 =====
ids_vazio = MockIds({})
l_vazio = MockLer({})

# Limite inferior exato
assert misseis(l_vazio, ids_vazio, 69) == 1
# Limite superior exato
assert misseis(l_vazio, ids_vazio, 78) == 10
# Um a menos que o limite inferior -> cai no while
assert misseis(l_vazio, ids_vazio, 68) == 1
# Um a mais que o limite superior -> cai no while
assert misseis(l_vazio, ids_vazio, 79) == 1
# Meio do intervalo
assert misseis(l_vazio, ids_vazio, 73) == 5

# ===== WHILE: len(x) > 0x30 =====
# Exatamente 0x30 bytes -> NÃO entra (precisa ser > 0x30)
l_exato_30 = MockLer({"67": b"x" * 0x30, "78": b"x" * 0x30})
assert misseis(l_exato_30, ids_vazio, 68) == 1
assert misseis(l_exato_30, ids_vazio, 79) == 1

# 0x31 bytes -> entra se flag estiver setada
l_31 = MockLer({"67": b"x" * 0x31, "78": b"x" * 0x31})
# Mas sem flag -> para no primeiro
assert misseis(l_31, ids_vazio, 68) == 1
assert misseis(l_31, ids_vazio, 79) == 1

# ===== WHILE: struct.unpack_from("<I", x, 0x2C)[0] & 0x400 =====
# Flag NÃO setada (bit 0x400 = 0)
sem_flag = (0).to_bytes(4, "little")
dados_sem_flag = b"x" * 0x2C + sem_flag + b"x" * 10  # len = 0x2C + 4 + 10 = 0x3A > 0x30
l_sem_flag = MockLer({"67": dados_sem_flag, "78": dados_sem_flag})
assert misseis(l_sem_flag, ids_vazio, 68) == 1
assert misseis(l_sem_flag, ids_vazio, 79) == 1

# Flag SETADA (bit 0x400 = 1)
com_flag = (0x400).to_bytes(4, "little")
dados_com_flag = b"x" * 0x2C + com_flag + b"x" * 10
# Um com flag -> n=2
ids_um = MockIds({67: "67", 66: "66"})
l_um = MockLer({"67": dados_com_flag, "66": b""})
assert misseis(l_um, ids_um, 68) == 2

# Dois consecutivos com flag -> n=3
ids_dois = MockIds({78: "78", 77: "77", 76: "76"})
l_dois = MockLer({"78": dados_com_flag, "77": dados_com_flag, "76": b""})
assert misseis(l_dois, ids_dois, 79) == 3

# ===== WHILE: n < 20 (limite máximo 20) =====
# 19 consecutivos com flag -> n chega a 20
ids_muitos = MockIds({})
l_muitos = MockLer({})
for i in range(1, 20):
    ids_muitos.id_map[100 - i] = str(100 - i)
    l_muitos.data_map[str(100 - i)] = dados_com_flag
# p=100: verifica 99,98,...,81 (19 itens) -> n vai 1->20
assert misseis(l_muitos, ids_muitos, 100) == 20

# 20 consecutivos com flag -> n para em 20 (n < 20 falha no 21º)
ids_20 = MockIds({})
l_20 = MockLer({})
for i in range(1, 21):
    ids_20.id_map[200 - i] = str(200 - i)
    l_20.data_map[str(200 - i)] = dados_com_flag
# p=200: verifica 199..180 (20 itens), mas n<20 para no 20º -> n=20
assert misseis(l_20, ids_20, 200) == 20

# ===== ids.get com chave inexistente retorna "" =====
# l.ler("", "pro") deve retornar vazio -> len=0 -> while não entra
l_com_default = MockLer({"": b""})
ids_com_default = MockIds({999: "inexistente"})
# p=1000: p-n=999 (existe no ids mas aponta para "inexistente" que não está no l)
# ids.get(999, "") retorna "inexistente", l.ler("inexistente", "pro") retorna b""
assert misseis(l_com_default, ids_com_default, 1000) == 1

# ===== Tipo "pro" passado para l.ler =====
# Verifica que o segundo argumento é "pro" (não testável diretamente, mas o mock ignora)

print("CERTO")
