"""P376, componente 2640: a regra de quem e golem de que, a paleta, e o .tph num jogo de mentira"""
import re
import shutil
import struct
import subprocess
from pathlib import Path

import golens as G

MOD = G.RAIZ
INI = "// x\r\n[general]\r\nanimation_type=7000\r\nmove_scale=13\r\n[monster]\r\nresref=MGLC\r\nsplit_bams=1\r\n"


def f(nome="", corpo=G.BARRO, classe=185, raca=G.GOLEM):
    return {"nome": nome, "corpo": corpo, "classe": classe, "raca": raca}


def test_quem_e_de_que():
    assert G.tipo(f("golem de carne", 0x7001, 183))[0] == "carne"
    assert G.tipo(f("golem de carne aprimorado", classe=185))[0] == "carne"  # a classe mente, o nome nao
    assert G.tipo(f("golem de pedra", 0x6405, 184))[0] == "pedra"
    assert G.tipo(f("golem de barro menor", G.MINI))[0] == "barro menor"
    assert G.tipo(f("golem de barro menor"))[0] == "barro"
    assert G.tipo(f("golem colossal", G.FERRO, 182))[0] == "colossal de ferro"
    assert G.tipo(f("argh", classe=184))[0] == "pedra"
    assert G.tipo(f("", G.FERRO, 0, 0))[0] == "ferro"
    assert G.tipo(f("golem de gelo", 0xE0F0, 215)) [1]
    assert G.tipo(f("estátua", 0x6100, 2))[1]
    assert G.tipo(f("lobo", 0x7E00, 1, 9)) == (None, None)


def test_passo_pela_conta_do_livro():
    for t, (_, _, _, livro, p, _) in G.TIPOS.items():
        assert abs(p - livro * 0.75) <= 0.5, t
    assert G.TIPOS["pedra"][4] < G.TIPOS["barro"][4] < G.TIPOS["carne"][4] < 9


def test_tinta_guarda_a_luz_e_as_cores_de_servico():
    pal = [(0, 255, 0), (0, 0, 0), (255, 128, 0)] + [(i, i // 2, i // 3) for i in range(3, 256)]
    novo = G.tingir(pal, *G.CORES["pedra"])
    assert novo[:3] == pal[:3] and len(novo) == 256
    luz = [sum(c) for c in novo[3:]]
    assert luz == sorted(luz)
    b = G.bmp(novo)
    assert len(b) == 1082 and struct.unpack_from("<iiHH", b, 18) == (1, 1, 1, 8)


def test_componente(tmp_path):
    t = tmp_path
    for d in ("override", "lang/pt_BR", "univo_eet/lib"):
        (t / d).mkdir(parents=True)
    (t / "chitin.key").write_bytes(b"KEY V1  " + bytes(8) + (24).to_bytes(4, "little") * 2)
    (t / "lang/pt_BR/dialog.tlk").write_bytes(b"TLK V1  " + bytes(2) + (1).to_bytes(4, "little") + (44).to_bytes(4, "little") + bytes(26))
    (t / "lang/en_US").symlink_to("pt_BR")
    (t / "WeiDU.log").touch()
    for n in ("7f07", "7f04", "7f40", "e250", "7001", "7312", "eb20"):
        (t / f"override/{n}.ini").write_bytes(INI.encode())
    (t / "override/animate.ids").write_text("IDS\n0x7F07 GOLEM_CLAY\n")
    for n in ("golfle01", "stonec", "icbone01", "lobo"):
        (t / f"override/{n}.cre").write_bytes(b"CRE V1.0" + bytes(0x20) + struct.pack("<I", 0x7F07) + bytes(0x2C0))
    for n, ref in (("golsan01", 7), ("uvy077", 7), ("uvx001", 8)):
        (t / f"override/{n}.cre").write_bytes(b"CRE V1.0" + struct.pack("<i", ref) + bytes(0x1C) + struct.pack("<I", 0x7F07) + bytes(0x2C0))
    shutil.copytree(MOD / "golens", t / "univo_eet/golens")
    for n in ("golens.tph", "golens_lista.tph"):
        shutil.copy(MOD / "lib" / n, t / "univo_eet/lib" / n)
    (t / "univo_eet/univo_eet.tp2").write_text("BACKUP ~univo_eet/backup~\nAUTHOR ~u~\nBEGIN ~a~\nINCLUDE ~univo_eet/lib/golens.tph~\nINCLUDE ~univo_eet/lib/golens.tph~\n")  # duas vezes: da no mesmo
    r = subprocess.run(["weidu", "univo_eet/univo_eet.tp2", "--force-install", "0", "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                       cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=60)
    assert r.returncode == 0 and not re.search("ERROR|WARNING", r.stdout), r.stdout[-1500:]
    o = t / "override"
    for tipo, (num, base, nome, _, p, _) in G.TIPOS.items():
        ini = (o / f"{num:04x}.ini").read_text()
        assert G.passo(ini) == p, tipo
        assert ini.count("palette") == (3 if tipo in G.CORES else 0), tipo
        assert tipo not in G.CORES or re.search(rf"\[general\][^\[]*new_palette={G.paletas(tipo)[0]}\b", ini), tipo  # sem ela o motor ignora as outras duas
        assert all(x in ini and (o / f"{x}.bmp").is_file() for x in (G.paletas(tipo) if tipo in G.CORES else ())), tipo
        assert not base or (o / "animate.ids").read_text().count(nome + "\n") == 1, tipo
    corpo = {n: struct.unpack_from("<I", (o / f"{n}.cre").read_bytes(), 0x28)[0] for n in ("golfle01", "stonec", "icbone01", "lobo", "uvy077", "uvx001")}
    assert corpo == {"golfle01": 0x7F63, "stonec": 0x7F64, "icbone01": 0xEB30, "lobo": 0x7F07, "uvy077": 0x7F65, "uvx001": 0x7F07}
