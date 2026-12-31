from funcao import estados_da_loja

def u32(x):
    return x.to_bytes(4, "little")

def make_dlg(ns, states, transitions, actions):
    state_data = b"".join(u32(a) + u32(b) + u32(c) + u32(d) for a, b, c, d in states)
    
    trans_data = b""
    for tr in transitions:
        fl, _, _, _, a = tr
        trans_data += u32(fl) + u32(0) + u32(0) + u32(0) + u32(a)
        trans_data += b"\x00" * 12
    
    na = len(actions)
    action_strings = b"".join(s.encode("latin1") for s in actions)
    action_lengths = [len(s.encode("latin1")) for s in actions]
    
    os_ = 48
    ot = os_ + len(state_data)
    oa = ot + len(trans_data)
    action_strings_offset = oa + 8 * na
    
    action_offsets = []
    current = action_strings_offset
    for length in action_lengths:
        action_offsets.append((current, length))
        current += length
    
    action_table = b"".join(u32(o) + u32(n) for o, n in action_offsets)
    
    header = u32(ns) + u32(os_) + u32(len(transitions)) + u32(ot) + u32(0) + u32(0) + u32(0) + u32(0) + u32(oa) + u32(na)
    
    blob = b"\x00" * 8 + header + state_data + trans_data + action_table + action_strings
    return blob

# Caso comum: 1 estado com transição que tem fl&4 e action com JL#RUP_A"
dlg1 = make_dlg(
    ns=1,
    states=[(0, 0, 1, 0)],
    transitions=[(4, 0, 0, 0, 0)],
    actions=['JL#RUP_A"']
)
assert estados_da_loja(dlg1) == [0]

# Lista vazia: ns=0
dlg_empty_ns = make_dlg(0, [], [], [])
assert estados_da_loja(dlg_empty_ns) == []

# Texto vazio: na=0
dlg_empty_na = make_dlg(1, [(0, 0, 0, 0)], [], [])
assert estados_da_loja(dlg_empty_na) == []

# Limite fl & 4: fl=4 (match), fl=3 (no match), fl=5 (match), fl=0 (no match)
dlg_fl4 = make_dlg(1, [(0, 0, 1, 0)], [(4, 0, 0, 0, 0)], ['JL#RUP_A"'])
assert estados_da_loja(dlg_fl4) == [0]

dlg_fl3 = make_dlg(1, [(0, 0, 1, 0)], [(3, 0, 0, 0, 0)], ['JL#RUP_A"'])
assert estados_da_loja(dlg_fl3) == []

dlg_fl5 = make_dlg(1, [(0, 0, 1, 0)], [(5, 0, 0, 0, 0)], ['JL#RUP_A"'])
assert estados_da_loja(dlg_fl5) == [0]

dlg_fl0 = make_dlg(1, [(0, 0, 1, 0)], [(0, 0, 0, 0, 0)], ['JL#RUP_A"'])
assert estados_da_loja(dlg_fl0) == []

# Limite action string: exact match, case variations, partial, no match
dlg_exact = make_dlg(1, [(0, 0, 1, 0)], [(4, 0, 0, 0, 0)], ['JL#RUP_A"'])
assert estados_da_loja(dlg_exact) == [0]

dlg_lower = make_dlg(1, [(0, 0, 1, 0)], [(4, 0, 0, 0, 0)], ['jl#rup_a"'])
assert estados_da_loja(dlg_lower) == [0]

dlg_partial = make_dlg(1, [(0, 0, 1, 0)], [(4, 0, 0, 0, 0)], ['JL#RUP_A'])
assert estados_da_loja(dlg_partial) == []

dlg_nomatch = make_dlg(1, [(0, 0, 1, 0)], [(4, 0, 0, 0, 0)], ['OUTRO'])
assert estados_da_loja(dlg_nomatch) == []

# Múltiplos estados: só o que tem match entra
dlg_multi = make_dlg(
    ns=3,
    states=[(0, 0, 1, 0), (0, 1, 1, 0), (0, 2, 1, 0)],
    transitions=[(4, 0, 0, 0, 0), (0, 0, 0, 0, 0), (4, 0, 0, 0, 0)],
    actions=['JL#RUP_A"']
)
assert estados_da_loja(dlg_multi) == [0, 2]

# Múltiplas actions: índice correto é usado
dlg_multi_act = make_dlg(
    ns=1,
    states=[(0, 0, 1, 0)],
    transitions=[(4, 0, 0, 0, 1)],
    actions=['OUTRO', 'JL#RUP_A"']
)
assert estados_da_loja(dlg_multi_act) == [0]

print("CERTO")
