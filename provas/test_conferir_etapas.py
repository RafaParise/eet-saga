"""conferir_etapas: acusa o que falta, o repetido e o sem dono"""
import conferir_etapas as m


def test_tudo_no_lugar():
    assert m.conferir({"1": {"P1": "eet: x"}, "4-r": {"P2": "ouvir"}}, {"P1", "P2"}) == ([], [])


def test_faltando_repetido_e_sem_dono():
    ruim, fechados = m.conferir({"1": {"P1": "eet"}, "2": {"P1": "eet", "P3": "alguem"}}, {"P1", "P2"})
    assert len(ruim) == 3 and fechados == ["P3"]


def test_so_os_vivos():
    assert m.abertos([{"id": "P1", "estado": "pronto"}, {"id": "P2", "estado": "copia"}, {"id": "P3", "estado": "fora"}]) == {"P2"}
