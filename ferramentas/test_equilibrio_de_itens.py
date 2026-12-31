"""2420 com WeiDU de verdade num jogo de mentira: o numero novo em toda copia, no efeito e no texto; o vizinho de mesmo nome nao muda; instalar de novo da no mesmo."""
import shutil
import struct
import subprocess
from pathlib import Path

import pytest

import equilibrio_de_itens as q
from lojas_itens import Leitor

COPIA = Path.home() / "Jogos/_prova-congelada"  # a leva: tem o 2270 e o 2300, de que este depende
LIB = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib"


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_a_tabela_inteira_e_duas_vezes_da_no_mesmo(tmp_path):
    t, l = tmp_path, Leitor(COPIA)
    for d in ("override", "lang/pt_BR", "univo_eet/lib", "data"):
        (t / d).mkdir(parents=True)
    k = bytearray((COPIA / "chitin.key").read_bytes()[:24])
    struct.pack_into("<IIII", k, 8, 0, 0, 24, 24)
    (t / "chitin.key").write_bytes(k)
    shutil.copy(COPIA / "lang/pt_BR/dialog.tlk", t / "lang/pt_BR/dialog.tlk")
    (t / "lang/en_US").symlink_to("pt_BR")
    de, ja = q.copias(l), "#2420 " in (COPIA / "WeiDU.log").read_text(encoding="utf-8", errors="replace")
    assert set(de.values()) == set(q.MUDA) and len(de) >= 70
    for n in (*de, *q.OUTROS, "clck31"):
        (t / f"override/{n}.itm").write_bytes(l.ler(n, "itm"))
    for n in ("highhedg", "ribald"):
        (t / f"override/{n}.sto").write_bytes(l.ler(n, "sto"))
    for n in ("trigger", "action", "object", "ea", "general", "race", "class", "specific", "gender", "align"):
        if b := l.ler(n, "ids"):
            (t / f"override/{n}.ids").write_bytes(b)
    (t / "override/baldur.bcs").write_bytes(b"SC\nSC\n")
    antes = {p.name: p.read_bytes() for p in (t / "override").iterdir()}
    for x in ("equilibrio_de_itens.tph", "capa_no_ribald.baf", "lojas.tpa", "vender.tpa"):
        shutil.copy(LIB / x, t / "univo_eet/lib")
    inc = "INCLUDE ~univo_eet/lib/equilibrio_de_itens.tph~\n"
    (t / "m.tp2").write_text("BACKUP ~univo_eet/backup~\nAUTHOR ~u~\nBEGIN ~a~\n" + inc + "BEGIN ~b~\n" + inc)
    (t / "WeiDU.log").touch()
    voltas = []
    for k in ("0", "1"):
        r = subprocess.run(["weidu", "m.tp2", "--force-install", k, "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                           cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=300)
        assert r.returncode == 0 and "ERROR" not in r.stdout, r.stdout[-2500:]
        voltas.append({p.name.lower(): p.read_bytes() for p in (t / "override").iterdir()} | {"tlk": (t / "lang/pt_BR/dialog.tlk").read_bytes()})
    assert voltas[0] == voltas[1]
    novo = Leitor(t)
    for n, b in de.items():
        assert q.erros_do_item(novo.ler(n, "itm"), b, q.descricao(novo, n)) == [], n
        assert ja or n != b or q.erros_do_item(l.ler(n, "itm"), b, q.descricao(l, n)), n  # antes estava errado
    assert ja or list(q.critico_calado(l))
    assert list(q.critico_calado(novo)) == []
    assert all(voltas[0][f"{n}.itm"] == antes[f"{n}.itm"] for n in (*q.OUTROS, "clck31"))
    assert b"clck31" not in voltas[0]["highhedg.sto"].lower() and voltas[0]["ribald.sto"].lower().count(b"clck31") == 1
    assert voltas[0]["baldur.bcs"].lower().count(b"uv_tem_clck31b") == 2  # o gatilho e a acao, uma vez so


def test_motivos_tem_texto():
    m = q.json.loads(q.MOTIVOS.read_text(encoding="utf-8"))
    assert m and all(len(v) > 25 for v in m.values())


def test_item_juntado_pelo_enxuga_se_acha_pelo_que_ficou():
    import struct
    from types import SimpleNamespace

    import equilibrio_de_itens as q
    item = lambda n: bytes(12) + struct.pack("<i", n) + bytes(0x80)  # noqa: E731
    pasta = {b: item(1000 + i) for i, b in enumerate(q.MUDA) if b != "rgcirc01"} | {"band03": item(77)}
    l = SimpleNamespace(ler=lambda n, _: pasta.get(n, b""), nomes=lambda _: list(pasta))
    assert q.copias(l, {"rgcirc01": "band03"})["band03"] == "rgcirc01"
