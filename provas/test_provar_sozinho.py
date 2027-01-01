"""provar_sozinho.py sem jogo: a ficha remontada, a roupa, o piloto e o julgamento"""
import re
import struct

import pytest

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
    assert r.index('SpellRES("SPWI408",Myself)') < r.index('SpellRES("SPWI304",NearestEnemyOf') and r.index("Attack") > r.index('!HaveSpellRES("SPWI304")') and "ForceSpell" not in r
    assert r.count("HaveSpellRES") == 3 and r.count("IF\n") == r.count("END\n")
    assert "AttackReevaluate" in p.piloto([], "POTN52", ())


def test_piloto_cura_so_ferido_e_arma_a_armadilha_so_antes():
    b = {m: next(x for x in p.piloto([("A", "cura"), ("B", "antes"), ("C", "luta")], "POTN52", ()).split("END\n") if f'SpellRES("{m}"' in x) for m in "ABC"}
    assert "HPPercentLT(Myself,50)" in b["A"] and "!See(" in b["B"] and "  See(" in b["C"] and all('",Myself)' in x for x in b.values())


def test_o_uso_de_cada_magia_e_dito_e_a_que_ninguem_listou_nao_se_usa():
    assert [p.uso_da(m) for m in ("SPWI305", "SPWI112", "SPPR402", "SPCL412", "SPCL815", "SPWI909", "SPCL922")] == ["eu", "ele", "eu", "antes", "cura", "luta", None]
    assert all(p.uso_da(m) for d in (p.MAGIAS, p.DE_SACERDOTE) for ms in d.values() for m in ms)


def test_sacerdote_so_memoriza_o_que_ja_conhece():
    f = bytearray(ficha(vagas=((0, 2, 2, 0),), inatas=()))
    assert not p.tabelas_da_ficha(p.com_magias(f, {}, {1: ("SPPR111",)}))[1][0][4]
    assert [p.res(m[:8]) for m in p.tabelas_da_ficha(p.com_magias(f, {}, {1: ("SPPR111", "SPWI112")}))[1][0][4]] == ["SPWI112"] * 2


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


class Lojas:
    """uma loja do jogo de agora, com um item barato e um caro"""
    def ler(self, n, ext):
        if ext == "sto":
            d = bytearray(0x9C)
            struct.pack_into("<II", d, 0x34, 0x9C, 2)
            return bytes(d) + b"".join(x.ljust(28, b"\0") for x in (b"BARATO", b"CARO"))
        d = bytearray(item(2))
        struct.pack_into("<I", d, 0x34, {"barato": 100, "caro": 5000}[n])
        return bytes(d)


def test_do_jogo_da_luta_so_o_que_a_loja_vende_e_cabe_no_teto():
    alc = {"BG1": {"itm": {"placa do chefe", "barato"}, "sto": {"loja"}}, "Icewind Dale 1": {"itm": {"tesouro do fim"}, "sto": {"loja"}}}
    assert p.ao_alcance(Lojas(), alc, "BG1", "comeco") == {"barato"} and p.ao_alcance(Lojas(), alc, "BG1", "meio") == {"barato", "caro"}
    assert p.ao_alcance(Lojas(), alc, "Icewind Dale 1", "comeco") == {"placa do chefe", "barato"}


def test_arma_de_cargas_nao_conta():
    d = bytearray(ITENS["espada"])
    assert p.dano(d) > 0
    struct.pack_into("<H", d, 0x72 + 0x22, 25)
    assert p.dano(d) == 0


def test_luta_fora_da_dificuldade_pedida_nao_e_prova():
    v = "UVREF VENCEU em 10 s\n"
    assert p.ler_luta("UVREF dificuldade 5 legado 1\n" + v) == "venceu"
    assert all(p.ler_luta(x + v) is None for x in ("UVREF dificuldade 5\n", "UVREF dificuldade 5 legado 0\n", "UVREF dificuldade 2 legado 1\n", ""))
    assert p.ler_luta("UVREF dificuldade 5\n" + v, False) == p.ler_luta("UVREF dificuldade 5 legado 0\n" + v, False) == "venceu"
    assert p.ler_luta("UVREF dificuldade 5 legado 1\n" + v, False) is None
    assert p.LEGADO == ("Game Options/Difficulty Level=5", "Game Options/Suppress Extra Difficulty Damage=0", "Game Options/BD_NIGHTMARE_MODE=1")
    assert p.ler_luta("UVREF dificuldade 5 legado 1 semdobro 0\n" + v) == "venceu" and p.ler_luta("UVREF dificuldade 5 legado 1 semdobro 1\n" + v) is None
    g = b"xx" + b"BD_NIGHTMARE_MODE".ljust(0x28, b"\0") + bytes(8)
    assert p.marca_legado(g, True)[2 + 0x28] == 1 and p.marca_legado(p.marca_legado(g, True), False) == g


def test_poder_de_lista_gasta_o_poder_e_lanca_a_escolha():
    b = p.piloto([("UVMO04", p.uso_da("UVMO04")), ("UVBM01", p.uso_da("UVBM01")), ("UVTH05", p.uso_da("UVTH05")), ("UVBM10", p.uso_da("UVBM10"))], "POTN08", ())
    assert 'ForceSpellRES("UVMO04A",Myself)' in b and 'RemoveSpellRES("UVMO04")' not in b  # a vontade
    assert b.index('RemoveSpellRES("UVBM01")') < b.index('ForceSpellRES("UVBM01A",Myself)') and b.count("UVBM01A") == 1
    no_chao = p.piloto([("UVBM01", "uma"), ("UVTH02", "uma")], "POTN08", (), chao=(300, 200))
    assert 'ForceSpellPointRES("UVBM01A",[300.200])' in no_chao and 'ForceSpellRES("UVBM01A"' not in no_chao and 'ForceSpellRES("UVTH02A",Myself)' in no_chao
    golpe = next(x for x in b.split("END\n") if "UVTH05D" in x)
    assert "See(NearestEnemyOf(Myself))" in golpe and "UVU" not in golpe
    assert 'SpellRES("UVBM10",Myself)' in b


def test_mago_so_vai_de_arma_sem_magia_de_ataque():
    fim = p.piloto([("SPWI304", "ele"), ("SPWI112", "ele")], "POTN08", (), perto=False).split("END\n")[-2]
    assert "AttackReevaluate" in fim and '!HaveSpellRES("SPWI112")' in fim
    assert 'OR(2)\n  !HaveSpellRES("SPWI304")\n  ' + p.LONGE[1:] in fim  # a que explode pode sobrar com o inimigo colado: nao segura a arma


def test_quem_perde_o_inimigo_de_vista_vai_atras_dele():
    """31/12: o adivinho ficou invisivel, o chefe parou de segui-lo e os dois esperaram 536 s a 512 pontos um do outro, com o chefe a 56 de 332"""
    b = p.piloto([("SPWI304", "ele"), ("SPWI408", "eu")], "POTN08", (), perto=False, procura=["UVALVO6"]).split("END\n")
    assert 'SetGlobal("UVACHOU","LOCALS",1)' in b[0] and "Continue()" in b[0]  # antes de tudo: a magia para o roteiro e a marca nunca seria posta
    anda = next(i for i, x in enumerate(b) if 'MoveToObject("UVALVO6")' in x)
    assert "!See(NearestEnemyOf(Myself))" in b[anda] and 'Global("UVACHOU","LOCALS",1)' in b[anda] and anda > max(i for i, x in enumerate(b) if "SpellRES(" in x)
    assert "MoveToObject" not in p.piloto([("SPWI304", "ele")], "POTN08", ())


def test_nome_vazio_ou_none_nao_se_procura():
    cre = lambda n: bytes(0x280) + n.ljust(32, b"\0")  # noqa: E731
    assert p.nomes_de([cre(b"UVALVO6"), cre(b"none"), cre(b""), cre(b"c6bodhi")]) == ["UVALVO6", "c6bodhi"]


def test_o_que_explode_so_vai_com_o_inimigo_longe():
    b = p.piloto([("SPWI412", "ele"), ("SPWI304", "ele"), ("SPWI112", "ele")], "POTN08", (), perto=False).split("END\n")
    de = lambda m: next(i for i, x in enumerate(b) if f'SpellRES("{m}",N' in x)  # noqa: E731
    assert p.LONGE in b[de("SPWI304")] and p.LONGE not in b[de("SPWI112")] and de("SPWI304") < de("SPWI412") < de("SPWI112")


def test_pele_de_pedra_volta_quando_acaba():
    b = p.piloto([("SPWI408", "eu"), ("SPWI405", "eu")], "POTN08", ())
    assert "STONESKINS" in next(x for x in b.split("END\n") if 'SpellRES("SPWI408",M' in x) and 'UVM1","LOCALS",120' in b


def vestido(f):
    """{lugar do corpo: item}"""
    lug, o, n = struct.unpack_from("<III", f, 0x2B8)
    itens = [p.res(f[o + 20 * i:o + 20 * i + 8]) for i in range(n)]
    return {k: itens[v] for k in range(38) if (v := struct.unpack_from("<H", f, lug + 2 * k)[0]) != 0xFFFF}


def com_tres_itens():
    f = bytearray(ficha())
    itens = b"".join(n.ljust(20, b"\0") for n in (b"ELMO", b"MINHP1", b"ESPADA"))
    o = 0x2D4 + 80
    f[o:o] = itens
    for c in (0x2A0, 0x2A8, 0x2B0, 0x2C4):
        struct.pack_into("<I", f, c, struct.unpack_from("<I", f, c)[0] + len(itens))
    struct.pack_into("<II", f, 0x2BC, o, 3)
    f[0x2D4:0x2D4 + 76] = b"\xff" * 76
    for lugar, i in ((0, 0), (5, 1), (9, 2)):
        struct.pack_into("<H", f, 0x2D4 + 2 * lugar, i)
    return bytes(f)


def test_tirar_a_vida_minima_deixa_o_resto_da_ficha_igual():
    f = com_tres_itens()
    g = p.sem_item(f, ("MINHP1",))
    assert vestido(f) == {0: "ELMO", 5: "MINHP1", 9: "ESPADA"} and vestido(g) == {0: "ELMO", 9: "ESPADA"}
    assert len(g) == len(f) - 20 and p.tabelas_da_ficha(g) == p.tabelas_da_ficha(f)
    e, = struct.unpack_from("<I", g, 0x2C4)
    assert g[e:e + 264] == b"\x07" * 264
    assert p.sem_item(f, ()) == f


def test_bodhi_acaba_onde_ela_foge_e_nao_na_morte():
    assert p.VENCE["bg2-meio"] == "UVFIM" and set(p.QUASE) == {x for x, v in p.VENCE.items() if v == "UVFIM"}
    assert 'HPPercentLT("c6bodhi",10)' in p.piloto([], "POTN52", (), fim=p.QUASE["bg2-meio"])
    assert "UVFIM" not in p.piloto([], "POTN52", ())


def test_pontos_do_ladrao_mudam_de_lugar_e_nao_de_soma():
    todas = [c for g in p.PONTOS for c in g]
    for bolso, abrir in ((150, 0), (200, 0), (225, 125), (225, 225)):
        f = bytearray(ficha())
        f[0x6A], f[0x67], f[0x66] = bolso, abrir, 18
        g = p.com_pontos(f)
        assert sum(g[c] for c in todas) == bolso + abrir and g[0x66] == 18
        assert min(g[c] for c in p.PONTOS[0]) >= min(100, (bolso + abrir) // 3)
    cheio = bytearray(ficha())
    for c in todas:
        cheio[c] = 200
    assert sum(p.com_pontos(cheio)[c] for c in todas) == 1400


def test_so_o_ladrao_some_e_so_depois_das_armadilhas():
    b = p.piloto([("SPCL412", "antes")], "POTN52", ("POTN14",), some="POTN10")
    assert b.index("SPCL412") < b.index("Hide()") < b.index('UseItem("POTN10",Myself)') < b.index("AttackReevaluate")
    assert "Hide()" not in p.piloto([], "POTN52", ("POTN14",))


def test_bomba_so_depois_da_protecao_e_nunca_estraga_o_golpe_escondido():
    b = p.piloto([("UVTH05", "luta")], "POTN52", ("POTN14", *p.FARTURA), some="POTN10", bomba=p.BOMBA[0]).split("END\n")
    usa = lambda q: next(x for x in b if f'UseItem("{q}",' in x)  # noqa: E731
    assert all("!See(NearestEnemyOf(Myself))" in usa(q) and 'SetGlobalTimer("UVREZA"' in usa(q) for q in p.FARTURA)
    assert "  See(" in usa(p.BOMBA[0]) and "!StateCheck(Myself,STATE_INVISIBLE)" in usa(p.BOMBA[0]) and "NearestEnemyOf(Myself))" in usa(p.BOMBA[0])
    assert f'!HasItem("{p.BOMBA[0]}",Myself)' in usa("POTN10")
    assert b.index(usa(p.BOMBA[0])) < next(i for i, x in enumerate(b) if "AttackReevaluate" in x)
    assert p.BOMBA[0] not in p.piloto([], "POTN52", ("POTN14",))


def test_na_equipe_o_piloto_bate_na_ordem_dela():
    b = p.piloto([], "POTN52", (), alvos=("Isair2", "Madae2")).split("END\n")
    q = [i for i, x in enumerate(b) if "AttackReevaluate" in x]
    assert ['"Isair2"' in b[q[0]], '"Madae2"' in b[q[1]], "NearestEnemyOf" in b[q[2]], len(q)] == [True, True, True, 3]


def test_o_nivel_conta_a_experiencia_da_raca():
    """31/12: o monge humano com 214 mil saiu no 9o nivel (225 mil) e a prova parou: a conta era a de antes dos 110% do humano"""
    t = {"tracos": {"Humano": {"experiência": [110, "dmg2"]}}}
    assert p.conta_para_o_nivel(214000, 1, t) == 235400 and p.conta_para_o_nivel(214000, 1, {"tracos": {"Humano": {}}}) == 214000
    with pytest.raises(SystemExit):
        p.conta_para_o_nivel(214000, 2, t)


def area(*atores):
    d = bytearray(0x60)
    struct.pack_into("<I", d, 0x54, len(d))
    struct.pack_into("<H", d, 0x58, len(atores))
    for ficha, lugares in atores:
        a = bytearray(272)
        for o, n in {0x80: ficha, **lugares}.items():
            a[o:o + 8] = n.encode().ljust(8, b"\0")
        d += a
    return bytes(d)


class Areas(dict):
    def nomes(self, _):
        return list(self)

    def ler(self, nome, _):
        return self[nome]


def test_chefe_vem_da_area_em_que_luta_e_nao_daquela_em_que_esta_escondido():
    escondida, luta = area(("41SHERI", {0x50: "41SHERI", 0x78: "IWHIDE3"})), area(("41SHERI", {0x50: "41ARSPEC", 0x58: "41SHERIN"}))
    _, r = p.da_area(Areas(iw4000=escondida, iw4100=luta), "41sheri")
    assert b"41SHERIN" in r and not any(b"IWHIDE" in x for x in r)
    _, r = p.da_area(Areas(iw4000=escondida), "41sheri")  # so ha essa: melhor que ficha sem roteiro (Malavon e os gemeos lutam assim)
    assert any(b"IWHIDE3" in x for x in r)
    assert p.da_area(Areas(iw4000=area(("OUTRO", {0x50: "X"}))), "41sheri") is None


def test_quem_so_luta_depois_da_conversa_entra_ja_tendo_conversado():
    fs = [(1, "uvLog('comeca')"), (2, "cria"), (3, "uvLog('luta') uvLuta()"), (4, "fim")]
    assert p.com_conversa(fs, (), lambda a: f"[{a}]") == fs
    g = p.com_conversa(fs, p.JA_FALOU["iwd2-meio"], lambda a: f"[{a}]")
    assert [x for x in g if x not in fs] == [g[1]] and g[1][1].startswith("cria ") and 'SetNumTimesTalkedTo(1)' in g[1][1]
    assert set(p.JA_FALOU) <= set(p.LUTAS)
    assert 'SetGlobal("FirstIwIHidden","LOCALS",1)' in p.com_conversa(fs, p.JA_FALOU["iwd1-meio"], lambda a: f"[{a}]")[1][1]  # sem a marca o Malavon some para sempre
    assert all(f'"UVALVO{list(p.LUTAS).index(x)}"' in a for x, v in p.JA_FALOU.items() for a in v)


def test_roteiro_de_espera_sozinho_nao_e_roteiro_de_luta():
    d = area(("20ORCCHF", {0x50: "IWHIDE1"}), ("20ORCCHF", {0x50: "IWHIDE1", 0x68: "20TORAKC", 0x78: "00T02ET"}))
    _, r = p.da_area(Areas(iw2001=d), "20orcchf")
    assert b"20TORAKC" in r
    assert p.da_area(Areas(iw2001=area(("20ORCCHF", {0x50: "IWHIDE1"}))), "20orcchf") is None


def test_item_de_dono_e_armadura_que_cala_a_magia_ficam_fora():
    """31/12: as quatro classes lutavam do BG2 em diante com a armadura da Caelar (efeito 319, so ela usa), e o adivinho nao lancava nada (145)"""
    def com(op, so_ele, valor, tabela):
        d = bytearray(0x72 + 48)
        d[:3] = b"ITM"
        p.struct.pack_into("<I", d, 0x6A, 0x72)
        p.struct.pack_into("<HH", d, 0x6E, 0, 1)
        p.struct.pack_into("<HBBiI", d, 0x72, op, 2, so_ele, valor, tabela)
        return bytes(d)
    todas = ("MONK", "THIEF", "BEASTMASTER", "DIVINER", "FIGHTER")
    assert not any(p.pode(com(319, 1, 0, t), c) for t in (10, 11) for c in todas)
    assert all(p.pode(com(319, 0, 0, 11), c) for c in todas)  # so aquela pessoa NAO usa
    assert [c for c in todas if p.pode(com(319, 1, 202, 5), c)] == ["DIVINER"] and [c for c in todas if not p.pode(com(319, 0, 4, 5), c)] == ["THIEF"]
    assert p.pode(com(319, 1, 1, 4), "FIGHTER") and not p.pode(com(319, 1, 2, 4), "FIGHTER")
    assert [c for c in todas if not p.pode(com(145, 0, 0, 0), c)] == ["DIVINER"] and p.pode(com(145, 0, 0, 1), "DIVINER")


def test_sozinho_e_imune_o_fogo_vai_de_perto_e_na_equipe_nao():
    """01/01: cercado por cinco orcs, imune ao fogo, morreu com seis bolas de fogo no livro"""
    m = [("SPWI712", "ele"), ("SPWI313", "ele"), ("SPWI112", "ele")]
    de = lambda b, n: next(x for x in b.split("END\n") if f'SpellRES("{n}"' in x)  # noqa: E731
    sozinho, equipe = p.piloto(m, "POTN08", (), perto=False, so=True), p.piloto(m, "POTN08", (), perto=False)
    assert f"OR(2)\n  {p.LONGE}\n  {p.IMUNE}\n" in de(sozinho, "SPWI712")
    assert p.IMUNE not in de(sozinho, "SPWI313")  # a caveira nao e fogo
    assert p.IMUNE not in equipe and p.LONGE in de(equipe, "SPWI712")
    arma = sozinho.split("END\n")[-2]
    assert f'OR(2)\n  !HaveSpellRES("SPWI712")\n  !{p.IMUNE}\n' in arma and f"!{p.IMUNE}" not in equipe  # com fogo que ainda da para lancar, nao vai de cajado
    assert arma.count("OR(2)") == 3


def test_vaga_que_sobra_leva_a_que_fere():
    assert p.na_memoria(["SPWI114", "SPWI112"])[:5] == ["SPWI114"] + ["SPWI112"] * 4
    assert p.na_memoria(["SPWI305", "SPWI304", "SPWI313"])[:5] == ["SPWI305", "SPWI304", "SPWI313", "SPWI304", "SPWI313"]
    assert p.na_memoria(["SPWI408", "SPWI412"]) == ["SPWI408", "SPWI412"]  # a Maldicao Maior nao fere: repete as duas, como antes
    assert set(p.FERE) <= set(p.CONTRA) and set(p.FOGO) <= set(p.EXPLODE)


def test_a_capa_que_nao_se_soma_nao_tira_o_anel_melhor():
    """01/01/2027: o monge vestia a capa unica +3 e ficava sem o anel +2, com outra capa +3 que se soma na mochila"""
    its = {"capa_so": item(32, [(0, 3, 0), (325, 1, 0)]), "capa": item(32, [(0, 3, 0)]), "anel_so": item(10, [(0, 2, 0)]), "anel": item(10, [(0, 1, 0)])}
    v = dict(p.guarda_roupa(its, lambda n, _: its[n], "MONK", 0x4000, {"capa_so", "anel_so"}, lambda d: True))
    assert sorted(v.values()) == ["anel", "anel_so", "capa"]


def test_ca_fixa_de_bracadeira_e_armadura_nao_se_soma():
    """a armadura que nao se soma so ganha 1 sobre a bracadeira; o anel que nao se soma ganha 2"""
    its = {"couro_so": item(2, [(0, 2, 16)]), "couro": item(2, [(0, 5, 16)]), "bracadeira": item(6, [(0, 3, 16)]), "anel_so": item(10, [(0, 2, 0)])}
    v = dict(p.guarda_roupa(its, lambda n, _: its[n], "THIEF", 0x4000, {"couro_so", "anel_so"}, lambda d: True))
    assert sorted(v.values()) == ["anel_so", "bracadeira", "couro"]


def test_ca_fixa_que_nao_soma_nao_tira_a_luva_que_soma():
    """01/01/2027: a bracadeira de CA 3 tomava o lugar da luva +1 de quem ja tinha placa, e do monge de CA 1 sem roupa"""
    luvas = {"bracadeira": item(6, [(0, 3, 16)]), "luva": item(6, [(0, 1, 0)])}
    com_placa = {**luvas, "placa": item(2, [(0, 1, 16)])}
    v = lambda its, classe, natural=0: sorted(n for _, n in p.guarda_roupa(its, lambda n, _: its[n], classe, 0x4000, set(), lambda d: True, natural=natural))  # noqa: E731
    assert v(com_placa, "FIGHTER") == ["luva", "placa"]
    assert v(luvas, "FIGHTER") == ["bracadeira"]
    assert v(luvas, "MONK", 9) == ["luva"] and v(luvas, "MONK", 7) == ["luva"]
    assert v(luvas, "MONK", 5) == ["bracadeira"]
    assert v({"bracadeira": luvas["bracadeira"]}, "MONK", 9) == ["bracadeira"]  # sem outra, veste a que ha: mal nao faz


def test_a_ca_fixa_de_uma_peca_unica_conta():
    """a placa que nao se soma vale quando ganha das outras; a luva entra do mesmo jeito"""
    its = {"placa_so": item(2, [(0, -3, 16)]), "couro": item(2, [(0, 5, 16)]), "anel_so": item(10, [(0, 2, 0)]), "bracadeira": item(6, [(0, 3, 16)]), "luva": item(6, [(0, 1, 0)])}
    assert sorted(n for _, n in p.guarda_roupa(its, lambda n, _: its[n], "FIGHTER", 0x4000, {"placa_so", "anel_so"}, lambda d: True)) == ["luva", "placa_so"]


def test_cinto_contra_o_golpe_de_quem_se_enfrenta():
    its = {"esmaga": item(3, [(0, 4, 1)]), "geral": item(3, [(0, 3, 0)])}
    for contra, quer in ((0, "geral"), (1, "esmaga"), (8, "geral")):
        assert [n for _, n in p.guarda_roupa(its, lambda n, _: its[n], "MONK", 0x4000, set(), lambda d: True, contra=contra)] == [quer]
    assert set(p.GOLPE_DE) <= set(p.LUTAS)


def test_mira_o_chefe_antes_de_quem_esta_mais_perto():
    """01/01: o adivinho gastou os 17 feiticos nos monstros da umbria, mais perto, e o Malavon levou 0 e 17 de dano"""
    m = [("SPWI304", "ele"), ("SPWI112", "ele")]
    b = p.piloto(m, "POTN08", (), perto=False, so=True, mira=("UVALVO13",)).split("END\n")
    onde = lambda feitico, alvo: next(i for i, x in enumerate(b) if f'SpellRES("{feitico}",{alvo})' in x)  # noqa: E731
    chefe, perto = '"UVALVO13"', "NearestEnemyOf(Myself)"
    assert max(onde(f, chefe) for f, _ in m) < min(onde(f, perto) for f, _ in m)  # tudo no chefe enquanto ele esta a vista; o resto so quando ele some
    bola = b[onde("SPWI304", chefe)]
    assert 'See("UVALVO13")' in bola and '!Range("UVALVO13",18)' in bola and p.LONGE not in bola  # a explosao e no chefe: a distancia que conta e a dele
    assert "Range(" not in b[onde("SPWI112", chefe)]
    assert 'OR(3)\n  !HaveSpellRES("SPWI304")\n  !See("UVALVO13")\n  Range("UVALVO13",18)\n' in b[-2]  # nao vai de cajado com fogo que ainda alcanca o chefe
    assert p.piloto(m, "POTN08", (), perto=False, so=True) == p.piloto(m, "POTN08", (), perto=False, so=True, mira=())


def test_o_save_do_legado_leva_a_dificuldade_dos_saves_dele():
    """01/01: as lutas do Legado correram com GAMEDIFFICULTY 3 no save, e 216 dos 236 saves dele trazem 7; os roteiros do SCS decidem por esse valor"""
    campo = lambda nome, v: nome.ljust(0x28, b"\0") + v.to_bytes(4, "little")  # noqa: E731
    g = campo(b"BD_NIGHTMARE_MODE", 0) + campo(b"GAMEDIFFICULTY", 3)
    dif = lambda b: int.from_bytes(b[-4:], "little")  # noqa: E731
    assert dif(p.marca_legado(g, True)) == 7
    assert p.marca_legado(g, False) == g  # fora do Legado, nao mexe
    assert dif(p.marca_legado(g, True, 3)) == 3  # o de antes, para comparar


def test_luta_do_legado_so_vale_com_a_resposta_do_motor():
    """o valor do INI e lido antes de o save entrar: quem prova a dificuldade e o Difficulty(n) respondido pelo motor"""
    diz = "UVREF dificuldade 5 legado 1 semdobro 0\n"
    motor = "INFO: sAchieveID=NONE,m_sGlobalName=UVDIF,m_nValue=%d\n"
    assert p.pca.na_dificuldade(diz + motor % 5, True)
    assert not p.pca.na_dificuldade(diz + motor % 3, True)
    q = p.pca.pergunta_dificuldade()
    assert q.count("Continue()") == q.count("Difficulty(") == 5 and "Difficulty(5)" in q


def test_baixa_a_resistencia_do_chefe_antes_de_ferir():
    """01/01: o Malavon tem 96 de Resistencia a Magia e barrou 8 ou 9 dos 10 ou 11 feiticos; o adivinho nunca levava o que a baixa"""
    m = [(p.BAIXA, p.uso_da(p.BAIXA)), ("SPWI112", "ele")]
    b = p.piloto(m, "POTN08", (), perto=False, so=True, mira=("UVALVO13",)).split("END\n")
    baixa = [i for i, x in enumerate(b) if f'SpellRES("{p.BAIXA}"' in x]
    assert len(baixa) == 1 and baixa[0] < next(i for i, x in enumerate(b) if 'SpellRES("SPWI112"' in x)
    assert f'CheckStatGT("UVALVO13",{p.SOBRA},RESISTMAGIC)' in b[baixa[0]] and 'See("UVALVO13")' in b[baixa[0]]  # com ela baixa, para de gastar
    assert p.BAIXA not in p.piloto(m, "POTN08", (), perto=False, so=True)  # sem chefe marcado, nao se gasta em monstro


def test_maldicao_vem_depois_da_resistencia_e_antes_das_explosoes():
    """01/01: com a resistencia em 8 os cinco feiticos entraram, mas o Malavon passou em todo salvamento e levou metade (79 de 260)"""
    m = [(p.BAIXA, "baixa"), ("SPWI304", "ele"), (p.MALDICAO, "ele"), ("SPWI112", "ele")]
    ordem = lambda magias: re.findall(r'SpellRES\("(\w+)","UVALVO13"', "".join(x for x in p.piloto(magias, "POTN08", (), perto=False, so=True, mira=("UVALVO13",)).split("END\n") if "THEN" in x))  # noqa: E731
    assert ordem(m) == [p.BAIXA, p.MALDICAO, "SPWI304", "SPWI112"]
    assert ordem(m[1:]) == ["SPWI304", p.MALDICAO, "SPWI112"]  # sem --baixa-rm, a ordem de antes


def test_quantas_vezes_baixar_pela_forca_no_nivel():
    spl = bytearray(0x72 + 40 * 2 + 48 * 2)
    struct.pack_into("<IHI", spl, 0x64, 0x72, 2, 0x72 + 80)
    for i, (nivel, tira) in enumerate(((1, -19), (12, -22))):
        struct.pack_into("<H", spl, 0x72 + 40 * i + 0x10, nivel)
        struct.pack_into("<HH", spl, 0x72 + 40 * i + 0x1E, 1, i)
        struct.pack_into("<i", spl, 0x72 + 80 + 48 * i + 4, tira)
    assert [p.quantas_baixas(rm, spl, 12) for rm in (0, 15, 16, 37, 38, 96)] == [0, 0, 1, 1, 2, 4]
    assert p.quantas_baixas(96, spl, 9) == 5  # antes do nivel 12 tira 19


def test_resistencia_soma_a_do_item():
    cre, it = bytearray(0x2D4 + 20), bytearray(0x72 + 48 * 3)
    cre[0x5D] = 86
    struct.pack_into("<II", cre, 0x2BC, 0x2D4, 1)
    cre[0x2D4:0x2DB] = b"WATCHER"
    struct.pack_into("<IHH", it, 0x6A, 0x72, 0, 3)
    for k, (op, v, modo) in enumerate(((166, 10, 0), (166, 50, 1), (31, 7, 0))):  # so a que soma na resistencia conta
        struct.pack_into("<H", it, 0x72 + 48 * k, op)
        struct.pack_into("<iI", it, 0x72 + 48 * k + 4, v, modo)
    l = type("L", (), {"ler": lambda self, n, x: bytes(it) if (n, x) == ("watcher", "itm") else None})()
    assert p.resistencia(l, bytes(cre)) == 96


def test_o_gole_nao_e_cortado_por_outro_bloco():
    b = p.piloto([("UVFI01", "cura")], "POTN52", ("POTN14", *p.FARTURA), bomba=p.BOMBA[0])
    novo = p.sem_corte(b)
    linhas = [x.strip() for x in novo.splitlines()]
    usos = [i for i, x in enumerate(linhas) if x.startswith("UseItem(")]
    assert len(usos) == b.count("UseItem(") == 6
    assert all((linhas[i - 1], linhas[i + 1]) == ("SetInterrupt(FALSE)", "SetInterrupt(TRUE)") for i in usos)
    assert [x for x in linhas if "SetInterrupt" not in x] == [x.strip() for x in b.splitlines()]


def test_pelas_costas_alterna_o_lado_e_so_com_a_chave():
    jeito = dict(some="POTN10", bomba=p.BOMBA[0])
    b = p.piloto([("UVTH05D", "luta")], "POTN52", ("POTN14",), costas=True, **jeito)
    norte, sul = (x for x in b.split("END\n") if "MoveToObjectOffset(" in x)
    for bl, lado, y in ((norte, 0, -p.ATRAS_DELE), (sul, 1, p.ATRAS_DELE)):  # o chefe nasce olhando para o sul: primeiro o norte
        assert "  StateCheck(Myself,STATE_INVISIBLE)" in bl and "  See(" in bl and f'  Global("UVLADO","LOCALS",{lado})' in bl
        assert f'SetGlobal("UVLADO","LOCALS",{1 - lado})' in bl and f"[0.{y}]" in bl
        assert bl.index("SetInterrupt(FALSE)") < bl.index("MoveToObjectOffset(") < bl.index("AttackOneRound(") < bl.index("SetInterrupt(TRUE)")
    assert b.index("MoveToObjectOffset(") < b.index('SpellRES("UVTH05D"') < b.index("AttackReevaluate")
    assert "MoveToObjectOffset(" not in p.piloto([("UVTH05D", "luta")], "POTN52", ("POTN14",), **jeito)
    assert "MoveToObjectOffset(" not in p.piloto([], "POTN52", ("POTN14",), costas=True)
    assert "BackStab(" not in b  # a acao do jogo deixa o ladrao parado


def test_o_limiar_do_gole_muda_so_a_pocao():
    base, cedo = (p.piloto([("UVFI01", "cura")], "POTN52", ("POTN14",), metade=n) for n in (50, 75))
    assert p.piloto([("UVFI01", "cura")], "POTN52", ("POTN14",)) == base
    mudou = [(a, b) for a, b in zip(base.splitlines(), cedo.splitlines(), strict=True) if a != b]
    assert mudou == [("  HPPercentLT(Myself,50)", "  HPPercentLT(Myself,75)")]
