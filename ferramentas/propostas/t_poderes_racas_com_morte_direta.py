from funcao import com_morte_direta

# Helper para construir SPL
def make_spl(h, n, e, abilities, effects):
    """abilities: lista de (q, i); effects: dict offset->bytes"""
    b = bytearray()
    b.extend(b"SPL ")
    b.extend(b"\0" * 96)                    # 4-99
    b.extend(h.to_bytes(4, "little"))       # 100-103
    b.extend(n.to_bytes(2, "little"))       # 104-105
    b.extend(e.to_bytes(4, "little"))       # 106-109
    # padding to h
    b.extend(b"\0" * (h - 110))
    # abilities
    for q, i in abilities:
        b.extend(b"\0" * 30)                # padding to q,i at +30
        b.extend(q.to_bytes(2, "little"))
        b.extend(i.to_bytes(2, "little"))
        b.extend(b"\0" * (0x28 - 34))       # rest of ability (40-34=6)
    # pad to e if needed
    if len(b) < e:
        b.extend(b"\0" * (e - len(b)))
    # effects
    for off, val in effects.items():
        if off + len(val) > len(b):
            b.extend(b"\0" * (off + len(val) - len(b)))
        b[off:off+len(val)] = val
    return bytes(b)

# Helper para construir ITM
def make_itm(h, n, e, abilities, effects):
    b = bytearray()
    b.extend(b"ITM ")
    b.extend(b"\0" * 96)
    b.extend(h.to_bytes(4, "little"))
    b.extend(n.to_bytes(2, "little"))
    b.extend(e.to_bytes(4, "little"))
    b.extend(b"\0" * (h - 110))
    for q, i in abilities:
        b.extend(b"\0" * 30)
        b.extend(q.to_bytes(2, "little"))
        b.extend(i.to_bytes(2, "little"))
        b.extend(b"\0" * (0x38 - 34))
    if len(b) < e:
        b.extend(b"\0" * (e - len(b)))
    for off, val in effects.items():
        if off + len(val) > len(b):
            b.extend(b"\0" * (off + len(val) - len(b)))
        b[off:off+len(val)] = val
    return bytes(b)

# SPL valido com efeito 13 (0x0d) presente
spl_com_13 = make_spl(128, 1, 176, [(1, 0)], {176: b"\x0d\0"})
assert com_morte_direta(spl_com_13) is True

# SPL valido sem efeito 13
spl_sem_13 = make_spl(128, 1, 176, [(1, 0)], {176: b"\x0e\0"})
assert com_morte_direta(spl_sem_13) is False

# ITM valido com efeito 13
itm_com_13 = make_itm(128, 1, 176, [(1, 0)], {176: b"\x0d\0"})
assert com_morte_direta(itm_com_13) is True

# ITM valido sem efeito 13
itm_sem_13 = make_itm(128, 1, 176, [(1, 0)], {176: b"\x0e\0"})
assert com_morte_direta(itm_sem_13) is False

# Arquivo muito curto (< 0x72 = 114 bytes)
assert com_morte_direta(b"SPL " + b"\0" * 100) is False

# Magic invalido
assert com_morte_direta(b"XXX " + b"\0" * 110) is False

# Limite exato: len(b) == 0x72 (114), magic valido, mas h+n*passo > len
curto_exato = b"SPL " + b"\0" * 96 + (200).to_bytes(4, "little") + (1).to_bytes(2, "little") + (0).to_bytes(4, "little") + b"\0" * 4
assert len(curto_exato) == 114
assert com_morte_direta(curto_exato) is False

# Malformado: h + passo * n > len(b)
malformado = make_spl(200, 1, 0, [(1, 0)], {})
# make_spl com h=200 cria arquivo com len ~200+40=240, mas h+passo*n = 240
# Vamos fazer um onde h+passo*n > len real
malformado2 = bytearray(b"SPL " + b"\0" * 96)
malformado2.extend((200).to_bytes(4, "little"))
malformado2.extend((1).to_bytes(2, "little"))
malformado2.extend((0).to_bytes(4, "little"))
malformado2.extend(b"\0" * 20)  # total ~126, h+passo*n = 240 > 126
assert com_morte_direta(bytes(malformado2)) is False

# n = 0 (sem habilidades)
sem_habilidades = make_spl(128, 0, 176, [], {})
assert com_morte_direta(sem_habilidades) is False

# Limite: h + passo * n == len(b) (exato, nao malformado)
limite_exato = make_spl(128, 1, 176, [(1, 0)], {176: b"\x0d\0"})
assert com_morte_direta(limite_exato) is True

# Um a mais no limite: h + passo * n > len(b) (malformado)
# h=160, n=1, passo=40 => h+passo*n=200. Fazer len=158
limite_um_mais = bytearray(b"SPL " + b"\0" * 96)
limite_um_mais.extend((160).to_bytes(4, "little"))
limite_um_mais.extend((1).to_bytes(2, "little"))
limite_um_mais.extend((0).to_bytes(4, "little"))
limite_um_mais.extend(b"\0" * 48)  # total 158, h+passo*n=200 > 158
assert com_morte_direta(bytes(limite_um_mais)) is False

# Multiplas habilidades: uma com efeito 13, outra sem
# hab 0: q=1,i=0 -> k=0 -> effect at e+0 = 176
# hab 1: q=1,i=0 -> k=0 -> effect at e+0 = 176 (same)
# Para testar hab separadas, preciso q>1 ou i diferente
# A funcao faz: for k in range(i, i+q)
# Se hab 0 tem q=1,i=0 -> k=0
# Se hab 1 tem q=1,i=1 -> k=1 -> effect at e+48
multiplas = make_spl(128, 2, 176, [(1, 0), (1, 1)], {176: b"\x0d\0", 224: b"\x0e\0"})
assert com_morte_direta(multiplas) is True

# Efeito 13 na segunda habilidade (k=1 -> offset e+48)
multiplas_segunda = make_spl(128, 2, 176, [(1, 0), (1, 1)], {176: b"\x0e\0", 224: b"\x0d\0"})
assert com_morte_direta(multiplas_segunda) is True

# q > 1 na mesma habilidade: k=0 e k=1
multiplas_q = make_spl(128, 1, 176, [(2, 0)], {176: b"\x0e\0", 224: b"\x0d\0"})
assert com_morte_direta(multiplas_q) is True

# Efeito 13 no primeiro de q=2
multiplas_q_primeiro = make_spl(128, 1, 176, [(2, 0)], {176: b"\x0d\0", 224: b"\x0e\0"})
assert com_morte_direta(multiplas_q_primeiro) is True

print("CERTO")
