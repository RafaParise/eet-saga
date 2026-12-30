"""P304: a regra por nivel e o julgamento reprovam o que esta errado"""
import medir_racas_em_jogo as m


def test_regra_do_livro():
    assert [m.regra((n, 0, 0)) for n in (1, 3, 4, 8, 9, 30)] == [20, 20, 25, 45, 50, 50] and m.regra((3, 8, 0)) == 45


def test_julgar():
    certo = {n: (20, m.regra(z) - 20) for n, (_, z) in m.GNOMOS.items()}
    antes = {n: (1420, 828) for n in m.ANDAM}
    anda = lambda sem, com, barbaro: {n: (1420 + {None: sem, "UVS_MBOS": com, "SPCL151": barbaro}[z], 828) for n, z in m.ANDAM.items()}  # noqa: E731
    ok = lambda *x: [z for z, _ in m.julgar(*x)]  # noqa: E731
    assert all(ok(certo, certo, {**antes, "gorion": (0, 0)}, anda(360, 400, 440)))
    assert ok(certo, certo, antes, anda(660, 700, 740))[-1] is None  # chegou no fim da rua: a conta nao vale
    assert ok(certo, certo, antes, anda(360, 400, 360))[-1] is None  # a regua nao enxerga nem o barbaro
    dobrou = {n: (20, 2 * b) for n, (_, b) in certo.items()}
    assert ok(certo, dobrou, antes, anda(360, 400, 440)).count(False) == sum(b > 0 for _, b in certo.values())
    assert ok(certo, certo, antes, anda(360, 360, 440))[-1] is False and ok(certo, certo, antes, antes)[-1] is None
    assert ok({}, certo, antes, anda(360, 400, 440))[0] is None


def test_nome_de_criatura_cabe_no_motor():
    assert all(len(n) <= 8 for n in [*m.GNOMOS, *m.ANDAM])  # com 9 letras a criatura nao abre e o jogo morre (30/12)
