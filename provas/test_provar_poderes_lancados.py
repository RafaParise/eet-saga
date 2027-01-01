import struct
import zlib

import pytest

import provar_poderes_lancados as t


def fx(op, p1=0, p2=0, dur=60, res="", alvo=2, tempo=None, dado=(0, 0)):
    return struct.pack("<HBBiiBBiBB8sIIIiI", op, alvo, 0, p1, p2, (0 if dur else 1) if tempo is None else tempo, 0, dur, 100, 0, res.encode(), *dado, 0, 0, 0)


def spl(*formas, alvo=5, proj=1):
    cab = bytearray(0x72)
    struct.pack_into("<IHI", cab, 0x64, 0x72, len(formas), 0x72 + 40 * len(formas))
    n = 0
    for nivel, efs in formas:
        h = bytearray(40)
        h[12] = alvo
        struct.pack_into("<H", h, 16, nivel)
        struct.pack_into("<HH", h, 0x1E, len(efs), n)
        struct.pack_into("<H", h, 0x26, proj)
        n += len(efs)
        cab += h
    return bytes(cab) + b"".join(e for _, efs in formas for e in efs)


def eff(op, res, p1=0, p2=1):
    b = bytearray(272)
    struct.pack_into("<I", b, 0x10, op)
    struct.pack_into("<ii", b, 0x1C, p1, p2)
    b[0x30:0x38] = res.encode().ljust(8, b"\0")
    return bytes(b)


def pro(marca):
    b = bytearray(0x300)
    struct.pack_into("<H", b, 8, 3)
    struct.pack_into("<I", b, 0x200, marca)
    return bytes(b)


class Leitor(dict):
    def ler(self, nome, tipo):
        return self.get(f"{nome}.{tipo}", b"")


PROT = b"2DA V1.0\n*\n STAT VALUE RELATION\n0_EA 0x10a 0 4\n1_UNDEAD 0x10b 4 1\n2_NIVEL>n 34 -1 3\n3_NIVEL<=n 34 -1 0\n4_SPLSTATE=n 0x112 -1 1\n"


def jogo(**arqs):
    return t.Jogo(Leitor({"splprot.2da": PROT, "projectl.ids": b"IDS\n10 UVMA\n11 UVMI\n", "uvma.pro": pro(0xC0), "uvmi.pro": pro(0x40), **{k.replace("_", "."): v for k, v in arqs.items()}}))


def cre(vida, *efs):
    b = bytearray(0x400)
    struct.pack_into("<h", b, 0x24, vida)
    struct.pack_into("<II", b, 0x2C4, 0x400, len(efs))
    for op, p1, p2, modo, fim, fonte in efs:
        x = bytearray(264)
        struct.pack_into("<I", x, 8, op)
        struct.pack_into("<iiII", x, 0x14, p1, p2, modo, fim)
        x[0x8C:0x94] = fonte.encode().ljust(8, b"\0")
        b += x
    return bytes(b)


def quem(j, s, nivel=10, **k):
    e, d, a = t.esperado(j, s, nivel, t.pessoas(nivel, k.pop("estados", ())), **k)
    return sorted((x.quem, x.op, x.p1, x.quando) for x in e), d, a


def test_forma_do_nivel_e_quem_o_projetil_pega():
    j = jogo(x_spl=spl((1, [fx(0, 1)]), (9, [fx(0, 2)])), y_spl=spl((1, [fx(0, 1)]), proj=11), z_spl=spl((1, [fx(0, 1)]), proj=12))
    assert quem(j, "x", 8)[0] == [("a", 0, 1, "ja")] and quem(j, "x", 9)[0] == [("a", 0, 2, "ja")]
    assert quem(j, "y") == ([("a", 0, 1, "ja"), ("b", 0, 1, "ja")], [], True)
    assert quem(j, "z")[0] == [("c", 0, 1, "ja")]


def test_condicoes_324_e_326():
    j = jogo(x_spl=spl((1, [fx(324, 3, 2, 0, "x"), fx(45)]), alvo=1), y_spl=spl((1, [fx(324, 9, 2, 0, "y"), fx(45)]), alvo=1), cor_spl=spl((1, [fx(326, 211, 4, 0, "s")])), s_spl=spl((1, [fx(27, 25)])))
    assert quem(j, "x")[0] == [] and quem(j, "y")[0] == [("c", 45, 0, "ja")]
    j.l["copia.spl"] = spl((1, [fx(324, 3, 2, 0, "x"), fx(45)]), alvo=1)
    assert quem(j, "copia")[0] == [("c", 45, 0, "ja")]  # a protecao cita a magia de origem: nao vale na copia
    assert quem(j, "cor")[0] == [] and quem(j, "cor", estados=(211,))[0] == [("a", 27, 25, "ja")]


def test_golpe_aura_e_gatilho():
    j = jogo(g_spl=spl((1, [fx(248, res="ge")])), ge_eff=eff(326, "gs", 0, 0), gs_spl=spl((1, [fx(74), fx(321, dur=0, res="g", alvo=9)])),
             a_spl=spl((1, [fx(272, 6, 3, res="ae")])), ae_eff=eff(146, "as"), as_spl=spl((1, [fx(37, 2, dur=7)]), proj=11), w_spl=spl((1, [fx(232, 0, 2, res="gs")])))
    assert quem(j, "g")[0] == [("a", 248, 0, "ja"), ("c", 74, 0, "golpe")] and t.gasta(j, "g", 5)
    assert quem(j, "a")[0] == [("a", 37, 2, "aura"), ("a", 272, 6, "ja"), ("b", 37, 2, "aura")]
    assert ("a", 74, 0, "gatilho") in quem(j, "w")[0]


def caso(j, s, **k):
    q, d, a = t.esperado(j, s, 10, t.pessoas(10))
    return {"spl": s, "quer": q, "vida": dict.fromkeys("abcde", 300), "gasta": t.gasta(j, s, 10), **k}


def test_julgar_acha_o_que_falta_o_prazo_e_o_intruso():
    j = jogo(uvba01_spl=spl((1, [fx(0, 2, dur=60)])))
    c, nada = caso(j, "uvba01"), cre(300)
    bom = cre(300, (0, 2, 0, 4096, 1000 + 58 * 15, "UVBA01"))
    s = lambda f, b=nada: [(1000, {"a": f, "b": b, "c": nada})] * 4  # noqa: E731
    assert t.julgar(c, s(bom)) == ([], [], 1)
    assert "sem o efeito 0" in t.julgar(c, s(nada))[0][0]
    assert "acaba em 3 s" in t.julgar(c, s(cre(300, (0, 2, 0, 4096, 1045, "UVBA01"))))[0][0]
    assert "esperava (2, 0)" in t.julgar(c, s(cre(300, (0, 9, 0, 4096, 1870, "UVBA01"))))[0][0]
    assert "nao era para essa pessoa" in t.julgar(c, s(bom, bom))[0][0]


def test_julgar_dano_cura_morte_e_golpe_que_nao_se_gasta():
    j = jogo(uvba01_spl=spl((1, [fx(12, 5, dur=0, dado=(2, 6))]), alvo=1), uvba02_spl=spl((1, [fx(17, 20, dur=0)])), uvba03_spl=spl((1, [fx(13, dur=0)]), alvo=1),
             uvba04_spl=spl((1, [fx(248, res="ge")])), ge_eff=eff(326, "uvba04b", 0, 0), uvba04b_spl=spl((1, [fx(74), fx(321, dur=0, res="uvba04", alvo=9)])))
    n = cre(300)
    s = lambda a=n, c=n: [(0, {"a": a, "b": n, "c": c})] * 4  # noqa: E731
    assert t.julgar(caso(j, "uvba01"), s(c=cre(290)))[0] == [] and t.julgar(caso(j, "uvba01"), s(c=cre(260)))[0] == ["c perdeu 40, esperava de 7 a 17"]
    assert t.julgar(caso(j, "uvba02"), s(a=cre(320)))[0] == [] and t.julgar(caso(j, "uvba02"), s())[0] == ["a recuperou 0, esperava de 20 a 20"]
    assert t.julgar(caso(j, "uvba03"), s(c=None))[0] == [] and "devia morrer" in t.julgar(caso(j, "uvba03"), s())[0][0]
    marcado, cego = cre(300, (248, 0, 0, 4096, 60 * 15, "UVBA04")), cre(300, (74, 0, 0, 4096, 60 * 15, "UVBA04B"))
    ida = [(0, {"a": marcado, "b": n, "c": n})]
    assert t.julgar(caso(j, "uvba04"), ida + [(75, {"a": n, "b": n, "c": cego})] * 3)[0] == []
    assert t.julgar(caso(j, "uvba04"), ida + [(75, {"a": marcado, "b": n, "c": cego})] * 3)[0] == ["o golpe marcado UVBA04 nao se gastou"]


def test_marca_que_fica_porque_o_golpe_errou_nao_e_defeito():
    """Quebra-feitico: o que ele faz no inimigo (58) nao se le na ficha; com o inimigo intacto a marca fica mesmo (leva 10c, 29/12)"""
    j = jogo(uvba04_spl=spl((1, [fx(248, res="ge")])), ge_eff=eff(326, "uvba04b", 0, 0), uvba04b_spl=spl((1, [fx(58, 30, 2, dur=0), fx(321, dur=0, res="uvba04", alvo=9)])))
    n, marcado, c = cre(300), cre(300, (248, 0, 0, 4096, 60 * 15, "UVBA04")), caso(j, "uvba04")
    s = lambda a, vida: [(0, {"a": marcado, "b": n, "c": n})] + [(75, {"a": a, "b": n, "c": cre(vida)})] * 3  # noqa: E731
    errou = t.julgar(c, s(marcado, 300))
    assert errou[0] == [] and t.veredito(*errou) == "SEM PROVA"
    assert t.julgar(c, s(marcado, 298))[0] == ["o golpe marcado UVBA04 nao se gastou"]
    assert t.veredito(*t.julgar(c, s(n, 298))) == "ok"


def test_revide_classe_acaso_e_arma():
    prot = PROT + b"5_CLASS=n 0x10d -1 1\n"
    j = jogo(aura_spl=spl((1, [fx(272, 6, 3, res="ae")])), ae_eff=eff(146, "as"), as_spl=spl((1, [fx(232, 1, 0, dur=7, res="raio")])), raio_spl=spl((1, [fx(12, 0, dur=0, dado=(2, 8))])),
             g_spl=spl((1, [fx(326, 2, 5, 0, "s"), fx(326, 3, 5, 0, "s")])), s_spl=spl((1, [fx(73, 2)])), m_spl=spl((1, [fx(111, 1, dur=0, tempo=4, res="uvgarra")])))
    j.prot = [x.split() for x in prot.decode().splitlines()[3:]]
    assert ("c", 12, 0, "revide") in quem(j, "aura")[0]
    assert quem(j, "g")[0] == [("a", 73, 2, "ja")]
    meio = bytearray(fx(280, 0, 2, 6))
    meio[18] = 50
    j.l["w.spl"] = spl((1, [bytes(meio)]))
    assert quem(j, "w")[:2] == ([], ["w: efeito 280 sai 50% das vezes"])
    com = bytearray(cre(300))
    struct.pack_into("<II", com, 0x2BC, len(com), 1)
    com += b"*VGARRA\0" + bytes(12)
    s = lambda f: [(0, {"a": bytes(f), "b": cre(300), "c": cre(300)})] * 4  # noqa: E731
    assert t.julgar(caso(j, "m"), s(com)) == ([], [], 1) and t.julgar(caso(j, "m"), s(cre(300)))[0] == ["a sem a arma UVGARRA"]


def test_sem_repetir():
    j = jogo(uvaa01_spl=spl((1, [fx(0, 2)])), uvbb01_spl=spl((1, [fx(0, 2)])), uvcc01_spl=spl((1, [fx(0, 3)])))
    cs = [caso(j, s, nivel=1, alvo="a", area=False, pre=(), proj=1, duvida=[]) for s in ("uvaa01", "uvbb01", "uvcc01")]
    fica, saiu = t.sem_repetir(cs)
    assert [c["spl"] for c in fica] == ["uvaa01", "uvcc01"] and saiu == 1


def test_desenho_trocado_nao_tira_o_poder_da_prova():
    a, b = [fx(140, p1=0, p2=3), fx(17, 5), fx(215)], [fx(141), fx(17, 5)]
    assert t.so_regra(a) == t.so_regra(b) and t.so_regra(a) != t.so_regra([fx(17, 6)])


def test_quem_entra_com_medo_nao_foge_da_cura():
    class Pt:
        ARMA1 = 9
        @staticmethod
        def bicho(molde, nome, males, **k):
            return males
    c = {"nivel": 30, "morto": False, "costas": False, "longe": False, "vida": {q: 300 for q in "abc"}, "mal": {24}}
    assert t.ficha(Pt, b"", "x", "b", c) == [(24, 0, 0), t.PRESO] and t.ficha(Pt, b"", "x", "a", c) == []
    assert t.PRESO not in t.ficha(Pt, b"", "x", "b", {**c, "mal": {45}})


def test_feitico_pedido_oito_vezes_e_tentado_oito_vezes():
    cs = [{"spl": "uvws03", "nivel": 30}] * 8
    assert t.sem_repetir(cs, pedidos=True) == (cs, 0)


def cheia(f, n):
    b = bytearray(f)
    struct.pack_into("<h", b, 0x26, n)
    return bytes(b)


def test_vida_com_prazo_nao_mata():
    com, sem = (18, 200, 2, 4096, 99, "UVPI02"), ()
    ida = [{"b": cheia(cre(80, com), 80)}, {"b": cheia(cre(3, com), 80)}]
    fim = lambda f: ida + [{"b": f}] * 2  # noqa: E731
    assert t.julgar_vida("b", 40, fim(cheia(cre(1, *sem), 40)))[0] is True
    assert t.julgar_vida("b", 40, fim(None))[0] is False and t.julgar_vida("b", 40, fim(cheia(cre(-37), 40)))[1].startswith("MORREU")
    assert t.julgar_vida("b", 40, fim(cheia(cre(1), 80)))[0] is False  # o maximo ficou dobrado
    assert t.julgar_vida("b", 40, [{"b": cheia(cre(40), 40)}] * 4)[0] is None


def test_faixa_de_nivel_atraso_leque_e_inimigo():
    j = jogo(p_spl=spl((1, [fx(13, dur=0, dado=(3, 0)), fx(45, dado=(7, 4)), fx(40, dado=(11, 8))]), alvo=1), d_spl=spl((1, [fx(0, 1), fx(73, -2, tempo=4)])), s_spl=spl((1, [fx(12, 1, dur=0)]), alvo=4, proj=12),
             c_spl=spl((1, [fx(17, 15, dur=60), fx(23)])))
    j.pro[12], j.l["leque.pro"] = "leque", pro(0x800)
    assert quem(j, "p")[0] == [("c", 45, 0, "ja")]  # nivel 5
    assert quem(j, "d")[:2] == ([("a", 0, 1, "ja")], ["d: efeito 73 so vem depois de 60 s"])
    assert quem(j, "s") == ([("c", 12, 1, "ja")], [], True)
    s = [(0, {"a": cre(315), "b": cre(300), "c": cre(300)})] * 4
    assert t.julgar(caso(j, "c"), s) == ([], ["a: efeito 23 e na hora, nao fica na ficha"], 1)


def test_sorteio_e_dado_gravado():
    j = jogo(uvwm02_spl=spl((1, [fx(129, 1, 0)])))
    s = lambda *e: [(1000, {"a": cre(300, *e), "b": cre(300), "c": cre(300)})] * 4  # noqa: E731
    assert t.julgar(caso(j, "uvwm02"), s((129, 1, 3, 4096, 1870, "UVWM02")))[0] == []
    extra = s((129, 1, 3, 4096, 1870, "UVWM02"), (280, 1, 0, 4096, 1870, "UVWM02"))
    assert "efeito 280" in t.julgar(caso(j, "uvwm02"), extra)[0][0]
    assert t.julgar(caso(j, "uvwm02", duvida=["uvwm02: efeito 280 sai 50% das vezes"]), extra)[0] == []


def test_condicoes_de_vida_estado_e_a_negacao_do_ou():
    j = jogo()
    j.prot = [x.split() for x in (PROT + b"5_CURRENTHP>=n 0x000 -1 4\n6_NEM_UM_NEM_OUTRO 0x104 1 2\n7_STATEBITS 0x111 16 8\n8_NAO_MAU 0x110 3 11\n").decode().splitlines()[3:]]
    forte, fraco = t.pessoas(10)["c"], t.pessoas(10, fraco=True)["c"]
    assert j.vale(5, 260, forte) and not j.vale(5, 260, fraco) and j.leu_vida
    assert j.vale(6, 9, forte) and not j.vale(6, 1, forte)  # nem morto-vivo nem acima do nivel n
    assert j.vale(7, 0, forte) is False and j.vale(8, 0, forte) is False and j.vale(8, 0, t.pessoas(10)["a"])


def test_cura_so_vale_com_o_mal_e_com_controle():
    j = jogo(uvim01_spl=spl((1, [fx(161, dur=0)]), alvo=1))
    q, _, _ = t.esperado(j, "uvim01", 1, t.pessoas(1), alvo="b")
    c = {"spl": "uvim01", "quer": q, "vida": dict.fromkeys("abcde", 300), "gasta": False, "mal": {24}}
    doente, sao = cre(300, (24, 0, 0, 9, 0, "")), cre(300)
    s = lambda b, z: [(0, {"a": sao, "b": b, "c": z})] * 4  # noqa: E731
    assert t.julgar(c, s(sao, doente)) == ([], [], 1)
    assert "continua com o efeito 24" in t.julgar(c, s(doente, doente))[0][0]
    assert t.julgar(c, s(sao, sao))[2] == 0  # ninguem tinha o mal: nao prova nada


def test_magia_gasta_volta_so_para_quem_usou_o_poder():
    molde = bytearray(cre(300))
    struct.pack_into("<II", molde, 0x2A8, len(molde), 2)
    molde += struct.pack("<4HII", 0, 0, 0, 0, 0, 0) + struct.pack("<4HII", 0, 0, 0, 1, 0, 0)
    gasta = t.com_magia_gasta(molde, 1)
    assert t.magias(gasta) == [0] and struct.unpack_from("<4HII", gasta, len(molde) - 16) == (0, 1, 1, 1, 0, 1)
    pronta = gasta[:-4] + b"\x01\0\0\0"
    c = caso(jogo(uvmg01_spl=spl((1, [fx(261, 1, dur=0)]))), "uvmg01")
    s = lambda a, b: [(0, {"a": a, "b": b, "c": cre(300)})] * 4  # noqa: E731
    assert t.julgar(c, s(pronta, gasta)) == ([], [], 1) and t.julgar(c, s(gasta, gasta))[0] == ["a magia gasta nao voltou"]
    assert t.julgar(c, s(pronta, pronta))[1:] == (["a: magia gasta que volta nao medida"], 0)


def test_teleporte_e_chamado_pelos_lugares():
    j = jogo(uvmo03_spl=spl((1, [fx(124, dur=1, tempo=4, alvo=1)])), uvbm01_spl=spl((1, [fx(67, res="uvurso")])))
    s = [(0, dict.fromkeys("abc", cre(300)))] * 4
    pulo, chama = caso(j, "uvmo03", alvo="d"), caso(j, "uvbm01")
    onde = [("VZA00", "uvza00", 700, 500), ("VZD00", "uvzd00", 720, 510), ("VURSO", "urso", 600, 500), ("ATCH", "none", 710, 500)]
    for c in (pulo, chama):
        t.anotar(c, 0, onde, {"ATCH"})
        assert t.julgar(c, s) == ([], [], 1)
        t.anotar(c, 0, [onde[0], ("VZD00", "uvzd00", 60, 510), onde[3]], {"ATCH"})
    assert t.julgar(pulo, s)[0] == ["nao foi para o lugar escolhido"] and t.julgar(chama, s)[0] == ["ninguem atendeu ao chamado"]


def test_ataque_de_fora_nao_vira_defeito_do_poder():
    s = lambda fim: [{"uvza00": cre(40), "uvzb00": cre(80)}, {"uvza00": cre(40), "uvzb00": cre(3)}, {}, {"uvza00": cre(fim), "uvzb00": cre(0)}]  # noqa: E731
    assert t.atacados(s(0)) == ["uvza00"] and t.atacados(s(40)) == []


def test_mapa_sem_moradores_e_o_resto_do_save_igual():
    are = bytearray(0x200)
    struct.pack_into("<IH", are, 0x54, 0x100, 7)
    struct.pack_into("<II", are, 0x60, 0x100, 3)

    def item(nome, b):
        z = zlib.compress(bytes(b))
        return struct.pack("<I", len(nome) + 1) + nome.encode() + b"\0" + struct.pack("<II", len(b), len(z)) + z

    sav = b"SAV V1.0" + item("worldmap.wmp", b"mapa") + item("BG2600.are", are) + item("BG2601.are", are)
    novo = t.sem_moradores(sav, "BG2600.ARE")
    quem = zlib.decompressobj().decompress(novo[novo.index(b"BG2600.are") + 11 + 8:])
    assert struct.unpack_from("<IH", quem, 0x54) == (0x100, 0) and struct.unpack_from("<II", quem, 0x60) == (0x100, 0) and len(quem) == len(are)
    assert novo.startswith(b"SAV V1.0" + item("worldmap.wmp", b"mapa")) and novo.endswith(item("BG2601.are", are))
    with pytest.raises(ValueError):
        t.sem_moradores(sav, "BG9999.ARE")


def itm(*efs):
    b = bytearray(0x72)
    struct.pack_into("<IHH", b, 0x6A, 0x72, 0, len(efs))
    return bytes(b) + b"".join(efs)


def com_itens(*nomes):
    b = bytearray(0x400)
    struct.pack_into("<II", b, 0x2BC, 0x400, len(nomes))
    return bytes(b) + b"".join(n.encode().ljust(20, b"\0") for n in nomes)


def test_aura_da_criatura_chamada_vale_para_quem_esta_ao_lado_e_nao_se_soma():
    j = jogo(uvim_spl=spl((1, [fx(67, dur=60, res="UVBICHO")]), alvo=4), uvbicho_cre=com_itens("UVARMA", "SEMARQ"), uvarma_itm=itm(fx(272, 6, 3, 0, "UVEFF"), fx(1, 1)),
             uveff_eff=eff(146, "UVIMA"), uvima_spl=spl((1, [fx(278, 5, 0, 7)]), alvo=5, proj=11))
    gente = t.pessoas(5)
    quer, duvida, _ = t.esperado(j, "UVIM", 5, gente, alvo="b")
    assert {(e.quem, e.op, e.p1, e.quando) for e in quer} == {("b", 67, 0, "ja"), ("a", 278, 5, "aura"), ("b", 278, 5, "aura")} and not duvida
    um = (278, 5, 0, 4096, 9000, "UVIMA")
    caso = {"spl": "UVIM", "quer": quer, "vida": {q: 300 for q in "abc"}, "chegou": ["GOND"], "duvida": []}
    def saves(*xs): return [(100 + 75 * k, {"a": cre(300, *(xs if k else ())), "b": cre(300, *([um] if k else ())), "c": cre(300)}) for k in range(4)]  # noqa: E704
    assert t.julgar(caso, saves(um))[0] == []
    assert any("se soma" in x for x in t.julgar(caso, saves(um, um))[0])
    assert any("sem o efeito 278" in x for x in t.julgar(caso, saves())[0])


def test_sem_golpe_nenhum_nao_vira_defeito_do_poder():
    e = t.Efeito("c", 0, -4, 0, 6, "UVTH04F", "golpe", (0, 0), "")
    c = {"spl": "uvth04a", "quer": [e], "vida": dict.fromkeys("abcde", 300)}
    g = lambda *vs: [(k * 90, {"a": cre(300), "c": cre(v)}) for k, v in enumerate(vs)]  # noqa: E731
    erros, falta, _ = t.julgar(c, g(300, 300, 300, 300))
    assert not erros and "nenhum golpe acertou" in falta[0]
    assert "sem o efeito 0" in t.julgar(c, g(300, 288, 288, 280))[0][0]  # acertou e nao pos: e do poder


def test_golpe_pelas_costas_que_nao_aconteceu():
    c = {"spl": "uvas03a", "quer": [t.Efeito("a", 340, 0, 0, None, "UVAS03A", "golpe", (0, 0), "PRAZO"), t.Efeito("c", 13, 0, 4, 0, "UVAS03C", "golpe", (0, 0), "")], "vida": dict.fromkeys("abcde", 300), "gasta_costas": True}
    j = jogo(uvas03a_spl=spl((1, [fx(340, res="UVAS03C")])), uvas03c_spl=spl((1, [fx(13, dur=0), fx(321, res="UVAS03A", dur=0, alvo=9)])), uvth04a_spl=spl((1, [fx(340, res="UVTH04F")])), uvth04f_spl=spl((1, [fx(0, -4)])))
    assert t.gasta_costas(j, "uvas03a", 16) and not t.gasta_costas(j, "uvth04a", 30)
    marca = (340, 0, 0, 0, 99, "UVAS03A")
    g = lambda *efs: [(k * 90, {"a": cre(300, *efs), "c": cre(v)}) for k, v in enumerate((300, 300, 295, 290))]  # noqa: E731
    assert t.veredito(*t.julgar(c, g(marca))) == "SEM PROVA" and t.julgar(c, g(marca))[2] == 1  # so a marca pegou
    assert t.veredito([], ["a: efeito 23 e na hora"], 2) == "ok"
    assert any("devia morrer" in x for x in t.julgar(c, g())[0])  # gastou a marca e nao matou: e do poder


def test_tendencia_do_inimigo():
    j = jogo()
    j.prot = [["BOM", "0x110", "2", "9"], ["NAO_BOM", "0x110", "2", "8"], ["MAU", "0x110", "3", "7"], ["NAO_MAU", "0x110", "3", "11"], ["CAOTICO", "0x110", "0x30", "7"]]
    mau, bom = (t.pessoas(5, bom=b)["c"] for b in (False, True))
    assert [j.vale(i, 0, mau) for i in range(5)] == [False, True, True, False, True]
    assert [j.vale(i, 0, bom) for i in range(5)] == [True, False, False, True, False]


def test_queda_do_jogo_e_defeito_e_nao_falta_de_prova(tmp_path):
    assert not t.caiu(tmp_path)
    (tmp_path / "jogo.log").write_text("INFO: UVREF fase 3.\n")
    assert not t.caiu(tmp_path)
    (tmp_path / "jogo.log").write_text("INFO: UVREF fase 3.\nnao veio no log: UVREF.salvo1[.] (o jogo morreu)\n")
    assert t.caiu(tmp_path)
    c = t.collections.Counter
    assert t.saida(c({"QUEDA": 1, "SEM PROVA": 9})) == 1
    assert t.saida(c({"SEM PROVA": 9})) == 2 == t.saida(c(), ["x"])
    assert t.saida(c({"ok": 3})) == 0


def com_natos(**usos):
    b = bytearray(0x400)
    sabe = b"".join(n.encode().ljust(8, b"\0") + struct.pack("<HH", 0, 2) for n in usos)
    dec = b"".join(n.encode().ljust(8, b"\0") + struct.pack("<I", v) for n, v in usos.items())
    struct.pack_into("<6I", b, 0x2A0, len(b), len(usos), 0, 0, len(b) + len(sabe), len(usos))
    return bytes(b) + sabe + dec


def test_poder_nato_que_entra_e_que_sai_da_ficha():
    quer = [t.Efeito("a", 171, 0, 0, 0, "UVBA05X", "ja", (0, 0), "UVBA05E2"), t.Efeito("a", 172, 0, 0, 0, "UVBA05X", "ja", (0, 0), "UVBA05")]
    caso = {"quer": quer, "spl": "uvba05x", "vida": dict.fromkeys("abc", 300), "sabia": {("a", "UVBA05")}}
    j = lambda f, **k: t.julgar({**caso, **k}, [(i * 75, {"a": f}) for i in range(4)])  # noqa: E731
    assert j(com_natos(UVBA05E2=1)) == ([], [], 2)
    assert j(com_natos(UVBA05E2=1), sabia=set())[1:] == (["a: poder UVBA05 que sai da ficha: nao foi posto antes"], 1)
    assert j(com_natos(UVBA05=1))[0] == ["a nao recebeu UVBA05E2", "a continua com UVBA05, que UVBA05X devia tirar"]
    assert j(com_natos(UVBA05E2=0))[0] == ["a recebeu UVBA05E2 sem uso pronto"]


def test_o_que_a_partida_deu_antes(tmp_path):
    assert t.sabia(tmp_path) == set()
    (tmp_path / "jogo.log").write_text('INFO: eval: ActionOverride("uvza07",AddSpecialAbility("uvba05"))\n')
    assert t.sabia(tmp_path) == {("a", 7, "UVBA05")}


def test_quem_chama_e_sai_correndo():
    eu = lambda x, y: [("VZA00", "uvza00", x, y)]  # noqa: E731
    lobo = [("OLFSU", "none", 992, 768)]
    saves = [eu(1440, 852), eu(1275, 798), eu(840, 1067) + lobo, eu(504, 1249) + lobo]
    c = {"alvo": "a"}
    t.anotar(c, 0, saves[-1], set())
    assert c["chegou"] == []
    t.anotar(c, 0, saves[-1], set(), saves)
    assert c["chegou"] == ["OLFSU"]
    t.anotar(c, 0, saves[-1], {"OLFSU"}, saves)
    assert c["chegou"] == []
    longe = eu(504, 1249) + [("OLFSU", "none", 3000, 768)]
    t.anotar(c, 0, longe, set(), saves)
    assert c["chegou"] == []


def test_palavra_de_poder_so_atordoa_quem_tem_pouca_vida():
    j = jogo(p_spl=spl((1, [fx(210, dur=0)]), alvo=1))
    assert quem(j, "p")[0] == [] and j.leu_vida  # 300 de vida
    c = t.caso_de(j, "p", 20, hostil=True)
    assert c["vida"]["c"] == t.FRACO and [(e.quem, e.op) for e in c["quer"]] == [("c", 45)]


def test_criatura_chamada_e_mandada_embora():
    prot = PROT + b"5_SUMMONED 271 6 1\n6_DEMONIO 271 9 1\n7_NAO_CHAMADA 260 5 6\n"
    j = jogo(splprot_2da=prot, uvcj04_spl=spl((1, [fx(324, 0, 7, 0, "UVCJ04"), fx(68, 0, 1, 0)]), alvo=1))
    assert t.esperado(j, "uvcj04", 9, t.pessoas(9), alvo="c")[:2] == ([], [])
    c = t.caso_de(j, "uvcj04", 9, hostil=True)
    assert c["chamado"] and c["alvo"] == "c" and [(e.quem, e.op) for e in c["quer"]] == [("c", 68)]
    gente = {"a": cre(300), "b": cre(300), "c": cre(300)}
    foi = {**gente, "c": None}
    assert t.julgar(c, [(1000, gente), *[(1100, foi)] * 3]) == ([], [], 1)
    assert "continua no mapa" in t.julgar(c, [(1000, gente)] * 4)[0][0]
    comum = t.caso_de(jogo(x_spl=spl((1, [fx(0, 1)]), alvo=1)), "x", 9, hostil=True)
    assert not comum["chamado"]


def test_ilusao_posta_antes_sai_de_quem_levou_e_fica_no_outro():
    j = jogo(uvil06_spl=spl((1, [fx(220, 9, 5, 0)]), alvo=1))
    c = t.caso_de(j, "uvil06", 30, hostil=True)
    assert c["ilusao"] and [(e.quem, e.op) for e in c["quer"]] == [("c", 220)]
    com, sem = cre(300, (119, 4, 0, 0, 9999, t.ILUSAO)), cre(300)
    s = lambda b, c_: [(1000, {"a": cre(300), "b": b, "c": c_})] * 4  # noqa: E731
    assert t.julgar(c, s(com, sem)) == ([], [], 1)
    assert "continua com a ilusao" in t.julgar(c, s(com, com))[0][0]
    assert t.julgar(c, s(sem, sem))[1] == ["c: ilusao nao foi posta no controle"]
    assert any(t.ILUSAO in y for _, y in t.fases(lambda x: x, [{**c, "pre": ()}]))
    assert t.caso_de(jogo(x_spl=spl((1, [fx(220, 9, 1, 0)]), alvo=1)), "x", 30, hostil=True)["quer"] == []  # outra escola: sem leitura


def test_marca_que_fica_porque_ninguem_bateu():
    c = {"spl": "uvuh04", "quer": [t.Efeito("a", 248, 0, 0, 60, "UVUH04", "ja", (0, 0)), t.Efeito("c", 13, 0, 4, 0, "UVUH04AW", "golpe", (0, 0))], "vida": dict.fromkeys("abcde", 300), "gasta": True}
    marca = (248, 0, 0, 0, 58 * 15, "UVUH04")
    g = lambda *vs: [(k * 90, {"a": cre(300, marca), "c": cre(v)}) for k, v in enumerate(vs)]  # noqa: E731
    erros, falta, _ = t.julgar(c, g(300, 300, 300, 300))
    assert not erros and "o golpe marcado UVUH04 nao se gastou: nenhum golpe acertou" in falta and t.veredito(erros, falta, 1) == "SEM PROVA"
    assert "o golpe marcado UVUH04 nao se gastou" in t.julgar(c, g(300, 280, 280, 280))[0]  # bateu e a marca ficou: e do poder


def test_ninguem_nasce_em_cima_da_casa():
    c = {"area": False}
    lugares = {(x, y) for n, q, _, (x, y) in t.elenco([c] * t.POR_LOTE) if q == "a"}
    assert len(lugares) == t.POR_LOTE and not lugares & {(900, 520), (1070, 520), (900, 630)}


def test_gatilho_no_inimigo_mais_perto():
    j = jogo(w_spl=spl((1, [fx(232, 2, 1, res="medo"), fx(232, 0, 4, res="eu")])), medo_spl=spl((1, [fx(24, dur=12)])), eu_spl=spl((1, [fx(208, 1, dur=6)])))
    quer, _, _ = t.esperado(j, "w", 30, t.pessoas(30), alvo="a")
    assert {(e.quem, e.op) for e in quer if e.op != 232} == {("c", 24), ("a", 208)}


def test_tirar_e_dar_de_novo_o_mesmo_poder_deixa_o_novo():
    """UVDESDAR: 172 e logo depois cinco 171 do mesmo poder (29/12/2026: a prova acusava o que o feitico acabou de dar)"""
    tira, da = (t.Efeito("a", op, 0, 0, 0, "UVDESDAR", "ja", (0, 0), "UVDESAR") for op in (172, 171))
    caso = {"spl": "uvdv04", "vida": dict.fromkeys("abc", 300), "sabia": {("a", "UVDESAR")}}
    j = lambda quer, f: t.julgar({**caso, "quer": quer}, [(i * 75, {"a": f}) for i in range(4)])  # noqa: E731
    assert j([tira, da], com_natos(UVDESAR=5)) == ([], [], 1)
    assert j([tira, da], com_natos())[0] == ["a nao recebeu UVDESAR"]
    assert j([da, tira], com_natos(UVDESAR=5))[0] == ["a continua com UVDESAR, que UVDESDAR devia tirar"]


def test_quem_leva_o_feitico_que_protege_do_outro_nao_leva_o_outro():
    """Raio de Dor: 9 e atordoa e protege do lado menor por 1 s; o lado menor so vem em quem resiste"""
    E = lambda op, p1, dur, fonte, dado=(0, 0), res="": t.Efeito("c", op, p1, 0, dur, fonte, "ja", dado, res)  # noqa: E731
    quer = [E(12, 9, 0, "UVIM08AR"), E(45, 0, 12, "UVIM08AR"), E(206, 0, 1, "UVIM08AR", res="UVIM08A"), E(12, 1, 0, "UVIM08A", (1, 4)), E(278, -2, 6, "UVIM08A")]
    c = {"spl": "uvim08", "quer": quer, "vida": dict.fromkeys("abcde", 300)}
    g = lambda v, *efs: [(k * 90, {"a": cre(300), "c": cre(v, *efs)}) for k in range(4)]  # noqa: E731
    pego, menor = (45, 0, 0, 0, 12 * 15, "UVIM08AR"), (278, -2, 0, 0, 6 * 15, "UVIM08A")
    erros, falta, _ = t.julgar(c, g(291, pego))
    assert not erros and "sem o efeito 206" in falta[0]
    assert t.julgar(c, g(281, pego))[0] == ["c perdeu 19, esperava de 9 a 9"]
    assert any("devia estar protegido" in x for x in t.julgar(c, g(291, pego, menor))[0])
    quer[:] = quer[3:] + quer[:3]  # o que veio antes da protecao vale
    assert any("sem o efeito 278" in x for x in t.julgar(c, g(291, pego))[0])


def test_golpe_marcado_que_nao_se_gasta_resistencia_e_golpe_comum():
    """Golpe de mestre, 29/12: a marca fica sempre; o 206 na ficha diz que o golpe entrou"""
    e = [t.Efeito("c", 39, 0, 0, 60, "UVTH06D", "golpe", (0, 0), "", 4), t.Efeito("c", 206, 0, 0, 7200, "UVTH06D", "golpe", (0, 0), "UVTH06D"), t.Efeito("a", 340, 0, 0, None, "UVTH06A", "ja", (0, 0), "PRAZO")]
    c = {"spl": "uvth06a", "quer": e, "vida": dict.fromkeys("abcde", 300)}
    marca, entrou = (340, 0, 0, 0, 99, "UVTH06A"), (206, 0, 0, 0, 7200 * 15, "UVTH06D")
    g = lambda *efs: [(k * 90, {"a": cre(300, marca), "c": cre(v, *(efs if k else ()))}) for k, v in enumerate((300, 300, 269, 269))]  # noqa: E731
    erros, falta, certos = t.julgar(c, g(entrou))
    assert not erros and falta[0].endswith("resistiu ao golpe") and certos == 2 and t.veredito(erros, falta, certos) == "SEM PROVA"
    erros, falta, _ = t.julgar(c, g())
    assert not erros and all("costas nao aconteceu" in x for x in falta)
    e[0] = e[0]._replace(salva=0)
    assert any("sem o efeito 39" in x for x in t.julgar(c, g(entrou))[0])  # sem teste de resistencia nao ha desculpa


def test_o_que_o_206_barra_e_a_resistencia_nao_mudam_a_numeracao():
    """30 minutos de saves viram lixo se a lista de casos andar (29/12)"""
    c = lambda s, res, salva: {"nivel": 9, "alvo": "c", "area": False, "gasta": False, "pre": (), "proj": 1, "duvida": [], "quer": [t.Efeito("c", 206, 0, 0, 1, s, "ja", (0, 0), res, salva)]}  # noqa: E731
    assert t.sem_repetir([c("UVA", "UVB", 4), c("UVC", "", 0)])[1] == 1


def test_poder_de_chao_se_lanca_no_chao():
    """31/12: o companheiro animal passava lancado numa criatura, e clicado no chao nao vinha ninguem"""
    assert t.no_alvo({"spl": "UVBM01A", "chao": True}, "uvza00", "uvzb00", (355, 200)) == 'ActionOverride("uvza00",ReallyForceSpellPointRES("UVBM01A",[355.200]))'
    assert t.no_alvo({"spl": "UVBM10", "chao": False}, "uvza00", "uvza00", (1, 2)) == 'ActionOverride("uvza00",ReallyForceSpellRES("UVBM10","uvza00"))'


def test_chamado_no_chao_se_le_no_ultimo_save():
    """31/12: lancado no chao, o bicho do jogo original so aparece no segundo save"""
    from types import SimpleNamespace as N
    chama, fere = N(op=67, quando="ja"), N(op=12, quando="ja")
    assert t.no_fim({"chao": True, "quer": [chama]}) and not t.no_fim({"chao": False, "quer": [chama]}) and not t.no_fim({"chao": True, "quer": [fere]})
    assert t.no_fim({"quer": [N(op=67, quando="gatilho")]}) and t.no_fim({"quer": [N(op=t.PULA, quando="ja")]})
