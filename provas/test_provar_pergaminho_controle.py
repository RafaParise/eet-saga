import struct

import provar_pergaminho_controle as c


def test_medida():
    assert c.medida((4, True), (3, False)) == "valeu" and c.medida((4, True), (4, True)) == "não valeu"
    assert c.medida((4, False), (4, False)).startswith("sem medida") and c.medida((0, True), (0, True)).startswith("sem medida")
    assert c.medida((4, True), (3, True)).startswith("estranho")  # gastou e não levantou
    assert c.medida((4, True), (4, False), 0) == "valeu" and c.medida((4, True), (4, True), 0) == "não valeu"  # a magia forçada não usa pergaminho (01/01: dizia "estranho")


def test_so_acusa_o_jogo_com_o_controle_de_pe():
    r = dict.fromkeys([x[0] for x in c.MEDIDAS], "não valeu")
    assert c.veredito(r)[0] == 2 and c.veredito({**r, "forca-seis": "valeu"})[0] == 2  # a magia forçada não é o caminho do jogador
    assert c.veredito({**r, "seis": "valeu"})[0] == 1
    assert c.veredito({**r, "seis": "valeu", "ela": "estranho: x"})[0] == 2
    assert c.veredito({**r, "corpo": "valeu"})[0] == 0 and c.veredito({**r, "ela": "valeu"})[0] == 0


def test_cada_medida_mata_grava_age_e_grava_com_o_mouse_longe():
    lua, ps = c.lua((456, 402)), c.passos()
    assert lua.count("SaveGame") == 2 * len(c.MEDIDAS) and lua.count("OnLButtonPressed") == 3 and lua.count("ReallyForceSpellRES") == 1 and "Kill(\\\"" not in lua and 'Kill("' not in lua
    for n, (nome, le, _, alvo) in enumerate(c.MEDIDAS, 1):
        assert lua.index(f"morto{n}.") < lua.index(f"retrato{n}.") < lua.index(f"age{n}.") < lua.index(f"gravou{n}.")
        i = ps.index(f"log:UVREF.age{n}[.]")
        assert ps[i - 1] == c.LONGE and ps.index(f"saves:{nome}-antes,1") < i < ps.index(f"saves:{nome},1")
        if le:
            k = ps.index(alvo, i)
            assert ps.index(f"ponteiro:{nome}-mira") < k and ps[k + 2] == c.LONGE


def test_equipe_a_sacerdote_ganha_so_a_magia_e_a_equipe_original_fica_igual(tmp_path):
    antes = c.ida.v.gam_de(c.ida.equipe()).read_bytes()
    novo = c.ida.v.gam_de(c.com_magia(c.ida.equipe(), tmp_path / "gente")).read_bytes()
    assert c.ida.v.gam_de(c.ida.equipe()).read_bytes() == antes
    velhos, novos = c.ida.v.criados(antes), c.ida.v.criados(novo)
    assert [a == b for a, b in zip(velhos, novos)][:4] == [True, True, False, True]
    f = novos[2][1]
    io, n = struct.unpack_from("<II", f, 0x2A8)
    so = struct.unpack_from("<I", f, 0x2B0)[0]
    natos = [x for x in (struct.unpack_from("<HHHHII", f, io + 16 * k) for k in range(n)) if x[3] == 2]
    prontas = [f[so + 12 * (x[4] + k):so + 12 * (x[4] + k) + 8].rstrip(b"\0") for x in natos for k in range(x[5])]
    assert prontas and set(prontas) == {b"SPPR504"}


def test_equipe_lanca_le_e_clica_no_retrato_dele():
    t, p = c.lua((400, 400), c.EQUIPE), " ".join(c.passos(c.EQUIPE))
    assert t.count("Kill(Myself)") == 3 and "DYNAHEIR" not in t.upper() and t.index(f"OnLButtonPressed({c.pd.md.ESPECIAIS})") < t.index("OnLButtonPressed(0)")
    assert p.count(c.UM_DOS_SEIS) == 2 and "magia-mira" in p and "ela-mira" not in p


def test_equipe_gastar_sem_levantar_e_defeito_e_nao_gastar_e_sem_prova():
    bom = {"forca-seis": ((3, True), (3, False)), "magia": ((2, True), (1, False)), "seis": ((3, True), (2, False))}
    assert c.veredito_equipe(bom)[0] == 0
    assert c.veredito_equipe({**bom, "magia": ((2, True), (1, True))})[0] == 1
    assert c.veredito_equipe({**bom, "forca-seis": ((3, True), (3, True))})[0] == 1
    assert c.veredito_equipe({**bom, "seis": ((3, True), (3, True))})[0] == 2
    assert c.veredito_equipe({**bom, "magia": (None, (1, False))})[0] == 2
