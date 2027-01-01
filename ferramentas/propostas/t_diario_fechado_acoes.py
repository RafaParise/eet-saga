from funcao import acoes

def p32(x):
    return x.to_bytes(4, "little")

def mk_buf(ns, os_, ot, oa, states, actions, action_texts, strings):
    buf = bytearray(8)
    buf += p32(ns) + p32(os_) + p32(0) + p32(ot) + p32(0) + p32(0) + p32(0) + p32(0) + p32(oa) + p32(0)
    
    while len(buf) < os_ + 16 * len(states) + 4:
        buf += b"\x00"
    for s, (de, n) in enumerate(states):
        off = os_ + 16 * s + 4
        buf[off:off+8] = p32(de) + p32(n)
    
    while len(buf) < ot + 32 * len(actions):
        buf += b"\x00"
    for k, (fl, ac) in enumerate(actions):
        off = ot + 32 * k
        buf[off:off+20] = p32(fl) + p32(0) + p32(0) + p32(0) + p32(ac)
    
    while len(buf) < oa + 8 * len(action_texts):
        buf += b"\x00"
    for ac, (o, tam) in enumerate(action_texts):
        off = oa + 8 * ac
        buf[off:off+8] = p32(o) + p32(tam)
    
    max_off = max((o + tam for o, tam in action_texts), default=0)
    while len(buf) < max_off:
        buf += b"\x00"
    for o, data in strings.items():
        buf[o:o+len(data)] = data
    
    return bytes(buf)

# Caso comum: 1 estado, 1 ação com fl&4, string "teste"
b = mk_buf(
    ns=1, os_=48, ot=64, oa=128,
    states=[(0, 1)],
    actions=[(4, 0)],
    action_texts=[(148, 5)],
    strings={148: b"teste"}
)
assert acoes(b) == [(0, 0, "teste")]

# Lista vazia: ns=0
b2 = mk_buf(ns=0, os_=48, ot=64, oa=128, states=[], actions=[], action_texts=[], strings={})
assert acoes(b2) == []

# Estado sem ações (n=0)
b3 = mk_buf(ns=1, os_=48, ot=64, oa=128, states=[(0, 0)], actions=[], action_texts=[], strings={})
assert acoes(b3) == []

# Ação sem fl&4 (fl=0) -> não entra no if
b4 = mk_buf(
    ns=1, os_=48, ot=64, oa=128,
    states=[(0, 1)],
    actions=[(0, 0)],
    action_texts=[(0, 0)],
    strings={}
)
assert acoes(b4) == []

# Limite: fl=3 (não tem bit 2) vs fl=4 (tem bit 2)
b5 = mk_buf(
    ns=1, os_=48, ot=64, oa=128,
    states=[(0, 1)],
    actions=[(3, 0)],
    action_texts=[(0, 0)],
    strings={}
)
assert acoes(b5) == []

b6 = mk_buf(
    ns=1, os_=48, ot=64, oa=128,
    states=[(0, 1)],
    actions=[(4, 0)],
    action_texts=[(148, 1)],
    strings={148: b"x"}
)
assert acoes(b6) == [(0, 0, "x")]

# Múltiplas ações no mesmo estado
b7 = mk_buf(
    ns=1, os_=48, ot=64, oa=128,
    states=[(0, 2)],
    actions=[(4, 0), (4, 1)],
    action_texts=[(148, 1), (150, 1)],
    strings={148: b"a", 150: b"b"}
)
assert acoes(b7) == [(0, 0, "a"), (0, 1, "b")]

# Múltiplos estados (offsets não sobrepostos: os_=48, 2 estados -> 80; ot=80, 2 ações -> 144; oa=144)
b8 = mk_buf(
    ns=2, os_=48, ot=80, oa=144,
    states=[(0, 1), (1, 1)],
    actions=[(4, 0), (4, 1)],
    action_texts=[(160, 1), (162, 1)],
    strings={160: b"u", 162: b"v"}
)
assert acoes(b8) == [(0, 0, "u"), (1, 0, "v")]

# String vazia (tam=0)
b9 = mk_buf(
    ns=1, os_=48, ot=64, oa=128,
    states=[(0, 1)],
    actions=[(4, 0)],
    action_texts=[(148, 0)],
    strings={}
)
assert acoes(b9) == [(0, 0, "")]

print("CERTO")
