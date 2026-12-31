"""P185 e P186: o objeto na mao de quem usa (sem jogo nenhum), e os numeros que a biblioteca e o gerador tem de ter iguais."""
import re
import struct
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import guardadas as g  # noqa: E402
import usadas as u  # noqa: E402  antes do provar_gestos, que poe a pasta do projeto na frente da deste ramo
import provar_gestos  # noqa: E402

C = (Path(__file__).resolve().parent / "gestos" / "gestos.c").read_text(encoding="utf-8")
PAL = b"\0\0\0\0" * 2 + b"\0\0\0\0" + b"\x20\x20\xc0\0" * 253  # a cor 2 e preta, como a sombra dos icones


def icone(desenho):
    m = np.zeros((40, 40), np.uint8)
    desenho(m)
    return g.grava([(m, 0, 0)], [[0]], PAL)


def diagonal(m):
    """varinha de baixo a direita para cima a esquerda, com a ponta larga em cima"""
    for i in range(4, 36):
        m[i, i:i + (7 if i < 12 else 3)] = 60


def frasco(m):
    m[4:30, 14:26] = 60
    m[10:34, 26:30] = 2  # a sombra
    m[15, 18] = 2        # um preto do proprio desenho


@pytest.mark.parametrize("ty,gesto,d", [(35, 0, diagonal), (9, 1, frasco), (11, 2, diagonal), (11, 2, frasco)])
def test_dezesseis_direcoes_no_quadrado_que_a_biblioteca_espera(ty, gesto, d):
    b = u.objeto(icone(d), ty, gesto)
    assert b[:8] == b"BAMCV1  "
    qs, cic = g.le_quadros(b)[:2]
    assert len(cic) == (u.FLUTUA + 1 if gesto == 2 else 16) and all(len(c) == 1 for c in cic)
    assert all(q[0].shape == (u.LADO, u.LADO) and q[1:] == (u.LADO // 2, u.LADO // 2) for q in qs)
    assert all((q[0] > 0).any() for q in qs)
    assert max(np.ptp(np.nonzero(q[0])[1]) for q in qs[:16]) <= u.GRANDE[gesto] * 1.3
    assert gesto != 2 or u.ABERTO * .8 <= max(np.ptp(np.nonzero(qs[u.FLUTUA][0])[k]) + 1 for k in (0, 1)) <= u.ABERTO * 1.2


def test_o_contorno_preto_nao_toma_a_cor_do_objeto():
    """frasco com listras pretas a cada tres pontos: a cor que mais aparece em cada ponto da tela seria ora uma, ora outra; o tom tem de ficar o do icone"""
    def listrado(m):
        m[4:34, 12:28] = 60
        m[6:32:3, 14:26] = 2
    b = icone(listrado)
    b = b.replace(PAL, PAL[:12] + b"".join(bytes((i // 8, i // 8, i * 3 // 4, 0)) for i in range(3, 256)))  # tons do preto ao vermelho, para a media ter onde cair
    assert u.distancia(b, u.objeto(b, 9, 1)) < 8


def test_a_varinha_aponta_para_onde_a_pessoa_olha():
    qs, cic = g.le_quadros(u.objeto(icone(diagonal), 35, 0))[:2]
    for d, lado in ((4, -1), (12, 1)):
        m = qs[cic[d][0]][0] > 0
        meio = u.LADO // 2
        colunas = m.sum(0)
        ponta, cabo = colunas[:meio], colunas[meio:]
        assert (ponta.max() - cabo.max()) * -lado > 0  # o lado largo do desenho vai adiante


def test_a_sombra_sai_e_o_preto_de_dentro_fica():
    m = np.zeros((40, 40), np.uint8)
    frasco(m)
    r = u.sem_sombra(m, PAL)
    assert (r == 60).sum() == (m == 60).sum() and (r == 2).sum() == 1


def test_o_ponto_da_mao_volta_ao_lugar():
    """uma pessoa de mentira com a mao num ponto conhecido: a conta tem de o achar"""
    certo, quadros = np.array((3., 24., 38.)), {}
    for d in u.OLHA[0][0]:
        m = np.zeros((70, 120), np.uint8)
        m[2:62, 56:64] = 60
        x, y = u.matriz(d) @ certo
        m[round(57 + y) - 1:round(57 + y) + 2, round(60 + x) - 1:round(60 + x) + 2] = 60
        quadros[d] = (m, 60, 57)
    p, erro = u.mao(quadros, 0)
    assert np.abs(p - certo).max() < 2 and erro < 1


def test_a_biblioteca_e_o_gerador_tem_os_mesmos_numeros():
    sobe = [[int(x) for x in l.split(",")] for l in re.findall(r"\{([\d, ]+)\}", re.search(r"SOBE\[2\]\[3\]\[6\] = (.*?);", C)[1])]
    assert [l[-1] for l in sobe] == [*u.FICA[0], *u.FICA[1]]
    assert int(re.search(r"#define QUADRADO (\d+)", C)[1]) == u.LADO
    assert int(re.search(r"#define FLUTUA (\d+)", C)[1]) == u.FLUTUA and "CICLO(solto) = FLUTUA" in C
    assert re.search(r'POSE\[3\] = \{(.*?)\}', C)[1].replace('"', "").split(", ") == list(u.ARQUIVO)
    assert struct.calcsize("8s96b") == 104 and "struct maos { char corpo[8]; signed char xy[3][16][2]; }" in C


def test_o_tempo_de_cada_uso_sai_do_diario(tmp_path):
    f = tmp_path / "d.log"
    f.write_text("entrou\n10 7 pede\n11 7 usa WAND03\n30 7 gasta\n40 9 pede\n50 7 pede\n50 7 gasta\n")
    assert provar_gestos.tempos(f) == [20, 0]


def test_o_objeto_so_aparece_com_o_braco_no_lugar():
    assert "if (p->quadro != SOBE[f == &V][q][5]) p->obj = 0;" in C and "t < 0 ? 0 : t > 5 ? 5 : t]" in C


def test_a_sombra_do_corpo_antigo_nao_sai_de_novo_com_o_objeto():
    """a figura vazia tem um quadro so, sem nenhum ponto pintado, e a biblioteca a procura por este nome"""
    b = u.comprime(u.g.grava([(np.zeros((1, 1), np.uint8), 0, 0)], [[0]], bytes(1024)))
    qs, cic = u.g.le_quadros(b)[:2]
    assert len(qs) == len(cic) == 1 and not qs[0][0].any()
    assert f'memcpy(&nome, "{u.VAZIO[:-4]}", 8)' in C and len(u.VAZIO[:-4]) == 7


def test_a_prova_deixa_o_uso_acabar():
    """29/12: a prova limpava as acoes 600 ms depois do pedido, antes dos 20 tiques do motor, e culpava a biblioteca"""
    import provar_gestos as pg
    for fases in (pg.usar("scrl03")[0], pg.pergaminho()[0]):
        espera = None
        vistos = 0
        for ms, x in fases:
            if "ClearActions" in x and espera is not None:
                assert espera >= 3000
                vistos, espera = vistos + 1, None
            if "UseItem" in x:
                espera = 0
            if espera is not None:
                espera += ms
        assert vistos >= 4


def test_cada_prova_tem_o_seu_arquivo_de_alvo():
    """29/12: provar_gestos.py apagou o uvmalva.cre que o provar_golpes.py tinha posto, e a sonda da azagaia ficou sem inimigo"""
    aqui = Path(__file__).resolve().parent
    a, b = (set(re.findall(r"override/(uvmalv\w)\.cre", (aqui / n).read_text())) for n in ("provar_gestos.py", "provar_golpes.py"))
    assert a and b and not a & b
    for n, x in (("provar_gestos.py", a), ("provar_golpes.py", b)):
        assert set(re.findall(r'CreateCreature\("(\w+)"', (aqui / n).read_text())) == x


def test_a_figura_vale_pelo_desenho_e_nao_pelo_numero():
    """31/12: o 2770 tirou um item, o numero de todas as figuras seguintes andou, e 30 certas saiam como diferentes"""
    certo = {"UVUS0000.BAM": b"b", u.VAZIO: b"v", u.MAOS: b"m", u.USAR: b"ITB UVUS0000 1\nITC - 0\n"}
    f = lambda b: lambda: b  # noqa: E731
    ov = {"UVUS0001.BAM": f(b"b"), u.VAZIO.upper(): f(b"v"), u.MAOS.upper(): f(b"m"), u.USAR.upper(): f(b"ITC - 0\nITB UVUS0001 1\n")}
    assert u.faltas(certo, ov) == []
    assert len(u.faltas(certo, ov | {"UVUS0001.BAM": f(b"x")})) == 1 and len(u.faltas(certo, ov | {"UVUS0009.BAM": f(b"b")})) == 1
    assert len(u.faltas(certo, ov | {u.USAR.upper(): f(b"ITC - 0\n")})) == 2  # o item sem linha e a figura que sobra


def test_o_que_nasce_depois_entra_na_lista_sem_mexer_no_que_ja_estava():
    its = [("NOVO1", "ICA", 11, 2), ("NOVO2", "ICB", 11, 2), ("NOVO3", "ICB", 11, 2), ("NOVO4", "", 35, 0), ("VELHO", "ICA", 11, 2)]
    pedidos = []
    out, linhas = u.que_faltam(its, "VELHO UVUS0007 2\nROUPA - 0\n", lambda *x: pedidos.append(x) or b"figura")
    assert linhas == ["NOVO1 UVUS0007 2", "NOVO2 UVUS0008 2", "NOVO3 UVUS0008 2", "NOVO4 - 0"]
    assert out == {"UVUS0008.BAM": b"figura"} and pedidos == [("ICB", 11, 2)]
    assert u.que_faltam(its, "\n".join(["VELHO UVUS0007 2", *linhas]), None) == ({}, [])
