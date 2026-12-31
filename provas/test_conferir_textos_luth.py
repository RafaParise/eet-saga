"""o conferente dos textos do Luth reprova o que tem de reprovar; o caso certo de verdade é a cópia montada"""
import conferir_textos_luth as c

LUA = "uvLivroPaginas[9] = {'meio', 6}\n-- univo_vidente: as paginas de Luth\nuvLivroPaginas[0] = {'abre'}\nuvLivroPaginas[1] = {'fecha', 6}\n"
TEXTOS, PAPEIS = {"1a": ["abri"], "3a": ["fechei"]}, {"1a": "'abre'", "3a": "'fecha',6"}


def junto(x):
    return " ".join(x.split())


def roda(lua=LUA, tlk=("abri", "fechei")):
    return c.paginas(c.do_livro(lua), list(tlk), TEXTOS, PAPEIS, junto)[0]


def test_certo_e_so_as_paginas_do_mago():
    assert c.do_livro(LUA) == {0: "'abre'", 1: "'fecha',6"} and roda() == []
    assert c.do_livro("uvLivroPaginas[9] = {'abre'}") == {}


def test_texto_diferente_reprova_a_pagina_e_o_caso():
    assert len(roda(tlk=("abri mal", "fechei"))) == 2


def test_papel_errado_reprova():
    assert any("a tabela pede 'fecha',6" in e for e in roda(LUA.replace("'fecha', 6", "'fecha', 7")))


def test_pagina_que_falta_reprova():
    assert roda(LUA.replace("uvLivroPaginas[1] = {'fecha', 6}\n", "")) == ["caso 3a: a página aprovada não está no livro"]


def test_numero_fora_do_tlk_reprova_sem_quebrar():
    assert roda(tlk=("abri",))


def test_falas_lidas_do_documento():
    doc = "\n## 12. x\n### Narrações novas\n- **(1310, morto)** *Um.*\n### Outra\n- **(z)** nao\n## 13. y\n- **Ida, 11c (nova):** Dois.\n- **Decidido:** nao\n"
    assert c.falas_aprovadas(doc) == {"12 1310, morto": "*Um.*", "13 Ida, 11c (nova)": "Dois."}
