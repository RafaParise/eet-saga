"""medir_regras_vida: a conta de cada regra, sem abrir o jogo"""
import copy

import medir_regras_vida as m

V = 270


def partida():
    """um jogo que segue o livro em tudo, menos nos 10%"""
    s = {}
    xp, vida = {k: 1000 for k in range(6)}, {0: 10, 1: 87, 2: 59, 3: 64, 4: 79, 5: 79}
    mx, t = dict(vida), 100

    def foto(nome, mortos=()):
        s[nome] = {"tempo": t, "xp": dict(xp), "vida": dict(vida), "max": dict(mx), "mortos": list(mortos)}
    foto("antes")
    xp = {k: x + 45 for k, x in xp.items()}
    foto("matou6")
    vida.update({1: 15, 2: 12, 3: 12, 4: 12})
    foto("ferido")
    t += 72
    vida[1] += 1
    foto("passou")
    t += 2400
    vida.update({3: 13, 4: 13})
    foto("dormiu")
    vida.update({4: -30, 5: -32})
    foto("zero", [5])
    xp = {k: x + 54 * (k != 5) for k, x in xp.items()}
    foto("matou5", [5])
    return s


def achado(s, comeco):
    return next(x for x in m.comparar(s, V) if x[0].startswith(comeco))


def test_o_livro_sai_igual_e_os_10_por_cento_diferente():
    fora = [x[0] for x in m.comparar(partida(), V) if not x[3]]
    assert fora == ["10% a mais com atributo principal 16"]


def test_morto_que_ganha_experiencia_e_diferente():
    s = partida()
    s["matou5"]["xp"] = {k: x + 45 for k, x in s["zero"]["xp"].items()}
    assert not achado(s, "experiencia com um morto")[3]


def test_ogro_que_nao_morreu_fica_sem_medida():
    s = partida()
    s["matou6"]["xp"] = dict(s["antes"]["xp"])
    assert achado(s, "experiencia repartida")[2] is None


def test_quem_vivia_com_1_e_morreu_reprova():
    s = copy.deepcopy(partida())
    s["zero"]["mortos"] = [4, 5]
    assert not achado(s, "morre com 0")[3]


def test_cada_parada_tem_um_salvamento():
    assert sum("SaveGame" in x for _, x in m.fases()) == len(m.PARADAS)
    assert all(len(n) <= 8 for n in m.magias())


def test_nenhuma_parada_pede_save_alem_do_rodizio():
    assert {x.rsplit(",", 1)[1] for x in m.passos() if x.startswith("saves:")} == {"1"}


def test_o_conserto_sai_da_copia_quando_a_partida_acaba(tmp_path, monkeypatch):
    import roteiro_consertado as rc
    ov = tmp_path / "override"
    ov.mkdir()
    (ov / "HPCONBON.2DA").write_bytes(b"velho")
    monkeypatch.setattr(rc, "consertar", lambda *a, outros, **k: {n: (b"novo", "") for n in outros})
    with m.com_consertos(tmp_path, [m.Path("regeneracao_constituicao.tph"), m.Path("duas_armas.tph")]):
        assert (ov / "HPCONBON.2DA").read_bytes() == b"novo" and (ov / "stylbonu.2da").exists()
    assert [x.name for x in ov.iterdir()] == ["HPCONBON.2DA"] and (ov / "HPCONBON.2DA").read_bytes() == b"velho"
