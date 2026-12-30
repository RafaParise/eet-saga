"""provar_sozinho.py sem jogo: a ficha remontada, a roupa, o piloto e o julgamento"""
import struct

import provar_sozinho as p


def ficha(vagas=((0, 2, 2, 1), (0, 1, 1, 2)), inatas=(b"SPIN101",)):
    f = bytearray(0x2D4 + 80)
    f[0x33] = 1
    struct.pack_into("<I", f, 0x2B8, 0x2D4)
    ef = b"\x07" * 264
    struct.pack_into("<II", f, 0x2C4, len(f), 1)
    f += ef
    k = struct.pack("<8sHH", b"SPWI112", 0, 1)
    struct.pack_into("<II", f, 0x2A0, len(f), 1)
    f += k
    struct.pack_into("<II", f, 0x2A8, len(f), len(vagas))
    f += b"".join(struct.pack("<HHHHII", *v, 0, len(inatas) if v[3] == 2 else 0) for v in vagas)
    struct.pack_into("<II", f, 0x2B0, len(f), len(inatas))
    return bytes(f) + b"".join(struct.pack("<8sI", i, 1) for i in inatas)


def test_magias_enchem_as_vagas_de_mago_e_as_inatas_ficam():
    sabe, vagas = p.tabelas_da_ficha(p.com_magias(ficha(), {1: ["SPWI114", "SPWI112"]}))
    assert [p.res(m[:8]) for m in vagas[0][4]] == ["SPWI114", "SPWI112"] and [p.res(m[:8]) for m in vagas[1][4]] == ["SPIN101"]
    assert [p.res(k[:8]) for k in sabe] == ["SPWI112", "SPWI114"]
    assert all(m[8] == 1 for v in vagas for m in v[4])


def test_sem_livro_a_ficha_guarda_o_que_tinha():
    antes, depois = p.tabelas_da_ficha(ficha()), p.tabelas_da_ficha(p.com_magias(ficha(), {}))
    assert antes == depois


def test_vestir_guarda_os_efeitos_do_kit_e_poe_cada_coisa_no_lugar():
    f = p.com_itens(ficha(), [(0, "helm01", 0), (18, "potn52", 15)], [b"\x09" * 264])
    o, n = struct.unpack_from("<II", f, 0x2C4)
    assert n == 2 and f[o] == 7 and f[o + 264] == 9
    oi, ni = struct.unpack_from("<II", f, 0x2BC)
    vagas = struct.unpack_from("<38h", f, 0x2D4)
    assert ni == 2 and vagas[0] == 0 and vagas[18] == 1 and vagas[1] == -1 and f[oi + 20:oi + 26] == b"POTN52" and struct.unpack_from("<H", f, oi + 30)[0] == 15


def item(cat, efs=(), nao=0, bandeiras=4, pericia=0, kit=0):
    d = bytearray(0x72 + 0x38)
    d[:4] = b"ITM "
    struct.pack_into("<IHI", d, 0x18, bandeiras, cat, nao)
    d[0x29], d[0x31] = kit, pericia
    struct.pack_into("<IH", d, 0x64, 0x72, 1 if pericia else 0)
    struct.pack_into("<IHH", d, 0x6A, len(d), 0, len(efs))
    if pericia:
        d[0x72], d[0x72 + 0x16], d[0x72 + 0x18] = 1, 8, 1
    for op, a, b in efs:
        e = bytearray(48)
        struct.pack_into("<Hxxii", e, 0, op, a, b)
        d += e
    return bytes(d)


ITENS = {"placa": item(2, [(0, 1, 16)]), "manto1": item(32, [(0, 1, 0)]), "anel1": item(10, [(0, 1, 0)]), "anel2": item(10, [(0, 2, 0)]), "maldito": item(10, [(0, 9, 0)], bandeiras=0x14), "preso": item(10, [(0, 9, 0)], bandeiras=0),
         "escudo": item(12, [(0, 1, 0)]), "espada": item(20, pericia=90), "espadao": item(20, pericia=93, bandeiras=6)}


def veste(nomes, classe="FIGHTER", sozinhos=()):
    return dict(p.guarda_roupa(nomes, lambda n, _: ITENS[n], classe, 0x4000, set(sozinhos), lambda d: True))


def test_roupa_nao_leva_maldito_nem_o_que_nao_cai_e_soma_so_uma_das_que_nao_se_somam():
    v = veste(ITENS.keys() - {"espadao"}, sozinhos=("anel1", "anel2", "manto1"))
    assert v[p.pca.CORPO] == "placa" and v[p.pca.ESCUDO] == "escudo" and v[p.pca.ARMA1] == "espada"
    assert sorted(x for x in v.values() if x in ("anel1", "anel2", "manto1")) == ["anel2"]
    assert not {"maldito", "preso"} & set(v.values())


def test_duas_maos_dispensa_escudo_e_o_monge_nao_leva_arma():
    assert p.pca.ESCUDO not in veste({"espadao", "escudo"}) and p.pca.ARMA1 not in veste({"espada", "anel1"}, "MONK")


def test_trava_de_classe_e_de_kit():
    assert not p.pode(item(2, nao=p.fere.CLASSES["mago"]), "DIVINER") and p.pode(item(2, nao=p.fere.CLASSES["mago"]), "FIGHTER")
    assert not p.pode(item(2, kit=0x40), "THIEF", 0x40000000) and p.pode(item(2, kit=0x40), "THIEF")


def test_piloto_gasta_o_que_tem_protege_se_primeiro_e_o_mago_nao_vai_para_o_soco():
    r = p.piloto([("SPWI304", "ele"), ("SPWI408", "eu")], "POTN52", ("POTN14", "POTN09"), perto=False)
    assert r.index('SpellRES("SPWI408",Myself)') < r.index('SpellRES("SPWI304",NearestEnemyOf') and "Attack" not in r and "ForceSpell" not in r
    assert r.count("HaveSpellRES") == 2 and r.count("IF\n") == r.count("END\n")
    assert "AttackReevaluate" in p.piloto([], "POTN52", ())


def test_so_conta_contra_a_classe_a_luta_que_o_controle_vence():
    V, D = ["venceu"], ["perdeu"]
    j = lambda monge, guerreiro: p.julgar({("MONK", "x"): monge, ("FIGHTER", "x"): guerreiro}, ("MONK", "FIGHTER"))[0]  # noqa: E731
    assert (j(V, V), j(V, D), j(D, V), j(D, D), j([None], V), j(D, [None])) == (0, 0, 1, 2, 2, 2)


def test_toda_luta_tem_jogo_do_caminho_e_as_tres_etapas():
    assert all(v[0] in p.fere.CAMINHO for v in p.LUTAS.values())
    assert {x.split("-")[0] for x in p.LUTAS} == {"bg1", "sod", "bg2", "tob", "iwd1", "iwd2"} and len(p.LUTAS) == 18


def test_nenhuma_partida_da_subida_passa_das_gravacoes_que_o_jogo_guarda():
    partes = p.degraus()
    assert tuple(x for q in partes for x in q) == p.XPS and max(map(len, partes)) <= p.GUARDA == 4
