"""ler_discussoes.py sem rede: robots, texto, trecho sem citacao repetida e paginas da mesma discussao"""
import ler_discussoes as d

PAG = '<html><head><link rel="canonical" href="https://f.x/discussion/7/best/p2"></head><nav>menu Monk</nav><p>First. The Monk is weak. Why? No armor. End.</p><p>The Monk is weak.</p></html>'


def prepara(monkeypatch, tmp_path, robots=""):
    monkeypatch.setattr(d, "GUARDA", tmp_path)
    monkeypatch.setattr(d, "PAUSA", 0)
    pedidos = []

    def abre(u):
        pedidos.append(u)
        if "recusa" in u:
            raise OSError("403")
        return u, robots if u.endswith("robots.txt") else PAG
    monkeypatch.setattr(d, "abre", abre)
    return pedidos


def test_baixa_uma_vez_e_acha_a_mesma_discussao(monkeypatch, tmp_path):
    p = prepara(monkeypatch, tmp_path)
    us = ["https://f.x/discussion/comment/1", "https://f.x/discussion/comment/2"]
    assert d.baixar(us) == 0 and d.baixar(us) == 0
    assert len(p) == 3   # robots uma vez, cada pagina uma vez
    assert [len(v) for v in d.repetidas().values()] == [2] and "https://f.x/discussion/7/best" in d.repetidas()


def test_robots_e_recusa_saem_1(monkeypatch, tmp_path):
    p = prepara(monkeypatch, tmp_path, "User-agent: *\nDisallow: /discussion/")
    assert d.baixar(["https://f.x/discussion/1"]) == 1 and len(p) == 1
    assert d.baixar(["https://f.x/recusa"]) == 1 and not list(tmp_path.glob("*.txt"))


def test_trecho_com_contexto_sem_repetir_nem_menu(monkeypatch, tmp_path):
    prepara(monkeypatch, tmp_path)
    d.baixar(["https://f.x/discussion/1"])
    assert [t for _, t in d.trechos("monk")] == ["First. The Monk is weak. Why? No armor."]
    assert d.trechos("monk", ["outro_nome"]) == []
