import missoes_fora_do_diario as m

LINHA = "| Noober | sem diário | AR4800 → BG4800 | Noober | Aguentar a conversa | nenhum | não achei | [GB-NASH] | Certo |"
CURTA = "| Nashkel | Noober | não achei | [GB-NASH] | Certo |"
COM_DIARIO = "| Outra | secundária | AR4800 | Berrun | Ir às minas | nenhum | não | [GB] | Certo |"


def test_so_a_tabela_completa_e_sem_diario():
    xs = m.linhas("\n".join([CURTA, LINHA, COM_DIARIO, "texto"]))
    assert [(x["missao"], x["grau"]) for x in xs] == [("Noober", "Certo")]


def test_area_ganha_o_nome_da_saga():
    assert m.areas("AR4800 → BG4800", "bg") == {"bg4800"}
    assert m.areas("AR1000–AR1002", "iw") == {"iw1000", "iw1001", "iw1002"}
    assert m.areas("BD0010-BD0011", "") == {"bd0010", "bd0011"}
    assert m.areas("AR0602", "") == {"ar0602"} and m.areas("loja de Nashkel", "bg") == set()


def test_par_que_nao_e_intervalo_vale_os_dois():
    assert m.areas("AR1000-AR2000", "") == {"ar1000", "ar2000"} and m.areas("AR1005-AR1000", "") == {"ar1005", "ar1000"}
    assert m.areas("AR1000 → AR1003", "") == {"ar1000", "ar1003"} and m.areas("AR10001", "") == set()
    assert len(m.areas("AR1000-AR1060", "")) == 61


def test_quem():
    assert m.palavras("Cespenar (imp)") == ["Cespenar"] and m.palavras("dois mercenários") == [] and m.palavras("Lord Binky the Buffoon") == ["Binky", "Buffoon"]


P = [("Noober", "bg4800", "noober", "noober"), ("Noober", "bg0001", "noobe2", "noobe2"), ("Mudo", "bg4800", "mudo", ""),
     ("Wilfred the Red", "id2017", "trple01", "trple01"), ("Red Toe", "iw3600", "redtoe", "redtoe")]


def quem(q, area="AR4800"):
    return {"quem": q, "missao": "x", "area": area}


def test_vereditos():
    assert m.procurar(quem("Noober"), 1, P) == ("certo", [("bg4800", "noober", "noober", "Noober")])
    assert m.procurar(quem("Noober", "AR9999"), 1, P)[0] == "area do jogo" and m.procurar(quem("Noober", "Nashkel"), 1, P)[0] == "area do jogo"
    assert m.procurar(quem("Mudo"), 1, P)[0] == "sem conversa"
    assert m.procurar(quem("Fulano"), 1, P)[0] == "ninguem com esse nome"
    assert m.procurar(quem("uma criatura"), 1, P)[0] == "sem nome proprio"


def test_fora_da_area_so_nome_inteiro_e_mesmo_jogo():
    assert m.procurar(quem("Red Toe (verbeeg)", "AR3600"), 5, P)[0] == "ninguem com esse nome"
    assert m.procurar(quem("Noober", "AR4800"), 5, P)[0] == "ninguem com esse nome"


def test_perdidas_por_lugar():
    cab = "| Missão | Tipo | Área | Quem dá | O que pede | Pré | Fica perdida? Quando | Fonte | Grau |\n|---|---|---|---|---|---|---|---|---|"
    sim = "| Nessa | secundária | AR2600 | Dreppin | Levar o antídoto | nenhum | sim, ao sair com Gorion | [GB] | [Certo] |"
    xs = m.perdidas("\n".join(["### Candlekeep (prólogo)", cab, sim, LINHA, sim.replace("sim, ao", "simples: ao")]))
    assert [(x["missao"], x["lugar"], x["grau"]) for x in xs] == [("Nessa", "Candlekeep (prólogo)", "Certo")]
