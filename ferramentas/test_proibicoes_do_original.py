import re
import struct
import subprocess
from pathlib import Path

import proibicoes_perdidas as p

MOD = Path(__file__).resolve().parents[1] / "mods/univo_eet"
KENSAI, MESTRE_DAS_FERAS = 4, 0x20000


def item(cat, classe=0, kit=(0, 0, 0, 0), efs=((0, 5, 16),)):
    d = bytearray(0x72 + 48 * len(efs))
    d[:8] = b"ITM V1  "
    struct.pack_into("<IH", d, 0x18, 4, cat)
    struct.pack_into("<I", d, 0x1E, classe)
    d[0x29], d[0x2B], d[0x2D], d[0x2F] = kit
    struct.pack_into("<IHIHH", d, 0x64, 0x72, 0, 0x72, 0, len(efs))
    for i, (op, a, b) in enumerate(efs):
        struct.pack_into("<HBBiI", d, 0x72 + 48 * i, op, 1, 0, a, b)
    return bytes(d)


ITENS = {
    "iplat01": item(2, 0x404C0040, (0x20, 0, 0, 0)), "ishld02": item(12, 0x604C0040, efs=((0, 2, 0),)), "sw1h15": item(20, 0x4C780, efs=()), "secret05": item(2),
    "roupa": item(2, efs=((166, 5, 0),)), "dela": item(2, efs=((0, 3, 16), (319, 0, 11))), "ioun": item(7, efs=((0, 1, 0),)), "traje": item(2, 0x800), "pronta": item(2, 1, (0, 0, 0, 0x86)),
}


def rodar(t, vezes=1):
    for d in ("override", "lang/pt_BR", "m/lib"):
        (t / d).mkdir(parents=True)
    (t / "chitin.key").write_bytes(b"KEY V1  " + bytes(8) + (24).to_bytes(4, "little") * 2)
    (t / "lang/pt_BR/dialog.tlk").write_bytes(b"TLK V1  " + bytes(2) + (1).to_bytes(4, "little") + (44).to_bytes(4, "little") + bytes(26))
    (t / "lang/en_US").symlink_to("pt_BR")
    for n, d in ITENS.items():
        (t / f"override/{n}.itm").write_bytes(d)
    (t / "override/vazio.itm").write_bytes(b"")
    (t / "m/lib/p.tph").write_text((MOD / "lib/proibicoes_do_original.tph").read_text(encoding="utf-8"), encoding="utf-8")
    (t / "m/m.tp2").write_text("BACKUP ~m/backup~\nAUTHOR ~u~\nBEGIN ~a~\n" + "INCLUDE ~m/lib/p.tph~\n" * vezes)
    (t / "WeiDU.log").touch()
    r = subprocess.run(["weidu", "m/m.tp2", "--force-install", "0", "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                       cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=60)
    assert r.returncode == 0 and not re.search("ERROR|WARNING", r.stdout), r.stdout[-1500:]
    return {n: (t / f"override/{n}.itm").read_bytes() for n in ITENS}


def marcas(d):
    return struct.unpack_from("<I", d, 0x1E)[0], (d[0x29], d[0x2B], d[0x2D], d[0x2F])


def test_volta_a_proibicao_do_bg1_e_o_kensai_fica_sem_armadura(tmp_path):
    d = rodar(tmp_path)
    assert marcas(d["iplat01"]) == (0x604C0040, (0x70, 3, 0x80, 4))
    assert marcas(d["ishld02"]) == (0x604C0040, (0, 0, 0, 4))
    assert marcas(d["sw1h15"]) == (0x4C780, (0, 2, 0, 0))
    assert marcas(d["secret05"]) == (0, (0, 0, 0, 4))
    for n in ("roupa", "dela", "ioun", "traje", "pronta"):
        assert d[n] == ITENS[n], n
    for n in d:  # so as proibicoes mudam
        limpo = lambda b: b[:0x1E] + b[0x22:0x29] + b[0x30:]  # noqa: E731
        assert limpo(d[n]) == limpo(ITENS[n]) and d[n][0x2A] == d[n][0x2C] == d[n][0x2E] == 0


def test_duas_vezes_da_no_mesmo(tmp_path):
    (tmp_path / "a").mkdir(), (tmp_path / "b").mkdir()
    assert rodar(tmp_path / "a") == rodar(tmp_path / "b", 2)


def test_conferidor_ve_so_o_que_muda_para_alguem():
    velho, novo = item(2, 0, (0, 0, 0, 4)), item(2)
    kits = [("KENSAI", 11, KENSAI), ("BEASTMASTER", 21, MESTRE_DAS_FERAS)]
    assert p.perdidas(velho, novo, kits) == ["KENSAI"] and p.perdidas(velho, velho, kits) == []
    assert p.perdidas(velho, item(2, 1 << 11), kits) == []  # a classe nem usa
    assert p.de_dono(ITENS["dela"]) and not p.de_dono(novo) and p.da_armadura(novo) and not p.da_armadura(ITENS["roupa"])


def test_componente_no_tp2_e_na_ordem():
    tp2 = (MOD / "univo_eet.tp2").read_text(encoding="utf-8")
    assert re.search(r"BEGIN @1649 DESIGNATED 2560 .*?INCLUDE ~univo_eet/lib/proibicoes_do_original\.tph~", tp2, re.S)
    assert "@1649 = ~" in (MOD / "tra/pt_br/setup.tra").read_text(encoding="utf-8")
    assert " 2550 2560 " in (MOD.parents[1] / "ferramentas/instalar_na_prova.sh").read_text(encoding="utf-8")
