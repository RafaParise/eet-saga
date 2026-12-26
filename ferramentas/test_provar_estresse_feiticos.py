import struct
import subprocess

import provar_estresse_feiticos as e


def feitico(efs_por_hab, globais=1):
    n = len(efs_por_hab)
    oe = 0x72 + 40 * n
    b = bytearray(oe)
    b[:8] = b"SPL V1  "
    struct.pack_into("<IHIHH", b, 0x64, 0x72, n, oe, 0, globais)
    j, corpo = globais, b"".join(struct.pack("<H46x", 900 + g) for g in range(globais))
    for k, q in enumerate(efs_por_hab):
        struct.pack_into("<HH", b, 0x72 + 40 * k + 0x1E, q, j)
        corpo += b"".join(struct.pack("<H46x", 100 * (k + 1) + i) for i in range(q))
        j += q
    return bytes(b) + corpo


def ops(b, k):
    oh, _, oe = struct.unpack_from("<IHI", b, 0x64)
    n, j = struct.unpack_from("<HH", b, oh + 40 * k + 0x1E)
    return [struct.unpack_from("<H", b, oe + 48 * i)[0] for i in range(j, j + n)]


def test_marca_entra_em_toda_habilidade_e_nada_se_perde():
    b = e.marca(feitico([2, 0, 3]), 7)
    assert ops(b, 0) == [265, 265, 100, 101] and ops(b, 1) == [265, 265] and ops(b, 2) == [265, 265, 300, 301, 302]
    j, n = struct.unpack_from("<HH", b, 0x6E)
    oe = struct.unpack_from("<I", b, 0x6A)[0]
    assert (j, n, struct.unpack_from("<H", b, oe)[0]) == (0, 1, 900)
    assert (len(b) - oe) == 48 * (1 + 5 + 6) and b.count(b"UVF0007") == 3 and b.count(b"UVH0007") == 3


def pessoa(efeitos=(), estado=0, pos=(1, 1)):
    return {"efeitos": list(efeitos), "estado": estado, "vida": 10, "ea": 2, "pos": pos}


def retrato(hora, eu=None, outro=None):
    return {"hora": hora, "equipe": {"EU": eu or pessoa(), "UVT1": outro or pessoa()}, "gente": {}, "outros": {}}


def partida(**k):
    s = {"comeco": retrato(100), "lutou": retrato(300), "venceu": retrato(20000, outro=pessoa(pos=(9, 9))), "recarregou": retrato(20010, outro=pessoa(pos=(9, 9)))}
    return {**s, **k}


def test_partida_certa_nao_acusa_nada():
    assert e.conferir(partida(), {"A": [], "B": []}) == []


def test_acusa_feitico_que_nao_saiu_efeito_preso_estado_e_relogio():
    ruim = retrato(20000, eu=pessoa([(39, 0, 0, 0x1000, 5000 * 15, "SPWI116")], 0x80), outro=pessoa(pos=(9, 9)))
    t = "\n".join(e.conferir(partida(venceu=ruim), {"A": ["SPWI999"], "B": []}))
    assert "SPWI999" in t and "SPWI116 efeito 39 venceu e ficou em 1" in t and "estado 0x80" in t and "recarregou: a equipe" in t
    assert "o relogio andou" in "\n".join(e.conferir(partida(venceu=retrato(400)), {"A": [], "B": []}))


def test_efeito_que_ainda_vale_ou_e_permanente_nao_e_preso():
    s = retrato(100, eu=pessoa([(39, 0, 0, 0x1000, 9999 * 15, "A"), (78, 0, 0, 1, 0, "B"), (101, 0, 0, 9, 0, "")]))
    assert not e.presos(s) and e.para_sempre(s, retrato(1)) == {"B": {78}, "": {101}}


def test_janela_de_sequenciador_se_fecha_a_cada_meio_segundo_e_nao_come_as_ondas(tmp_path):
    """26/12: um da multidao lancou o Sequenciador, o jogo abriu a janela dele e o mundo ficou parado da onda 6 ate o fim"""
    fs = e.fases(3, 4)
    ondas = [i for i, (_, x) in enumerate(fs) if "uvOnda(" in x]
    assert all("uvFecha()" in x for _, x in fs)
    assert all(ms <= 500 for ms, _ in fs[ondas[0]:ondas[-1]])
    for a, b in zip(ondas, ondas[1:4]):
        assert sum(ms for ms, _ in fs[a:b]) == e.ONDA
    roda = tmp_path / "x.lua"
    roda.write_text("""
aberta, fechou, motor = true, 0, 'mago'
worldScreen, mageScreen = 'mundo', {CancelSequencingSpells = function() fechou = fechou + 1 end}
e = {SelectEngine = function(_, m) motor = m end}
function Infinity_IsMenuOnStack(n) return n == 'MAGE_CHOOSE_CONTINGENCY' and aberta end
function Infinity_PopMenu() aberta = false end
function uvLog(x) print(x) end
""" + e.LUA + "uvFecha() uvFecha() assert(fechou == 1 and motor == 'mundo' and not aberta)")
    r = subprocess.run(["luajit", str(roda)], capture_output=True, text=True)
    assert (r.returncode, r.stdout.strip()) == (0, "janela 1"), r.stderr


def test_sequenciador_e_contingencia_nao_vao_para_a_multidao():
    """26/12 03h23: lancado por quem nao e da equipe, CGameEffectSequencerStart abre a tela de magias sem ficha e o jogo aborta"""
    assert {"SPWI420", "SPWI710", "SPWI809", "SPWI617", "SPWI908", "OHPMYS6"} <= set(e.FORA)


def test_as_partes_cobrem_a_lista_uma_vez_e_guardam_o_numero_do_contador():
    ls = [(f"S{i}", 1, False) for i in range(11)]
    partes = [e.da_parte(ls, f"{k}/4") for k in (1, 2, 3, 4)]
    assert sorted(z for q in partes for z in q) == [(i, *z) for i, z in enumerate(ls)]
    assert "[0]={'s1',1,false,1},[1]={'s5',1,false,5}" in e.extra(partes[1], 45)


def test_partida_que_passou_do_limite_do_motor_nao_vira_defeito():
    linha = "INFO: In order to find this temporal ID, we had to search {} entries...  We found a temporal ID: 584\n"
    assert e.passou_do_limite(linha.format(2) + linha.format(1691)) == 0
    assert e.passou_do_limite(linha.format(2000) * 3) == 3


def test_a_equipe_nao_morre_por_dreno_nem_por_dano():
    """26/12: o protagonista morreu com 3018 de vida e a partida acabou na onda 4"""
    assert {216, 10, 15, 19, 44, 49, 97} <= set(e.IMUNE)
    b = e.permanente(e.VIDA_MINIMA, 1, 0)
    assert len(b) == 264 and struct.unpack_from("<IIIiII", b, 8) == (208, 1, 0, 1, 0, 9)
    assert struct.unpack_from("<IIIiII", e.imune(216), 8) == (101, 1, 0, 0, 216, 9)


def ficha(*efeitos, vida=100, estado=0):
    return {"efeitos": list(efeitos), "estado": estado, "vida": vida, "ea": 2, "pos": (0, 0)}


def test_recarga_so_e_defeito_quando_a_ficha_se_contradiz():
    tempo, conta, sempre = (142, 0, 1, 0x1000, 900, "SPWI1"), (333, 5, 1, 7, 0, "SPWI524B"), (174, 0, 0, 7, 0, "SPWI2")
    assert not e.outra_ficha(ficha(tempo, conta, sempre), ficha(sempre, vida=92))  # queimou e o fogo acabou
    assert e.outra_ficha(ficha(sempre), ficha())             # permanente que sumiu
    assert e.outra_ficha(ficha(), ficha(tempo))              # efeito que nao estava no save
    assert e.outra_ficha(ficha(), ficha(vida=92))            # vida que mudou sem nada queimando
    assert e.outra_ficha(ficha(), ficha(estado=8))
    # pesadelo 4/4, 26/12: 15 inimigos de pe batiam na equipe nos segundos depois da recarga
    assert not e.outra_ficha(ficha(), ficha(vida=92), luta=True)
    assert e.outra_ficha(ficha(), ficha(vida=108), luta=True)                    # pancada nao cura
    assert e.outra_ficha(ficha(sempre), ficha(vida=92), luta=True)               # nem tira efeito permanente


def test_so_inimigo_de_pe_desculpa_a_vida_que_caiu():
    eu = lambda v: {**pessoa(), "vida": v}  # noqa: E731
    s = partida(venceu=retrato(20000, eu=eu(100), outro=pessoa(pos=(9, 9))), recarregou=retrato(20010, eu=eu(92), outro=pessoa(pos=(9, 9))))
    acusa = lambda: any("nao e a mesma" in x for x in e.conferir(s, {"A": [], "B": []}))  # noqa: E731
    assert acusa()
    s["venceu"]["gente"]["UVB000"] = {**pessoa(estado=e.MORTO), "ea": 255}
    assert acusa()
    s["venceu"]["gente"]["UVB000"] = {**pessoa(), "ea": 255}
    assert not acusa()


def test_quem_esta_no_labirinto_nao_conta_vencido_mas_tem_de_voltar():
    """pesadelo 4/4, 26/12: a UVA009 entrou depois da luta e somava um 312 por rodada; 5 de 5 que estavam la no fim da luta voltaram"""
    preso = pessoa([(e.LABIRINTO, 0, 1, 1, 0, "SPPR750"), (312, 0, 1, 0x1000, 15, "")])
    s = partida()
    s["venceu"]["gente"]["UVA009"] = preso
    assert e.conferir(s, {"A": [], "B": []}) == []
    s["lutou"]["gente"]["UVA009"] = preso
    assert any("UVA009" in x and "Labirinto" in x for x in e.conferir(s, {"A": [], "B": []}))
    s["venceu"]["gente"]["UVA009"] = pessoa()
    assert e.conferir(s, {"A": [], "B": []}) == []


def test_encarcerado_fica_fora_do_tempo():
    vencido = (142, 0, 1, 0x1000, 15, "SPWI1")
    s = {"hora": 9000, "equipe": {}, "gente": {"UVA000": ficha(vencido, (e.ENCARCERADO, 0, 0, 1, 0, "SPWI910"))}}
    assert not e.presos(s)
    s["gente"]["UVA000"] = ficha(vencido)
    assert e.presos(s)


INTEIRA = "UVREF contado\nUVREF fim\n"


def test_resto_e_o_que_nao_saiu_de_algum_lado_em_partida_inteira():
    ls = [("AA", 1, True), ("BB", 1, True), ("CC", 1, True), ("DD", 1, True)]
    um, dois = "UVREF faltou A aa cc\nUVREF faltou B aa\n" + INTEIRA, "UVREF faltou B aa\n" + INTEIRA
    impar, par = {"AA", "CC"}, {"BB", "DD"}
    assert e.resto(ls, [(impar, um), (impar, dois), (par, INTEIRA)]) == [(0, *ls[0])]     # a CC saiu na segunda
    # quem caiu, congelou ou passou do limite do motor contou os feiticos mas nao prova que o jogo aguenta
    for ruim in ("UVREF contado\n", "we had to search 2000 entries\n" + INTEIRA):
        assert [z[1] for z in e.resto(ls, [(impar, INTEIRA), (par, ruim)])] == ["BB", "DD"]


def test_nunca_acertou_e_quem_ficou_sem_alvo_em_todas():
    ls = [("AA", 1, True), ("BB", 1, True)]
    assert e.sem_alvo_nunca(ls, [({"AA", "BB"}, "UVREF sem alvo aa bb\n" + INTEIRA), ({"BB"}, INTEIRA)]) == ["AA"]


def test_cada_dificuldade_so_ve_as_suas_partidas(tmp_path):
    """ate 26/12 o que saiu no Pesadelo valia para o normal, e 16 feiticos do lado B passaram por jogados"""
    ls = [("AA", 1, True), ("BB", 1, True)]
    for nome, txt in (("normal-1de2", INTEIRA), ("pesadelo-2de2", INTEIRA), ("normal-resto2", INTEIRA), ("normal-1de2-velha", INTEIRA)):
        (tmp_path / nome).mkdir()
        (tmp_path / nome / "jogo.log").write_text(txt)
    (tmp_path / "normal-resto2/lista.txt").write_text("BB")
    assert sorted(sorted(n) for n, _ in e.jogadas(tmp_path, "normal", ls)) == [["AA"], ["BB"]]
    assert [n for n, _ in e.jogadas(tmp_path, "pesadelo", ls)] == [{"BB"}]
    assert e.proximo_resto(tmp_path, "normal") == "normal-resto3" and e.proximo_resto(tmp_path, "pesadelo") == "pesadelo-resto"


def test_a_ordem_de_andar_espera_o_mundo_e_a_conversa_tem_resposta():
    assert any("uvAnda()" in x and "return end" in x for _, x in e.fases(3, 4))
    assert "UVANDOU" in e.LUA and list(e.CONVERSA.values()) == ["uvFala()"]


def test_quem_andou_se_ve_pela_posicao_no_save():
    """26/12: a pessoa parou a 6 pontos do destino, porque havia gente no ponto exato; a ordem nunca terminou e a prova a dava por presa"""
    assert e.conferir(partida(), {"A": [], "B": []}, andou=False) == []
    parada = {k: retrato(h, outro=pessoa(pos=(1, 1))) for k, h in (("venceu", 20000), ("recarregou", 20010))}
    for andou in (True, False):
        assert any("UVT1 nao andou" in x for x in e.conferir(partida(**parada), {"A": [], "B": []}, andou=andou))


def test_o_relogio_salta_uma_vez_so():
    """dois saltos seguidos prendem efeito vencido mesmo sem luta; quem prova isso e o provar_tempo_parado.py"""
    texto = "\n".join(x for _, x in e.fases(3, 2))
    assert texto.count("AdvanceTime(") == 1 and "AdvanceTime(9000)" in texto


def test_o_destino_de_quem_anda_e_o_centro_de_uma_casa_livre_da_multidao():
    """26/12: o destino (1140, 670) nao era o centro da casa; o jogo parava a pessoa em (1144, 666) e a ordem nunca terminou, em 14 de 14 partidas"""
    casas = [(x, y) for x in range(40, 120) for y in range(30, 90)]
    eu, multidao = (1112, 630), [e.pl.centro((x, y)) for x in range(60, 80) for y in range(56, 66)]
    ps = e.destinos(casas, multidao, eu)
    assert len(ps) == 4 and len(set(ps)) == 4
    for q in ps:
        assert q[0] % 16 == 8 and q[1] % 12 == 6
        assert min(e.pl.dist(q, z) for z in multidao) >= 60 and e.pl.dist(q, eu) >= 60
    assert min(e.pl.dist(a, b) for a in ps for b in ps if a != b) >= 100


def test_cada_tentativa_usa_outro_destino_e_diz_se_a_pessoa_ouviu():
    txt = e.extra([(0, "AA", 1, True)], 45, [(1144, 666), (1000, 600)])
    assert "uvPontos = {'1144.666','1000.600'}" in txt and "{x}" not in txt
    assert "UVOUVIU" in e.LUA and "#uvPontos" in e.LUA


def test_a_ordem_de_andar_troca_de_ponto_e_acaba_quando_ela_chega(tmp_path):
    roda = tmp_path / "x.lua"
    roda.write_text("""
uvN, uvQ, vezes, chega = 5, 0, {}, false
function Infinity_GetClockTicks() return 0 end
function uvLe(n) return n == 'UVANDOU' and (chega and 1 or 0) or #vezes end
function uvA(x) local q = x:match('MoveToPoint%(%[(.-)%]') if q then vezes[#vezes + 1] = q end end
function uvLog(x) print(x) end
""" + e.extra([], 45, [(8, 6), (24, 18)]) + "uvLog = print while uvAnda() do end print(table.concat(vezes, ' ')) uvAndando, chega = 3, true assert(not uvAnda())")
    r = subprocess.run(["luajit", str(roda)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    assert r.stdout.split("\n")[:3] == ["nao andou, ouviu 7", "8.6 24.18 8.6 24.18 8.6 24.18 8.6", "andou em 3"]
