import listas_sem_guarda as l

LISTA = "menu\n{\n\tname 'TELA'\n\tlist\n\t{\n\t\ttable \"t\"\n\t\tvar i\n\t\taction\n\t\t\"\n%s\n\t\t\"\n\t}\n}\n"


def motivos(codigo):
    return [x[3] for x in l.achados(LISTA % codigo)]


def test_acusa_o_que_quebrou_em_partida():
    assert motivos("if i ~= nil then\n\tx = t[i][3]\nend")  # s36: o motor manda 0, que não é nil
    assert motivos("x = mouseoverRow - inicio + 1")  # s33
    assert motivos("if cellNumber == 7 and t[i].dispellable then\nend")


def test_aceita_a_lista_guardada():
    assert not motivos("if t[i] then\n\tx = t[i].id\nend")
    assert not motivos("if cellNumber == 7 and t[i] and t[i].dispellable then\nend")
    assert not motivos("local v = t[i]\nif v and v.a then\n\tx = t[i].value\nend")
    assert not motivos("x = (mouseoverRow or 0) - inicio + 1")
    assert not motivos("hover = mouseoverRow")
    assert not motivos("if (i <= 0) or (i > #t) then return end\nx = t[i].id")


def test_apelido_sem_if_nao_e_guarda():
    assert motivos("local v = t[i]\nx = t[i].value")


def test_saida(tmp_path):
    p = tmp_path / "ui.menu"
    p.write_text(LISTA % "x = t[i].id")
    assert l.main([str(p)]) == 1
    p.write_text((LISTA % "x = t[i].id").replace("TELA", "MOVIES"))
    assert l.main([str(p)]) == 0
    p.write_text("nada aqui")
    assert l.main([str(p)]) == 2
