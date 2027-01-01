"""P348 a P350: o gesto de cada magia, perguntado ao proprio C da biblioteca."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gestos_de_conjurar as c  # noqa: E402

# quadros por grupo do CA e, no fim, os do SA e do SX (8 e 9), medidos nos 680 corpos em 29 e 30/12; 10 e 11, so de quem furta animal: do G19 servem os 4 primeiros (depois ele cai), e do A5 os 12
NOVO, VELHO = (56, 10, 29, 20, 94, 8, 20, 7, 14, 14, 4, 0), (34, 6, 11, 8, 7, 8, 8, 8, 12, 12, 0, 12)

JOGO = Path.home() / "Jogos" / "_prova-congelada"


@pytest.fixture(scope="module")
def tudo():
    return c.pergunta()


def test_todo_quadro_existe_no_corpo(tudo):
    for (n, v, l), (total, passos, _) in tudo[0].items():
        assert total > 0 and passos, n
        assert all(0 <= q < (VELHO if v else NOVO)[g] for g, q in passos), (n, v, l)


def test_cada_familia_tem_o_seu_e_os_originais_ficam(tudo):
    assert c.proprios(tudo[0]) == []


def test_nenhum_gesto_de_uma_familia_se_repete_em_outra_escola(tudo):
    for v in (0, 1):
        p = [tuple(x[1]) for (n, a, l), x in tudo[0].items() if a == v and not l and c.da_familia(n) not in ("original", "oficio")]
        assert len(p) == len(set(p)) == 26


def test_quem_conjura_decide(tudo):
    q = tudo[1]
    assert q[2, 0, 3, 6, 0] == "sacerdote evocacao"          # a mesma magia: clerigo
    assert q[2, 0, 11, 6, 0] == "druida evocacao"            # e druida
    assert q[2, 0, 12, 0, 1] == q[2, 0, 21, 0, 0] == "druida"  # patrulheiro e xama
    assert q[2, 1, 18, 2, 0] == "druida conjuracao"          # clerigo/patrulheiro com magia so de druida (bit 30)
    assert q[2, 0, 18, 2, 0] == "sacerdote conjuracao"
    assert {q[1, 0, 1, 6, s] for s in (0, 1)} == {"mago evocacao", "original evocacao"}
    assert q[4, 0, 6, 0, 0] == "sacerdote"                   # impor as maos, do paladino
    assert q[4, 0, 2, 0, 0] == q[1, 0, 1, 0, 0] == q[0, 0, 3, 1, 0] == "-"


def test_todo_gesto_se_mexe_e_so_o_corpo_usa_outro_arquivo(tudo):
    for (n, v, l), (_, passos, lista) in tudo[0].items():
        if not l:
            assert ("|" in lista) != (c.da_familia(n) == "oficio") and len(set(passos)) > 1, (n, v)  # o oficio toca uma vez
        if c.da_familia(n) == "original":
            assert max(g for g, _ in passos) < 8, n


def test_lista_lida_como_escrita():
    import subprocess
    prova = c.PERGUNTA.split("int main")[0] % c.FONTE + """int main(void) { int g, q; const char *s = "8:5-3/2 9:1*2 | 0:4 0:5*2";
        for (int t = 0; t < 14; t++) quadro_do_gesto(s, t, &g, &q), printf("%d:%d ", g, q); printf("%d", quadro_do_gesto(s, -1, 0, 0)); return 0; }"""
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        Path(d, "p.c").write_text(prova, encoding="utf-8")
        subprocess.run(["gcc", "-w", "-o", d + "/p", d + "/p.c"], check=True)
        r = subprocess.run([d + "/p"], capture_output=True, text=True, check=True).stdout
    assert r == "8:5 8:5 8:4 8:4 8:3 8:3 9:1 9:1 0:4 0:5 0:5 0:4 0:5 0:5 11"


@pytest.mark.skipif(not JOGO.exists(), reason="sem o jogo")
def test_dois_gestos_nunca_se_confundem(tudo):
    """abjuracao e evocacao do sacerdote eram a mesma pose com outro numero (30/12, p348/g)"""
    import guardadas
    f = guardadas.Fonte(str(JOGO))
    for corpo, lim in (("CHMB1", 0), ("CDMB1", 0), ("QDFC1", 1)):
        d, x, y = c.distancias(f, corpo, tudo[0])[0]
        assert d >= c.DIFERENTE[lim], (corpo, x, y, d)
    velha = dict(tudo[0])
    velha["sacerdote abjuracao", 0, 0] = 0, [(2, 0)] * 5 + [(2, 12)] * 195, ""  # a tabela de antes
    velha["sacerdote evocacao", 0, 0] = 0, [(2, 0)] * 5 + [(2, 14)] * 195, ""
    assert c.distancias(f, "CHMB1", velha)[0][0] < .02


def test_oficios(tudo):
    """P352 a P355: cada oficio cabe na rodada do motor (100 tiques), e procurar armadilha alterna com achar ilusao so em quem sabe os dois"""
    oficios = {(n, v): x[0] for (n, v, _), x in tudo[0].items() if c.da_familia(n) == "oficio"}
    assert len(oficios) == 30 and all(12 <= t <= 100 for t in oficios.values()), oficios
    import subprocess
    import tempfile
    prova = c.PERGUNTA.split("int main")[0] % c.FONTE + """int main(void) { int x[][4] = {{1, 0, 0, 0}, {2, 50, 0, 0}, {2, 50, 0, 1}, {2, 50, 30, 0}, {2, 50, 30, 1}, {2, 0, 30, 0}, {3, 50, 50, 1}, {4, 0, 0, 0}, {5, 0, 0, 0}, {0, 0, 0, 0}};
        for (int i = 0; i < 10; i++) { int o = oficio_do_modo(x[i][0], x[i][1], x[i][2], x[i][3]); printf("%s,", o < NENHUM ? OFICIO[o].nome : "-"); } return 0; }"""
    with tempfile.TemporaryDirectory() as d:
        Path(d, "p.c").write_text(prova, encoding="utf-8")
        subprocess.run(["gcc", "-w", "-o", d + "/p", d + "/p.c"], check=True)
        r = subprocess.run([d + "/p"], capture_output=True, text=True, check=True).stdout
    assert r == "canta,procura armadilha,procura armadilha,procura armadilha,acha ilusao,acha ilusao,-,expulsa mortos-vivos,danca,-,"


def do_c(corpo):
    """o que imprime um programinha que inclui a biblioteca inteira"""
    import subprocess
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        Path(d, "p.c").write_text(c.PERGUNTA.split("int main")[0] % c.FONTE + "int main(void) { " + corpo + " return 0; }", encoding="utf-8")
        subprocess.run(["gcc", "-w", "-o", d + "/p", d + "/p.c"], check=True)
        return subprocess.run([d + "/p"], capture_output=True, text=True, check=True).stdout


def test_so_quem_furta_animal_se_abaixa_por_outro_arquivo(tudo):
    """P355: "se abaixa". A conjuracao nao sabe desenhar os grupos 10 e 11 (o poe so troca SA e SX)"""
    assert {(n, v) for (n, v, _), x in tudo[0].items() if max(g for g, _ in x[1]) > 9} == {("oficio furta animal", 0), ("oficio furta animal", 1)}


def test_pergaminho_abaixo_do_brilho_que_desce():
    """P357: o anel do brilho 9 e a nuvem do 13 chegam a altura do pe (0); ali o alto do pergaminho, de 20 pontos, fica do pe para baixo. Os que ja se viam nao mudam"""
    r = [int(x) for x in do_c('for (int b = 0; b < 20; b++) printf("%d ", desce(b)); for (int d = 0; d < 9; d++) printf("%d ", EMBAIXO[d][1]);').split()]
    brilho, lugar = r[:20], r[20:]
    assert [b for b, x in enumerate(brilho) if x] == [9, 13]
    for b in (9, 13):
        assert all(y + brilho[b] - 10 >= -2 for y in lugar[:5]), (b, lugar)  # de frente e de lado; de costas o brilho do motor esta 17 pontos mais alto
        assert all(y + brilho[b] - 10 >= -17 for y in lugar[5:]), (b, lugar)


def test_quadro_que_passou_do_fim_vale_o_ultimo():
    """P355: durante o gesto o quadro do motor passa do fim do movimento (39 de 26 em p355-p357/d, 01/01/2027), e a arma guardada saia com a posicao do movimento vizinho, 14 pontos ao lado do corpo"""
    r = do_c('int q[][2] = {{0, 26}, {25, 26}, {26, 26}, {39, 26}, {5, 0}, {0, 1}}; for (int i = 0; i < 6; i++) printf("%d ", ate_o_fim(q[i][0], q[i][1]));').split()
    assert r == ["0", "25", "25", "25", "5", "0"]
    assert "int q = ate_o_fim(QUADRO(corpo), comprimento(corpo, CICLO(corpo)))" in Path(c.FONTE).read_text(encoding="utf-8")


@pytest.mark.skipif(not JOGO.exists(), reason="sem o jogo")
def test_quem_furta_animal_fica_mais_baixo(tudo):
    """de frente para a tela: a altura da pose mais demorada contra a de quem esta parado (corpo novo de joelhos, com arquivo dividido ou nao; antigo so curvado)"""
    import guardadas
    import numpy as np
    f = guardadas.Fonte(str(JOGO))
    for corpo, limite in (("CHMT1", .6), ("CDFB1", .65), ("CHMB1", .6), ("QDFC1", .88), ("CMNK1", .88)):
        v = corpo + "SAE" in f.nomes
        s, passos = c.silhuetas(f, corpo, v), tudo[0]["oficio furta animal", int(v), 0][1]
        alto = lambda k: 75 - np.nonzero(s[k][1].reshape(90, 100).any(1))[0].min()
        assert alto(max(set(passos), key=passos.count)) <= limite * alto((1, 0)), corpo


def test_quem_vira_a_cabeca_esta_parado():
    """30/12, P353: no corpo novo os grupos 7 e 8 sao de quem esta parado; dano, queda, chao, sono e andar nao sao. O corpo antigo nao tem os dois"""
    import subprocess
    import tempfile
    prova = c.PERGUNTA.split("int main")[0] % c.FONTE + """int main(void) { for (int g = -1; g < 11; g++) printf("%d", parado(&N, g)); printf(" "); for (int g = -1; g < 9; g++) printf("%d", parado(&V, g)); return 0; }"""
    with tempfile.TemporaryDirectory() as d:
        Path(d, "p.c").write_text(prova, encoding="utf-8")
        subprocess.run(["gcc", "-w", "-o", d + "/p", d + "/p.c"], check=True)
        r = subprocess.run([d + "/p"], capture_output=True, text=True, check=True).stdout
    assert r == "001110001100 0011110000"


@pytest.mark.skipif(not JOGO.exists(), reason="sem o jogo")
def test_oficios_nao_se_confundem(tudo):
    import guardadas
    f = guardadas.Fonte(str(JOGO))
    for corpo, lim in (("CHMB1", 0), ("CHFW2", 0), ("QDFC1", 1)):
        d, x, y = c.distancias(f, corpo, tudo[0], True)[0]
        assert d >= c.OFICIO_DIFERENTE[lim], (corpo, x, y, d)
