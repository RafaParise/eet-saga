"""2290 com WeiDU de verdade, num jogo de mentira: as quatro barreiras ganham o fogo e o frio magicos, nada mais muda e instalar de novo da no mesmo."""
import shutil
import struct
import subprocess
from pathlib import Path

import pytest

import conferir_magias_que_valem as c
from lojas_itens import Leitor

COPIA = Path.home() / "Jogos/_prova-virtude"
LIB = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib/magias_que_valem.tph"
FICA = ("sppr210", "spwi304")


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_instala_duas_vezes_e_so_mexe_no_que_deve(tmp_path):
    t, l = tmp_path, Leitor(COPIA)
    for d in ("override", "lang/pt_BR", "m/lib", "data"):
        (t / d).mkdir(parents=True)
    k = bytearray((COPIA / "chitin.key").read_bytes()[:24])
    struct.pack_into("<IIII", k, 8, 0, 0, 24, 24)
    (t / "chitin.key").write_bytes(k)
    shutil.copy(COPIA / "lang/pt_BR/dialog.tlk", t / "lang/pt_BR/dialog.tlk")
    (t / "lang/en_US").symlink_to("pt_BR")
    if c.faltas(COPIA) == []:
        pytest.skip("a copia ja tem o 2290")
    for n in (*c.BARREIRAS, *FICA):
        (t / f"override/{n}.spl").write_bytes(l.ler(n, "spl"))
    antes = {p.name: p.read_bytes() for p in (t / "override").iterdir()}
    assert len(c.faltas(t)) > 200  # 4 magias, 30 niveis, 2 efeitos
    shutil.copy(LIB, t / "m/lib")
    inc = "INCLUDE ~m/lib/magias_que_valem.tph~\n"
    (t / "m/m.tp2").write_text("BACKUP ~m/backup~\nAUTHOR ~u~\nBEGIN ~a~\n" + inc + "BEGIN ~b~\n" + inc)
    (t / "WeiDU.log").touch()
    voltas = []
    for k in ("0", "1"):
        r = subprocess.run(["weidu", "m/m.tp2", "--force-install", k, "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                           cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=300)
        assert r.returncode == 0 and "ERROR" not in r.stdout, r.stdout[-1500:]
        assert c.faltas(t) == []
        voltas.append({p.name: p.read_bytes() for p in (t / "override").iterdir()} | {"tlk": (t / "lang/pt_BR/dialog.tlk").read_bytes()})
    assert voltas[0] == voltas[1]
    assert {n for n in antes if voltas[0][n] != antes[n]} == {f"{n}.spl" for n in c.BARREIRAS}
    for n in c.BARREIRAS:  # os efeitos de antes seguem todos, na mesma ordem
        a, d = (c.niveis(x[f"{n}.spl"]) for x in (antes, voltas[0]))
        assert a == [[e for e in h if c.op(e) not in (84, 85) and c.op(e) != 206 and c.tiradas([e]) not in ([c.GEMEA[n]], ["sppr210"])] for h in d]


def magia(efeitos):
    d = bytearray(0x72)
    struct.pack_into("<IHI", d, 0x64, 0x72, 1, 0x72 + 40)
    h = bytearray(40)
    struct.pack_into("<HH", h, 0x1E, len(efeitos), 0)
    return bytes(d + h) + b"".join(struct.pack("<HBBii", o, 1, 0, v, 0) + struct.pack("<I", p) + bytes(32) for o, v, p in efeitos)


def test_o_conferidor_reprova_cada_defeito():
    certo = [(30, 20, 60), (84, 20, 60), (28, 20, 60), (85, 20, 60)]
    assert c.da_barreira(magia(certo), 20) == []
    assert c.da_barreira(magia([certo[0], certo[2]]), 20)
    assert c.da_barreira(magia(certo + certo[1:2]), 20)
    assert c.da_barreira(magia([certo[0], (84, 75, 60), *certo[2:]]), 20)
    assert c.da_barreira(magia([*certo[:3], (85, 20, 6)]), 20)
    assert c.da_barreira(magia(certo), 20, ("sppr223", "spwi232"))
    assert c.da_barreira(magia(certo), 20, (), ("sppr210",))
    assert c.da_barreira(magia([*certo, (206, 0, 60)]), 20) and c.da_barreira(magia([*certo, (206, 0, 6)]), 20, (), ("",))
    assert c.da_barreira(magia([*certo, (206, 0, 60)]), 20, (), ("",)) == []
    assert c.da_barreira(magia(certo), 75) and c.da_barreira(magia([]), 20)


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_a_lista_do_que_a_barreira_cobre_sai_do_jogo():
    l = Leitor(COPIA)
    assert c.so_fogo_e_frio(l) == {"sppr210": 50, "sppr223": 20, "spwi232": 20, "sppr306": 100, "spwi319": 100, "spwi320": 100}
    assert c.cobertas(l) == c.COBRE
