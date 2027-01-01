"""P154: o texto de quem derruba protecao contra o arquivo."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corrigir_textos  # noqa: E402
import remocoes_no_texto as x  # noqa: E402

TODAS = {x.norma(n) for n in ("Globo de Invulnerabilidade", "Globo de Invulnerabilidade Menor", "Escudo de Feitiço", "Imunidade a Feitiços", "Armadilha de Feitiço")}
LISTA = "Tira: Escudo de Feitiço, Globo de Invulnerabilidade, Globo de Invulnerabilidade Menor, e Imunidade a Feitiços. Escudo de Feitiço não atrapalha."


def tira(*fora):
    return {n: True for n in TODAS if n not in {x.norma(f) for f in fora}}


def test_lista_certa_e_citacao_fora_dela_nao_conta():
    assert x.defeitos(LISTA, tira("Armadilha de Feitiço"), TODAS) == []


def test_falta_sobra_e_repeticao():
    assert x.defeitos(LISTA, tira(), TODAS) == ["falta armadilha de feitiço"]
    assert x.defeitos(LISTA, tira("Armadilha de Feitiço", "Imunidade a Feitiços"), TODAS) == ["nao tira imunidade a feitiços"]
    dobro = LISTA.replace("Tira: ", "Tira: Globo de Invulnerabilidade Menor; ")
    assert x.defeitos(dobro, tira("Armadilha de Feitiço"), TODAS) == ["repete globo de invulnerabilidade menor"]
    assert x.defeitos("Nada.", tira(), TODAS) == ["nao traz a lista"]


def test_magia_que_nao_e_de_livro_pode_faltar():
    t = tira("Armadilha de Feitiço")
    t[x.norma("Armadilha de Feitiço")] = False
    assert x.defeitos(LISTA, t, TODAS) == []


def test_conferir_conta_tipo_nivel_e_imunidade(monkeypatch):
    nomes = ["Globo de Invulnerabilidade Menor", "Globo de Invulnerabilidade", "Escudo de Feitiço", "Imunidade a Feitiços"]
    prot = [(n, 1, 5, True, set()) for n in nomes] + [("Armadilha de Feitiço", 1, 5, True, {7})]
    monkeypatch.setattr(x, "ler", lambda jogo, com: ({"SPWI704": ("Raio", LISTA, {(1, 9, 7)}), "SPWI903": ("Golpe", LISTA, {(1, 9, 10)}), "SPWI100": ("Fraca", LISTA, {(1, 4, 0)})}, prot))
    fora = x.conferir(".")[1]
    assert "SPWI704" not in fora and fora["SPWI903"][1] == ["falta armadilha de feitiço"]
    assert len(fora["SPWI100"][1]) == 4


def test_trocas_acabam_com_a_lista_colada():
    pares = corrigir_textos.trocas()
    velho = "Desvio de Feitiço Menor; Desvio de Feitiço; Absorção de Feitiço Menor; Absorção de Feitiço; Globo de Invulnerabilidade Menor; Globo de Invulnerabilidade; Imunidade a Feitiços; Escudo de Feitiço; e Absorção de Feitiço, "
    resto = "Absorção de Feitiço Menor, Armadilha de Feitiço, Bênção de Selûne, Desvio de Feitiço, Desvio de Feitiço Menor, Escudo de Feitiço, Escudo dos Arcontes"
    golpe, escudo = "proteções nela, incluindo " + velho + resto, "inclui é: " + velho + resto
    for a, b in pares:
        golpe, escudo = golpe.replace(a, b), escudo.replace(a, b)
    assert golpe.count("Globo") == 0 and "Escudo Antimagia, Escudo de Feitiço" in golpe
    assert escudo == "inclui é: Absorção de Feitiço, " + resto
