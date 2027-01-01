import json
import struct

import areas_abertas as aa
import provar_todas_areas as t


def sav(*nomes, corta=0):
    b = b"SAV V1.0"
    for n in nomes:
        x = n.encode() + b"\0"
        b += struct.pack("<I", len(x)) + x + struct.pack("<II", 99, 5) + b"abcde"
    return b[:len(b) - corta] if corta else b


def test_areas_do_sav_le_so_areas_e_aguenta_arquivo_cortado(tmp_path):
    f = tmp_path / "BALDUR.SAV"
    f.write_bytes(sav("AR0602.are", "default.toh", "bg2600.ARE"))
    assert aa.areas_do_sav(f) == {"ar0602", "bg2600"}
    f.write_bytes(sav("AR0602.are", "bg2600.are", corta=12))
    assert "ar0602" in aa.areas_do_sav(f)
    f.write_bytes(b"nada")
    assert aa.areas_do_sav(f) == set()


def test_o_que_ja_foi_lido_vale_mesmo_sem_o_save(tmp_path):
    (tmp_path / "a/save").mkdir(parents=True)
    f = tmp_path / "a/save/BALDUR.SAV"
    f.write_bytes(sav("ar0602.are"))
    cache = {}
    assert aa.juntar([tmp_path], cache) == ({"ar0602": 1}, 1)
    f.unlink()
    assert aa.juntar([tmp_path], json.loads(json.dumps(cache))) == ({"ar0602": 1}, 0)


def test_dividir_cobre_tudo_sem_repetir():
    for n in (1, 2, 7, 1006):
        fs = t.dividir(list(range(n)), 3)
        assert [i for a, b in fs for i in range(a, b + 1)] == list(range(1, n + 1))


A = ["ar0001", "ar0002", "ar0003"]


def foi(*n):
    return "UVREF roteiro vivo.\n" + "".join(f"UVREF vai AR000{x}.\nUVREF vi AR000{x}.\n" for x in n)


def test_onde_parou_so_acredita_no_vi():
    assert t.onde_parou(foi(1, 2, 3) + "UVREF fim.\n", A) == (3, None, None)
    assert t.onde_parou(foi(1) + "UVREF vai AR0002.\n(o jogo morreu)\n", A) == (1, "ar0002", "CAIU")
    assert t.onde_parou(foi(1) + "(o jogo morreu)\n", A) == (1, "ar0001", "CAIU")  # caiu sem ter mandado entrar na 2
    assert t.onde_parou(foi(1) + "UVREF vai AR0002.\nUVREF de novo AR0002, esta em 1\n", A) == (1, "ar0001", "PRENDEU")
    assert t.onde_parou(foi() + "UVREF vai AR0001.\n", A) == (0, "ar0001", "NAO ABRIU")
    assert t.onde_parou(foi(1, 2, 3), A) == (3, "ar0003", "PRENDEU")  # entrou na ultima e nao chegou ao fim


def test_heroi_morto_culpa_onde_ele_estava():
    assert t.onde_parou(foi(1, 2) + "UVREF vai AR0003.\n" + t.MORTE + "\nUVREF vi AR0003.\n", A) == (3, "ar0003", "MATOU")  # morreu na conversa de chegada, antes do "vi"
    assert t.onde_parou(foi(1, 2) + t.MORTE + "\nUVREF vai AR0003.\n", A) == (2, "ar0002", "MATOU")


def jogar(monkeypatch, tmp_path, regra, areas, de=1, ate=None):
    """parte() com um jogo de mentira: regra(fatia) devolve o texto do registro"""
    corridas = []

    def partida(copia, pasta, base, *_):
        ini = dict(x.split("=") for x in _[2] if "=" in x)
        fatia = areas[int(ini["UVDE"]) - 1:int(ini["UVATE"])]
        corridas.append(fatia)
        pasta.mkdir()
        (pasta / "jogo.log").write_text(regra(fatia))
    monkeypatch.setattr(t.v, "partida", partida)
    t.parte(None, tmp_path, None, areas, de, ate or len(areas))
    r = json.loads(next(tmp_path.glob("parte*.json")).read_text())
    return corridas, r["vistos"], r["ruim"]


def ate_travar(preso=(), fechada=()):
    """preso = area que segura quem entra; fechada = area que nunca abre"""
    def regra(fatia):
        s = "UVREF roteiro vivo.\n"
        for a in fatia:
            s += f"UVREF vai {a.upper()}.\n"
            if a in fechada:
                return s
            s += f"UVREF vi {a.upper()}.\n"
            if a in preso:
                return s
        return s + "UVREF fim.\n"
    return regra


def test_quem_prende_leva_a_culpa_e_a_seguinte_abre(monkeypatch, tmp_path):
    c, vistos, ruim = jogar(monkeypatch, tmp_path, ate_travar(preso=["b"]), list("abcd"))
    assert c == [list("abcd"), list("cd")] and vistos == list("abcd") and ruim == [["b", "PRENDEU"]]


def test_quem_nao_abre_nem_do_comeco_e_nao_abriu(monkeypatch, tmp_path):
    c, vistos, ruim = jogar(monkeypatch, tmp_path, ate_travar(fechada=["c"]), list("abcd"))
    assert vistos == list("abd") and ["c", "NAO ABRIU"] in ruim and c[-1] == ["d"]
    assert ["b", "PRENDEU"] not in ruim, "a anterior e inocente: a seguinte nao abre de lugar nenhum"


def test_morte_na_ultima_area_nao_passa_em_branco():
    assert t.onde_parou(foi(1, 2, 3) + t.MORTE + "\nUVREF fim.\n", A) == (3, "ar0003", "MATOU")


def test_cena_nao_e_area_fechada():
    assert t.onde_parou(foi() + "UVREF vai AR0001.\nUVREF cena AR0001.\n", A) == (0, "ar0001", "CENA")


def test_sem_o_roteiro_vivo_nao_ha_medida(monkeypatch, tmp_path):
    c, vistos, ruim = jogar(monkeypatch, tmp_path, lambda f: "UVREF vi A.\nUVREF fim.\n", list("ab"))
    assert len(c) == 3 and vistos == [] and ruim == [["a", "SEM PROVA"], ["b", "SEM PROVA"]]


def test_fatia_do_meio(monkeypatch, tmp_path):
    c, vistos, ruim = jogar(monkeypatch, tmp_path, ate_travar(), list("abcde"), 2, 4)
    assert vistos == list("bcd") and not ruim


def test_gancho_da_tela_de_capitulo():
    assert "uvCapitulo()" in t.GANCHOS.values() and "function uvCapitulo" in t.lua(["ar0602"])


def test_julgar_um_estado_por_area_e_entrou_soma_as_que_prenderam():
    r = t.julgar(list("abcde"), {"a", "b", "c"}, [["b", "PRENDEU"], ["c", "MATOU"], ["d", "CAIU"]])
    assert (r["ABRIU"], r["PRENDEU"], r["MATOU"], r["CAIU"], r["SEM PROVA"]) == (["a"], ["b"], ["c"], ["d"], ["e"])
    assert r["ENTROU"] == ["a", "b", "c"]


def test_o_vi_pergunta_ao_jogo():
    x = t.lua(["ar0602"])
    assert "if uvOnde() == g then uvLog('vi '" in x and x.count("uvLog('vi '") == 1 and x.index("DisableAI(Player1,FALSE)") < x.index("uvLog('de novo") and "%" not in x.replace("k % 3", "").replace("i % 20", "")


def test_roteiro_numera_as_areas_como_o_lua():
    b = t.baf(["ar0602", "bg2600"])
    assert 'AreaCheck("AR0602")\n  !Global("UVAQUI","GLOBAL",1)' in b and 'AreaCheck("BG2600")\n  !Global("UVAQUI","GLOBAL",2)' in b
    assert b.count("IF\n") == 3 and '"GLOBAL",-1)' in b


def test_fotos_so_quando_pede():
    assert "foto:c_st35" in t.passos(["c#st35"], True) and not [x for x in t.passos(["c#st35"]) if x == "foto:c_st35"]


def test_area_confirmada_sem_save_conta_como_aberta(tmp_path):
    (tmp_path / "resultado.json").write_text(json.dumps({"ABRIU": ["velha"], "ENTROU": ["bg5601"]}))
    (tmp_path / "outra").mkdir()
    (tmp_path / "outra/resultado.json").write_text("[1]")
    assert aa.juntar([tmp_path, tmp_path / "outra"], {})[0] == {"bg5601": 1}


def test_lua_e_passos_falam_das_mesmas_areas():
    a = ["ar0602", "bg2600"]
    assert "'AR0602','BG2600'" in t.lua(a)
    assert [x for x in t.passos(a) if "vi" in x] == ["log:UVREF.vi.AR0602[.]"] * 2 + ["log:UVREF.vi.BG2600[.]"] * 2


def test_documento_conta_so_o_que_a_partida_alcanca():
    d = aa.documento("x", {"ar0602", "bg2600", "bg0011"}, {"bg0011"}, {"ar0602", "bg0011", "zz"}, [[1, "Missao X"]], [["BP", "BG1", ["a"]], ["BG1", "SoD", []]])
    assert "Entrou em 1 de 2 áreas" in d and "- **Baldur's Gate 1** (1): bg2600" in d and "- Missao X" in d and "bg0011" not in d and "BP > BG1 sim, BG1 > SoD NÃO" in d


def test_missoes_separadas_pelo_original():
    m = [[1, "A"], [2, "B "], [3, "C"]]
    assert aa.missoes_por_origem(m, {"A": "igual ao original", "B": "de mod"})[1::3] == ["- A", "- B", "- C"]
    assert aa.missoes_por_origem(m, {})[0] == "### SEM OLHAR contra o original: 3"
