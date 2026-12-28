"""provar_pericias_iwd2: quem deve passar em cada conversa, e a condicao certa para cada pericia; sem abrir o jogo"""
import provar_pericias_iwd2 as p


def test_espera():
    assert {q: p.ESPERA[q] for q in ("uvpc0", "uvpc1", "uvpc2", "uvpc3")} == {"uvpc0": (1, 0), "uvpc1": (1, 0), "uvpc2": (1, 0), "uvpc3": (0, 1)}
    for n in (2, 7, 15):
        assert p.ESPERA[f"uvpd{n:02d}c"] == (1, 0) and p.ESPERA[f"uvpd{n:02d}s"] == (0, 1)


def test_cada_um_e_medido_pela_propria_pericia():
    t = p.roteiro()
    for q, (_, _, n) in p.QUEM.items():
        blocos = [b for b in t.split("END") if f'SetGlobal("{q.upper()}P"' in b or f'SetGlobal("{q.upper()}F"' in b]
        assert len(blocos) == 2 and all(f"UVP{n:02d}" in b and b.count("UVP0") + b.count("UVP1") >= 1 for b in blocos)
        assert not any(f"UVP{m:02d}" in b for b in blocos for m in (2, 4, 7, 15) if m != n)
    assert all(len(q) <= 8 for q in p.QUEM)


def test_toda_pericia_muda_tem_conversa_ou_usos():
    assert set(p.MUDOS) - {1} == {n for _, _, n in p.QUEM.values()}
