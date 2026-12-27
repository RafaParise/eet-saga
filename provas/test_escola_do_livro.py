"""escola_do_livro.py: sem jogo; o jogo de verdade e conferido por --provar."""
import escola_do_livro as m


def test_nome_da_escola_no_texto():
    assert m.linha_escola("Infravisão\n(Adivinhação)\n\nNível: 1\n(ver (Alteração))", "Alteração") == ["(Adivinhação)", "(Alteração)"]
    assert m.linha_escola("Pó de Duende (Ilusão, Fantasma)\nNível: 5", "Alteração") == ["Pó de Duende (Ilusão, Fantasma)", "Pó de Duende (Alteração)"]
    assert m.linha_escola("Nome\n(Necromancia) \nNível: 3", "Abjuração") == ["(Necromancia) ", "(Abjuração) "]
    assert m.linha_escola("Nome\nNível: 3\n(Necromancia)", "Abjuração") is None  # so no cabecalho


def test_proibicao_do_especialista_troca_e_o_resto_fica():
    # Golpe de Feitico: Abjuracao proibia o Transmutador; Alteracao proibe o Abjurador
    assert m.nova_exclusao(0x2000, 8) == 0x40
    assert m.nova_exclusao(0x80 | 0x80000000, 8) == 0x40 | 0x80000000


def test_tph():
    t = m.gerar([dict(arq="spwi111", velha=3, nova=8, mago=True, linha=["(Adivinhação)", "(Alteração)"], itens=["scrl76"]),
                 dict(arq="sppr320", velha=1, nova=1, mago=False, linha=["(Necromancia)", "(Abjuração)"], itens=[])])
    assert "WRITE_BYTE 0x25 8" in t and "0x3fc0" in t and "COPY_EXISTING ~scrl76.itm~" in t
    assert t.count("WRITE_BYTE 0x25") == 1  # a que so tem o texto errado nao muda de escola
