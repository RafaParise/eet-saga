"""2300, segunda parte, com WeiDU de verdade num jogo de mentira: a CA vai ao texto ou o texto a CA, nas copias uvj* tambem; o resto nao muda e instalar de novo da no mesmo."""
import shutil
import struct
import subprocess
from pathlib import Path

import pytest

import ca_como_o_texto as c
from lojas_itens import Leitor
from test_gerar_arremesso import COPIA

LIB = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib"
EFEITO, TEXTO = {"palhelm": 1, "fcaml01": 2, "helmsh": 1, "z0shld17": 3}, {"z0shld95": "+2 (nenhuma contra projéteis e perfuração)", "u2ham2a": "-1", "z0ringar": "+1", "z0staf84": "+1"}
FICA = ("helm03", "z0shldbu", "clck03")


def ca(d):
    o, i, n = struct.unpack_from("<IHH", d, 0x6A)
    return [struct.unpack_from("<ii", d, o + 48 * k + 4) for k in range(i, i + n) if struct.unpack_from("<H", d, o + 48 * k)[0] == 0]


def nome(d):
    return struct.unpack_from("<i", d, 12)[0]


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_efeito_e_texto_batem_e_duas_vezes_da_no_mesmo(tmp_path):
    t, l = tmp_path, Leitor(COPIA)
    for d in ("override", "lang/pt_BR", "univo_eet/lib", "data"):
        (t / d).mkdir(parents=True)
    k = bytearray((COPIA / "chitin.key").read_bytes()[:24])
    struct.pack_into("<IIII", k, 8, 0, 0, 24, 24)
    (t / "chitin.key").write_bytes(k)
    shutil.copy(COPIA / "lang/pt_BR/dialog.tlk", t / "lang/pt_BR/dialog.tlk")
    (t / "lang/en_US").symlink_to("pt_BR")
    base = {nome(l.ler(n, "itm")): n for n in (*EFEITO, *TEXTO)}
    copias = {n: base[nome(d)] for n in l.nomes("itm") if n.startswith("uvj") and len(d := l.ler(n, "itm")) > 0x71 and nome(d) in base}
    assert len(copias) >= 7
    de = {n: n for n in (*EFEITO, *TEXTO)} | copias
    for n in (*de, *FICA):
        (t / f"override/{n}.itm").write_bytes(l.ler(n, "itm"))
    antes = {p.stem: p.read_bytes() for p in (t / "override").iterdir()}
    shutil.copy(LIB / "ca_como_o_texto.tph", t / "univo_eet/lib")
    inc = "INCLUDE ~univo_eet/lib/ca_como_o_texto.tph~\n"
    (t / "m.tp2").write_text("BACKUP ~univo_eet/backup~\nAUTHOR ~u~\nBEGIN ~a~\n" + inc + "BEGIN ~b~\n" + inc)
    (t / "WeiDU.log").touch()
    voltas = []
    for k in ("0", "1"):
        r = subprocess.run(["weidu", "m.tp2", "--force-install", k, "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                           cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=300)
        assert r.returncode == 0 and "ERROR" not in r.stdout, r.stdout[-2500:]
        voltas.append({p.stem.lower(): p.read_bytes() for p in (t / "override").iterdir()} | {"tlk": (t / "lang/pt_BR/dialog.tlk").read_bytes()})
    assert voltas[0] == voltas[1]
    z, novo = voltas[0], Leitor(t)
    for n, b in de.items():
        if b in EFEITO:
            assert [v for v, tipo in ca(z[n]) if tipo == 0] == [EFEITO[b]], n
            assert [x for x in ca(z[n]) if x[1]] == [x for x in ca(antes[n]) if x[1]], n
        else:
            assert z[n] == antes[n], n
            assert novo.txt(struct.unpack_from("<i", z[n], 0x54)[0]).count(f"Classe de Armadura: {TEXTO[b]}") == 1, n
    assert all(z[n] == antes[n] for n in FICA)


def test_caso_conhecido_passa_e_com_outro_numero_reprova():
    x = {"caso": "NUMERO", "arq": "robeang", "nome": "Trajes da Agonia", "texto": "5", "da": {"ca": 0, "base": 7}}
    assert c.reprovados([x]) == []
    assert c.reprovados([x | {"da": {"ca": 0, "base": 6}}, x | {"nome": "Outro"}]) == [x | {"da": {"ca": 0, "base": 6}}, x | {"nome": "Outro"}]
