"""estados_certos.py (P391, componente 2790): o estado volta com o tempo do efeito, a marca de imune passa para antes da barreira, e o que nao tem par reprova"""
import json
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import estados_certos as e  # noqa: E402

NUM = {"BUFF": 66, "PROT": 193, "CHARM_IMMUNITY": 119, "CHARM_IMMUNITY_SEEN": 155}


def ef(op, p1=0, p2=0, dur=0, esp=0, alvo=2, save=0, rec=""):
    return struct.pack("<HBBiiBBIBB8siiIiI", op, alvo, 0, p1, p2, 0, 1, dur, 100, 0, rec.encode().ljust(8, b"\0"), 0, 0, save, 0, esp)


def test_o_estado_volta_com_o_tempo_do_efeito_e_uma_vez_so():
    regra = {"op": 200, "estados": ["BUFF", "PROT"]}
    efs = [ef(140), ef(200, 12, 1, 252, alvo=1), ef(200, 12, 2, 252, alvo=1), ef(215)]
    novo = e.volta(efs, regra, NUM)
    assert [e.poe(x) for x in novo] == [None, None, 66, 193, None, None]
    assert struct.unpack_from("<I", novo[2], 14)[0] == 252 and novo[2][2] == 1 and novo[2][20:28] == bytes(8)
    assert e.volta(novo, regra, NUM) == novo
    assert e.volta([ef(140)], regra, NUM) == [ef(140)]  # sem o efeito que faz o servico, nada
    assert e.volta([ef(200, dur=9), ef(328, 0, 66, 9, 1)], regra, NUM).__len__() == 3  # so o que falta
    assert struct.unpack_from("<I", e.volta([ef(17, 9)], {"op": 17, "estados": ["BUFF"], "duracao": 12}, NUM)[1], 14)[0] == 12


def test_a_marca_vem_antes_da_barreira_sem_salvaguarda():
    barra, outra, encanta, marca = ef(324, 119, 110, rec="SPWI104"), ef(324, 1, 113, rec="SPWI104"), ef(5, save=1), ef(328, 1, 155, 144, 1, save=1)
    novo = e.marca_antes([ef(146), barra, outra, encanta, marca], {119: 155}, {76, 110})
    assert [e.op(x) for x in novo] == [146, 328, 324, 324, 5] and e.poe(novo[1]) == 155
    assert struct.unpack_from("<I", novo[1], 36)[0] == 0 and novo[1][13] == 0 and struct.unpack_from("<I", novo[1], 14)[0] == 144
    assert e.marca_antes(novo, {119: 155}, {76, 110}) == novo
    assert e.marca_antes([outra, encanta, marca], {119: 155}, {76, 110}) == [outra, encanta, marca]  # sem barreira, a ordem do SCS serve
    assert e.op(e.marca_antes([ef(324, 119, 76)], {119: 155}, {76, 110})[0]) == 328  # as duas linhas da SPLPROT que perguntam o mesmo


def test_marca_no_comeco_so_em_quem_e_alvo():
    efs = [ef(142, alvo=1), ef(12, 5)]
    assert [e.poe(x) for x in e.marca_no_comeco(efs, 158)] == [None, 158, None]
    assert e.marca_no_comeco([ef(142, alvo=1)], 158) == [ef(142, alvo=1)]


def test_sem_par_so_passa_com_motivo():
    fica = {"ninguem poe": {"BUFF": "x"}, "ninguem pergunta": {}}
    assert e.sem_par({193: {"a.spl"}}, {66: {"b.bcs"}}, NUM, fica) == ["PROT (193): poem 1 (a.spl) e ninguem pergunta"]
    assert len(e.sem_par({}, {193: {"b.bcs"}}, NUM, fica)) == 1


OUTRO, NOME = b'0 0 0 0 0 0 0 1 18 0 0 0 ""OB', b'0 0 0 0 0 0 0 0 0 0 0 0 "Edwin"OB'


def bloco(alvo, magia=2604, texto=b"", escolhe=True):
    se = e.gatilho(16610, 190, 1, alvo=alvo) if escolhe else e.gatilho(16419, 0)
    return b'SC\nCR\nCO\n%sCO\nRS\nRE\n100AC\n31OB\n%s\nOB\n%s\nOB\n%s\n%d 0 0 0 0"%s" "" AC\nRE\nRS\nCR\nSC\n' % (se, e.VAZIO, alvo, e.VAZIO, magia, texto)


def test_quem_petrifica_pergunta_antes_e_a_cena_nao_muda():
    muda = lambda d: e.pergunta_antes(d, {2604, "spin865"}, 134, 165)  # noqa: E731
    novo = muda(bloco(OUTRO))
    fim = e.gatilho(16521, 2) + e.gatilho(16610, 165, 1, alvo=OUTRO) + e.gatilho(16610, 134, 1, alvo=OUTRO) + b"CO\nRS\n"
    assert fim in novo and novo.replace(fim, b"CO\nRS\n") == bloco(OUTRO) and muda(novo) == novo
    assert muda(bloco(OUTRO, 0, b"SPIN865")) != bloco(OUTRO, 0, b"SPIN865")
    janela = bloco(OUTRO).replace(b"\n", b"\r\n")
    assert muda(janela).replace(b"\r\n", b"\n") == novo and b"\n" not in muda(janela).replace(b"\r\n", b"")
    for igual in (bloco(OUTRO, 2605), bloco(e.EU), bloco(NOME), bloco(OUTRO, escolhe=False)):
        assert muda(igual) == igual


def test_estado_que_so_existe_como_estatistica():
    d = e.gatilho(16610, 27, 1, alvo=OUTRO) + e.gatilho(16610, 190, 1)
    assert e.pela_estatistica(d, {27: 67}) == e.gatilho(16453, 0, 1, 67, alvo=OUTRO) + e.gatilho(16610, 190, 1)


def test_o_bardo_ataca_o_mais_perto():
    ou, canta, hora = e.gatilho(16521, 2), e.gatilho(16610, 85, alvo=e.EU), e.gatilho(16399, 3, 1)
    assert e.sem_a_sobra(ou + canta + hora + canta + hora, 85) == ou + canta + hora + hora
    nao = e.gatilho(16610, 85, 1, alvo=e.EU)
    assert e.sem_a_sobra(nao, 85) == nao and e.troca_estado(canta, 85, 86) == e.gatilho(16610, 86, alvo=e.EU)


def test_a_cancao_poe_o_estado_em_quem_canta():
    lenta = bytearray(ef(54, dur=100))
    lenta[12] = 10
    novo = e.canta([ef(321), bytes(lenta)], 85)
    assert (e.op(novo[-1]), e.numero(novo[-1]), novo[-1][2], novo[-1][12], novo[-1][20:28]) == (326, 0, 1, 1, b"UV085007") and e.canta(novo, 85) == novo
    assert all(e.poe(x) is None for x in novo)  # dentro da propria cancao o 321 da onda o apagaria
    assert e.canta([ef(54, dur=19)], 85)[-1][20:28] == b"UV085019" and e.canta([ef(321)], 85) == [ef(321)]
    nome, d = e.portador(85, 7)
    efs = [d[i:i + 48] for i in range(len(d) - 96, len(d), 48)]
    assert nome == "uv085007" and e.op(efs[0]) == 321 and efs[0][20:28] == b"UV085007" and efs[0][2] == efs[1][2] == 1
    assert e.poe(efs[1]) == 85 and struct.unpack_from("<I", efs[1], 14)[0] == 7


def test_o_segundo_anel_igual_sai_e_o_resto_da_ficha_anda_junto():
    itens = [b"RING95", b"VAMPREG2", b"VAMPREG2", b"BODHI"]
    d = bytearray(0x2D4) + b"".join(x.ljust(20, b"\0") for x in itens)
    lugares = len(d)
    d += struct.pack("<40h", *([-1] * 4 + [0, 1, 2, -1, -1, 3] + [-1] * 30))
    struct.pack_into("<III", d, 0x2B8, lugares, 0x2D4, 4)
    novo = e.um_so(bytes(d), "vampreg2")
    onde, item, n = struct.unpack_from("<III", novo, 0x2B8)
    assert (onde, item, n, len(novo)) == (lugares - 20, 0x2D4, 3, len(d) - 20)
    assert struct.unpack_from("<10h", novo, onde) == (-1, -1, -1, -1, 0, 1, -1, -1, -1, 2) and novo[0x2D4 + 40:0x2D4 + 45] == b"BODHI"
    assert e.um_so(novo, "vampreg2") == novo


def test_os_dados_tem_fonte_e_motivo():
    d = json.loads(e.DADOS.read_text(encoding="utf-8"))
    assert all(len(r["fonte"]) > 30 and r["estados"] and r["tipo"] in ("spl", "itm") for r in d["volta"])
    assert all(len(r["fonte"]) > 30 for r in (d["estatistica"], *d["canta"].values(), *d["roteiro"], *d["pergunta_antes"].values()))
    assert all(len(m) > 20 for x in d["fica"].values() for m in x.values())


def test_invocacao_lancada_no_chao_vai_em_quem_lanca():
    """31/12: 14 poderes nossos (Servo do abismo, Companheiro animal, Duplicata...) nao traziam ninguem quando o jogador apontava o chao"""
    def spl(lugar, projetil, *efs):
        b = bytearray(0x72 + 0x28)
        struct.pack_into("<IHI", b, 0x64, 0x72, 1, 0x9A)
        b[0x72 + 0x0C] = lugar
        struct.pack_into("<HH", b, 0x72 + 0x1E, len(efs), 0)
        struct.pack_into("<H", b, 0x72 + 0x26, projetil)
        return bytes(b) + b"".join(efs)
    chama, certa, luz = ef(67, rec="BICHO"), ef(67, alvo=1, rec="BICHO"), ef(141)
    assert e.no_chao(spl(4, 1, luz, chama)) == spl(4, 1, luz, certa) == e.no_chao(spl(4, 1, luz, certa))
    for lugar, projetil in ((1, 1), (5, 1), (4, 94)):  # em criatura, em si e com projetil de area ha alvo
        assert e.no_chao(spl(lugar, projetil, chama)) == spl(lugar, projetil, chama)
