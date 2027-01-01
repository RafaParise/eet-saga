"""prazos_originais.tph com WeiDU de verdade num jogo de mentira: cada nivel com o prazo do original, nada mais muda no feitico, e instalar de novo da no mesmo."""
import shutil
import struct
import subprocess
from pathlib import Path

import pytest

import consertos_textos as c
import prazos_originais as p
from lojas_itens import Leitor

RAIZ = Path(__file__).resolve().parent.parent
COPIA = next((z for n in ("tel-l20", "leva20", "leva19") if ((z := Path.home() / f"Jogos/_prova-{n}") / "chitin.key").exists()), Path("sem-copia"))
com_jogo = pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")


@pytest.fixture(scope="module")
def jogo(tmp_path_factory):
    t, l = tmp_path_factory.mktemp("jogo"), Leitor(COPIA)
    for d in ("override", "lang/pt_BR", "univo_eet/lib", "data"):
        (t / d).mkdir(parents=True)
    k = bytearray((COPIA / "chitin.key").read_bytes()[:24])
    struct.pack_into("<IIII", k, 8, 0, 0, 24, 24)
    (t / "chitin.key").write_bytes(k)
    shutil.copy(COPIA / "lang/pt_BR/dialog.tlk", t / "lang/pt_BR/dialog.tlk")
    (t / "lang/en_US").symlink_to("pt_BR")
    for n in p.CERTO:
        (t / f"override/{n}.spl").write_bytes(l.ler(n, "spl"))
    for n in ("prazos_originais", "consertos_textos"):
        shutil.copy(RAIZ / f"mods/univo_eet/lib/{n}.tph", t / "univo_eet/lib")
    inc = "INCLUDE ~univo_eet/lib/prazos_originais.tph~\n"  # por cima do 2800, como na instalacao
    (t / "m.tp2").write_text("BACKUP ~univo_eet/backup~\nAUTHOR ~u~\nBEGIN ~t~\nINCLUDE ~univo_eet/lib/consertos_textos.tph~\nBEGIN ~a~\n" + inc + "BEGIN ~b~\n" + inc)
    (t / "WeiDU.log").touch()
    le = lambda: {n: (t / f"override/{n}.spl").read_bytes() for n in p.CERTO}  # noqa: E731
    voltas = [le()]
    for v in ("0", "1", "2"):
        r = subprocess.run(["weidu", "m.tp2", "--force-install", v, "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                           cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=300)
        assert r.returncode == 0 and "ERROR" not in r.stdout and "WARNING" not in r.stdout, r.stdout[-2500:]
        voltas.append(le())
    return t, voltas


@com_jogo
def test_antes_reprova_e_depois_passa(jogo, capsys):
    assert p.main([str(jogo[0])]) == 0, capsys.readouterr().out
    l = Leitor(COPIA)
    if p.main([str(COPIA)]) == 0:
        pytest.skip("a copia ja tem o 2820")
    for n in p.CERTO:
        assert p.julgar(n, jogo[1][0][n], l.txt(struct.unpack_from("<i", jogo[1][0][n], 0x50)[0])), n


@com_jogo
def test_de_novo_da_no_mesmo(jogo):
    assert jogo[1][2] == jogo[1][3]


@com_jogo
def test_a_regua_de_texto_aceita_os_tres(jogo):
    """a mesma conta do consertos_textos.py: duracao, salvamento, ajuste e resistencia do texto contra o arquivo"""
    l, ids = Leitor(jogo[0]), c.t.f.projeteis(Leitor(COPIA))
    for n in p.CERTO:
        texto = l.txt(struct.unpack_from("<i", jogo[1][2][n], 0x50)[0])
        assert not {k: v for k, v in (c.t.comparar(l, ids, n, texto) or {}).items() if k in c.t.DE_TODOS}, n
        assert "Permanente" not in texto and "4 horas" not in texto


@com_jogo
@pytest.mark.parametrize("n", p.CERTO)
def test_so_o_prazo_muda(jogo, n):
    a, d = jogo[1][0][n], jogo[1][2][n]
    velho, novo = p.formas(a), p.formas(d)
    assert [x for x, _ in novo] == ([1] if n == "iwwi620" else list(range(1, 31)))
    limpa = lambda e: e[3] if e[0] not in p.CERTO[n][2] else e[3][:12] + e[3][18:]  # noqa: E731
    for _, es in novo:
        assert [limpa(e) for e in es] == [limpa(e) for e in velho[0][1]]
    fo, fd = struct.unpack_from("<I", a, 0x6A)[0], struct.unpack_from("<I", d, 0x6A)[0]
    g = struct.unpack_from("<H", a, 0x70)[0]
    assert a[fo:fo + 0x30 * g] == d[fd:fd + 0x30 * g]  # os efeitos de quem lanca
    assert a[8:0x50] + a[0x54:0x68] == d[8:0x50] + d[0x54:0x68]
    ha, hd = struct.unpack_from("<I", a, 0x64)[0], struct.unpack_from("<I", d, 0x64)[0]
    for i in range(len(novo)):  # alcance, projetil, alvo e icone de cada forma
        h = d[hd + 0x28 * i:hd + 0x28 * (i + 1)]
        assert h[:0x10] + h[0x12:0x20] + h[0x22:] == a[ha:ha + 0x10] + a[ha + 0x12:ha + 0x20] + a[ha + 0x22:ha + 0x28]
    assert len(d) == fd + 0x30 * (g + sum(len(es) for _, es in novo))


def feitico(formas):
    """um .spl so com o que o conferidor le: {nivel: [(efeito, quando, segundos)]}"""
    b = bytearray(0x72)
    struct.pack_into("<IHI", b, 0x64, 0x72, len(formas), 0x72 + 0x28 * len(formas))
    i, fim = 0, b""
    for nv, es in formas.items():
        h = bytearray(0x28)
        struct.pack_into("<H", h, 0x10, nv)
        struct.pack_into("<HH", h, 0x1E, len(es), i)
        b += h
        i += len(es)
        for op, q, s in es:
            fim += struct.pack("<H10xBxI30x", op, q, s)
    return bytes(b + fim)


def test_o_conferidor_pega_o_erro():
    t = "x\nDuração: 3 rodadas + 1 rodada/nível\ny"
    certo = {n: [(177, 0, 18 + 6 * n)] for n in range(1, 31)}
    assert p.julgar("iwin968", feitico(certo), t) == []
    assert p.julgar("iwin968", feitico(certo | {7: [(177, 1, 0)]}), t)  # um nivel sem fim
    assert p.julgar("iwin968", feitico(certo | {30: [(177, 0, 192)]}), t)
    assert p.julgar("iwin968", feitico({1: [(177, 0, 24)]}), t)  # uma forma so
    assert p.julgar("iwin968", feitico(certo), "Duração: Permanente")
