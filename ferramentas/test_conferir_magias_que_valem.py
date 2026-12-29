"""2290 com WeiDU de verdade, num jogo de mentira: fogo e frio, comuns e magicos, nunca passam de 100, nada mais muda e instalar de novo da no mesmo."""
import shutil
import struct
import subprocess
from pathlib import Path

import pytest

import conferir_magias_que_valem as c
from lojas_itens import Leitor

COPIA = Path.home() / "Jogos/_prova-virtude"
LIB = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib/magias_que_valem.tph"
COPIAS = ("uvba05bn", "uvba05a4", "uvba05dg", "dwsp306", "dwsw319", "dwsw320")
FICA = ("spwi304", "uvpm04fi", "uvmg05z", "uvba05az")  # nada com isso, ou so citam as oito
TOQUE = ("spwi102", "dwsw102")  # a Armadura e a copia
PARTES = {"uvref30", "uvref84", "uvref28", "uvref85", "uvrrfo", "uvrrfr", "uvrmfo", "uvrmfr", "uvrpfo", "uvrpfr"}


def instalar(t, k):
    r = subprocess.run(["weidu", "m/m.tp2", "--force-install", k, "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                       cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=300)
    assert r.returncode == 0 and "ERROR" not in r.stdout, r.stdout[-2500:]


@pytest.fixture(scope="module")
def jogo(tmp_path_factory):
    if not (COPIA / "chitin.key").exists():
        pytest.skip("precisa do jogo")
    t, l = tmp_path_factory.mktemp("j"), Leitor(COPIA)
    for d in ("override", "lang/pt_BR", "m/lib", "data"):
        (t / d).mkdir(parents=True)
    k = bytearray((COPIA / "chitin.key").read_bytes()[:24])
    struct.pack_into("<IIII", k, 8, 0, 0, 24, 24)
    (t / "chitin.key").write_bytes(k)
    shutil.copy(COPIA / "lang/pt_BR/dialog.tlk", t / "lang/pt_BR/dialog.tlk")
    (t / "lang/en_US").symlink_to("pt_BR")
    if l.ler("uvref30", "spl"):
        pytest.skip("a copia ja tem o 2290")
    for n in (*c.VALE, *COPIAS, *FICA, *TOQUE):
        (t / f"override/{n}.spl").write_bytes(l.ler(n, "spl"))
    for n in ("scrl67", "z0ring78"):
        (t / f"override/{n}.itm").write_bytes(l.ler(n, "itm"))
    shutil.copy(LIB, t / "m/lib")
    inc = "INCLUDE ~m/lib/magias_que_valem.tph~\n"
    (t / "m/m.tp2").write_text("BACKUP ~m/backup~\nAUTHOR ~u~\nBEGIN ~a~\n" + inc + "BEGIN ~b~\n" + inc)
    (t / "WeiDU.log").touch()
    foto = lambda: {p.name.lower(): p.read_bytes() for p in (t / "override").iterdir()} | {"tlk": (t / "lang/pt_BR/dialog.tlk").read_bytes()}  # noqa: E731
    voltas, antes = [foto()], len(c.faltas(t))
    for k in ("0", "1"):
        instalar(t, k)
        voltas.append(foto())
    return t, voltas, antes


def test_conserta_tudo_e_o_conferidor_acusava_antes(jogo):
    t, _, antes = jogo
    assert antes > 200 and c.faltas(t) == []


def test_as_copias_entram_na_familia(jogo):
    assert set(c.familia(Leitor(jogo[0]))) == {*c.VALE, *COPIAS}


def test_instalar_de_novo_da_no_mesmo_e_so_mexe_no_que_deve(jogo):
    _, (antes, uma, duas), _ = jogo
    assert uma == duas
    assert {n for n in uma if uma[n] != antes.get(n)} == {f"{n}.spl" for n in (*c.VALE, *COPIAS, *PARTES, *TOQUE)} | {"scrl67.itm", "tlk"}


def test_os_outros_efeitos_seguem_na_mesma_ordem(jogo):
    _, (antes, uma, _), _ = jogo
    limpa = lambda es: [e for e in es if c.op(e) not in (*c.KINDS, 326, 206, 321)]  # noqa: E731
    for n in (*c.VALE, *COPIAS):
        a, d = (c.cab(x[f"{n}.spl"]) for x in (antes, uma))
        assert [(k, limpa(es)) for k, es in a] == [(k, limpa(es)) for k, es in d]
        for _, es in d:  # tirar vem antes de tudo, senao a magia levaria embora o que acabou de lancar
            ops = [c.op(e) for e in es]
            assert ops[:ops.count(321)] == [321] * ops.count(321)
            assert all(e[12] == 1 for e in es if c.op(e) == 326)


def test_a_armadura_so_muda_quem_recebe(jogo):
    """fora o alvo do cabecalho e o dos efeitos, nenhum byte muda; antes, a magia, a copia e o pergaminho reprovavam"""
    t, (antes, uma, _), _ = jogo
    mudou = lambda n: {i for i, (a, b) in enumerate(zip(antes[n], uma[n])) if a != b}  # noqa: E731
    for n in TOQUE:
        d = antes[f"{n}.spl"]
        o, f = struct.unpack_from("<I", d, 0x64)[0], struct.unpack_from("<I", d, 0x6A)[0]
        assert len(d) == len(uma[f"{n}.spl"]) and mudou(f"{n}.spl") == {o + 0xC} | {z + 2 for z in range(f, len(d), 48) if d[z + 2] == 1}
    assert mudou("scrl67.itm") == {struct.unpack_from("<I", antes["scrl67.itm"], 0x64)[0] + 0xC}

    class Falso:
        def __init__(self, arq): self.arq = arq
        def ler(self, n, ext): return self.arq.get(f"{n}.{ext}", b"")
        def txt(self, r): return Leitor(t).txt(r)
    assert c.armadura(Falso(uma)) == [] and len(c.armadura(Falso(antes))) >= 5
    for n in (*(f"{x}.spl" for x in TOQUE), "scrl67.itm"):
        assert c.armadura(Falso(uma | {n: antes[n]})), n


def test_sem_uma_trava_o_conferidor_reprova(jogo):
    """tira uma trava de cada vez (321, 206 ou 326): o conferidor tem de acusar todas"""
    arq = {n[:-4]: b for n, b in jogo[1][1].items() if n.endswith(".spl")}
    base = c.familia(Leitor(jogo[0]))
    assert c.numeros(lambda n: arq.get(n, b""), base) == []
    sem, vistas = [], 0
    for n in (*c.VALE, *sorted(PARTES)):
        d = arq[n]
        o, q, f = struct.unpack_from("<IHI", d, 0x64)
        qe, ie = struct.unpack_from("<HH", d, o + 40 * (q - 1) + 0x1E)
        for z in range(f + 48 * ie, f + 48 * (ie + qe), 48):
            e = d[z:z + 48]
            if c.op(e) in (206, 321, 326) and c.res(e).startswith("uvr"):
                b = d[:z + 20] + b"uvnada\0\0" + d[z + 28:]
                vistas += 1
                if not c.numeros(lambda x: b if x == n else arq.get(x, b""), base):
                    sem.append((n, c.op(e), c.res(e)))
    assert vistas > 32 and sem == []


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_a_lista_das_que_so_dao_fogo_e_frio_sai_do_jogo():
    assert c.so_fogo_e_frio(Leitor(COPIA)) == {n: max(v) for n, v in c.VALE.items() if n not in c.FORTE}
