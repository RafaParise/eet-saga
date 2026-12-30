"""sondar_arma_de_longe.py: a conta, sem abrir o jogo"""
import sondar_arma_de_longe as p


def tudo(muda=lambda i, k, v: v):
    por = {0: [muda(i, 0, c[4][0]) for i, c in enumerate(p.CASOS)]}
    for k in range(p.LEITURAS):
        por[10 + k] = [muda(i, 10 + k, c[4][1]) for i, c in enumerate(p.CASOS)]
        por[20 + k] = [muda(i, 20 + k, c[4][0]) for i, c in enumerate(p.CASOS)]
    return por


def test_distingue():
    assert p.julgar(tudo())[1] == 0


def test_so_olha_o_item():
    assert p.julgar(tudo(lambda i, k, v: 2 if i >= p.CONTROLES else v))[1] == 1


def test_controle_errado_ou_sem_leitura_nao_prova_nada():
    assert p.julgar(tudo(lambda i, k, v: 2 if i == 0 else v))[1] == 2
    assert p.julgar(tudo(lambda i, k, v: None if i == p.JOGADOR else v))[1] == 2
    assert p.julgar({})[1] == 2


def test_quanto_demora_a_virar():
    por = tudo(lambda i, k, v: 1 if i == 2 and k in (10, 11) else v)
    assert p.virou(por, 2, 10, 2) == 3 and p.virou(por, 3, 10, 1) == 1
    assert p.virou(tudo(lambda i, k, v: 1 if k == 15 else v), 2, 10, 2) is None


def test_leitura_da_linha():
    n = len(p.CASOS)
    assert p.leituras(["le 10 " + "2 " * n, "le 11 0 " + "1.0 " * (n - 1), "le 12 1 2 "]) == {10: [2] * n, 11: [None] + [1] * (n - 1)}


def test_a_partida_so_monta_os_arquivos_com_a_copia_trancada(tmp_path, monkeypatch):
    ordem, copia = [], tmp_path / "_prova-x"
    monkeypatch.setattr(p.t, "por_base", lambda *_: None)

    class D:
        class p:
            @staticmethod
            def rodar(_copia, destino, casos, _passos, postos, **_):
                ordem.append("trancou")
                assert postos() == {copia / "override/baldur.bcs": b"novo"}
                (destino / "olha").mkdir(parents=True)
                return {n: ["fim"] for n in casos}

    def monta():
        ordem.append("montou")
        return {"baldur.bcs": b"novo"}
    p.partida(D, copia, tmp_path / "sai", "olha", monta, [], "")
    assert ordem == ["trancou", "montou"] and (tmp_path / "sai/olha/linhas.txt").read_text() == "fim"
