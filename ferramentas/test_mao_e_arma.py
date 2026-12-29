"""Boneco inventado: nenhum arquivo do jogo aqui."""
import pytest

np = pytest.importorskip("numpy")  # o notebook não tem; no PC roda

import mao_e_arma as m  # noqa: E402

PELE, ROUPA, ACO = 45, 60, 100


def quadro(*blocos, pe=(30, 50), tam=(60, 60)):
    """blocos (x, y, largura, altura, cor) em volta do pé"""
    t = np.zeros(tam, np.uint8)
    for x, y, w, h, cor in blocos:
        t[y + pe[1]:y + pe[1] + h, x + pe[0]:x + pe[0] + w] = cor
    return t, *pe


ELMO = quadro((-4, -40, 8, 8, ACO))
CORPO = quadro((-4, -40, 8, 8, PELE), (-4, -32, 8, 30, ROUPA), (8, -24, 3, 3, PELE))  # rosto, tronco e a mão à direita


def justo(q):
    """o quadro sem sobra em volta, como no jogo"""
    t, cx, cy = q
    y, x = np.nonzero(t)
    return t[y.min():y.max() + 1, x.min():x.max() + 1], cx - x.min(), cy - y.min()


ARMA = justo(quadro((10, -34, 2, 12, ACO)))


def bam(*qs):
    return list(qs), [list(range(len(qs)))]


def jogo(**mais):
    b = {"CHMB1A1": bam(CORPO, CORPO), "WQLS1A1": bam(ARMA, ARMA), "WQLH0A1": bam(ELMO, ELMO), **mais}
    return b.get


def test_o_cabo_e_a_mao_e_nao_o_rosto():
    c = m.cabo(ARMA, CORPO, ELMO)
    assert 8 <= c[0] <= 11 and -25 <= c[1] <= -21


def test_arma_no_rosto_nao_da_cabo():
    assert m.cabo(quadro((-3, -39, 3, 3, ACO)), CORPO, ELMO) is None


def test_corpo_de_referencia_da_zero():
    (t, quem, mov, arma, r), = m.Medidor(jogo(), {}).corpo("CHMB1", "WQL")
    assert (t, quem, mov, arma) == ("MÃO", "CHMB1", "A1", "S1")
    assert r["acima"] == 0 and r["pior"] <= m.TOQUE and r["quadros"] == 2


@pytest.mark.parametrize("dx,acusa", [(0, False), (1, False), (9, True)])
def test_mao_fora_do_lugar_acusa(dx, acusa):
    outro = quadro((-4, -40, 8, 8, PELE), (-4, -32, 8, 30, ROUPA), (8 + dx, -24, 3, 3, PELE))
    linha, = m.Medidor(jogo(CXXB1A1=bam(outro, outro)), {}).corpo("CXXB1", "WQL")
    assert m.reprova(linha, 10) is acusa


def test_raca_nova_se_mede_na_escala_dela():
    metade = quadro((-2, -20, 4, 4, PELE), (-2, -16, 4, 15, ROUPA), (4, -12, 2, 2, PELE))
    bams = jogo(ZZMB1A1=bam(metade, metade), WZLS1A1=bam(ARMA, ARMA))
    assert m.Medidor(bams, {"WZL": ("WQL", .5, .5)}).corpo("ZZMB1", "WZL")[0][4]["acima"] == 0
    assert m.Medidor(bams, {}).corpo("ZZMB1", "WQL")[0][4]["acima"] == 2  # sem a escala, a mesma mão reprova


def test_luva_no_lugar_da_mao_passa():
    luva = quadro((-4, -40, 8, 8, PELE), (-4, -32, 8, 30, ROUPA), (8, -24, 3, 3, ROUPA))
    linha, = m.Medidor(jogo(CHMB4A1=bam(luva, luva)), {}).corpo("CHMB4", "WQL")
    assert linha[4]["acima"] == 0


def test_sombra_nao_e_corpo():
    so_sombra = quadro((-4, -40, 8, 8, PELE), (8, -24, 3, 3, 2))
    linha, = m.Medidor(jogo(CXXB1A1=bam(so_sombra, so_sombra)), {}).corpo("CXXB1", "WQL")
    assert linha[4]["acima"] == 2


def test_quadro_a_menos_aparece():
    linha, = m.Medidor(jogo(CXXB1A1=bam(CORPO, CORPO, CORPO)), {}).corpo("CXXB1", "WQL")
    assert linha[4]["sem par"] == 1 and linha[4]["quadros"] == 2


@pytest.mark.parametrize("dy,acusa", [(0, False), (-1, False), (-6, True)])
def test_arma_da_raca_fora_do_lugar(dy, acusa):
    nova = justo(quadro((20, -68 + dy, 4, 24, ACO), pe=(40, 90), tam=(100, 100)))
    med = m.Medidor(jogo(WZLS1A1=bam(nova, nova)), {"WZL": ("WQL", 2.0, 2.0)})
    linha, = med.arma("WZL", "S1")
    assert m.reprova(linha, 10) is acusa


def test_arma_que_falta_reprova():
    linha, = m.Medidor(jogo(), {"WZL": ("WQL", 2.0, 2.0)}).arma("WZL", "S1")
    assert m.reprova(linha, 10) and "falta o arquivo" in m.relatorio([linha], [linha], [], 3, 10)


def test_motivo_tira_da_lista_e_fica_escrito():
    linha, = m.Medidor(jogo(), {"WZL": ("WQL", 2.0, 2.0)}).arma("WZL", "S1")
    aberto, com = m.separa([linha], {"ARMA WZL * S1": "de propósito"}, 10)
    assert not aberto and com[0][5] == "de propósito"


def test_tarefas_so_corpo_novo_sem_repetir():
    cs = [("6000", "novo", "WQL", "WQL", "WQL", ["CHMB1", "CHMB2"]), ("6100", "novo", "WQL", "WQL", "WQL", ["CHMB1"]), ("5000", "velho", "WPL", "WPL", "WPL", ["QHMF1"])]
    assert m.tarefas(cs, {"S1"}, {"WZL": 0}) == [("corpo", "CHMB1", "WQL"), ("corpo", "CHMB2", "WQL"), ("arma", "WZL", "S1")]


def test_cabecalho_do_bam_basta_para_o_canto():
    import struct
    import zlib
    cru = b"BAM V1  " + struct.pack("<HBB3I", 2, 1, 0, 24, 0, 24 + 24 + 4) + struct.pack("<HHhhI", 4, 24, -10, 34, 0) + struct.pack("<HHhhI", 1, 1, 0, 0, 0) + struct.pack("<HH", 3, 0) + struct.pack("<3H", 0, 1, 0)
    certo = [(10, -34, 14, -10), (0, 0, 1, 1)], [[0, 1, 0]]
    assert m.molduras(cru) == certo
    assert m.molduras(b"BAMCV1  " + struct.pack("<I", len(cru)) + zlib.compress(cru)) == certo
    with pytest.raises(ValueError):
        m.molduras(b"BAM V2  ")


def test_origem_sem_desenho_nao_conta():
    assert m.saiu((0, 0, 9, 9), (0, 0, 1, 1), 1, 1) is None


LINHA = ("MÃO", "CXXB1", "A1", "S1", {"quadros": 9, "acima": 9, "metade": 9.0, "pior": 9.0, "sem par": 0, "conjunto": "WQL"})


def test_igual_em_todos_os_jogos_e_de_fabrica():
    f = {"CXXB1A1": "a", "WQLS1A1": "b"}.get
    motivos, outros = m.de_fabrica([LINHA], f, {"BG1": f, "BG2": f, "IWD": {}.get})
    assert "BG1, BG2" in motivos["MÃO CXXB1 A1 S1"] and "IWD" not in motivos["MÃO CXXB1 A1 S1"] and not outros


def test_outro_desenho_num_jogo_segue_acusado():
    f, g = {"CXXB1A1": "a", "WQLS1A1": "b"}.get, {"CXXB1A1": "inteiro", "WQLS1A1": "b"}.get
    motivos, outros = m.de_fabrica([LINHA], f, {"BG1": g, "BG2": f})
    assert not motivos and outros == {LINHA[:4]: ["BG1"]}
    assert "outro desenho em BG1" in m.relatorio([LINHA], [LINHA], [], 3, 10, outros)


def test_corpo_que_so_existe_no_mod_nao_ganha_motivo():
    f = {"CXXB1A1": "a", "WQLS1A1": "b"}.get
    assert m.de_fabrica([LINHA], f, {"BG2": {}.get}) == ({}, {})


def test_arma_trocada_nao_e_de_fabrica():
    f, g = {"CXXB1A1": "a", "WQLS1A1": "nova"}.get, {"CXXB1A1": "a", "WQLS1A1": "b"}.get
    assert m.de_fabrica([LINHA], f, {"BG2": g}) == ({}, {})


def test_malho_se_mede_pela_haste_sobre_a_alabarda_do_mesmo_corpo():
    """29/12: o canto muda de proposito (cabeca nova, cabo curto); haste fora do lugar continua acusada"""
    def arma(x, *mais):
        return justo(quadro((x, -34, 2, 12, 55), *mais))
    alabarda, cabeca = arma(10, (8, -44, 6, 10, ACO)), (2, -40, 14, 8, 66)
    b = {"WZLHBA2": bam(alabarda), "WZLVCA2": bam(arma(10, cabeca)), "WQLVCA2": bam(arma(20, cabeca))}
    racas = {"WZL": ("WQL", .5, .5)}

    def acima(malho, **troca):
        return [(x[2], x[4]["acima"]) for x in m.Medidor({**b, **troca}.get, racas, malho=malho).arma("WZL", "VC")]
    assert acima("VC") == [("A2", 0)] and acima(None) == [("A2", 1)]  # pelo canto, o mesmo malho reprovava
    assert acima("VC", WZLVCA2=bam(arma(15, cabeca))) == [("A2", 1)]
    assert acima("VC", WZLVCA2=None) == [("A2", 0)] and m.Medidor({**b, "WZLVCA2": None}.get, racas, malho="VC").arma("WZL", "VC")[0][4]["sem par"] == -1
