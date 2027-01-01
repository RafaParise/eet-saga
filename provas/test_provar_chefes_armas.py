import struct
import provar_chefes_armas as p


def arma(nome, per, dano, duas=False, quem=("guerreiro", "paladino", "patrulheiro")):
    return {"nome": nome, "arq": nome, "pericia": per, "rodada": dano, "duas": duas, "quem": list(quem), "enc": 1}


def test_cada_pessoa_com_uma_arma_diferente_e_so_repete_quando_acaba():
    v = [arma("a", "clava", 9), arma("b", "clava", 7, quem=("guerreiro",)), arma("x", "longa", 20)]
    assert [x["nome"] for x in p.melhores(v, "clava", (2, 12, 2), lambda x: True)] == ["a", "a", "b"]
    assert p.melhores(v, "lanca", (2,), lambda x: True) == [None]


def test_arma_unica_nao_pega_arma_de_duas_maos():
    v = [arma("alab", "alabarda", 30, duas=True), arma("esp", "longa", 5)]
    assert p.melhores(v, p.UMA, (2,), lambda x: True)[0]["nome"] == "esp"


def test_a_mais_forte_nunca_e_uma_das_fracas():
    assert p.mais_forte([arma("l", "lanca", 90), arma("m", "martelo", 10), arma("c", "curta", 5)], (2,), lambda x: True) == "martelo"


def test_ferir_so_conta_golpe_de_perto_que_passa_do_encanto():
    a = {"enc": 2, "flags": 0x40, "golpes": [(1, {"perf"}), (2, {"perf"})]}
    assert p.fere_o_chefe(a, {"imune": [], "res": {}})
    assert not p.fere_o_chefe(a, {"imune": [(0, 2)], "res": {}})
    assert not p.fere_o_chefe({**a, "golpes": [(2, {"perf"})]}, {"imune": [], "res": {}})


def test_a_que_comeca_arremessando_nao_serve():
    alvo, tipos = {"imune": (), "res": {}}, next(iter(p.fere.ler_arma(_punhal(1, 2))["golpes"]))[1]
    assert tipos and p.fere_o_chefe(p.fere.ler_arma(_punhal(1, 2)), alvo) and not p.fere_o_chefe(p.fere.ler_arma(_punhal(2, 1)), alvo)


def _punhal(*modos):
    """um punhal +2 com um golpe por modo (1 = de perto, 2 = arremesso)"""
    b = bytearray(0x72 + 56 * len(modos))
    b[:8] = b"ITM V1  "
    struct.pack_into("<I", b, 0x60, 2)
    struct.pack_into("<IH", b, 0x64, 0x72, len(modos))
    for i, m in enumerate(modos):
        o = 0x72 + 56 * i
        b[o], b[o + 0x18], b[o + 0x16] = m, 1, 4
        struct.pack_into("<H", b, o + 0x1C, 2)
    return bytes(b)


def test_nivel_cabe_na_experiencia_e_ignora_o_resto_da_linha():
    t = {"FIGHTER": {"1": "0", "2": "2000", "3": "4000", "41": "-1", "X": "9"}}
    assert [p.nivel_de(t, 2, x) for x in (0, 3999, 4000)] == [1, 2, 3]


def test_chefe_nasce_hostil_e_so_os_marcados_mudam_mais():
    cre = bytes(0x2D4)
    b = p.do_chefe(cre, "sarevo")
    assert b[0x270] == 255 and b[:0x270] == cre[:0x270] and b[0x271:] == cre[0x271:]
    g = p.do_chefe(cre, "63madan2")
    assert g[0x280:0x287] == b"Madae2\0" and [g[o:o + 8].rstrip(b"\0") for o in range(0x250, 0x270, 8)] == [b"00T19ET", b"63MADAE2", b"63MADAEC", b"00T19M"]
    assert p.do_chefe(cre, "balth")[0x248:0x24C] == b"None"


def test_julgar():
    j = lambda **k: p.julgar({("c", w): v for w, v in k.items()})[0]  # noqa: E731
    assert j(lanca=["venceu"], forte=["perdeu"]) == 0
    assert j(lanca=["perdeu", "venceu"], forte=["venceu"]) == 0
    assert j(lanca=["perdeu"], forte=["venceu"]) == 1
    assert j(lanca=["perdeu"], forte=["perdeu"]) == 2
    assert j(lanca=[None], forte=["venceu"]) == 2
    assert j(forte=["venceu"]) == 2


def test_ler():
    assert p.ler("UVREF VENCEU em 30 s") == "venceu" and p.ler("UVREF TEMPO") == p.ler("UVREF DERROTA: x") == "perdeu" and p.ler("nada") is None
    assert p.ler("UVREF VENCEU em 56 s\nUVREF DERROTA: o protagonista morreu") == "perdeu"


def test_ficha_aponta_para_efeitos_e_itens():
    nua = bytearray(0x2D4 + 80)
    struct.pack_into("<I", nua, 0x2B8, 0x2D4)
    b = p.pessoa(nua, lambda *e: bytes(264), 2, 8, {"arq": "sper02", "duas": False}, 98, 1, 13, [1, 2, 3, 4, 5], False)
    oi, ni = struct.unpack_from("<II", b, 0x2BC)
    oe, ne = struct.unpack_from("<II", b, 0x2C4)
    assert oi == oe + 264 * ne and len(b) == oi + 20 * ni and b[0x52] == 13
    assert b[oi + 20 * struct.unpack_from("<H", b, 0x2D4 + 2 * p.ARMA1)[0]:][:6] == b"SPER02"


VAGAS = {"8": dict(zip("1234567", "3332000")), "1": dict(zip("1234567", "1000000"))}


def test_curas_descontam_a_preparacao_e_nunca_ficam_negativas():
    assert p.curas_de(VAGAS, 8) == {1: 1, 2: 2, 3: 2, 4: 0, 5: 0, 6: 0}
    assert p.preparo_de(VAGAS, 8) == [m for _, m in p.PREPARO]
    assert p.curas_de(VAGAS, 1)[1] == 0 and p.preparo_de(VAGAS, 1) == ["SPPR101"]


def test_clerigo_cura_a_maior_primeiro_e_nao_ataca():
    r = p.roteiro_clerigo({1: 1, 3: 2, 4: 0})
    assert r.index("SPPR315") < r.index("SPPR103") and "SPPR401" not in r and "Attack" not in r
    assert r.count("SPPR103") == 6 and r.count("IF\n") == r.count("END\n")


def test_quem_bate_vai_primeiro_nos_que_protegem_o_chefe():
    r = p.roteiro(("SEMAJ",))
    assert r.index('AttackReevaluate("SEMAJ"') < r.index("AttackReevaluate(NearestEnemyOf")


def test_clerigo_tem_roteiro_e_vida_dele():
    nua = bytearray(0x2D4 + 80)
    struct.pack_into("<I", nua, 0x2B8, 0x2D4)
    b = p.pessoa(nua, lambda *e: bytes(264), p.CLERIGO, 8, {"arq": p.MACA, "duas": False}, 115, 1, 16, [1, 2, 3, 4, 5], False, "UVREZA0")
    assert b[0x248:0x250] == b"UVREZA0\0" and struct.unpack_from("<H", b, 0x24)[0] == p.vida_clerigo(8)


def test_gemeo_deixa_de_nascer_invisivel_e_guarda_os_outros_efeitos():
    for v2 in (0, 1):
        ef = lambda op: struct.pack("<8xI", op).ljust(264, b"\0") if v2 else struct.pack("<H", op).ljust(48, b"\0")  # noqa: E731
        cre = bytearray(0x2D4) + ef(120) + ef(20) + ef(33)
        cre[0x33] = v2
        struct.pack_into("<II", cre, 0x2C4, 0x2D4, 3)
        b = p.do_chefe(cre, "63isarn2")
        o, n = struct.unpack_from("<II", b, 0x2C4)
        assert n == 2 and b[o:] == ef(120) + ef(33)


def test_diario_grava_cada_linha_uma_vez_mesmo_com_a_tabela_no_limite():
    import shutil
    import subprocess
    lua = next(filter(None, map(shutil.which, ("luajit", "lua", "lua5.4", "lua5.1"))))
    prog = "function uvLog(t) print(t) end\n" + p.LUA + """
combatLog = {'velha'} uvDiario()
combatLog = {'velha', '^0xff00ff00a^-', 'b', 'b'} uvDiario() uvDiario()
combatLog = {'^0xff00ff00a^-', 'b', 'b', 'c'} uvDiario()
"""
    assert subprocess.run([lua, "-"], input=prog, capture_output=True, text=True, check=True).stdout.split("\n") == ["DIARIO a", "DIARIO b", "DIARIO b", "DIARIO c", ""]


def test_bebe_uma_por_rodada_e_so_deixa_de_beber_quando_a_pocao_acaba():
    r = p.roteiro()
    blocos = [b for b in r.split("END\n") if any(x in b for x in p.ANTES)]
    assert len(blocos) == 2 and all('!GlobalTimerNotExpired("UVBEBE"' in b and "HasItem" in b and "UVTOMOU" not in b for b in blocos)
    assert "POTN09" not in p.roteiro_clerigo({1: 1})


def _mapa(linhas):
    """BMP de 16 cores com uma casa por letra: # parede, . chao"""
    larg, passo = len(linhas[0]), (len(linhas[0]) * 4 + 31) // 32 * 4
    corpo = b"".join(bytes.fromhex("".join("0" if c == "#" else "9" for c in li).ljust(passo * 2, "0")) for li in reversed(linhas))
    return struct.pack("<2sIIIIiiHH", b"BM", 0, 0, 54, 40, larg, len(linhas), 1, 4).ljust(54, b"\0") + corpo


def test_lugar_atras_da_parede_ou_em_beco_de_uma_casa_nao_se_alcanca():
    m = _mapa(["###########", "#...###...#", "#.........#", "#...###...#", "#...###...#", "###########"])
    assert p.alcanca_a_pe(m, (2 * 16, 3 * 12)) == {(2, 2), (2, 3)}
    aberto = _mapa(["###########", "#.........#", "#.........#", "#.........#", "###########"])
    assert (8, 2) in p.alcanca_a_pe(aberto, (2 * 16, 2 * 12)) and (8, 1) not in p.alcanca_a_pe(aberto, (2 * 16, 2 * 12))


def test_cada_inimigo_nasce_num_lugar_so_dele_a_leste_da_equipe():
    for c in (v for q, v in p.CHEFES.items() if q not in p.NASCE or q == "sarevok"):
        v = p.lugares_dos_chefes(len(c[3]))
        assert len(set(v)) == len(c[3]) and all(x == p.MEIO[0] + p.LADO and abs(y - p.MEIO[1]) <= 120 for x, y in v)


def test_a_luta_dos_gemeos_acaba_quando_um_cai_abaixo_de_um_quarto():
    r = p.roteiro((), p.FIM["gemeos"])
    assert r.startswith("IF\n  Global(\"UVFIM\"") and r.count('SetGlobal("UVFIM","GLOBAL",1)') == 2 and 'HPPercentLT("Madae2",25)' in r
    assert p.CHEFES["gemeos"][5] == ("UVFIM",) and "UVFIM" not in p.roteiro()


def test_angelo_fica_e_a_cena_leva_a_marca():
    assert any('SetGlobal("DMWWMoveAngelo","GLOBAL",1)' in t for _, t in p.fases(lambda x: x, ["a"], p.CHEFES["sarevok"][4], ("V",)))


def _itens(b):
    o, n = struct.unpack_from("<II", b, 0x2BC)
    vagas, = struct.unpack_from("<I", b, 0x2B8)
    nomes = [b[o + 20 * i:o + 20 * i + 8].rstrip(b"\0").decode() for i in range(n)]
    return {k: nomes[i] for k in range(38) for i in [struct.unpack_from("<h", b, vagas + 2 * k)[0]] if 0 <= i < n}


def test_o_que_a_equipe_tem_a_mais_entra_no_lugar_certo_e_nao_dobra():
    nua = bytearray(0x2D4 + 80)
    struct.pack_into("<I", nua, 0x2B8, 0x2D4)
    nua[0x2D4:] = b"\xff" * 80
    faz = lambda duas, **k: _itens(p.pessoa(bytes(nua), lambda *a: bytes(264), 2, 8, {"arq": "sw1h01", "duas": duas}, 89, 1, 13, [1] * 5, False, **k))  # noqa: E731
    v = faz(False, mais={p.ELMO: "HELM07", p.ESCUDO: "SHLD06", p.CINTO: "BELT04"}, forca=("POTN04", "POTN05"))
    assert (v[p.ELMO], v[p.ESCUDO], v[p.CINTO], v[21], v[22]) == ("HELM07", "SHLD06", "BELT04", "POTN04", "POTN05")
    assert p.ESCUDO not in faz(True, mais={p.ESCUDO: "SHLD06"})
    assert faz(False)[p.ELMO] == "HELM01"


def test_a_segunda_pocao_de_forca_espera_a_primeira_acabar():
    r = p.roteiro(forca=("POTN04", "POTN05"))
    assert r.count("CheckStatLT(Myself,20,STR)") == 2 and r.index("POTN05") < r.index("AttackReevaluate")
    assert "STR" not in p.roteiro()


def test_pecas_da_equipe_uma_por_pessoa_e_a_fase_de_beber_cabe():
    assert all(len(v) == len(p.GENTE) + 1 for v in p.EQUIPE.values())
    E = lambda x: x  # noqa: E731
    dura = lambda n: next(ms for ms, f in p.fases(E, ["a"], {}, ["V"], goles=n) if "bebem" in f)  # noqa: E731
    assert (dura(2), dura(3)) == (16000, 22000)


def test_velocidade_dissipada_se_repoe_na_luta_e_antes_dela_nao_se_gasta():
    r = p.roteiro(forca=("POTN04",), veloz=2)
    bloco = next(b for b in r.split("END\n") if p.ANTES[0] in b)
    assert r.count('UseItem("POTN14"') == 1 and "!StateCheck(Myself,STATE_HASTED)" in bloco and "NearestEnemyOf" not in bloco
    assert r.index("POTN14") < r.index("AttackReevaluate") and "STATE_HASTED" not in p.roteiro()


def test_a_ficha_leva_as_velocidades_a_mais_e_so_elas():
    nua = bytearray(0x2D4 + 80)
    struct.pack_into("<I", nua, 0x2B8, 0x2D4)
    nua[0x2D4:] = b"\xff" * 80

    def quantas(**k):
        b = p.pessoa(bytes(nua), lambda *a: bytes(264), 2, 8, {"arq": "sw1h01", "duas": False}, 89, 1, 13, [1] * 5, False, **k)
        o, n = struct.unpack_from("<II", b, 0x2BC)
        return {b[o + 20 * i:o + 20 * i + 6].decode(): struct.unpack_from("<H", b, o + 20 * i + 10)[0] for i in range(n)}
    assert (quantas()["POTN14"], quantas(veloz=2)["POTN14"], quantas(veloz=2)["POTN09"]) == (1, 3, 1)


def test_esqueletos_tomam_o_lugar_das_curas_e_nunca_passam_das_vagas():
    curas, preparo = p.com_esqueletos(p.curas_de(VAGAS, 8), p.preparo_de(VAGAS, 8), 2)
    assert curas[3] == 0 and preparo.count(p.ANIMAR) == 2 and preparo[:-2] == p.preparo_de(VAGAS, 8)
    assert p.com_esqueletos({3: 1}, [], 2) == ({3: 0}, [p.ANIMAR]) and p.com_esqueletos({3: 2}, ["x"], 0) == ({3: 2}, ["x"])


def test_quem_esta_protegido_de_arma_magica_espera_e_o_resto_segue():
    r = p.roteiro(("SEMAJ", "GALDOR"))
    assert '!CheckSpellState("SEMAJ",PROTECTION_FROM_MAGICAL_WEAPONS)' in r and "CheckSpellState(NearestEnemyOf" not in r


def test_o_sarevok_e_o_alvo_depois_dos_quatro_e_a_cura_vem_cedo():
    r = p.roteiro(p.PRIMEIRO["sarevok"], veloz=2, cura=p.BEBE_COM["sarevok"])
    ordem = [r.index(f'AttackReevaluate({q}') for q in ('"GALDOR"', '"Sarevok"', "NearestEnemyOf(Myself)")]
    assert ordem == sorted(ordem) and "HPPercentLT(Myself,70)" in r and "HPPercentLT(Myself,50)" not in r
    assert "HPPercentLT(Myself,50)" in p.roteiro()


def test_mago_nao_gasta_mais_que_as_vagas_do_nivel_9_e_nao_fere_a_equipe():
    vagas = {1: 4, 2: 3, 3: 3, 4: 2, 5: 1}  # mxsplwiz.2da
    gasta = {}
    for m, _, n in p.MAGIAS_DO_MAGO:
        gasta[int(m[4])] = gasta.get(int(m[4]), 0) + n
    assert gasta == vagas and not {"SPWI304", "SPWI503", "SPWI313"} & {m for m, *_ in p.MAGIAS_DO_MAGO}


def test_mago_mira_a_fila_e_chama_os_bichos_no_mais_perto():
    b = p.roteiro_mago(primeiro=p.PRIMEIRO["sarevok"])
    assert b.index('ForceSpellRES("SPWI112","diarmi")') < b.index('ForceSpellRES("SPWI112","Sarevok")') and 'ForceSpellRES("SPWI504",NearestEnemyOf(Myself))' in b
    assert b.count("IF\n") == b.count("END\n") and "Attack" not in b


def test_so_o_sarevok_tem_mago_e_ele_fica_atras():
    assert set(p.COM_MAGO) == {"sarevok"}
    salta = lambda m: next(t for _, t in p.fases(lambda x: x, ["a"], {}, ("V",), com_mago=m) if "Player6,JumpToPoint" in t)  # noqa: E731
    assert f"Player6,JumpToPoint([{p.ATRAS[0] + 60}.{p.ATRAS[1]}])" in salta(True) and f"{p.ATRAS[1]}])\") uv" not in salta(False)


def test_no_legado_a_luta_sem_a_marca_do_jogo_nao_conta(tmp_path, capsys):
    for k, diz in enumerate(("dificuldade 5 legado 1", "dificuldade 2 legado 0")):
        d = tmp_path / f"sarevok-lanca-{k}"
        d.mkdir()
        (d / "jogo.log").write_text(f"UVREF {diz}\nUVREF VENCEU em 30 s\n")
    teto = p.TETO
    try:
        p.main([str(tmp_path / "_prova-x"), str(tmp_path), "--chefes", "sarevok", "--armas", "lanca", "--vezes", "2", "--so-comparar"])
        assert "1 de 2" in capsys.readouterr().out and p.TETO == p.TETO_LEGADO
        p.TETO = teto
        p.main([str(tmp_path / "_prova-x"), str(tmp_path), "--chefes", "sarevok", "--armas", "lanca", "--vezes", "2", "--so-comparar", "--normal"])
        assert "2 de 2" in capsys.readouterr().out and p.TETO == teto
    finally:
        p.TETO = teto


def test_arma_que_enfurece_o_dono_fica_fora():
    b = bytearray(0x72 + 0x30 * 2)
    struct.pack_into("<IHH", b, 0x6A, 0x72, 0, 2)
    struct.pack_into("<H", b, 0x72 + 0x30, 3)
    assert p.enfurece(bytes(b))
    struct.pack_into("<H", b, 0x72 + 0x30, 5)
    assert not p.enfurece(bytes(b))


def test_tempo_sem_ninguem_se_achar_nao_e_derrota():
    luta, dano = "UVREF luta\n", "UVREF DIARIO A: Sofreu 5 de dano corte de B\n"
    assert p.ler(luta * 5 + dano + luta * 30 + "UVREF TEMPO") is None
    assert p.ler(luta * 40 + dano + luta * 5 + "UVREF TEMPO") == "perdeu"


def test_no_legado_todo_chefe_tem_alvo_e_o_piloto_antigo_segue_igual():
    assert set(p.ALVO_LEGADO) == set(p.CHEFES) and set(p.PRIMEIRO) == {"sarevok"} and p.ALVO_LEGADO["sarevok"] == p.PRIMEIRO["sarevok"]
    r = p.roteiro(p.ALVO_LEGADO["gemeos"], legado=True)
    assert r.index('AttackReevaluate("Isair2"') < r.index('AttackReevaluate("Madae2"') < r.index("AttackReevaluate(NearestEnemyOf")


def test_a_receita_espera_o_preparo_mais_longo_e_a_luta_inteira():
    r = p.receita(p.TETO_LEGADO).split()
    maior = 4 + max(map(len, p.SECA.values()))
    preparo = sum(ms for ms, _ in p.fases(lambda a: a, ["uvch00"], {}, ("X",), [], maior, False, True)[:7]) / 1000
    assert preparo < 40 * r.count("log:UVREF.salvo0[.]") - 20
    assert 40 * r.count("log:UVREF.(VENCEU|TEMPO|DERROTA)") > p.TETO_LEGADO + 60


def test_no_legado_o_sarevok_abre_a_luta_de_longe_e_dois_entram_depois():
    n = p.CHEFES["sarevok"][3]
    v = p.lugares_dos_chefes(5, "sarevok")
    meio = p.palco("sarevok")[0]
    assert len(p.NASCE["sarevok"]) == len(n) == len(set(v)) and min(((x - meio[0]) ** 2 + (y - meio[1]) ** 2) ** .5 for x, y in v) > 300
    fs = [t for _, t in p.fases(lambda x: x, list(n), {}, ("V",), legado=True, c="sarevok")]
    juntos = next(t for t in fs if 'CreateCreature("sarevo"' in t)
    assert "galdor" not in juntos and "tazok2" in juntos and any('CreateCreature("galdor"' in t and '"dw#diarm"' in t for t in fs)
    assert p.palco("gemeos") == (p.MEIO, p.ATRAS)


def test_com_teia_quem_bate_espera_quem_chega_perto():
    r = p.roteiro(("SEMAJ",), legado=True, trava=True)
    assert f'See("SEMAJ")\n  Range("SEMAJ",{p.tl.FORA_DA_TEIA})' in r and "Range(" not in p.roteiro(("SEMAJ",))
    m = p.tl.roteiro_mago(p.tl.magias_do_mago({"2": "3"}, p.tl.COM_TEIA))
    assert m.index("SPWI215") < m.index("SPWI212") and "UVTEIA" in m


def test_a_arma_se_escolhe_contra_a_ca_do_chefe_no_legado():
    """31/12: contra a CA mediana ganhava o golpe pesado; contra a do chefe, so o 20 acertava"""
    pesada = {**arma("p", "martelo", 90), "tac0": 1, "ataques": 3, "golpe": 30, "fixo": 0}
    certeira = {**arma("c", "martelo", 60), "tac0": -5, "ataques": 3, "golpe": 20, "fixo": 0}
    a, b = p.contra_ca([pesada, certeira], -19)
    assert (a["chance"], a["rodada"]) == (0.05, 4.5) and b["chance"] == 0.35 and b["rodada"] == 21.0
    assert p.contra_ca([pesada], None) == [pesada]
    cinto = {**pesada, "forca": 25}
    assert [x["chance"] for x in p.contra_ca([pesada, cinto], -19, 4, 3)] == [0.4, 0.25]


def test_quantas_rodadas_a_equipe_leva_para_derrubar():
    """31/12: contra o Belhifet de Dragonspear os tres somam 4 por rodada; sao 1130 de vida no Legado"""
    assert p.rodadas(350, 100, [{"rodada": 1.3}] * 3) == 290
    assert p.rodadas(360, 75, [{"rodada": 16}, {"rodada": 13}, {"rodada": 8.5}]) == 23
    assert p.rodadas(360, 75, [{"rodada": 0}]) is None


def test_cura_so_quem_se_afastou_do_chefe_que_caca_o_protagonista():
    r = p.roteiro_clerigo({5: 1}, foge=("balth",))
    assert '!TriggerOverride(Player2,Range("balth",22))' in r and "TriggerOverride" not in p.roteiro_clerigo({5: 1})


def test_o_protagonista_nasce_a_mais_de_20_passos_do_balthazar():
    (x, y), (a, b) = p.lugares_dos_chefes(1, "balthazar")[0], p.palco("balthazar")[1]
    assert ((x - a) ** 2 + (y - b) ** 2) ** 0.5 > 22 * 16


def test_duas_pocoes_de_fogo_contra_o_sopro_do_irenicus():
    assert p.SECA["irenicus"] == ("POTN02", "POTN02")


def test_a_resistencia_do_chefe_entra_na_conta_da_arma():
    clava, machado, morningstar = ({"golpes": [(1, z)]} for z in ({"esm"}, {"corte", "fogo"}, {"perf", "esm"}))
    isair, madae = {"esm": 50, "perf": 25, "corte": 0, "fogo": 50}, {"esm": 0, "perf": 50, "corte": 50}
    assert [p.passa(x, isair) for x in (clava, machado, morningstar)] == [0.5, 1, 0.75]
    assert [p.passa(x, madae) for x in (clava, machado, morningstar)] == [1, 0.5, 1]
    assert p.passa(clava, {}) == 1 and p.passa({"golpes": []}, isair) == 1
    x = {"tac0": 0, "ataques": 2, "golpe": 20, "fixo": 0}
    inteiro, metade = p.contra_ca([x], -10)[0]["rodada"], p.contra_ca([x], -10, parte=lambda _: 0.5)[0]["rodada"]
    assert metade == inteiro / 2


def test_a_equipe_vai_no_gemeo_que_cai_antes():
    assert p.mais_rapido([40, 23]) == 1 and p.mais_rapido([23, 23]) == 0 and p.mais_rapido([None, 90]) == 1 and p.mais_rapido([None]) == 0


def test_contra_quem_bate_com_o_corpo_a_espada_vem_antes_de_todo_bicho():
    assert p.SO_ESPADA <= set(p.CHEFES) and p.REVELA["balthazar"] >= 2
    bichos = [m for m, q, _ in p.tl.magias_do_mago({"3": 2, "5": 2, "7": 3}) if q == "bicho"]
    assert bichos[0] == "SPWI716"


def test_epicas_sao_uma_por_nivel_a_partir_do_20():
    assert p.epicas(19) == (0, 0, 0) and p.epicas(20) == (1, 0, 0) and p.epicas(24) == (2, 1, 2) and sum(p.epicas(28)) == 9


def test_as_guardas_vao_em_cada_um_dos_quatro():
    f = str(p.fases(lambda x: x, ["uvch30"], {}, ["x"], ["SPPR101", *((m, q) for _, m in p.GUARDA["balthazar"] for q in (1, 2, 3, 4))], legado=True, c="balthazar"))
    assert all(f'ReallyForceSpellRES("{m}",Player{q})' in f for m in ("SPPR508", "SPPR409") for q in (1, 2, 3, 4)) and 'ReallyForceSpellRES("SPPR101",Player1)' in f


def test_com_o_guerreiro_de_protagonista_quem_reza_e_o_segundo_e_os_lugares_trocam():
    faz = lambda h: str(p.fases(lambda x: x, ["uvch30"], {}, ["x"], ["SPPR101", ("SPPR409", 1)], legado=True, c="balthazar", heroi_bate=h))  # noqa: E731
    velho, novo = faz(False), faz(True)
    assert 'ActionOverride(Player1,ReallyForceSpellRES("SPPR101",Player1))' in velho
    assert 'ActionOverride(Player2,ReallyForceSpellRES("SPPR101",Player2))' in novo and 'ActionOverride(Player2,ReallyForceSpellRES("SPPR409",Player1))' in novo
    a, b = p.palco("balthazar")[1]
    assert f"ActionOverride(Player1,JumpToPoint([{a}.{b}]))" in velho and f"ActionOverride(Player2,JumpToPoint([{a}.{b}]))" in novo


def test_cada_um_gasta_as_epicas_do_seu_nivel():
    r = p.roteiro(("balth",), legado=True, epico=[("FIGHTER", p.epicas(28)), ("RANGER", p.epicas(24)), ("PALADIN", p.epicas(19))])
    assert r.count("Class(Myself,FIGHTER)") == 3 and r.count("Class(Myself,RANGER)") == 3 and "PALADIN" not in r
    assert 'GlobalLT("UVSPCL901","LOCALS",6)' in r and 'GlobalLT("UVSPCL901","LOCALS",2)' in r


def test_quem_bate_vai_atras_do_chefe_que_se_teletransporta():
    r = p.roteiro(("EEBELHI1",), legado=True, persegue=("EEBELHI1",))
    assert 'MoveToObject("EEBELHI1")' in r and '!Dead("EEBELHI1")' in r
    assert r.index("AttackReevaluate") < r.index('MoveToObject("EEBELHI1")') < r.rindex("MoveToPoint")  # bate se ve; senao vai atras; so entao o meio
    assert "MoveToObject" not in p.roteiro(("balth",), legado=True)
    assert set(p.PERSEGUE) == {"belhifet-vale"}


def _linha(arma, flecha, rodada, dura, **mais):
    return {"nivel": 1, "tipo": "arco longo", "pontos": 5, "arma": arma, "nome": arma, "municao": flecha, "dura": dura, "rodada": rodada, "chance": 0.5, "marca": "", **mais}


def test_arco_um_por_pessoa_com_a_melhor_flecha_primeiro_e_a_que_nao_acaba_depois():
    linhas = [_linha("a1", "boa", 30, False), _linha("a1", "comum", 20, True), _linha("a2", "comum", 25, True), _linha("raro", "boa", 90, False), _linha("longe", "comum", 80, True), _linha("efeito", "comum", 70, True, marca="*"),
              _linha("curto", "comum", 60, True, tipo="arco curto"), _linha("nivel30", "comum", 99, True, nivel=30)]
    v = p.arcos_de(linhas, 1, {"a1", "a2", "raro", "efeito", "curto", "nivel30"}, 3, lambda f: 40)
    assert [x["arq"] for x in v] == ["a2", "a1"]
    assert v[1]["aljava"] == (("boa", 40), ("comum", 40), ("comum", 40))


def test_a_aljava_vai_para_os_tres_lugares_dela_com_a_quantidade():
    nua = bytearray(0x2D4 + 80)
    struct.pack_into("<I", nua, 0x2B8, 0x2D4)
    b = p.pessoa(nua, lambda *_: bytes(264), 2, 9, {"arq": "bow07", "duas": True}, 104, 1, 12, (1, 2, 3, 4, 5), False, aljava=(("arow01", 40), ("arow02", 20), ("arow02", 20)))
    onde, = struct.unpack_from("<I", b, 0x2BC)
    vagas, = struct.unpack_from("<I", b, 0x2B8)
    lidos = [struct.unpack_from("<8sHH", b, onde + 20 * struct.unpack_from("<H", b, vagas + 2 * (p.ALJAVA + i))[0]) for i in range(3)]
    assert [(q.split(b"\0")[0], n) for q, _, n in lidos] == [(b"AROW01", 40), (b"AROW02", 20), (b"AROW02", 20)]


def test_quem_atira_nao_espera_e_se_afasta():
    com, sem = p.roteiro(("x",), legado=True, arco=True), p.roteiro(("x",), legado=True)
    assert "UVESPERA" not in com and "RunAwayFrom(NearestEnemyOf(Myself),20)" in com and 'AttackReevaluate("x",30)' in com
    assert "UVESPERA" in sem and "RunAwayFrom(NearestEnemyOf(Myself),20)" not in sem


def test_quem_leva_brecha_contra_mago_invisivel_leva_tambem_a_visao():
    """Sarevok, 31/12: sem a Visao Verdadeira o See("SEMAJ") falha sob a Porta das Sombras, e tres lutas com Brecha nao lancaram nenhuma"""
    assert "sarevok" in p.MAGO_INIMIGO and p.REVELA["sarevok"] >= 1 and p.REVELA_DEPOIS["sarevok"] > 8  # o Remover Magia dele sai aos 8 s


def test_mago_desnudado_passa_a_frente_da_fila():
    assert p.na_frente(("diarmi", "Tazok", "SEMAJ", "Sarevok"), ("SEMAJ",)) == ("SEMAJ", "diarmi", "Tazok", "Sarevok")
    assert p.na_frente(("a", "b"), ()) == ("a", "b")
    r = p.roteiro(("SEMAJ", "Tazok"), arco=True, legado=True)
    assert r.index('AttackReevaluate("SEMAJ"') < r.index('AttackReevaluate("Tazok"') and '!CheckSpellState("SEMAJ",PROTECTION_FROM_MAGICAL_WEAPONS)' in r


def test_as_lutas_pedidas_pela_eet_so_entram_pelo_nome_e_nao_mexem_nas_seis():
    assert set(p.PEDIDAS) == set(p.XP_NORMAL) and list(p.CHEFES)[-2:] == list(p.PEDIDAS)  # no fim: o numero de cada chefe da nome aos arquivos da prova
    for c in p.PEDIDAS:
        quem, vence = p.CHEFES[c][3], p.CHEFES[c][5]
        assert len(quem) == len(vence) == len(p.NASCE[c]) and all(v == "SPRITE_IS_DEAD" + p.DA_AREA[q][0] for q, v in zip(quem, vence))  # so vence com todos mortos
        assert set(p.ALVO_LEGADO[c]) <= {p.DA_AREA[q][0] for q in quem}


def test_alpheus_fica_sem_o_salto_para_a_vila_e_sem_a_invisibilidade():
    b = p.do_chefe(bytearray(0x2D4), "alpheus")
    assert b[0x280:0x288] == b"Alpheus\0" and b[0x250:0x270] == b"\0" * 8 + b"LWVAARTM" + b"\0" * 8 + b"LWALPH1\0" and b"LWALPWG" not in b


def test_o_vaarglan_usa_o_amuleto_depois_de_nascer_e_antes_da_luta():
    textos = [t for _, t in p.fases(lambda x: x, ["a"] * 6, {}, ("V",), c="vaarglan")]
    nasce, usa, luta = (next(i for i, t in enumerate(textos) if z in t) for z in ("CreateCreature", "AMULBAR", "uvLuta("))
    assert nasce < usa < luta
    assert not any("AMULBAR" in t for _, t in p.fases(lambda x: x, ["a"] * 3, {}, ("V",), c="kieran"))


def test_o_feitico_forcado_sai_uma_vez_depois_do_amuleto_e_so_com_a_opcao():
    def conta(**k):
        return [t for _, t in p.fases(lambda x: x, ["a"] * 6, {}, ("V",), c="vaarglan", **k)]
    com = conta(forca_magia=True)
    i, = [n for n, t in enumerate(com) if "ForceSpellRES" in t and "IDWI805" in t]
    assert "RemoveSpellRES" in com[i] and next(n for n, t in enumerate(com) if "AMULBAR" in t) < i < next(n for n, t in enumerate(com) if "uvLuta(" in t)
    assert not any("IDWI805" in t for t in conta())


def test_espalhados_um_lance_do_abi_dalzim_no_meio_nao_pega_ninguem():
    """01/01: 256 pontos de raio; 4 dos 6 mortos de uma vez em 4 de 6 lutas"""
    meio, _ = p.palco("kieran")
    longe = p.tl.ESPALHADOS(meio)
    assert len(longe) == len(p.tl.PAPEIS)
    centro = (meio[0] + 60, meio[1])  # onde nascem os invocados
    assert all(((x - centro[0]) ** 2 + (y - centro[1]) ** 2) ** .5 > 256 for x, y in longe)
    m1, m2 = longe[4:]
    assert ((m1[0] - m2[0]) ** 2 + (m1[1] - m2[1]) ** 2) ** .5 > 512  # nenhum lance pega os dois magos


def test_espalha_espera_antes_de_bater_e_so_pula_quando_o_inimigo_nasce():
    sem, com = p.roteiro(("KieranNye",), legado=True), p.roteiro(("KieranNye",), legado=True, espalha=True)
    assert "UVLONGE" not in sem and com.replace(p.tl.fora_do_raio(), "") == sem
    assert com.index("UVLONGE") < com.index("AttackReevaluate") and com.index("UseItem") < com.index("UVLONGE")  # bebe antes de esperar
    fs = lambda n: p.fases(lambda x: f"<{x}>", ["a", "b", "c"], {}, ("M",), legado=True, c="kieran", espalha=n)  # noqa: E731
    junto, longe = fs(0), fs(20)
    assert [i for i, (x, y) in enumerate(zip(junto, longe)) if x != y] == [i for i, (_, f) in enumerate(longe) if "CreateCreature" in f]
    nasce = next(f for _, f in longe if "CreateCreature" in f)
    assert 'SetGlobalTimer("UVLONGE","GLOBAL",20)' in nasce and nasce.index("JumpToPoint") < nasce.index("CreateCreature")
    assert set(p.ESPERA_LONGE) <= set(p.CHEFES)


def test_nenhum_gole_da_equipe_pode_ser_cortado():
    r = p.bebe_forca(["POTN25"]) + p.bebe_veloz() + p.bebe()
    linhas = [x.strip() for x in p.sem_corte(r).splitlines()]
    usos = [i for i, x in enumerate(linhas) if x.startswith("UseItem(")]
    assert len(usos) == r.count("UseItem(") > 4
    assert all((linhas[i - 1], linhas[i + 1]) == ("SetInterrupt(FALSE)", "SetInterrupt(TRUE)") for i in usos)
    fonte = open(p.__file__, encoding="utf-8").read()  # todo roteiro de gente da equipe passa pelo compila
    assert fonte.count("= compila(lambda: ") == 5 and not [x for x in fonte.splitlines() if '"uv' in x and "d.compilar(" in x]


def test_na_equipe_o_ladrao_tambem_vai_para_as_costas_e_so_ele(monkeypatch):
    """P324, 01/01/2027: sozinho ele ja ia (5 apunhaladas em 6 golpes escondidos, contra 4 em 56); dentro da equipe ainda batia de onde chegasse"""
    import provar_sozinho as so
    monkeypatch.setattr(so, "montar_pessoa", lambda c, f, *a, **k: (f, [], [], [], "POTN52", None, [], []))
    monkeypatch.setattr(so, "com_itens", lambda f, itens, efs: f)
    monkeypatch.setattr(so, "tabelas_da_ficha", lambda f: (0, []))
    joga = lambda c: p.da_classe(so, c, bytes(0x300), set(), None, {}, 10, 0, ({}, ()), None, ("KieranNye",), (600, 600), (), 0, ())[1]  # noqa: E731
    ladrao = joga("THIEF")
    assert "MoveToObjectOffset(" in ladrao and ladrao.index("MoveToObjectOffset(") < ladrao.index('AttackReevaluate("KieranNye"')
    assert all("MoveToObjectOffset(" not in joga(c) for c in ("FIGHTER", "MONK", "BEASTMASTER", "DIVINER"))


def test_o_mago_de_controle_e_o_adivinho_sem_a_marca(tmp_path):
    import provar_chefes_armas as pca
    f = bytes(range(256)) * 4
    (tmp_path / "DIVINER-9.cre").write_bytes(f)
    (tmp_path / "MONK-9.cre").write_bytes(f)
    m = pca.ficha_de(tmp_path, "MAGE", 9)
    assert m[0x244:0x248] == bytes((0, 0, 0, 0x40)) and m[:0x244] + m[0x248:] == f[:0x244] + f[0x248:]
    assert pca.ficha_de(tmp_path, "MONK", 9) == f and pca.ficha_de(tmp_path, "DIVINER", 9) == f
