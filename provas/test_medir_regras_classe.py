"""medir_regras_classe: a conta de cada regra com registro e saves inventados, sem abrir o jogo. Por regra: um caso igual, um diferente e um vazio."""
import re
import struct

import medir_regras_classe as m
import regras_na_final as rf

LOG = "INFO: LUA: UVREF PARADA s0\n"
CTX = {"xp": 40000, "xplevel": {"FIGHTER": [0, 2000, 4000, 8000, 16000, 32000, 64000, -1], "MAGE": [0, 2500, 5000, 10000, 20000, 40000, 60000, -1]},
       "vida": {"FIGHTER": [10] * 9, "MAGE": [4] * 9}, "ilusao": ("SPWI105", "cegueira"), "pergaminhos": (0, 40)}
UM = {q: 1 for q in m.ANDAM}


def parada(vida, lugar=None, niveis=None, maximo=None, efeitos=None):
    return {"vida": vida, "lugar": lugar or {}, "niveis": niveis or {}, "max": maximo or {}, "xp": {}, "efeitos": efeitos or {}}


def fila(x0, passo):
    """{quem: lugar} de quem anda, uma fileira cada; passo = {quem: quanto andou}"""
    return {q: (x0 + passo.get(q, 0), 420 + 40 * i) for i, q in enumerate(m.ANDAM)}


def saves(**troca):
    """as paradas de uma partida em que tudo sai como o livro; troca muda uma parada (None apaga)"""
    ao_livro = {"UVT4": 300, "UVT0": 300, "UVT1": 200, "UVT3": 150, "UVT2": 150}
    s = {"s0": parada(1941, niveis={"UVT2": (1, 1)}, maximo={"UVT2": 8}), "voz0": parada(1941 - 18), "voz1": parada(1923 - 11, niveis={"UVT2": (1, 1)}, maximo={"UVT2": 8}), "multi": parada(1912, niveis={"UVT2": (5, 5)}, maximo={"UVT2": 36}),
         "cal0": parada(1912, fila(1000, {})), "cal1": parada(1912, fila(1000, {q: 300 for q in m.ANDAM})), "and0": parada(1912, fila(1000, {})), "and1": parada(1912, fila(1000, ao_livro)),
         "ilus": parada(1912, efeitos={"UVT0": {"SPWI105"}, "UVT4": set()})}
    for k, x in troca.items():
        if x is None:
            s.pop(k)
        else:
            s[k] = x
    return s


def linhas(s=None, log=LOG, ctx=CTX):
    return {x[0]: x for x in m.comparar(saves() if s is None else s, log, ctx)}


def regra(texto, s=None, log=LOG, ctx=CTX):
    x = linhas(s, log, ctx)
    return [z for k, z in x.items() if texto in k]


def test_tudo_como_o_livro():
    x = linhas()
    assert len(x) == 10 and all(z[2] is not None and z[3] for z in x.values()), [z for z in x.values() if not z[3]]


def test_silencio():
    com, sem = regra("silenciado")
    assert com[2].startswith("nao lancou") and sem[2].startswith("lancou")
    tudo = saves(voz1=parada(1923 - 18))  # as duas sairam: o silencio nao segurou a de voz
    assert [z[3] for z in regra("silenciado", tudo)] == [False, True]
    nada = saves(voz1=parada(1923))  # nenhuma saiu: nem a sem voz
    assert [z[3] for z in regra("silenciado", nada)] == [True, False]
    assert all(z[2] is None for z in regra("silenciado", saves(voz0=parada(1941))))  # controle sem dano: o lancar nao funcionou, nada se mede
    assert all(z[2] is None for z in regra("silenciado", saves(voz1=None)))
    tarde = saves(voz0=parada(1941 - 7), voz1=parada(1934 - 22))  # medido em 28/12: a segunda do controle saiu depois do save
    assert [z[3] for z in regra("silenciado", tarde)] == [True, True]
    assert all(z[2] is None for z in regra("silenciado", saves(voz0=parada(1941 - 7), voz1=parada(1934 - 11))))  # 7 e 11: nao se sabe de quem e o 11


def test_pergaminho():
    assert regra("pergaminho")[0][3] is True
    x = regra("pergaminho", ctx={**CTX, "pergaminhos": (40, 40)})[0]
    assert x[2] == "40 de 40 pergaminhos proibem ladrao" and x[3] is False
    assert regra("pergaminho", ctx={**CTX, "pergaminhos": (0, 0)})[0][2] is None

    def scrl(quem, magia=b"SPWI104", tipo=11):
        b = bytearray(0x72 + 48)
        b[:4] = b"ITM "
        struct.pack_into("<H", b, 0x1C, tipo)
        struct.pack_into("<I", b, 0x1E, quem)
        b[0x72 + 0x14:0x72 + 0x14 + len(magia)] = magia
        return bytes(b)
    itens = {"SCRL1": scrl(1 << 22), "SCRL2": scrl(0), "SCRL3": scrl(1 << 18), "SCRL4": scrl(0, b"SPPR101"), "SCRL5": scrl(0, tipo=2), "POTN1": scrl(1 << 22)}
    assert m.pergaminhos(itens) == (1, 2) and m.pergaminhos({}) == (0, 0)


def test_guerreiro_mago():
    xp, vida = regra("guerreiro/mago")
    assert xp[2] == "niveis (5, 5) (sem dividir seriam (6, 6))" and vida[2].startswith("ganhou 28")
    s = saves(multi=parada(1912, niveis={"UVT2": (6, 6)}, maximo={"UVT2": 8 + 70}))  # sem dividir: XP inteiro e vida somada
    xp, vida = regra("guerreiro/mago", s)
    assert xp[3] is False and vida[3] is False and vida[2].startswith("ganhou 70")
    assert all(z[2] is None for z in regra("guerreiro/mago", saves(multi=parada(1912, niveis={"UVT2": (1, 1)}, maximo={"UVT2": 8}))))  # nao subiu
    assert regra("guerreiro/mago", saves(multi=parada(1912, niveis={"UVT2": (5, 5)}, maximo={"UVT2": 8 + 19})))[1][2] is None  # dado sorteado: nem media nem soma


def test_carga_e_raca():
    x = regra("anda a metade") + regra("carregado")
    assert len(x) == 4 and all(z[3] for z in x)
    pesado = saves(and1=parada(1912, fila(1000, {"UVT4": 300, "UVT0": 200, "UVT1": 0, "UVT3": 300, "UVT2": 300})))  # no limite ja lento, acima parado, anao e halfling como humano
    assert [z[3] for z in regra("carregado", pesado) + regra("anda a metade", pesado)] == [False, False, False, False]
    torto = saves(cal1=parada(1912, fila(1000, {**{q: 300 for q in m.ANDAM}, "UVT3": 120})))  # um bateu num obstaculo na caminhada de controle
    assert all(z[2] is None for z in regra("carregado", torto) + regra("anda a metade", torto))
    assert all(z[2] is None for z in regra("carregado", saves(and1=None)))


def test_ilusao():
    assert regra("Inteligencia 19")[0][3]
    assert regra("Inteligencia 19", saves(ilus=parada(1912, efeitos={"UVT0": {"SPWI105"}, "UVT4": {"SPWI105"}})))[0][3] is False
    assert regra("Inteligencia 19", saves(ilus=parada(1912, efeitos={"UVT0": set(), "UVT4": set()})))[0][2] is None  # nem o controle ficou iludido
    so19 = regra("Inteligencia 19", saves(ilus=parada(1912, efeitos={"UVT0": set(), "UVT4": {"SPWI105"}})))[0]  # o controle nao pegou, mas o 19 pegou: responde
    assert so19[3] is False and "nao se sabe com 10" in so19[2]
    assert regra("Inteligencia 19", ctx={**CTX, "ilusao": None})[0][2] is None


def test_o_juiz_le_as_linhas(monkeypatch):
    monkeypatch.setitem(rf.MINIMO, "classe", 10)
    saida = lambda s: "\n".join(m.linha(*z) for z in m.comparar(s, LOG, CTX))  # noqa: E731
    assert rf.julgar(saida(saves()), "classe")[0] == 0
    assert rf.julgar(saida(saves(voz1=parada(1923 - 18))), "classe")[0] == 1
    assert rf.julgar(saida({}), "classe")[0] == 2 and rf.julgar("", "classe")[0] == 2


def test_leitura_vazia_e_sem_prova(tmp_path):
    assert m.main([str(tmp_path), str(tmp_path), "--so-comparar"]) == 2
    (tmp_path / "partida").mkdir()
    (tmp_path / "partida/jogo.log").write_text("")
    assert m.main([str(tmp_path), str(tmp_path), "--so-comparar"]) == 2


def itm(efeitos, tipo=11):
    """ITM minimo: uma habilidade com os efeitos [(opcode, recurso)]"""
    b = bytearray(0x72 + 0x38 + 48 * len(efeitos))
    b[:8] = b"ITM V1  "
    struct.pack_into("<H", b, 0x1C, tipo)
    struct.pack_into("<IHI", b, 0x64, 0x72, 1, 0x72 + 0x38)
    struct.pack_into("<HH", b, 0x72 + 0x1E, len(efeitos), 0)
    for i, (op, res) in enumerate(efeitos):
        z = 0x72 + 0x38 + 48 * i
        struct.pack_into("<H", b, z, op)
        b[z + 0x14:z + 0x1C] = res.encode().ljust(8, b"\0")
    return bytes(b)


def spl(escola, ops, tipo=1):
    b = bytearray(0x72 + 48 * len(ops))
    b[:8] = b"SPL V1  "
    struct.pack_into("<H", b, 0x1C, tipo)
    b[0x25] = escola
    struct.pack_into("<I", b, 0x6A, 0x72)
    for i, op in enumerate(ops):
        struct.pack_into("<H", b, 0x72 + 48 * i, op)
    return bytes(b)


def test_escolhas_na_copia():
    magias = {"SPWI101": spl(1, (0,)), "SPWI105": spl(5, (74, 142)), "SPWI106": spl(5, (24,)), "SPWI201": spl(5, (74,))}
    assert m.ilusao(magias) == ("SPWI105", "cegueira") and m.ilusao({"SPWI104": spl(5, (12,))}) is None
    assert struct.unpack_from("<I", m.peso(itm([]), 117), 0x4C)[0] == 117
    t = m.tabela("2DA V1.0\n0\n   TO_HIT DAMAGE WEIGHT_ALLOWANCE\n10 0 0 115\n18 1 2 200\n")
    assert t["10"]["WEIGHT_ALLOWANCE"] == "115" and m.nivel(CTX["xplevel"]["MAGE"], 20000) == 5 and m.nivel(CTX["xplevel"]["MAGE"], 19999) == 4


def test_fichas_de_prova():
    molde = bytearray(0x400)
    molde[:8] = b"CRE V1.0"
    struct.pack_into("<I", molde, 0x2B8, 0x300)
    f = m.ficha(2, bytes(molde))
    assert (f[0x273], tuple(f[0x234:0x236]), f[0x238], f[0x23A], struct.unpack_from("<I", f, 0x28)[0]) == (m.GM, (1, 1), 10, 10, 0x6100)
    assert m.ficha(4, bytes(molde))[0x23A] == 19 and tuple(m.ficha(3, bytes(molde))[0x234:0x236]) == (24, 0)


def test_com_prova_poe_e_tira(tmp_path):
    (tmp_path / "override").mkdir()
    antes = (m.v.criados, m.r.GANCHOS, m.mv.INI)
    with m.com_prova(tmp_path, {"UVRPERG.ITM": b"x"}):
        assert (tmp_path / "override/UVRPERG.ITM").exists() and m.r.GANCHOS is m.pc.GANCHOS and "Game Options/Maximum HP=1" in m.mv.INI and m.v.criados is not antes[0]
    assert not (tmp_path / "override/UVRPERG.ITM").exists() and (m.v.criados, m.r.GANCHOS, m.mv.INI) == antes


def test_lua_e_passos():
    x, ps = m.lua(40000, "SPWI105"), m.passos(40000, "SPWI105")
    assert [z.split(",")[0] for z in ps if z.startswith("saves:")] == [f"saves:{n}" for n in m.PARADAS]
    assert "foto:calibra" in ps and "foto:anda" in ps
    fases = [int(z) for z in re.findall(r"UVREF\.fase\.(\d+)", " ".join(ps))]
    assert fases == sorted(fases) and fases[-1] == len(m.fases(40000, "SPWI105"))
    tela = [z for z in x.splitlines() if "characterScreen" in z or "uvAnda()" in z]
    assert tela and not any(m.p.PRONTO in z for z in tela)
    ordem = [z.split(":")[0] for z in ps if z.startswith(("pula:UVREF.fase", "log:UVREF.fase"))]
    assert ordem.count("log") == sum(z.startswith(m.TELA) for _, z in m.fases(40000, "SPWI105")) + 1  # nenhum Escape com a tela de subida aberta
    assert "function uvAnda" in x and "function uvGasta" in x and "AddXPObject(\"UVT2\",40000)" in x
    assert "ForceSpellRES" not in m.lua(40000, None) and all(len(n) <= 8 for n in m.magias())
    assert x.index("UVRCALA") > x.index("uvLog('falou')") and x.index("UVRPESOL") > x.index("ANDA cal0")
