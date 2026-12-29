import conferir_fontes as f

MD = """## A
| Nível | Poder | O que diz | Ed. | Link |
|---|---|---|---|---|
| 1 | X | +10% e 3 magias | 2e | [P (T)](https://a.b/wiki/P_(T)); ver outra |
| 2 | Y | 47 de dano | 2e | idem |
"""


def test_linhas_e_idem():
    assert [(n, k) for n, _, k in f.linhas(MD)] == [(4, "https://a.b/wiki/P_(T)"), (5, "https://a.b/wiki/P_(T)")]


def test_acusa_so_o_numero_que_falta():
    r = f.conferir(MD, {"https://a.b/wiki/P_(T)": "a 10% bonus to three spells, 147 in all"})
    assert [(x[0], x[1]) for x in r] == [(5, "fora da pagina: 47")]


def test_pagina_que_nao_abriu():
    assert len(f.conferir(MD, {"https://a.b/wiki/P_(T)": "\0HTTPError 404"})) == 2


def test_link_do_fandom_que_nao_e_artigo_nao_derruba(tmp_path, monkeypatch):
    monkeypatch.setattr(f, "GUARDA", tmp_path)
    vistos = []

    def abre(pede, timeout):
        vistos.append(pede.full_url)
        raise OSError("sem rede no teste")
    monkeypatch.setattr(f.urllib.request, "urlopen", abre)
    assert f.pagina("https://x.fandom.com/api.php?action=query&list=search").startswith("\0OSError")
    f.pagina("https://x.fandom.com/wiki/Shield")
    assert "action=query" in vistos[0] and "page=Shield" in vistos[1]
