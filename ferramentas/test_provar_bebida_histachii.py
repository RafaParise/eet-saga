"""python3 -m pytest -q test_provar_bebida_histachii.py"""
import re

import provar_bebida_histachii as b

BOM = ["comeca", "chegou 5", "raiz 6", "bebida 7", "troca 8", "depois 8", "fim"]


def test_missao_que_anda_passa():
    assert b.julgar(BOM, b.PASSOS)[0] == 0
    assert b.julgar(["chegou 5", "depois 5", "fim"], [])[0] == 0


def test_parada_diz_onde():
    s, t = b.julgar(["chegou 5", "raiz 5", "bebida 5", "troca 5", "depois 5", "fim"], b.PASSOS)
    assert s == 1 and "'raiz'" in t


def test_controle_que_anda_sozinho_reprova():
    assert b.julgar(["chegou 5", "depois 6", "fim"], [])[0] == 1


def test_sem_fim_ou_sem_chegar_nao_e_prova():
    assert b.julgar(BOM[:-1], b.PASSOS)[0] == 2
    assert b.julgar(["chegou 0", "fim"], [])[0] == 2


def test_a_raiz_comum_sai_da_mesa_antes_de_a_outra_entrar():
    """o roteiro da mesa so anda de 5 para 6 sem a z6genmr dentro, e ela nasce la"""
    acoes = b.PASSOS[0][1]
    tira = next(i for i, x in enumerate(acoes) if 'DestroyItem("z6genmr")' in x)
    assert tira < next(i for i, x in enumerate(acoes) if 'CreateItem("z6genmm"' in x)


def test_missao_que_anda_na_segunda_volta_do_roteiro_passa():
    """a partida de 02/01/2027 na _prova-final-s: 7 so apareceu depois da primeira leitura da bebida"""
    assert b.julgar(["chegou 5", "raiz 6", "bebida 6", "bebida 7", "troca 7", "troca 8", "depois 8", "fim"], b.PASSOS)[0] == 0
    assert b.julgar(["chegou 5", "raiz 6", "bebida 7", "troca 7", "troca 7", "depois 7", "fim"], b.PASSOS)[0] == 1


def jogo(missao, passos):
    """corre as fases num Lua de mentira: missao(ms) diz o valor dela a cada hora. Devolve (linhas, ms gastos)"""
    fases, n, t, vez, linhas = b.fases(passos), 0, 0, 0, []
    while n < len(fases):
        ms, x = fases[n]
        n += 1
        if m := re.match(r"uvEspia\('(\w+)'\)", x):
            linhas.append(f"{m[1]} {missao(t)}")
        elif m := re.match(r"uvPasso\('(\w+)', (\d+), (\d+)\)", x):
            linhas.append(f"{m[1]} {missao(t)}")
            vez += 1
            if missao(t) != int(m[2]) and vez < int(m[3]):
                n -= 1
            else:
                vez = 0
        t += ms
    return [*linhas, "fim"], t


def test_quem_para_espera_o_prazo_e_quem_anda_nao():
    """raiz, troca e o fim: 30 s; a bebida, 2 min, porque o alquimista caminha e conta 5 rodadas"""
    linhas, parado = jogo(lambda t: 5, b.PASSOS)
    assert [sum(x == f"{n} 5" for x in linhas) for n in ("raiz", "bebida", "troca", "depois")] == [5, 20, 5, 5] and b.julgar(linhas, b.PASSOS)[0] == 1
    assert sum(x == "depois 5" for x in jogo(lambda t: 5, [])[0]) == 5
    inicio = sum(ms for ms, x in b.fases(b.PASSOS)[:next(i for i, (_, x) in enumerate(b.fases(b.PASSOS)) if "uvPasso" in x)])
    linhas, andou = jogo(lambda t: 5 if t < inicio else 6 if t < inicio + 50000 else 7 if t < inicio + 62000 else 8, b.PASSOS)
    assert b.julgar(linhas, b.PASSOS)[0] == 0 and parado - andou > 90000


def test_a_prova_nao_mexe_na_alavanca_nem_no_tempo_da_bebida():
    """quem os mexe e o alquimista; a prova que mexia junto brigava com ele (02/01/2027)"""
    texto = " ".join(x for _, x in b.fases(b.PASSOS))
    assert "OpenDoor" not in texto and "BrewTime" not in texto and "SendTrigger" not in texto and "DestroySelf" not in texto
    sinal = [x for _, x in b.fases(b.SINAL, sem_ele=True)]
    some, puxa = (next(i for i, x in enumerate(sinal) if k in x) for k in ("DestroySelf", "SendTrigger"))
    assert some < puxa


def test_o_alquimista_nao_abre_conversa_por_cima_da_prova():
    f = [x for _, x in b.fases(b.PASSOS)]
    assert next(i for i, x in enumerate(f) if "61Alchemist_Intimidated" in x) < next(i for i, x in enumerate(f) if b.MISSAO + '","GLOBAL",5' in x)


def test_espiao_ve_cada_estado_uma_vez_e_segue():
    for ve in b.VE.values():
        t, n = b.blocos(ve), sum(map(len, ve.values()))
        assert t.count("IF\n") == t.count("Continue()") == t.count("END\n") == n
    assert len(b.TODAS) == 7 and all(f"uvLe('{v}')" in b.ESPIA for v in b.TODAS) and "relogio" in b.ESPIA


def test_espiao_entra_na_frente_e_o_roteiro_do_jogo_fica_igual():
    dele = b"SC\nCR\nCO\nbloco do jogo\nCR\nSC\n"
    novo = b.na_frente(dele, b"CR\nCO\nmeu\nCR\n")
    assert novo == b"SC\nCR\nCO\nmeu\nCR\n" + dele[3:]
    assert b.na_frente(b"SC\nSC\n", b"x\n") == b"SC\nx\nSC\n"


def test_mudancas_mostra_so_o_que_mudou():
    linhas = ["bebida 6", "espiao alav 1.", "bebida 6", "espiao alav 1.", "bebida 7", "espiao alav 2.", "fim"]
    assert b.mudancas(linhas) == ["bebida 6: alav 1.", "bebida 7: alav 2."]
    assert b.julgar(["chegou 5", "espiao alav 0.", "depois 5", "fim"], [])[0] == 0


def test_espiao_mora_em_roteiro_que_corre_e_nao_no_player1():
    assert set(b.VE) == {"61pwrlev", "61alchem"}
    assert not any("ChangeAIScript" in x for _, x in b.fases(b.PASSOS))


def test_a_equipe_inteira_fica_onde_o_jogador_esta():
    """longe da equipe o roteiro do alquimista nao correu uma vez (02/01/2027)"""
    for passos, sem_ele, (x, y) in ((b.PASSOS, False, b.JUNTO_DELE), (b.SINAL, True, b.NA_ALAVANCA), ([], False, b.JUNTO_DELE)):
        f = [z for _, z in b.fases(passos, sem_ele)]
        pula = [i for i, z in enumerate(f) if "JumpToPoint" in z]
        assert len(pula) == 1 and f[pula[0]].count(f"JumpToPoint([{x}.{y}])") == 6 and "MoveViewPoint" in f[pula[0]]
        assert f.index(b.VAI) < pula[0] < next(i for i, z in enumerate(f) if b.MISSAO + '","GLOBAL",5' in z)


def test_relogio_parado_e_sem_prova_e_nao_defeito_do_mod():
    """a mesa de 02/01/2027, 13h33: o heroi morreu, a missao ficou no 5 e a prova culpava a mesa"""
    parou = ["chegou 5", "relogio 31736", "raiz 5", "relogio 31768", "bebida 5", "relogio 31768", "troca 5", "relogio 31768", "fim"]
    assert b.parado(parou) and b.julgar(parou, b.PASSOS)[0] == 2
    anda = [x.replace("31768", str(31768 + i)) for i, x in enumerate(parou)]
    assert not b.parado(anda) and b.julgar(anda, b.PASSOS)[0] == 1
    assert not b.parado(["relogio 0"] * 5) and not b.parado(["relogio 7"] * 2)


def test_o_heroi_nao_morre_e_a_protecao_vem_antes_da_viagem():
    f = [x for _, x in b.fases(b.PASSOS)]
    assert max(i for i, x in enumerate(f) if "MINHP1" in x) < f.index(b.VAI)


def test_o_que_cada_opcao_troca_nos_roteiros(monkeypatch, tmp_path):
    (tmp_path / "override").mkdir()
    for n in ("61PWRLEV.bcs", "61ALCHEM.bcs"):
        (tmp_path / "override" / n).write_bytes(b"SC\nSC\n")
    monkeypatch.setattr(b.ep, "compilar", lambda *a: b"espiao\n")
    monkeypatch.setattr(b, "consertado", lambda x: x.replace(b"SC\nSC", b"SC\nconserto\nSC"))
    visto = []
    monkeypatch.setattr(b.p, "rodar", lambda *a, **k: visto.append({x.name: y for x, y in k["postos"]().items()}))
    for extra in ([], ["--sem-espiao"], ["--com-conserto"], ["--sem-espiao", "--com-conserto"]):
        assert b.main([str(tmp_path), str(tmp_path / "d"), *extra]) == 2
    espiao, limpo, os_dois, conserto = visto
    assert set(espiao) == {"61PWRLEV.bcs", "61ALCHEM.bcs"} and limpo == {}
    assert conserto == {"61PWRLEV.bcs": b"SC\nconserto\nSC\n"}  # a alavanca consertada, sem mais nada
    assert os_dois["61PWRLEV.bcs"] == b"SC\nespiao\nconserto\nSC\n"
