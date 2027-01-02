"""entregas_certas.py: o poder que chega a quem entra ja no nivel e o do proprio kit, aberto elo por elo"""
import shutil
import struct
import subprocess
from pathlib import Path

import entregas_certas as e
import pytest
from test_feiticos_repetidos import spl


def com_nome(b, n):
    b = bytearray(b)
    struct.pack_into("<i", b, 8, n)
    return bytes(b)


PODER = {"passo": com_nome(spl((17, 5, 0, "")), 10), "salto": com_nome(spl((17, 5, 0, "")), 11)}
ANTES = {"uvlv00": spl((326, 20, 105, "UVLV00A")), "uvlv00a": spl((326, 10, 241, "UVLV00B"), (326, 4, 241, "UVLV00C")), "uvlv00b": spl((171, 0, 0, "PASSO")), "uvlv00c": spl((171, 0, 0, "SALTO"))}
TROCA = {"uvlv00b": "uvlv00c"}
HOJE = {k: v for k, v in ANTES.items() if k != "uvlv00b"} | {"uvlv00a": spl((326, 10, 241, "UVLV00C"), (326, 4, 241, "UVLV00C"))}


def le(d):
    return lambda n: (d | PODER).get(n, b"")


def test_acusa_o_poder_trocado_e_so_ele():
    falta, sobra = e.compara(le(ANTES), le(HOJE), TROCA)
    assert [r for _, r in falta] == ["passo"] and [r for _, r in sobra] == ["salto"]
    assert e.compara(le(ANTES), le(ANTES), TROCA) == ({}, {})


def test_conserto_devolve_o_elo_e_acerta_quem_o_chama():
    volta, muda = e.consertos(ANTES, le(HOJE), TROCA)
    assert volta == ["uvlv00b"] and list(muda) == ["uvlv00a"] and [r for _, r in muda["uvlv00a"]] == ["uvlv00b"]
    b = bytearray(HOJE["uvlv00a"])
    for i, r in muda["uvlv00a"]:
        b[i + 20:i + 28] = r.upper().encode().ljust(8, b"\0")
    novo = HOJE | {"uvlv00a": bytes(b), "uvlv00b": ANTES["uvlv00b"]}
    assert e.compara(le(ANTES), le(novo), TROCA) == ({}, {})
    assert e.consertos(ANTES, le(novo), TROCA)[1] == {}  # de novo: nada a fazer


def test_peca_sem_nome_vale_pelo_que_faz():
    a, b = {"uvlv00": spl((326, 1, 1, "P31"))}, {"uvlv00": spl((326, 1, 1, "P33"))}
    assert e.compara(le(a | {"p31": spl((17, 5, 0, ""))}), le(b | {"p33": spl((17, 5, 0, ""))}), {}) == ({}, {})
    assert e.compara(le(a | {"p31": spl((17, 5, 0, ""))}), le(b | {"p33": spl((17, 6, 0, ""))}), {}) != ({}, {})


ZERO = Path.home() / "Jogos/_prova-zero"


@pytest.mark.skipif(not (ZERO / "univo_eet/backup/2750").is_dir(), reason="precisa da copia com o 2750")
def test_componente_com_o_weidu(tmp_path):
    """o que o montar escreve instala sem aviso, duas vezes da no mesmo, e cada poder entregue volta a ser o do kit"""
    import classes_do_livro as cl
    from enxuga import trocados
    from lojas_itens import Leitor
    from usos_uma_vez import sem_guarda
    l, troca, t = Leitor(ZERO), trocados(ZERO), tmp_path
    for d in ("override", "lang/pt_BR", "univo_eet"):
        (t / d).mkdir(parents=True)
    k = bytearray((ZERO / "chitin.key").read_bytes()[:24])
    struct.pack_into("<IIII", k, 8, 0, 0, 24, 24)
    (t / "chitin.key").write_bytes(k)
    shutil.copy(ZERO / "lang/pt_BR/dialog.tlk", t / "lang/pt_BR/dialog.tlk")
    (t / "lang/en_US").symlink_to("pt_BR")
    assert e.main(["montar", str(ZERO), str(t / "univo_eet/entregas_certas")]) == 0
    for n in l.nomes("spl"):
        if n.lower().startswith("uvlv"):
            (t / f"override/{n.lower()}.spl").write_bytes(l.ler(n, "spl"))
    inc = "INCLUDE ~univo_eet/entregas_certas/lista.tph~\n"
    (t / "m.tp2").write_text("BACKUP ~univo_eet/backup~\nAUTHOR ~u~\nBEGIN ~a~\n" + inc + "BEGIN ~b~\n" + inc)
    (t / "WeiDU.log").touch()
    vistos = []
    for c in ("0", "1"):
        p = subprocess.run(["weidu", "m.tp2", "--force-install", c, "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                           cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=100)
        assert p.returncode == 0 and "ERROR" not in p.stdout and "WARNING" not in p.stdout, p.stdout[-1500:]
        vistos.append({x.stem.lower(): x.read_bytes() for x in (t / "override").iterdir()})
    assert vistos[0] == vistos[1]
    m = cl.montar(l)
    l.over.update({f"{n}.spl": t / f"override/{n}.spl" for n in vistos[1] if n.startswith("uvlv")})
    g = sem_guarda(l)  # o 2970 poe uma marca antes do poder: le-se por baixo dela, como o conferidor
    hoje = lambda n: g.ler(n, "spl") or b""  # noqa: E731
    assert e.compara(lambda n: m.spl[n][0] if n in m.spl else hoje(n), hoje, troca) == ({}, {})
