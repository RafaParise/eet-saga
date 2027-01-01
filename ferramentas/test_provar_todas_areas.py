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


def test_onde_parou_culpa_a_ultima_em_que_mandou_entrar():
    a = ["ar0001", "ar0002", "ar0003"]
    foi = lambda *n: "".join(f"UVREF vai AR000{x}.\nUVREF vi AR000{x}.\n" for x in n)
    assert t.onde_parou(foi(1, 2, 3) + "UVREF fim.\n", a) == (3, None)
    assert t.onde_parou(foi(1) + "UVREF vai AR0002.\nnao veio no log: x (o jogo morreu)\n", a) == (1, "CAIU")
    assert t.onde_parou(foi(1, 2) + "nao veio no log: x\n", a) == (1, "PRENDEU")  # entrou na 2 e a cena dela nao deixou sair
    assert t.onde_parou("", a) == (0, "PRENDEU")


def test_resto_volta_ao_ultimo_save_sem_a_culpada():
    x = list(range(1, 61))
    assert t.resto(x, 2) == [1, 2, *range(4, 61)]
    assert t.resto(x, 45) == [*range(41, 46), *range(47, 61)]
    assert t.resto([7], 0) == []


def test_gancho_da_tela_de_capitulo():
    assert "uvCapitulo()" in t.GANCHOS.values() and "function uvCapitulo" in t.lua(["ar0602"])


def test_julgar_cai_vale_mais_que_abrir_e_sem_save_nao_abriu():
    r = t.julgar(["a", "b", "c", "d"], {"a", "b"}, [["b", "CAIU"], ["c", "PRENDEU"]])
    assert r["ABRIU"] == ["a"] and r["CAIU"] == ["b"] and r["PRENDEU"] == ["c"] and r["NAO ABRIU"] == ["d"]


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
