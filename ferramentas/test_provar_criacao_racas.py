"""a prova da criacao das racas novas, sem abrir o jogo"""
import gerar_racas as gr
import provar_criacao_racas as p


def test_todas_cobre_cada_classe_do_livro_nos_dois_sexos():
    quer = {(r, c, s) for r, x in gr.dados().items() for c in [*x["niveis"], *x["multi"]] if c not in gr.SEM_MOTOR for s in "mf"}
    assert {tuple(c.split(":")) for c in p.todas()} == quer and len(p.todas()) == len(quer)


def test_amostra_tem_as_doze_racas_em_mulher_e_todas_as_classes():
    a = [c.split(":") for c in p.AMOSTRA]
    assert {r for r, _, s in a if s == "f"} == set(gr.RACAS)
    assert {c for _, c, _ in a} == set(gr.CLASSES)


def test_ordem_das_classes_igual_a_da_tela():
    """a lista fotografada em jogo (raca16-1/classes.png)"""
    assert p.classes("ogro mago") == ["guerreiro", "mago", "ladrao", "xama", "guerreiro/mago", "guerreiro/ladrao", "guerreiro/mago/ladrao", "mago/ladrao"]
    assert p.modo("ogro mago:mago:f") == "cria-16-2-f-mu"


def test_corpo_do_guerreiro_ogro_mago_e_o_que_saiu_em_jogo():
    assert p.corpo("ogro mago", "guerreiro", "m") == 0x61D0


def test_juntar_poe_cada_uma_com_o_nome_da_raca():
    import struct

    import provar_volta as v
    eu = bytearray(352)
    eu[0xC0:0xC2] = b"eu"
    base = bytearray(0xB4) + eu
    struct.pack_into("<II", base, 0x20, 0xB4, 1)
    g = p.juntar(bytes(base), [("orc:clerigo:f", b"A" * 0x300), ("ogro mago:mago:f", b"B" * 0x300)])
    assert [(r[0xC0:0xE0].rstrip(b"\0"), b[:1]) for r, b in v.criados(g)] == [(b"orc", b"A"), (b"ogro mago", b"B")]


def test_poder_do_xama_no_nivel_1_e_da_classe_e_o_do_5_nao():
    import classes_do_livro as cl
    assert cl.sem_os_da_classe(["UVLGARS", "UVXA01"], 1) == ["UVLGARS"]
    assert cl.sem_os_da_classe(["UVXA01", "UVXA02"], 1) == ["UVXA02"] and cl.sem_os_da_classe(["UVXA02"], 5) == []


def test_copia_anterior_ao_poder_nao_e_defeito(tmp_path):
    import provar_criacao_racas as p
    (tmp_path / "override").mkdir()
    assert p.sem_arquivo(tmp_path, "hobgoblin") == ["UVRPHOB"]
    (tmp_path / "override/uvrphob.SPL").write_bytes(b"")
    assert p.sem_arquivo(tmp_path, "hobgoblin") == []
