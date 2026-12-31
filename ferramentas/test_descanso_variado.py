import struct

import descanso_variado as v

ACOES = b"10 Enemy()\n115 SetGlobalTimer(S:Name*,S:Area*,I:Time*)\n140 GiveItemCreate(S:ResRef*,O:Object*)\n30 SetGlobal(S:Name*,S:Area*,I:Value*)\n7 CreateCreature(S:NewObject*,P:Location*,I:Face*)\n"


def cre(nome, vida=20, nivel=3, xp=100, poder=10, geral=1, classe=2, ea=255, roteiro="", conversa="", estado=0, item=None):
    d = bytearray(0x2D4 + 20 * bool(item))
    d[:8] = b"CRE V1.0"
    struct.pack_into("<iIIII", d, 8, nome, nome, 0, xp, poder)
    struct.pack_into("<IHH", d, 0x20, estado, vida, vida)
    d[0x234], d[0x270], d[0x271], d[0x273] = nivel, ea, geral, classe
    d[0x248:0x250] = roteiro.encode().ljust(8, b"\0")
    d[0x280:0x285] = b"MORTE"
    d[0x2CC:0x2D4] = conversa.encode().ljust(8, b"\0")
    struct.pack_into("<II", d, 0x2BC, 0x2D4, bool(item))
    if item:
        d[0x2D4:0x2DC] = item.encode().ljust(8, b"\0")
    return bytes(d)


def are(gente, lista, tipo=32, para=(), mx=5, dif=5, modo=0, chance=10, pontos=()):
    """pontos = [(criaturas, base, máximo)]"""
    o_a, o_s, o_r = 0x11C, 0x11C + 272 * len(gente), 0x11C + 272 * len(gente) + 196 * len(para)
    d = bytearray(o_r + 0xE4 + 200 * len(pontos))
    struct.pack_into("<II", d, 0x60, o_r + 0xE4, len(pontos))
    for i, (cr, base, m) in enumerate(pontos):
        z = o_r + 0xE4 + 200 * i
        for j, c in enumerate(cr):
            d[z + 0x24 + 8 * j:z + 0x2C + 8 * j] = c.encode().ljust(8, b"\0")
        struct.pack_into("<HH", d, z + 0x74, len(cr), base)
        struct.pack_into("<HH", d, z + 0x84, m, 1)
    struct.pack_into("<H", d, 0x48, tipo)
    struct.pack_into("<IH", d, 0x54, o_a, len(gente))
    struct.pack_into("<HI", d, 0x5A, len(para), o_s)
    struct.pack_into("<I", d, 0xC0, o_r)
    for i, c in enumerate(gente):
        d[o_a + 272 * i + 0x80:o_a + 272 * i + 0x88] = c.encode().ljust(8, b"\0")
    for i, a in enumerate(para):
        struct.pack_into("<H", d, o_s + 196 * i + 0x20, 2)
        d[o_s + 196 * i + 0x38:o_s + 196 * i + 0x40] = a.encode().ljust(8, b"\0")
    for j, c in enumerate(lista):
        struct.pack_into("<i", d, o_r + 0x20 + 4 * j, 1000 + j)
        d[o_r + 0x48 + 8 * j:o_r + 0x50 + 8 * j] = c.encode().ljust(8, b"\0")
    struct.pack_into("<HH", d, o_r + 0x98, len(lista), dif)
    struct.pack_into("<4H", d, o_r + 0xA4, mx, 1, chance, chance)
    struct.pack_into("<H", d, o_r + 0xAC, modo)
    return bytes(d)


class Leitor:
    def __init__(self, **tipos):
        self.t = {"ids": {"action": ACOES}, "cre": {}, "are": {}, "bcs": {}, "itm": {}, "2da": {}} | tipos

    def nomes(self, ext):
        return list(self.t[ext])

    def ler(self, nome, ext):
        return self.t[ext][nome]


def ato(n, texto=""):
    return f'AC\n{n}OB\n0 0OB\n0 0 0"{texto}" "" AC\n'.encode()


FICHAS = {
    "orc": cre(1), "gnoll": cre(2, xp=300, poder=20), "maga": cre(3, vida=12, classe=1, nivel=5), "lobo": cre(4, geral=2), "morto": cre(5, geral=4), "gigante": cre(6, vida=90), "fraco": cre(7, vida=4),
    "chefe": cre(8), "conta": cre(9, roteiro="conta"), "hostil": cre(10, roteiro="hostil"), "aldeao": cre(11, ea=128), "fala": cre(12, conversa="fala"), "caido": cre(13, estado=0x800), "orc_b": cre(1),
    "rico": cre(14, item="espada"), "mestre": cre(15, nivel=9, vida=20),
}
ROTEIROS = {"conta": ato(30, "GLOBALMISSAO"), "hostil": ato(10) + ato(115, "GLOBALRAIO") + ato(140, "TEIA")}


def saga(fichas=FICHAS, itens=None, **areas):
    return v.Saga(Leitor(cre=dict(fichas), are=areas, bcs=ROTEIROS, itm=itens or {}))


def de(s, area="a1"):
    r = s.mudar()[area]
    return r, [next(n for n, d in s.l.t["cre"].items() if d[8:12] == s.novas[c][8:12]) for c in r["depois"] or () if c in s.novas]


def test_entra_quem_mora_ali_e_nunca_quem_e_da_historia():
    todos = [c for c in FICHAS if c not in ("chefe", "rico")]
    s = saga(a1=are(todos * 2 + ["chefe"], ["orc"]))
    r, novos = de(s)
    assert set(novos) == {"gnoll", "hostil", "lobo", "maga"} and r["mago"] == "maga"  # nem o chefe (um só), nem conta, aldeao, fala, caido, gigante, fraco, morto, mestre; orc_b tem o nome do orc
    z, lista = v.bloco(r["d"])
    assert set(lista) == set(r["depois"]) and "orc" in lista
    assert struct.unpack_from("<H", r["d"], z + 0xAC)[0] == v.MISTURA and all(r["pesos"])
    poder = [s.ficha(c)["poder"] for c in lista]
    assert poder == sorted(poder)  # a mais barata na frente: o motor não sorteia para sempre
    assert r["pesos"][lista.index("orc")] >= sum(r["pesos"]) / 2


def test_a_copia_nao_conta_em_missao_e_custa_o_que_vale():
    s = saga(a1=are(["gnoll"] * 2, ["orc"]))
    r, _ = de(s)
    c = next(d for d in s.novas.values())
    assert c[0x280:0x2A0] == bytes(32) and struct.unpack_from("<I", c, 0x18)[0] == 20
    for soma in (6, 18, 30):
        antes, depois = v.experiencia(s, s.are["a1"], soma)[1], v.experiencia(s, r["d"], soma)[1]
        assert 0.7 < depois / antes < 1.35
    assert FICHAS["gnoll"][0x280:0x285] == b"MORTE"


def test_item_caro_nao_cai():
    itm = bytearray(0x72)
    struct.pack_into("<I", itm, 0x18, 4)
    for preco, preso in ((99, 0), (100, 8)):
        struct.pack_into("<I", itm, 0x34, preco)
        s = saga(itens={"espada": bytes(itm)}, a1=are(["rico"] * 2, ["orc"]))
        s.mudar()
        assert struct.unpack_from("<I", s.novas["uvy000"], 0x2D4 + 16)[0] == preso


def test_vem_da_area_ao_lado_so_se_for_do_mesmo_tipo():
    outra = are(["gnoll"] * 2, [])
    assert de(saga(a1=are([], ["orc"], para=["a2"]), a2=outra))[1] == ["gnoll"]
    assert de(saga(a1=are([], ["orc"], para=["a2"], tipo=1), a2=outra))[0]["motivo"] == v.SO_ELE
    assert de(saga(a1=are([], ["orc"]), a2=outra))[0]["motivo"] == v.SO_ELE


def test_quem_combina():
    gente = ["lobo", "morto", "maga", "gnoll"] * 2
    assert set(de(saga(a1=are(gente, ["morto"])))[1]) == {"maga"}
    r, novos = de(saga(a1=are(gente, ["lobo"])))
    assert novos == [] and saga(a1=are(gente, ["lobo"])).sem_mago(r) == v.SEM_CONJURADOR["fera"]


def test_lista_sem_poder_fica_sem_poder():
    fichas = FICHAS | {"sombra": cre(20, poder=0, xp=60)}
    s = saga(fichas, a1=are(["gnoll"] * 2, ["sombra"]))
    r, novos = de(s)
    assert novos == ["gnoll"] and struct.unpack_from("<II", s.novas["uvy000"], 0x14) == (60, 0)


def test_de_novo_nao_muda_e_descanso_seguro_fica_fora():
    s = saga(a1=are(["gnoll"] * 2, ["orc"]), a2=are(["gnoll"] * 2, ["orc"], chance=0))
    r = s.mudar()
    assert set(r) == {"a1"}
    d = saga(FICHAS | s.novas, a1=r["a1"]["d"]).mudar()
    assert d["a1"]["depois"] is None and d["a1"]["motivo"] == v.FEITO


def test_experiencia_segue_a_conta_do_motor():
    s = saga(a1=are([], ["orc"], mx=5, dif=5))
    assert v.experiencia(s, s.are["a1"], 6) == (3, 300)  # verba 30, poder 10
    assert v.experiencia(s, s.are["a1"], 72) == (5, 500)
    assert v.experiencia(s, s.are["a1"], 1) == (1, 100)
    s = saga(a1=are([], ["orc", "orc"], mx=5, dif=5, modo=0x40))
    assert v.experiencia(s, s.are["a1"], 6) == (3, 300)


def test_quem_nao_cabia_na_verba_continua_vindo_sozinho():
    """o demônio de obsidiana (poder 250, verba 72): um gibberling mais barato o tiraria do sorteio, e a noite ficaria fácil"""
    fichas = FICHAS | {"demo": cre(30, vida=30, poder=250, xp=6000)}
    s = saga(fichas, ar1=are(["gnoll"] * 2, ["demo"], mx=10, dif=1))
    x = s.mudar()["ar1"]
    z, lista = v.bloco(x["d"])
    dif, = struct.unpack_from("<H", x["d"], z + 0x9A)
    mx, = struct.unpack_from("<H", x["d"], z + 0xA4)
    assert (mx, dif) == (1, 250) and lista[0] == "demo" and s.ficha("uvy000")["poder"] == 250
    assert v.experiencia(s, x["d"], 42)[1] > 0.8 * 6000


def test_quem_entra_nunca_custa_menos_que_o_original():
    fichas = FICHAS | {"barato": cre(31, poder=1)}
    s = saga(fichas, a1=are(["barato"] * 2, ["orc"]))
    x = s.mudar()["a1"]
    assert x["depois"] == ["orc", "uvy000"] and s.ficha("uvy000")["poder"] == 10


def test_componente_no_tp2_e_depois_do_1660():
    raiz = v.Path(v.__file__).resolve().parents[1]
    ordem = (raiz / "ferramentas/instalar_na_prova.sh").read_text(encoding="utf-8").split('ORDEM="')[1].split('"')[0].split()
    assert ordem.index("1660") < ordem.index("2570") < ordem.index("1690")
    assert "DESIGNATED 2570 " in (raiz / "mods/univo_eet/univo_eet.tp2").read_text(encoding="utf-8")


def test_ponto_de_um_so_vira_bando_com_a_experiencia_perto_da_original():
    """P240: um orc contra seis pessoas"""
    s = saga(FICHAS | {"orc2": cre(40)}, ar1=are(["gnoll"] * 2, [], pontos=[(["orc", "orc2"], 100, 1), (["fala"], 100, 1), (["orc", "gnoll"], 534, 6)]))
    r = s.mudar()
    assert set(r) == {"ar1 p1", "ar1 p2"} and r["ar1 p2"]["motivo"] == v.DELA  # o terceiro já é misturado e de seis
    x = r["ar1 p1"]
    assert x["novo_maximo"] == 6 and all(c.startswith("uvy") for c in x["depois"])  # vem mais gente: os originais também custam menos experiência
    for _, (q0, x0), (q1, x1) in x["conta"]:
        assert q0 == 1 and q1 > 4 and 0.6 < x1 / x0 < 1.6
    o, = struct.unpack_from("<I", s.final["ar1"], 0x60)
    assert struct.unpack_from("<HHH", s.final["ar1"], o + 0x74) == (3, 534, 0) and s.final["ar1"][o + 200:] == s.are["ar1"][o + 200:]


def test_uma_pessoa_so_nao_enfrenta_o_bando_inteiro():
    s = saga(FICHAS | {"sombra": cre(41, poder=0)}, ar1=are([], [], pontos=[(["sombra"], 1, 1)]))
    x = s.mudar()["ar1 p1"]
    assert s.ficha("uvy000")["poder"] == 12  # 4 por nível: com poder 0 o motor soltaria os seis até contra um
    assert v.conta(534, 6, v.MISTURA, [60], [(12, 100)], 3, 100)[0] == 1 and x["novo_maximo"] == 6


def test_o_2620_nao_muda_o_julgamento_do_2570(tmp_path):
    assert v.antes_do_2620(tmp_path) == {}  # sem o 2620 no jogo, vale o jogo como esta
    guarda = tmp_path / "univo_eet/backup/2620"
    guarda.mkdir(parents=True)
    (guarda / "AR1200.ARE").write_bytes(b"velha")
    (guarda / "ARGS.2620").write_bytes(b"x")
    assert v.antes_do_2620(tmp_path) == {"ar1200": b"velha"}
    s = saga(a1=are(["orc"], ["orc"]))
    t = v.Saga(s.l, {"a1": are(["gnoll"], ["orc"]), "fora": b""})
    assert "gnoll" in t.mora["a1"] and "gnoll" not in s.mora["a1"] and "fora" not in t.are  # a vizinhanca sai da area velha
