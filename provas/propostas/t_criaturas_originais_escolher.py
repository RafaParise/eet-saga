from funcao import escolher


def _u32(v):
    return v.to_bytes(4, "little")


def _u16(v):
    return v.to_bytes(2, "little")


def _i16(v):
    return v.to_bytes(2, "little", signed=True)


def _make_item(magic=0x12345678, attacks=None, has_effect=False, per_attack_effects=None):
    """Cria bytes de item para teste.
    
    Estrutura (conforme funcao.py):
    - 0x60: magic (4 bytes)
    - 0x64: offset (4 bytes) -> onde começam os ataques
    - 0x68: n (2 bytes) = número de ataques = effect_count
    - 0x70: has_effect flag (2 bytes)
    - Por ataque (56 bytes cada, a partir do offset):
      - +0x14: dmg_type (2 bytes, signed)
      - +0x16: bonus (1 byte)
      - +0x18: dado (1 byte)
      - +0x1A: tac0 (2 bytes, signed)
      - +0x1E: effect (2 bytes) - lido por tem_efeito
      - +0x1C: extra (1 byte)
    """
    if attacks is None:
        attacks = []
    if per_attack_effects is None:
        per_attack_effects = [0] * len(attacks)
    b = bytearray(512)
    b[0x60:0x64] = _u32(magic)
    o = 0x100
    n = len(attacks)
    b[0x64:0x68] = _u32(o)
    b[0x68:0x6A] = _u16(n)
    b[0x70:0x72] = _u16(1 if has_effect else 0)
    for i, (dado, bonus, tac0, dmg_type, extra) in enumerate(attacks):
        base = o + 56 * i
        b[base + 0x18] = dado
        b[base + 0x16] = bonus
        b[base + 0x1A:base + 0x1C] = _i16(tac0)
        b[base + 0x14:base + 0x16] = _i16(dmg_type)
        b[base + 0x1C] = extra
        b[base + 0x1E:base + 0x20] = _u16(per_attack_effects[i])
    return bytes(b)


def _iwd_factory(items):
    def iwd(nome):
        return items.get(nome, b"")
    return iwd


def _eet_factory(items):
    def eet(nome):
        return items.get(nome, b"")
    return eet


# Caso comum: arma no IWD e EET com mesmo golpe, retorna nome original
iwd = _iwd_factory({"ESPADA": _make_item(attacks=[(1, 2, 3, 4, 5)])})
eet = _eet_factory({"ESPADA": _make_item(attacks=[(1, 2, 3, 4, 5)])})
novos = {}
assert escolher("ESPADA", iwd, eet, novos) == "ESPADA"

# Caso comum: arma no IWD, EET tem com nome "ID..." e mesmo golpe
iwd = _iwd_factory({"ARCO": _make_item(attacks=[(2, 3, 4, 5, 6)])})
eet = _eet_factory({"IDARCO": _make_item(attacks=[(2, 3, 4, 5, 6)])})
novos = {}
assert escolher("ARCO", iwd, eet, novos) == "IDARCO"

# Limite: ataque com dado=0 (menor valor válido)
iwd = _iwd_factory({"DAGA": _make_item(attacks=[(0, 0, -128, -32768, 0)])})
eet = _eet_factory({"DAGA": _make_item(attacks=[(0, 0, -128, -32768, 0)])})
novos = {}
assert escolher("DAGA", iwd, eet, novos) == "DAGA"

# Limite: ataque com dado=255, bonus=255, tac0=127, dmg_type=32767, extra=255 (maiores valores)
iwd = _iwd_factory({"MAÇA": _make_item(attacks=[(255, 255, 127, 32767, 255)])})
eet = _eet_factory({"MAÇA": _make_item(attacks=[(255, 255, 127, 32767, 255)])})
novos = {}
assert escolher("MAÇA", iwd, eet, novos) == "MAÇA"

# Lista vazia de ataques: golpe retorna None para ambos, batem e retorna nome
iwd = _iwd_factory({"CETRO": _make_item(attacks=[])})
eet = _eet_factory({"CETRO": _make_item(attacks=[])})
novos = {}
assert escolher("CETRO", iwd, eet, novos) == "CETRO"

# IWD tem efeito (has_effect flag) -> retorna None (linha 29-30): EET tem ataque DIFERENTE para forçar chegar no tem_efeito
iwd = _iwd_factory({"VARINHA": _make_item(attacks=[(1, 1, 1, 1, 1)], has_effect=True)})
eet = _eet_factory({"VARINHA": _make_item(attacks=[(9, 9, 9, 9, 9)])})  # golpe diferente
novos = {}
assert escolher("VARINHA", iwd, eet, novos) is None

# EET tem efeito no ataque (per_attack_effect) -> tem_efeito True -> retorna None: IWD tem golpe diferente
iwd = _iwd_factory({"CETRO2": _make_item(attacks=[(1, 1, 1, 1, 1)], per_attack_effects=[1])})
eet = _eet_factory({"CETRO2": _make_item(attacks=[(9, 9, 9, 9, 9)])})  # golpe diferente
novos = {}
assert escolher("CETRO2", iwd, eet, novos) is None

# Nome original não existe no EET, cria novo com nome original (linha 31: c = nome)
iwd = _iwd_factory({"NOVO": _make_item(attacks=[(1, 2, 3, 4, 5)])})
eet = _eet_factory({})
novos = {}
assert escolher("NOVO", iwd, eet, novos) == "NOVO"
assert "NOVO" in novos

# Nome original existe no EET, cria com prefixo UO (linha 31: c = ("UO" + nome)[:8])
# "EXISTE" tem 6 chars -> "UOEXISTE" (8 chars)
iwd = _iwd_factory({"EXISTE": _make_item(attacks=[(1, 2, 3, 4, 5)])})
eet = _eet_factory({"EXISTE": _make_item(attacks=[(9, 9, 9, 9, 9)])})  # golpe diferente
novos = {}
assert escolher("EXISTE", iwd, eet, novos) == "UOEXISTE"
assert "UOEXISTE" in novos

# UO já existe em novos e golpe bate (linha 32-33: c != nome and (eet(c) or c in novos))
iwd = _iwd_factory({"TESTE": _make_item(attacks=[(1, 2, 3, 4, 5)])})
eet = _eet_factory({"TESTE": _make_item(attacks=[(9, 9, 9, 9, 9)])})
novos = {"UOTESTE": _make_item(attacks=[(1, 2, 3, 4, 5)])}
assert escolher("TESTE", iwd, eet, novos) == "UOTESTE"

# UO já existe em novos mas golpe NÃO bate -> retorna None (linha 33)
iwd = _iwd_factory({"TESTE2": _make_item(attacks=[(1, 2, 3, 4, 5)])})
eet = _eet_factory({"TESTE2": _make_item(attacks=[(9, 9, 9, 9, 9)])})
novos = {"UOTESTE2": _make_item(attacks=[(9, 9, 9, 9, 9)])}
assert escolher("TESTE2", iwd, eet, novos) is None

# UO já existe no EET e golpe bate -> retorna UO (linha 32-33)
iwd = _iwd_factory({"TESTE3": _make_item(attacks=[(1, 2, 3, 4, 5)])})
eet = _eet_factory({"TESTE3": _make_item(attacks=[(9, 9, 9, 9, 9)]), "UOTESTE3": _make_item(attacks=[(1, 2, 3, 4, 5)])})
novos = {}
assert escolher("TESTE3", iwd, eet, novos) == "UOTESTE3"

# UO já existe no EET mas golpe NÃO bate -> retorna None (linha 33)
iwd = _iwd_factory({"TESTE4": _make_item(attacks=[(1, 2, 3, 4, 5)])})
eet = _eet_factory({"TESTE4": _make_item(attacks=[(9, 9, 9, 9, 9)]), "UOTESTE4": _make_item(attacks=[(9, 9, 9, 9, 9)])})
novos = {}
assert escolher("TESTE4", iwd, eet, novos) is None

# Nome longo: truncado para 8 chars (ID + nome[:6], UO + nome[:6])
# "ESPADALONGA" -> "IDESPADA" (ID + ESPADA)
iwd = _iwd_factory({"ESPADALONGA": _make_item(attacks=[(1, 2, 3, 4, 5)])})
eet = _eet_factory({"IDESPADA": _make_item(attacks=[(1, 2, 3, 4, 5)])})
novos = {}
assert escolher("ESPADALONGA", iwd, eet, novos) == "IDESPADA"

# Vários ataques: todos devem bater
iwd = _iwd_factory({"DUAS": _make_item(attacks=[(1, 2, 3, 4, 5), (6, 7, 8, 9, 10)])})
eet = _eet_factory({"DUAS": _make_item(attacks=[(1, 2, 3, 4, 5), (6, 7, 8, 9, 10)])})
novos = {}
assert escolher("DUAS", iwd, eet, novos) == "DUAS"

# Vários ataques: um diferente -> não bate no primeiro loop, sem efeito -> cria UO + nome
iwd = _iwd_factory({"DUAS2": _make_item(attacks=[(1, 2, 3, 4, 5), (6, 7, 8, 9, 10)])})
eet = _eet_factory({"DUAS2": _make_item(attacks=[(1, 2, 3, 4, 5), (6, 7, 8, 9, 11)])})
novos = {}
assert escolher("DUAS2", iwd, eet, novos) == "UODUAS2"

# Magic diferente mas ataques iguais -> golpe compara magic TAMBÉM, então não bate -> cria UO + nome
iwd = _iwd_factory({"MAGIC": _make_item(magic=0x11111111, attacks=[(1, 2, 3, 4, 5)])})
eet = _eet_factory({"MAGIC": _make_item(magic=0x22222222, attacks=[(1, 2, 3, 4, 5)])})
novos = {}
assert escolher("MAGIC", iwd, eet, novos) == "UOMAGIC"

print("CERTO")
