"""P384: a regua da prova que cria a equipe clicando"""
import provar_biografia_na_tela as p

CERTO = {"Ana": "vida da Ana", "Bia": "vida da\nBia"}


def test_cada_uma_com_a_sua():
    assert p.julgar(CERTO, [("Ana", 0xF0000D, "vida  da Ana\r\n"), ("Bia", 7, None)], lambda r: "vida da Bia") == []


def test_diz_de_quem_e_o_texto_trocado_e_quem_falta():
    assert p.julgar(CERTO, [("Ana", 0xF0000D, "vida da Bia")], str) == ["Ana: tem a de Bia", "Bia: NAO ESTA NA EQUIPE"]


def test_equipe_incompleta_e_sem_prova_e_texto_errado_pesa_mais():
    assert p.veredito([]) == 0
    assert p.veredito(["Bia: NAO ESTA NA EQUIPE"]) == 2
    assert p.veredito(["Ana: tem a de Bia", "Bia: NAO ESTA NA EQUIPE"]) == 1


def test_os_seis_passam_pela_tela_de_criar_equipe():
    for c in p.CAMPANHAS:
        t = " ".join(p.passos(c))
        assert t.count("OnCreateDeleteButtonClick") == 6 and all(f"equipe:{i} " in t for i in range(1, 7)) and t.endswith("grava:4 foto:salvo saves:save,1")


def test_misto_poe_quatro_exportados_entre_dois_dos_seis():
    t = " ".join(p.passos("bg1", True))
    assert t.count("desce:640,400") == 4 and t.index("equipe:1 ") < t.index("clique:640,468") < t.index("clique:640,595") < t.index("equipe:2 ")
