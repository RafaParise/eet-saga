import struct
import re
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


def test_golpe_dado_depois_da_recarga_nao_e_defeito_dela():
    """normal 1/4, 27/12: a Deva inimiga atordoou UVT2 e UVT3 nos 10 s depois da recarga. O que ja estava na ficha volta com a MESMA hora de vencer; golpe novo tem outra"""
    velho, golpe = (45, 0, 0, 0x1000, 900, "DEVA"), (45, 0, 0, 0x1000, 990, "DEVA")
    assert not e.outra_ficha(ficha(), ficha(golpe, golpe, vida=92), luta=True)
    assert not e.outra_ficha(ficha(velho), ficha(velho, golpe, vida=92), luta=True)
    assert e.outra_ficha(ficha(), ficha(golpe))                                          # sem luta, de onde veio?
    assert e.outra_ficha(ficha(velho), ficha(velho, velho), luta=True)                   # a recarga dobrou o efeito
    assert e.outra_ficha(ficha(), ficha((45, 0, 0, 1, 0, "DEVA")), luta=True)            # surgiu sem hora de acabar


def test_som_do_fim_do_feitico_que_tocou_nao_e_permanente_que_sumiu():
    """normal 3/4, 28/12: gravou em 11324 s, releu em 11332; o SPPR203E venceu em 11328,8 e o som dele (174, "permanente depois da hora") tocou e saiu da ficha"""
    som = (174, 0, 0, 7, 11328 * 15 + 12, "SPPR203E")
    assert not e.outra_ficha(ficha(som), ficha(), janela=(11324, 11332))
    assert e.outra_ficha(ficha(som), ficha(), janela=(11324, 11327))                           # sumiu antes da hora
    assert e.outra_ficha(ficha(som), ficha(), janela=(11330, 11340))                           # a hora ja tinha passado quando gravou
    assert e.outra_ficha(ficha((45, 0, 0, 7, som[4], "X")), ficha(), janela=(11324, 11332))    # outro efeito teria de ficar para sempre
    assert e.outra_ficha(ficha(som, som), ficha(som, som, som), janela=(11324, 11332))         # a recarga dobrou
    s = partida(venceu=retrato(20000, eu={**pessoa(), "efeitos": [(174, 0, 0, 7, 20005 * 15, "S")]}), recarregou=retrato(20010))
    assert not any("nao e a mesma" in x for x in e.conferir(s, {"A": [], "B": []}))


def test_som_do_feitico_dissipado_sai_com_ele():
    """guerra g9, 30/12: um inquisidor inimigo dissipou a equipe nos 6 s entre a recarga e o save; os efeitos sairam todos e o som do fim (174, modo 7) junto"""
    efeito, som, outro = (0, 2, 0, 0x1000, 40000, "SPWI312"), (174, 0, 0, 7, 40000, "SPWI312"), (0, 2, 0, 0x1000, 40000, "SPPR101")
    assert not e.outra_ficha(ficha(efeito, som, outro), ficha(outro), luta=True)
    fica = (206, -1, 0, 0x1000, 90000, "SPWI312")                                               # a trava dele, que nao se dissipa e vence noutra hora
    assert not e.outra_ficha(ficha(efeito, som, fica), ficha(fica), luta=True)
    assert e.outra_ficha(ficha(efeito, som, som), ficha(), luta=True) is False                 # duas vezes lancado, dois sons
    assert e.outra_ficha(ficha(efeito, som), ficha(), luta=False)                               # sem inimigo, quem dissipou?
    assert e.outra_ficha(ficha(efeito, efeito, som), ficha(efeito), luta=True)                  # o feitico ficou, o som tinha de ficar
    assert e.outra_ficha(ficha(som), ficha(), luta=True)                                       # som sozinho nao se dissipa
    assert e.outra_ficha(ficha(efeito, (45, 0, 0, 7, 40000, "SPWI312")), ficha(), luta=True)    # outro efeito nesse modo fica para sempre


def test_som_marcado_pelo_golpe_novo_vem_com_ele():
    """normal-resto, 28/12: um SPIN839 confundiu UVT2 depois da recarga; o golpe era perdoado, o som marcado para o fim dele (174, modo 7) nao"""
    golpe, som = (128, 0, 0, 0x1000, 170610, "SPIN839"), (174, 0, 0, 7, 170610, "SPIN839")
    assert not e.outra_ficha(ficha(), ficha(golpe, som), luta=True)
    assert e.outra_ficha(ficha(), ficha(golpe, som))                                           # sem luta, de onde veio?
    assert e.outra_ficha(ficha(), ficha(som), luta=True)                                       # som sem golpe
    assert e.outra_ficha(ficha(), ficha(golpe, (*som[:4], 170900, som[5])), luta=True)         # som de outra hora
    assert e.outra_ficha(ficha(), ficha(golpe, (45, 0, 0, 7, 170610, "SPIN839")), luta=True)   # outro efeito nesse modo fica para sempre
    assert e.outra_ficha(ficha(golpe, som), ficha(golpe, som, som), luta=True)                 # a recarga dobrou


def test_feitico_marcado_para_o_fim_de_outro_dispara_e_sai():
    """guerra g8, 30/12: gravou em 2369 s, releu em 2378; a SPWI505 venceu em 2373,6 e o 326 dela (lanca dw#blhda, a limpeza) disparou e saiu da ficha"""
    for op in (326, 146, 172, 12):
        fim = (op, 0, 43, 7, 35604, "SPWI505")
        assert not e.outra_ficha(ficha(fim), ficha(), janela=(2369, 2378))
        assert e.outra_ficha(ficha(fim), ficha(), janela=(2360, 2369))                             # sumiu antes da hora
        assert e.outra_ficha(ficha(fim), ficha(fim, fim), janela=(2369, 2378))                     # a recarga dobrou
        assert e.outra_ficha(ficha((*fim[:3], 1, 0, "SPWI505")), ficha(), janela=(2369, 2378))     # permanente nao tem hora
    golpe = (142, 0, 41, 0x1000, 36486, "SPWI312")
    assert not e.outra_ficha(ficha(), ficha(golpe, (326, 0, 0, 7, 36486, "SPWI312")), luta=True)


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


def test_labirinto_que_o_combate_segura_se_cobra_depois_da_luta():
    """normal-resto, 28/12: UVA004 e UVA024. O motor (CGameEffectFreedom::ApplyEffect) so solta do Labirinto de tempo fixo quando o combate da area para: ate la poe outro 213 e marca outro 212 para dali a 4 s"""
    hora = partida()["venceu"]["hora"]
    preso = lambda solta: pessoa([(e.LABIRINTO, 0, 1, 1, 15, "SPPR750B"), *([(e.LIBERDADE, 0, 1, 7, solta, "")] if solta else [])])  # noqa: E731
    acusa = lambda s: any("UVA009" in x and "Labirinto" in x for x in e.conferir(s, {"A": [], "B": []}))  # noqa: E731
    s = partida()
    s["lutou"]["gente"]["UVA009"], s["venceu"]["gente"]["UVA009"] = preso(15), preso((hora + 3) * e.BATIDAS)
    assert acusa(s)                                                          # sem inimigo de pe, tinha de ter saido
    s["venceu"]["gente"]["UVB000"] = {**pessoa(), "ea": 255}
    assert not acusa(s)
    s["venceu"]["gente"]["UVA009"] = preso(None)
    assert acusa(s)                                                          # ninguem vai soltar
    s["venceu"]["gente"]["UVA009"] = preso((hora - 9) * e.BATIDAS)
    assert acusa(s)                                                          # a soltura ja passou e nao soltou


def test_em_paz_so_prova_com_a_equipe_viva_e_o_combate_parado():
    def foto(hora, preso=False, vida=10, x=0, estado=0):
        s = retrato(hora, eu=pessoa(pos=(x, 0)), outro={**pessoa(pos=(x, 0), estado=estado), "vida": vida})
        s["gente"]["UVA004"] = pessoa([(e.LABIRINTO, 0, 1, 1, 15, "SPPR750B")] if preso else [])
        return s
    antes, anda = foto(100, True), [foto(170, x=90), foto(185, x=90)]
    assert e.em_paz(antes, [foto(130, True), foto(147), *anda])[0] == 0
    assert e.em_paz(antes, [foto(130), foto(147, True), *anda])[0] == 1                      # vale a segunda gravacao
    assert "nao andou: EU UVT1" in e.em_paz(antes, [foto(130), foto(147), *[foto(170)] * 2])[1]
    assert e.em_paz(antes, [foto(130), foto(147, vida=8), *anda])[0] == 2                    # ainda batiam na equipe
    assert e.em_paz(antes, [foto(130), foto(147), foto(170, x=90)])[0] == 2
    # 28/12: a equipe morreu, o jogo acabou e as duas gravacoes sairam na mesma hora
    assert e.em_paz(antes, [foto(130, vida=65519), foto(147, vida=65519), *anda])[0] == 2
    assert e.em_paz(antes, [foto(130), foto(147, estado=e.MORTO), *anda])[0] == 2
    assert e.em_paz(antes, [foto(130, True), foto(130, True), *anda])[0] == 2


def test_paz_espera_o_encanto_e_poupa_quem_esta_no_labirinto():
    s = retrato(100, eu=pessoa([(5, 0, 1003, 0x1000, 161 * 15, "SPWI936")]))
    s["gente"] = {"UVB003": {**pessoa([(e.LABIRINTO, 0, 1, 1, 15, "X")]), "ea": 255}, "UVA004": pessoa([(e.LABIRINTO, 0, 1, 1, 15, "X")]),
                  "UVA005": pessoa(), "UVA006": pessoa([(5, 0, 0, 0x1000, 900 * 15, "X")]), "UVA007": pessoa(estado=e.MORTO)}
    fs = e.paz(s)
    lua = " ".join(x for _, x in fs)
    assert (66000, "") in fs                                                 # 61 s de encanto e 5 de folga, antes de matar
    assert "Player1" in lua and "UVB002" in lua and "UVA005" in lua
    assert not any(q in lua for q in ("UVB003", "UVA004", "UVA006", "UVA007"))


def test_troca_com_quem_esta_longe_do_beco():
    antes = {"EU": pessoa(pos=(1056, 492)), "UVT1": pessoa(pos=(1040, 540)), "UVT2": pessoa(pos=(1112, 702)), "UVT3": pessoa(pos=(1033, 772))}
    assert e.pares(antes, ["EU"]) == [((1033, 772), (1056, 492))]


def test_soltar_repete_quem_o_andar_nao_aprovou():
    assert e.nao_andou("normal-1de4: a equipe inteira andou\nnormal-resto: SEM PROVA, nao sairam do lugar e a troca nao foi jogada: EU\n"
                       "pesadelo-3de4: nao sairam do lugar, nem noutro lugar: EU\nsaida 2 as 19:53:57\n") == {"normal-resto", "pesadelo-3de4"}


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


def test_rejulgar_o_resto_le_o_ultimo_jogado_e_nao_abre_outro(tmp_path, capsys):
    """28/12: `--resto --so-comparar` abria uma rodada vazia e saia 0 sem julgar nada"""
    copia = tmp_path / "copia"  # desarmada: sem lista.json
    pede = ["provar", str(copia), str(tmp_path), "--resto", "--so-comparar"]
    assert e.main(pede) == 2 and "nenhum resto" in capsys.readouterr().out
    for n in ("normal-resto", "normal-resto2", "normal-resto10", "pesadelo-resto11"):
        (tmp_path / n).mkdir()
        (tmp_path / n / "lista.txt").write_text(f"X {n}")
        (tmp_path / n / "jogo.log").write_text("")
    assert e.ultimo_resto(tmp_path, "normal") == ("normal-resto10", ["X", "normal-resto10"])
    assert e.main(pede) == 2 and "a partida nao chegou em 'comeco'" in capsys.readouterr().out
    assert not (tmp_path / "normal-resto11").exists()


def test_a_conversa_tem_resposta_e_a_luta_nao_espera_ordem_de_andar():
    assert not any("MoveToPoint" in x for _, x in e.fases(3, 4)) and list(e.CONVERSA.values()) == ["uvFala()"]


def test_a_equipe_inteira_recebe_a_ordem_cada_um_para_um_ponto():
    """26/12: com uma pessoa so, o protagonista parado na boca de um beco a prendia, e o jogo levava a culpa"""
    fs = [x for _, x in e.ordens([(8, 6), (24, 18), (40, 30)], ["EU", "UVT0"], 3) if "MoveToPoint" in x]
    assert len(fs) == 3 and all("Player1" in x and '"UVT0"' in x for x in fs)
    assert [re.findall(r"MoveToPoint\(\[(.+?)\]", x) for x in fs] == [["8.6", "24.18"], ["24.18", "40.30"], ["40.30", "8.6"]]


def test_quem_andou_se_ve_pela_posicao_no_save():
    a = {"EU": {"pos": (1040, 540)}, "UVT2": {"pos": (1040, 516)}, "UVT3": {"pos": (1080, 660)}}
    assert e.parados(a, [{"EU": {"pos": (1200, 540)}, "UVT2": {"pos": (1042, 522)}}]) == ["UVT2", "UVT3"]
    assert e.parados(a, [{q: {"pos": (984, 784)} for q in a}]) == []


def test_quem_andou_e_voltou_andou_e_quem_se_mexeu_no_canto_nao():
    """27/12: o protagonista de normal-2de4 estava na reta entre dois destinos, a 8 do comeco, e reprovou; em pesadelo-4de4 tres presos no canto se mexeram de 20 a 40 e passaram"""
    assert e.parados({"EU": {"pos": (856, 942)}}, [{"EU": {"pos": (856, 1014)}}, {"EU": {"pos": (864, 941)}}]) == []
    antes = {"EU": {"pos": (1040, 516)}, "UVT0": {"pos": (1040, 540)}, "UVT3": {"pos": (1056, 492)}}
    assert e.parados(antes, [{"EU": {"pos": (1080, 522)}, "UVT0": {"pos": (1048, 522)}, "UVT3": {"pos": (1080, 498)}}]) == ["EU", "UVT0", "UVT3"]


def test_cada_ordem_de_andar_e_gravada_antes_da_seguinte():
    fs = [x for _, x in e.ordens([(8, 6), (24, 18)], ["EU"], 3)]
    assert ["M" if "MoveToPoint" in x else "S" for x in fs if "MoveToPoint" in x or "SaveGame" in x] == list("MSMSMS")


def test_o_parado_troca_de_lugar_com_quem_andou(tmp_path):
    import struct
    g = bytearray(0x40 + 352 * 3)
    struct.pack_into("<II", g, 0x20, 0x40, 3)
    for i, (vaga, pos) in enumerate(((0, (10, 20)), (1, (30, 40)), (2, (50, 60)))):
        struct.pack_into("<H", g, 0x40 + 352 * i + 2, vaga)
        struct.pack_into("<HH", g, 0x40 + 352 * i + 0x20, *pos)
    (tmp_path / "BALDUR.gam").write_bytes(g)
    e.trocar(tmp_path, [((10, 20), (50, 60))])
    n = (tmp_path / "BALDUR.gam").read_bytes()
    assert [struct.unpack_from("<HH", n, 0x40 + 352 * i + 0x20) for i in range(3)] == [(50, 60), (30, 40), (10, 20)]
    assert len(n) == len(g) and sum(x != y for x, y in zip(n, g)) == 4


def test_pares_da_troca_e_veredito():
    antes = {q: {"pos": (n, n)} for n, q in enumerate(("EU", "UVT0", "UVT1", "UVT2"))}
    assert e.pares(antes, ["UVT0"]) == [((3, 3), (1, 1))]  # o mais distante
    assert e.pares(antes, ["UVT0", "UVT1", "UVT2"]) is None  # nao ha com quem trocar todos
    assert e.veredito(["UVT0"], ["EU"])[0] == 0  # o parado mudou com o lugar
    assert e.veredito(["UVT0"], [])[0] == 0
    assert e.veredito(["UVT0"], ["EU", "UVT0"])[0] == 1  # parado nos dois lugares: e dele
    assert e.veredito(["UVT0"], None)[0] == 2


def test_andar_so_usa_partida_inteira(tmp_path, monkeypatch):
    monkeypatch.setattr(e, "Leitor", lambda c: type("L", (), {"ler": lambda *a: b""})())
    monkeypatch.setattr(e.pl, "ler_busca", lambda b: [])
    (tmp_path / "normal-1de8").mkdir()
    (tmp_path / "normal-1de8/jogo.log").write_text("UVREF contado\n")
    assert e.andar(tmp_path, tmp_path) == 2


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


def test_flecha_acida_que_chegou_depois_da_recarga_marca_um_dano_por_rodada():
    """guerra da zero, 02/01/2027: a SPWI211 acertou UVT3 entre a recarga e o save; cada dano dela (12, modo 7) espera a sua hora, e so o ultimo vence com o icone"""
    icone, danos = (142, 0, 102, 0x1000, 36952, "SPWI211"), [(12, 0, 65536, 7, h, "SPWI211") for h in (36772, 36862, 36952)]
    assert not e.outra_ficha(ficha(), ficha(icone, *danos), luta=True)
    assert e.outra_ficha(ficha(), ficha(icone, *danos))                                          # sem luta, de onde veio?
    assert e.outra_ficha(ficha(), ficha(*danos), luta=True)                                      # dano marcado sem o feitico dele
    assert e.outra_ficha(ficha(icone, *danos), ficha(icone, *danos, danos[0]), luta=True)        # ja estava la: a recarga dobrou
    assert e.outra_ficha(ficha(), ficha(icone, (45, 0, 0, 7, 36772, "SPWI211")), luta=True)      # so o dano


def test_barreira_de_tempo_1_entra_e_sai_da_ficha_sem_ser_defeito():
    """guerra da zero, 02/01/2027: a UVCL11M deixou o 318 dela no EU; provar_barreira_gravada.py mostrou que o motor refaz a pergunta a cada magia"""
    for op in (318, 324):
        b = (op, 5, 242, 1, 0, "UVCL11M")
        assert not e.outra_ficha(ficha(), ficha(b), luta=True) and not e.outra_ficha(ficha(b), ficha(), luta=True)
        assert e.outra_ficha(ficha(), ficha(b))                                                  # fora da luta ninguem lancou nada
    assert e.outra_ficha(ficha(), ficha((206, 0, 0, 1, 0, "UVCL11M")), luta=True)                # a imunidade sem pergunta e outra coisa
