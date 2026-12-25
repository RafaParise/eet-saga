import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import consertar_tlk_eet as C  # noqa: E402
import corrigir_textos as X  # noqa: E402

CAB = None


def test_lista_boa():
    pares = X.trocas()
    assert len({a for a, _ in pares}) == len(pares) >= 18


def test_troca_so_o_trecho_e_repete_sem_efeito():
    ent = [("c", "antes nunce depois".encode()), ("d", b"nada")]
    novas, feitas = X.corrigir(ent, [("nunce", "nunca")])
    assert novas == [("c", b"antes nunca depois"), ("d", b"nada")] and len(feitas) == 1
    assert X.corrigir(novas, [("nunce", "nunca")]) == (novas, [])


def test_repetida_recusada(tmp_path):
    import json
    import pytest
    a = tmp_path / "x.json"
    a.write_text(json.dumps({"trocas": [["luxo", "luxo bom", ""]]}))
    with pytest.raises(ValueError):
        X.trocas(a)


def test_pasta_errada(tmp_path):
    assert X.main([str(tmp_path)]) == 2


def test_restos_em_ingles():
    ing = "Get away from me, you!".encode()
    ent = [("a", ing), ("b", "Já em português aqui.".encode()), ("c", b"Another one in English")]
    novas, feitas = X.traduzir_restos(ent, {X.digital(ing): "Suma daqui!", X.digital(ent[2][1]): "=1"})
    assert [b.decode() for _, b in novas] == ["Suma daqui!", "Já em português aqui.", "Já em português aqui."] and len(feitas) == 2
    assert X.traduzir_restos(novas, {X.digital(ing): "Suma daqui!"})[1] == []


def test_troca_presa_ao_titulo_nao_toca_em_outro_texto():
    e = [((0,), "Fogo\nÁrea: Raio de 9 m\n".encode()), ((0,), "Gelo\nÁrea: Raio de 9 m\n".encode())]
    novas, feitas = X.corrigir_presas(e, [("Fogo", "Raio de 9 m", "Raio de 4,5 m")])
    assert [b.decode().split("de ")[1].strip() for _, b in novas] == ["4,5 m", "9 m"] and len(feitas) == 1
    assert X.corrigir_presas(novas, [("Fogo", "Raio de 9 m", "Raio de 4,5 m")])[1] == []


def test_linha_numerada_so_troca_a_linha_inteira():
    e = [(0, b"x"), (0, "Faca\n  Peso: 15\r\n  Peso: 1\n".encode())]
    novas, feitas = X.corrigir_numeradas(e, [(1, "Peso: 1", "Peso: 2")])
    assert novas[1][1] == "Faca\n  Peso: 15\r\n  Peso: 2\n".encode() and len(feitas) == 1
    assert X.corrigir_numeradas(novas, [(1, "Peso: 1", "Peso: 2")]) == (novas, [])
