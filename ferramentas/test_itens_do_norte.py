import struct

import itens_do_norte as n


def item(cat=20, enc=0, efeitos=()):
    """ITM com um golpe corpo a corpo 1d8 e efeitos de vestir (opcode, valor, tipo)"""
    d = bytearray(0x72 + 56 + 48 * len(efeitos))
    d[:8] = b"ITM V1  "
    struct.pack_into("<IH", d, 0x18, 4, cat)
    struct.pack_into("<I", d, 0x60, enc)
    struct.pack_into("<IHIHH", d, 0x64, 0x72, 1, 0x72 + 56, 0, len(efeitos))
    d[0x72], d[0x72 + 0x16], d[0x72 + 0x18] = 1, 8, 1
    for k, (op, v, t) in enumerate(efeitos):
        struct.pack_into("<HHii", d, 0x72 + 56 + 48 * k, op, 0, v, t)
    return bytes(d)


REGUA = {"BG1": {("arma", "dano medio"): 6, ("arma", ("0", "veste")): 1}, "SoD": {("arma", "dano medio"): 8}, "BG2": {("arma", "dano medio"): 9, ("arma", ("28", "veste")): 50}, "ToB": {}}


def test_forca_decide_o_jogo_e_o_vale_2_nunca_vem_antes_do_bg2():
    assert n.jogo_certo(item(), 20, 0, {"IWD1"}, REGUA)[0] == "BG1"
    assert n.jogo_certo(item(), 20, 3, {"IWD1"}, REGUA)[0] == "BG2"  # +3 passa do teto do BG1 e de Dragonspear
    assert n.jogo_certo(item(efeitos=[(28, 40, 0)]), 20, 0, {"IWD1"}, REGUA)[0] == "BG2"  # resistencia que so o BG2 ja da
    assert n.jogo_certo(item(efeitos=[(28, 90, 0)]), 20, 0, {"IWD1"}, REGUA)[0] == "ToB"
    assert n.jogo_certo(item(), 20, 0, {"IWD2"}, REGUA) == ("BG2", "a 2a viagem parte do BG2")


def test_datas_entre_as_viagens_e_o_bg1_e_lugar_pelo_prefixo_maior():
    for _, f in n.LUGARES.values():
        assert 1311 <= int(f.split(" em ")[1][:4]) <= 1367, f
    assert n.frase("id3601")[0] == "Templo do Deus Esquecido" and n.frase("id3101")[0] == "Vale das Sombras" and n.frase("iw6001")[0] == "Kuldahar"


def test_encomenda_a_venda_e_defeito():
    x = {"arquivo": "a", "jogos": ["IWD1"], "vende": "BG1", "encomenda": True, "igual_a": "a", "lugar": "x", "frase": "y", "loja": "taerum"}
    assert n.defeitos([x]) == ["a: encomenda a venda"]
    assert n.defeitos([{**x, "loja": ""}]) == []


def test_quem_so_existe_no_norte_manda_na_origem():
    assert n.casa([{"IWD1"}, {"BG1", "SoD"}, set()]) == {"IWD1"}  # Tiernon e os companheiros que o interrompem
    assert n.casa([{"BG1"}, {"BG1", "IWD1"}]) == {"BG1", "IWD1"} and n.casa([]) == set()


def test_nivel_da_magia_lancada_conta_e_a_maldicao_nao():
    def lanca(golpe):
        """ITM com um golpe (3 = magia) que lanca SPX, ou que a lanca ao vestir"""
        d = bytearray(item(cat=6, efeitos=[(146, 0, 0)]))
        d[0x72] = 3
        d[0x72 + 56 + 0x14:0x72 + 56 + 0x17] = b"spx"
        if golpe:
            struct.pack_into("<HH", d, 0x6E, 0, 0)
            struct.pack_into("<HH", d, 0x72 + 0x1E, 1, 0)
        return bytes(d)
    regua = {"BG1": {("joia", ("146", "usa")): 1, ("joia", ("nivel da magia", "usa")): 6, ("joia", ("146", "veste")): 1}, "SoD": {}, "BG2": {}, "ToB": {}}
    regua["SoD"] = regua["BG1"]
    regua["BG2"] = {**regua["BG1"], ("joia", ("nivel da magia", "usa")): 7}
    jogo = lambda d, nivel: n.jogo_certo(d, 6, 0, {"IWD1"}, regua, lambda nome: nivel if nome == "spx" else 0)
    assert jogo(lanca(True), 5)[0] == "BG1"
    assert jogo(lanca(True), 7)[0] == "BG2"
    assert jogo(lanca(True), 8)[0] == "ToB"
    assert jogo(lanca(False), 8)[0] == "BG1"  # so fere quem veste


def test_item_adiado_nao_troca_a_loja_dos_outros():
    import gerar_itens_do_norte as ger
    antes = [{"arquivo": a, "tipo": "arma", "vende": "BG1", "sem_nivel": "BG1", "loja": "taerum"} for a in "abc"]
    depois = [dict(x) for x in antes]
    depois[0].update(vende="BG2", loja="ribald")
    x, y = ger.lojas(antes), ger.lojas(depois)
    assert (x["b"], x["c"]) == (y["b"], y["c"])
    assert y["a"] == {"BG2": "ribald", "ToB": x["a"]["ToB"]}
