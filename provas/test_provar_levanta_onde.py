import provar_levanta_onde as q

M = {v: (f"UVT{v}", 1, True) for v in q.VAGAS}


def test_todos_voltam_um_fica_e_ninguem_morreu():
    vivo = {v: (*M[v][:2], False) for v in M}
    assert q.julgar(M, vivo)[0] == 0
    s, linhas = q.julgar(M, {**vivo, 5: ("UVT5", 5, True)})
    assert s == 1 and "continua morto" in linhas[3]
    assert q.julgar(vivo, vivo)[0] == 2
    assert q.julgar(M, {2: M[2]})[0] == 2


def test_uma_magia_por_morto_e_o_save_so_depois():
    t = q.lua("SPPR504")
    assert t.count('ReallyForceSpellRES') == 4 and t.index("morreu.") < t.index("ReallyForceSpellRES") < t.index("voltou.")


def test_a_viagem_vem_antes_da_morte():
    t = q.lua("SPPR504", "BG2600,10,20")
    assert t.count('LeaveAreaLUA("BG2600"') + t.count('LeaveAreaLUA(\\"BG2600') == 5 and t.index("LeaveAreaLUA") < t.index("Kill(Myself)")


def test_as_globais_entram_antes_de_tudo_em_lotes():
    t = q.lua("SPPR504", None, [(f"G{i}", i) for i in range(13)])
    assert t.count("SetGlobal(") == 13 and t.rindex("SetGlobal(") < t.index("Kill(Myself)")
