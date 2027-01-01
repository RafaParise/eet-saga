from funcao import proibidas

def ler_vazio(nome, tipo):
    return None

def ler_spl_abjuracao(nome, tipo):
    if tipo != "spl":
        return None
    b = bytearray(0x200)
    b[:3] = b"SPL"
    b[0x64:0x64+10] = (0x100).to_bytes(4, "little") + (0).to_bytes(2, "little") + (0x100).to_bytes(2, "little") + (0).to_bytes(2, "little") + (0).to_bytes(2, "little")
    b[0x100:0x102] = (146).to_bytes(2, "little")
    b[0x100 + 0x14:0x100 + 0x1C] = b"spell1\0\0"
    b[0x25] = 1
    return bytes(b)

def ler_spl_necromancia(nome, tipo):
    if tipo != "spl":
        return None
    b = bytearray(0x200)
    b[:3] = b"SPL"
    b[0x64:0x64+10] = (0x100).to_bytes(4, "little") + (0).to_bytes(2, "little") + (0x100).to_bytes(2, "little") + (0).to_bytes(2, "little") + (0).to_bytes(2, "little")
    b[0x100:0x102] = (146).to_bytes(2, "little")
    b[0x100 + 0x14:0x100 + 0x1C] = b"spell2\0\0"
    b[0x25] = 7
    return bytes(b)

def ler_spl_transmutacao(nome, tipo):
    if tipo != "spl":
        return None
    b = bytearray(0x200)
    b[:3] = b"SPL"
    b[0x64:0x64+10] = (0x100).to_bytes(4, "little") + (0).to_bytes(2, "little") + (0x100).to_bytes(2, "little") + (0).to_bytes(2, "little") + (0).to_bytes(2, "little")
    b[0x100:0x102] = (146).to_bytes(2, "little")
    b[0x100 + 0x14:0x100 + 0x1C] = b"spell3\0\0"
    b[0x25] = 8
    return bytes(b)

def ler_spl_com_efeito(nome, tipo):
    if tipo != "spl":
        return None
    b = bytearray(0x200)
    b[:3] = b"SPL"
    # cab=0x100, n=1, base=0x100, de=0, q=2 (two effects)
    b[0x64:0x64+10] = (0x100).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0x100).to_bytes(2, "little") + (0).to_bytes(2, "little") + (2).to_bytes(2, "little")
    # Effect header at cab + 0x28*0 + 0x1E = 0x11E: file stores (qt, ini), code reverses to (ini, qt)
    # We want ini=0, qt=2, so store (2, 0)
    b[0x11E:0x11E+4] = (2).to_bytes(2, "little") + (0).to_bytes(2, "little")
    # Effect 0 at base + 48*0 = 0x100: type=146, name at 0x14
    b[0x100:0x102] = (146).to_bytes(2, "little")
    b[0x100 + 0x14:0x100 + 0x1C] = b"spellA\0\0"
    # Effect 1 at base + 48*1 = 0x130: type=146, name at 0x14 (lowercase because nome() lowercases)
    b[0x130:0x132] = (146).to_bytes(2, "little")
    b[0x130 + 0x14:0x130 + 0x1C] = b"spellb\0\0"
    b[0x25] = 2
    return bytes(b)

def ler_itm_com_efeito(nome, tipo):
    if tipo != "itm":
        return None
    b = bytearray(0x300)
    b[:3] = b"ITM"
    # cab=0x100, n=1, base=0x200, de=0, q=1
    b[0x64:0x64+10] = (0x100).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0x200).to_bytes(2, "little") + (0).to_bytes(2, "little") + (1).to_bytes(2, "little")
    # Effect header at cab + 0x38*0 + 0x1E = 0x11E: file stores (qt, ini), code reverses to (ini, qt)
    # We want ini=0, qt=1, so store (1, 0)
    b[0x11E:0x11E+4] = (1).to_bytes(2, "little") + (0).to_bytes(2, "little")
    # Effect data at base + 48*0 = 0x200: type=146, name at 0x14
    b[0x200:0x202] = (146).to_bytes(2, "little")
    b[0x200 + 0x14:0x200 + 0x1C] = b"itemspel\0"
    b[0x25] = 2
    return bytes(b)

def make_cre(spells=(), items=()):
    cre = bytearray(0x300)
    ko = 0x2C4
    so = ko + 12 * len(spells)
    io = so + 12 * len(spells)
    cre[0x2A0:0x2A0+24] = (ko).to_bytes(4, "little") + (len(spells)).to_bytes(4, "little") + (0).to_bytes(4, "little") + (0).to_bytes(4, "little") + (so).to_bytes(4, "little") + (len(spells)).to_bytes(4, "little")
    cre[0x2BC:0x2BC+8] = (io).to_bytes(4, "little") + (len(items)).to_bytes(4, "little")
    for i, s in enumerate(spells):
        cre[ko + 12*i:ko + 12*i + 8] = s.ljust(8, b"\0")[:8]
        cre[so + 12*i:so + 12*i + 8] = s.ljust(8, b"\0")[:8]
    for i, it in enumerate(items):
        cre[io + 20*i:io + 20*i + 8] = it.ljust(8, b"\0")[:8]
    return bytes(cre)

cre_vazio = make_cre()
assert proibidas(cre_vazio, ler_vazio) == []

cre_sem_proibidas = make_cre(spells=[b"spell3"])
def ler_so_transmutacao(nome, tipo):
    if nome == "spell3" and tipo == "spl":
        return ler_spl_transmutacao(nome, tipo)
    return None
assert proibidas(cre_sem_proibidas, ler_so_transmutacao) == []

cre_com_abjuracao = make_cre(spells=[b"spell1"])
assert proibidas(cre_com_abjuracao, ler_spl_abjuracao) == [("spell1", "Abjuração")]

cre_com_necromancia = make_cre(spells=[b"spell2"])
assert proibidas(cre_com_necromancia, ler_spl_necromancia) == [("spell2", "Necromancia")]

cre_duas_proibidas = make_cre(spells=[b"spell1", b"spell2"])
def ler_ambas(nome, tipo):
    if nome == "spell1":
        return ler_spl_abjuracao(nome, tipo)
    if nome == "spell2":
        return ler_spl_necromancia(nome, tipo)
    return None
assert proibidas(cre_duas_proibidas, ler_ambas) == [("spell1", "Abjuração"), ("spell2", "Necromancia")]

cre_com_item = make_cre(items=[b"item1"])
def ler_item_e_spl(nome, tipo):
    if nome == "item1" and tipo == "itm":
        return ler_itm_com_efeito(nome, tipo)
    if nome == "itemspel" and tipo == "spl":
        return ler_spl_abjuracao(nome, tipo)
    return None
assert proibidas(cre_com_item, ler_item_e_spl) == [("item1 > itemspel", "Abjuração")]

cre_recursivo = make_cre(spells=[b"spellA"])
def ler_recursivo(nome, tipo):
    if nome == "spella":
        return ler_spl_com_efeito(nome, tipo)
    if nome == "spellb":
        return ler_spl_abjuracao(nome, tipo)
    return None
assert proibidas(cre_recursivo, ler_recursivo) == [("spella > spellb", "Abjuração")]

cre_vedadas_custom = make_cre(spells=[b"spell3"])
assert proibidas(cre_vedadas_custom, ler_so_transmutacao, vedadas=(8,)) == [("spell3", "Transmutação")]

cre_escola_desconhecida = make_cre(spells=[b"spellX"])
def ler_escola_99(nome, tipo):
    if tipo != "spl":
        return None
    b = bytearray(0x200)
    b[:3] = b"SPL"
    b[0x64:0x64+10] = (0x100).to_bytes(4, "little") + (0).to_bytes(2, "little") + (0x100).to_bytes(2, "little") + (0).to_bytes(2, "little") + (0).to_bytes(2, "little")
    b[0x100:0x102] = (146).to_bytes(2, "little")
    b[0x100 + 0x14:0x100 + 0x1C] = b"spellX\0\0"
    b[0x25] = 99
    return bytes(b)
assert proibidas(cre_escola_desconhecida, ler_escola_99, vedadas=(99,)) == [("spellx", 99)]

cre_sem_ler = make_cre(spells=[b"spell1"])
assert proibidas(cre_sem_ler, ler_vazio) == []

cre_nome_vazio = make_cre(spells=[b""])
def ler_nome_vazio(nome, tipo):
    if nome == "" and tipo == "spl":
        b = bytearray(0x200)
        b[:3] = b"SPL"
        b[0x64:0x64+10] = (0x100).to_bytes(4, "little") + (0).to_bytes(2, "little") + (0x100).to_bytes(2, "little") + (0).to_bytes(2, "little") + (0).to_bytes(2, "little")
        b[0x100:0x102] = (146).to_bytes(2, "little")
        b[0x100 + 0x14:0x100 + 0x1C] = b"\0\0\0\0\0\0\0\0"
        b[0x25] = 1
        return bytes(b)
    return None
assert proibidas(cre_nome_vazio, ler_nome_vazio) == []

print("CERTO")
