import struct

import provar_bolsa as b


def medida(**k):
    return {"abriu": 50, "itens": 0, "quadros": 140, "maior": 40, "gasto": 1, "vezes": 280, **k}


def bom():
    return {("geral", c, q): medida(itens=300 if c == "cheia" else 0) for c in ("vazia", "cheia") for q in ("antes", "depois")}


def test_julga():
    assert b.julgar(bom(), ["geral"], 300) == ([], [])
    m = bom()
    m["geral", "cheia", "depois"]["maior"] = 400
    assert b.julgar(m, ["geral"], 300)[0]
    m = bom()
    m["geral", "cheia", "depois"]["abriu"] = 900
    assert b.julgar(m, ["geral"], 300)[0]


def test_bolsa_que_nao_encheu_ou_nao_abriu_nao_vale():
    m = bom()
    m["geral", "cheia", "antes"]["itens"] = 3
    assert b.julgar(m, ["geral"], 300)[1]
    assert len(b.julgar({}, ["geral"], 300)[1]) == 4


def test_le_a_linha_do_jogo():
    m = b.ler("INFO: UVREF bolsa geral-cheia-antes abriu 12 itens 300 quadros 90 maior 77 gasto 500 vezes 180\nUVREF bolsa joias-vazia-depois abriu nil itens nil quadros 0 maior 0 gasto 0 vezes 0")
    assert m["geral", "cheia", "antes"] == {"abriu": 12, "itens": 300, "quadros": 90, "maior": 77, "gasto": 500, "vezes": 180}
    assert m["joias", "vazia", "depois"]["abriu"] is None


def test_loja_cheia_aponta_para_os_itens():
    s = b.loja_com(b"STORV1.0" + bytes(0x9C - 8), ["SW1H01", "BOW01"])
    onde, n = struct.unpack_from("<II", s, 0x34)
    assert n == 2 and len(s) == onde + 56 and s[onde:onde + 6] == b"SW1H01" and s[onde + 28:onde + 33] == b"BOW01"


def test_escolhe_repetindo_quando_falta():
    assert b.escolher({5: ["A1"], 14: ["B1"]}, [5, 14], 5) == ["A1", "B1", "A1", "B1", "A1"]


def test_fecha_pelo_pronto_e_rola_dentro_da_lista():
    assert "ButtonClick()" not in b.EXTRA and b.passos(["geral"]).count("clique:1024,475") == 4  # fechar pelo relogio derruba o jogo
    x, y = map(int, b.re.search(r"desce:(\d+),(\d+)", b.passos(["geral"])).groups())
    assert 320 < x < 580 and 135 < y < 450  # a lista do compartimento, medida na foto de 1280x720


def test_invertida_abre_primeiro_com_o_conserto(monkeypatch):
    assert [n for n, *_ in b.casos(["geral"])] == ["geral-vazia-antes", "geral-vazia-depois", "geral-cheia-antes", "geral-cheia-depois"]
    monkeypatch.setattr(b, "INVERTIDA", True)
    assert [n for n, *_ in b.casos(["geral"])] == ["geral-vazia-depois", "geral-vazia-antes", "geral-cheia-depois", "geral-cheia-antes"]
