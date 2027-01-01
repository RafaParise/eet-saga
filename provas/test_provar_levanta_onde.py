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


OB = '0 0 0 0 0 0 0 {} 0 0 0 0 ""OB\n'
TR = 'TR\n{} 1 0 0 "" "" OB\n' + OB + 'TR\n'
FIM = "CO\nRS\nRE\n100AC\nRE\nRS\nCR\n"
UM = "CR\nCO\n" + TR.format("16413 0", 21) + FIM
ROBE = "CR\nCO\n" + TR.format("16412 4032", 21) + 'TR\n16399 0 0 0 0 "LOCALSChultRobe" "" OB\n' + OB.format(0) + "TR\n" + FIM
BCS = ("SC\n" + UM + ROBE + "SC\n").encode()


def test_tira_um_bloco_e_so_ele():
    assert q.sem_bloco(BCS, 1) == ("SC\n" + ROBE + "SC\n").encode()


def test_a_guarda_poe_os_seis_antes_das_condicoes():
    g = q.com_guarda(BCS, 1)
    assert g.count(b"16412 4032 1") == 7 and [b" %d 0 0 0 0 " % k in q.blocos(g)[0] for k in range(21, 27)] == [True] * 6
    assert q.blocos(g)[1] == ROBE.encode() and q.blocos(g)[0].index(b"16412") < q.blocos(g)[0].index(b"16413")


def test_o_roteiro_volta_mesmo_com_erro_e_depois_de_queda(tmp_path):
    (tmp_path / "override").mkdir()
    arq = tmp_path / "override/baldur.bcs"
    arq.write_bytes(BCS)
    try:
        with q.roteiro_trocado(tmp_path, lambda b: q.sem_bloco(b, 1)):
            assert arq.read_bytes() != BCS
            raise SystemExit("caiu")
    except SystemExit:
        pass
    assert arq.read_bytes() == BCS and not (tmp_path / "uv-baldur-original.bcs").exists()
    (tmp_path / "uv-baldur-original.bcs").write_bytes(BCS)
    arq.write_bytes(b"resto da queda")
    with q.roteiro_trocado(tmp_path, None):
        assert arq.read_bytes() == BCS


def test_a_marca_da_bodil_vem_antes_da_morte():
    t = q.lua("SPPR504", bodil=True)
    assert "UVSEIS" in t and t.index("UVSEIS") < t.index("Kill(Myself)") and "UVSEIS" not in q.lua("SPPR504")


def test_ja_mortos_ninguem_morre_de_novo():
    t = q.lua("SPPR504", matar=False)
    assert "Kill(Myself)" not in t and t.count("ReallyForceSpellRES") == 4 and "morreu." in t


def test_troca_o_roteiro_do_dragonspear_sem_tocar_no_outro(tmp_path):
    (tmp_path / "override").mkdir()
    for n in ("baldur.bcs", "bdbaldur.bcs"):
        (tmp_path / "override" / n).write_bytes(BCS)
    with q.roteiro_trocado(tmp_path, lambda b: b"velho", "bdbaldur.bcs"):
        assert (tmp_path / "override/bdbaldur.bcs").read_bytes() == b"velho" and (tmp_path / "override/baldur.bcs").read_bytes() == BCS
    assert (tmp_path / "override/bdbaldur.bcs").read_bytes() == BCS


def test_a_campanha_muda_so_o_nome_dela_e_na_copia(tmp_path):
    save = tmp_path / "s"
    save.mkdir()
    gam = bytes(range(256)) * 2
    (save / "BALDUR.gam").write_bytes(gam)
    novo = (q.na_campanha(save, tmp_path / "d", "C#STSD") / "BALDUR.gam").read_bytes()
    assert novo[0x94:0x9C] == b"C#STSD\0\0" and novo[:0x94] + novo[0x9C:] == gam[:0x94] + gam[0x9C:]
    assert (save / "BALDUR.gam").read_bytes() == gam
