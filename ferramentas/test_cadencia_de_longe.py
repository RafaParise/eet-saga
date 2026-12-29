"""2270 com WeiDU de verdade, num jogo de mentira: o arco comum, o de 3, o de 4, a besta de repeticao, o dardo de Zilzanzer e o arco sem cadencia; nada mais muda e instalar de novo da no mesmo."""
import re
import shutil
import struct
import subprocess
from pathlib import Path

import pytest

import cadencia_de_longe as c
from lojas_itens import Leitor
from test_gerar_arremesso import COPIA

LIB = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib/armas_de_longe.tph"
MEXE = {"bow01", "bow14", "bowmess", "ulbow4a", "ulbow5a", "uhxbw5a", "z5bwhxhb", "dartzil", "z0bowcag", "z0bowsrs", "bdbow05"}
FICA = {"slng01", "xbow01", "xbow06", "dart01", "sw1h01", "dagg05", "bownon"}


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_instala_duas_vezes_e_so_mexe_no_que_deve(tmp_path):
    t, l = tmp_path, Leitor(COPIA)
    for d in ("override", "lang/pt_BR", "m/lib", "data"):
        (t / d).mkdir(parents=True)
    k = bytearray((COPIA / "chitin.key").read_bytes()[:24])  # um jogo sem nada nos .bif: a varredura le so o que esta aqui
    struct.pack_into("<IIII", k, 8, 0, 0, 24, 24)
    (t / "chitin.key").write_bytes(k)
    shutil.copy(COPIA / "lang/pt_BR/dialog.tlk", t / "lang/pt_BR/dialog.tlk")
    (t / "lang/en_US").symlink_to("pt_BR")  # o WeiDU grava o texto na primeira lingua que acha
    tem = {n for n in MEXE | FICA if l.ler(n, "itm")}
    assert len(tem & MEXE) >= 9 and len(tem & FICA) >= 5
    for n in tem:
        (t / f"override/{n}.itm").write_bytes(l.ler(n, "itm"))
    (t / "override/weapprof.2da").write_bytes(l.ler("weapprof", "2da"))
    antes = {p.name: p.read_bytes() for p in (t / "override").iterdir()}
    assert c.faltas(t)
    shutil.copy(LIB, t / "m/lib")
    inc = "INCLUDE ~m/lib/armas_de_longe.tph~\n"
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
    depois = voltas[0]
    assert {n for n in antes if depois[n] != antes[n]} == {f"{n}.itm" for n in tem & MEXE} | {"weapprof.2da"}
    velhos, novos = (x["weapprof.2da"].decode("latin-1").split() for x in (antes, depois))
    assert [(a, b) for a, b in zip(velhos, novos, strict=True) if a != b] == [("2", "5")]
    for n in tem & MEXE:  # os efeitos de antes seguem todos, na mesma ordem, e os golpes tambem
        a, d = antes[n + ".itm"], depois[n + ".itm"]
        sem = [x for x in c.vestir(d) if x[4] not in c.VALOR]
        assert [x for x in sem if x[0] != 1] == [x for x in c.vestir(a) if x[0] != 1]
        o, q = struct.unpack_from("<IH", a, 0x64)
        assert d[o:o + 56 * q][:30] == a[o:o + 56 * q][:30]


def item(cat, efeitos, marcas=4):
    d = bytearray(0x72)
    d[:4] = b"ITM "
    struct.pack_into("<IH", d, 0x18, marcas, cat)
    struct.pack_into("<IHH", d, 0x6A, 0x72, 0, len(efeitos))
    return bytes(d) + b"".join(struct.pack("<HBBiiBBIBB8s20s", op, 1, 0, p1, p2, 2, 0, 0, 100, 0, r, b"") for op, p1, p2, r in efeitos)


def test_o_conferidor_reprova_cada_defeito():
    certo = [(1, 2, 1, b"")] + [(177, k, 5, b"UVARCP") for k in c.GUERREIROS]
    assert c.faltas_do_item(item(0x0F, certo), "") == []
    assert c.faltas_do_item(item(0x0F, certo[1:] + certo[:1]), "")  # a base depois do treino apaga o treino
    assert c.faltas_do_item(item(0x0F, certo[:-1]), "")
    assert c.faltas_do_item(item(0x0F, [(1, 3, 1, b"")] + certo[1:]), "")  # arco de 3 com o .eff do de 2
    assert c.faltas_do_item(item(0x0F, []), "") and not c.faltas_do_item(item(0x0F, [], 0), "")
    assert c.faltas_do_item(item(0x1B, [(1, 3, 1, b"")]), "") and not c.faltas_do_item(item(0x1B, [(1, 2, 1, b"")]), "- 2 ataques por rodada")
    assert c.faltas_do_item(item(0x1B, [(1, 2, 1, b"")]), "- 3 ataques por rodada")


def test_o_conferidor_dos_gigantes_aceita_so_o_treino_do_arco():
    from bonecos_gigantes import sem_cor
    antes = item(0x0F, [(1, 2, 1, b"")])
    assert sem_cor(item(0x0F, [(1, 2, 1, b""), (177, 2, 5, b"UVARCP")])) == sem_cor(antes)
    assert sem_cor(item(0x0F, [(1, 2, 1, b""), (177, 2, 5, b"OUTRO")])) != sem_cor(antes)
    assert sem_cor(item(0x0F, [(1, 3, 1, b"")])) != sem_cor(antes)


def test_a_ordem_na_montagem():
    """depois das classes (2190 escreve o texto do Arqueiro) e antes do 2230, que le os textos"""
    o = re.search(r'ORDEM="([^"]+)"', Path(__file__).with_name("instalar_na_prova.sh").read_text(encoding="utf-8"))[1].split()
    assert o.index("2190") < o.index("2270") < o.index("2230")
