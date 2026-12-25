"""Testes da guarda sem mapa: o bloco entra no topo uma vez só, o resto não muda, e os originais voltam."""
import provar_guarda_sem_mapa as t

BLOCO = b"SC\nCR\nCO\nguarda\nCO\nRS\nRS\nCR\nSC\n"
VELHO = b"SC\nCR\nCO\nvelho\nCO\nRS\nRS\nCR\nSC\n"


def test_bloco_no_topo_uma_vez_e_o_resto_igual():
    novo = t.poe(VELHO, BLOCO)
    assert novo.index(b"guarda") < novo.index(b"velho") and novo.endswith(VELHO[3:]) and t.poe(novo, BLOCO) == novo


def test_devolve_os_originais(monkeypatch, tmp_path):
    copia = tmp_path / "_prova-x"
    (copia / "override").mkdir(parents=True)
    monkeypatch.setattr(t, "CASA", tmp_path / "casa")
    (tmp_path / "casa/_prova-x").mkdir(parents=True)
    (tmp_path / "casa/_prova-x/baldur.bcs").write_bytes(VELHO)
    (copia / "override/baldur.bcs").write_bytes(t.poe(VELHO, BLOCO))
    t.devolve(copia)
    assert (copia / "override/baldur.bcs").read_bytes() == VELHO and not (tmp_path / "casa/_prova-x").exists()
