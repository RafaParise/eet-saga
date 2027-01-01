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


def test_biografia_dele_fica_como_ele_escreveu():
    dele = "sobreviveu aos Black Pit's".encode()
    for antes in (dele, "sobreviveu aos Fossos Negros".encode()):  # intacta, e ja estragada por uma montagem velha
        ent = [("a", b"nunce"), ("b", antes)]
        novas, feitas = X.corrigir(ent, [("nunce", "nunca"), ("Black Pit's", "Fossos Negros")])
        novas, feitas = X.corrigir_biografias(ent, novas, feitas, {1: dele})
        assert novas == [("a", b"nunca"), ("b", dele)] and [x[0] for x in feitas] == ([0] if antes == dele else [0, 1])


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


def nome(t, lista):
    return X.corrigir_nomes([(b"", t.encode())], lista)[0][0][1].decode()


def test_nome_em_ingles_acerta_a_preposicao():
    olho = [("Dragon's Eye", "Olho do Dragão", "m"), ("Viper's Fangs", "Presas da Víbora", "fp"), ("Coiled Cabal", "Cabala Enrodilhada", "f"), ("Umbreterna", "Umbreterna", "0")]
    for a, b in (("Fui de Dragon's Eye para Dragon's Eye.", "Fui do Olho do Dragão para o Olho do Dragão."), ("Está em Dragon's Eye.", "Está no Olho do Dragão."),
                 ("Vim me juntar aos Viper's Fangs.", "Vim me juntar às Presas da Víbora."), ("As aulas do Coiled Cabal não param.", "As aulas da Cabala Enrodilhada não param."),
                 ("O Umbreterna é longe; volte ao Umbreterna, saia do Umbreterna.", "Umbreterna é longe; volte a Umbreterna, saia de Umbreterna."),
                 ("O desolado Umbreterna não perdoa.", "O desolado Umbreterna não perdoa."), ("Dragon's Eye", "Olho do Dragão"), ("Go to Dragon's Eye now", "Go to Dragon's Eye now")):
        assert nome(a, olho) == b
        assert nome(b, olho) == b


def test_lista_de_nomes_nao_repete_nem_volta():
    lista = X.nomes()
    assert len({a for a, _, _ in lista}) == len(lista)
    for a, b, g in lista:
        assert g in ("m", "f", "mp", "fp", "=", "0"), a
        assert not lista[0][0] or len(a) <= len(lista[0][0])
        assert g == "0" or any(b == x for x, _, _ in lista) or b[0] == " " or nome("Eu não vi " + b + ".", lista) == "Eu não vi " + b + ".", (a, b)


def test_item_tem_o_mesmo_nome_na_lista_dos_itens():
    itens = __import__("json").loads(X.LISTA.with_name("nomes_iwd2.json").read_text(encoding="utf-8"))["nomes"]
    assert [(a, b, itens[a]) for a, b, _ in X.nomes() if a in itens and itens[a].lower() != b.lower()] == []


def test_concordancia_so_na_palavra_inteira():
    import corrigir_textos as c
    pares = [["um", "arma", "uma"], ["neste", "área", "nesta"]]
    e = [(b"", "Um arma no um armazém.".encode()), (b"", "Neste área.".encode()), (b"", "Uma arma.".encode())]
    novas, feitas = c.corrigir_concordancia(e, pares)
    assert [x[1].decode() for x in novas] == ["Uma arma no um armazém.", "Nesta área.", "Uma arma."]
    assert len(feitas) == 2


def test_crase_proibida():
    antes = ["À esta altura, junte-se à uma caravana.", "Volte à uma hora.", "Vou à taverna, à mulher e àquela casa.", "pour nous aider à jalonner", "Imunidade à dominar; dei à todas."]
    novas, feitas = X.corrigir_crase([(b"", t.encode()) for t in antes])
    assert [x[1].decode() for x in novas] == ["A esta altura, junte-se a uma caravana.", antes[1], antes[2], antes[3], "Imunidade a dominar; dei a todas."]
    assert len(feitas) == 4 and X.corrigir_crase(novas) == (novas, [])


def test_titulo_do_jogo_fica_e_o_lugar_se_traduz():
    lista = [("Icewind Dale", "Vale do Vento Gelado", "m")]
    novas, feitas = X.corrigir_nomes([("c", "Diário de Icewind Dale II".encode()), ("c", "Voltou de Icewind Dale com o Diário de Icewind Dale.".encode())], lista)
    assert [b.decode() for _, b in novas] == ["Diário de Icewind Dale II", "Voltou do Vale do Vento Gelado com o Diário de Icewind Dale."] and len(feitas) == 1


def test_so_se_houver_repete_sem_efeito():
    pares = X.so_se_houver()
    assert len({a for a, _ in pares}) == len(pares) >= 27 and all(a not in b for a, b in pares)
    novas, feitas = X.corrigir([("c", a.encode()) for a, _ in pares], pares)
    assert [b.decode() for _, b in novas] == [b for _, b in pares] and X.corrigir(novas, pares)[1] == []


def test_mod_e_correcao_dizem_o_mesmo():
    """a fala nova do setup.tra e a da troca sao a mesma: instalar de novo nao traz a comedia de volta"""
    import re
    t = (Path(__file__).resolve().parent.parent / "mods/univo_eet/tra/pt_br/setup.tra").read_text()
    falas = dict(re.findall(r"(?ms)^(@8[3-5]\d) = ~(.*?)~$", t))
    velhas = [a for a, _ in X.so_se_houver()]
    assert not [n for n, f in falas.items() if f in velhas] and not re.search(r"(?i)espirr|meu chá|bêbados", " ".join(falas.values()))


def test_a_copia_so_vigia_a_propria_pasta(tmp_path):
    assert X.onde_vigiar(tmp_path / "Jogos/_prova-x") == (tmp_path / "Jogos/_prova-x").resolve()
    assert X.onde_vigiar(tmp_path / "EET/eet") == (tmp_path / "EET").resolve()


def test_clero_em_portugues_e_na_ordem_certa():
    """01/01/2027: o plural e a frase inteira vem antes do nome solto, senao sobra 'Mestre do Terrors' ou 'As armas Lamina'."""
    falas = {"Os Dreadmasters e um Dreadmaster": "Os Mestres do Terror e um Mestre do Terror", "aos Stormlords de Talos": "aos Senhores das Tempestades de Talos",
             "As armas Moonblade de Selune brilham": "As Lâminas da Lua de Selûne brilham", "Emma Moonblade": "Emma Moonblade",
             "Minha deusa é a *mãe* de Auril.": "Meu deus é o *mestre* de Auril.", "Os Silverstars de Selune": "Os Estrelas de Prata de Selûne",
             "Eu também sou membro do Battleguard da Tempus.": "Eu também sou um Guarda de Batalha de Tempus."}
    novas, _ = X.corrigir([("x", a.encode()) for a in falas], X.trocas())
    assert [b.decode() for _, b in novas] == list(falas.values())
