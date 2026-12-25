#!/usr/bin/env python3
import struct

import consertar_tlk_eet as C

CAB = struct.pack("<H8sII", 1, b"SOM", 0, 0)


def tlk(arq, textos):
    arq.parent.mkdir(parents=True, exist_ok=True)
    C.gravar(arq, 0, [(CAB, t.encode()) for t in textos])


def dlg(arq, refs):
    arq.parent.mkdir(parents=True, exist_ok=True)
    cab = struct.pack("<8sIIII", b"DLG V1.0", len(refs), 48, 0, 48 + 16 * len(refs))
    arq.write_bytes(cab.ljust(48, b"\0") + b"".join(struct.pack("<IIII", r, 0, 0, 0) for r in refs))


def jogo(tmp_path, monkeypatch, log="~EET/EET.TP2~ #0 #0\n"):
    monkeypatch.setattr(C, "INICIO_BG1", 4)
    e, b = tmp_path / "eet", tmp_path / "bgee"
    tlk(e / "lang/pt_BR/dialog.tlk", ["zero", "um"])
    tlk(e / "lang/pt_BR/dialogf.tlk", ["zero", "uma"])
    tlk(e / "lang/en_US/dialog.tlk", ["zero en", "one", "fix", "", "Obrigado", "Olá"])
    tlk(b / "lang/pt_BR/dialog.tlk", ["Obrigado", "Olá"])
    tlk(b / "lang/pt_BR/dialogf.tlk", ["Obrigada", "Olá"])
    dlg(e / "override/BG1.DLG", [1, 5, 1007699])
    (e / "WeiDU.log").write_text(log)
    return e, b


def textos(arq):
    return [t.decode() for _c, t in C.ler(arq)[1]]


def test_junta_confere_repete_e_desfaz(tmp_path, monkeypatch):
    e, b = jogo(tmp_path, monkeypatch)
    pt = e / "lang/pt_BR/dialog.tlk"
    antes = pt.read_bytes()
    assert C.main([str(e), "--conferir"]) == 1
    assert C.main([str(e), "--bgee", str(b)]) == 0 and pt.read_bytes() == antes  # simulacao
    assert C.main([str(e), "--bgee", str(b), "--aplicar"]) == 0
    assert textos(pt) == ["zero", "um", "fix", "", "Obrigado", "Olá"]
    assert textos(e / "lang/pt_BR/dialogf.tlk") == ["zero", "uma", "fix", "", "Obrigada", "Olá"]
    assert C.ler(pt)[1][4][0] == CAB  # som e bandeiras preservados
    assert C.main([str(e), "--conferir"]) == 0
    depois = pt.read_bytes()
    assert C.main([str(e), "--aplicar"]) == 0 and pt.read_bytes() == depois  # idempotente
    assert C.main([str(e), "--desfazer"]) == 0 and pt.read_bytes() == antes


def test_recusa_depois_dos_mods(tmp_path, monkeypatch):
    e, _b = jogo(tmp_path, monkeypatch, "~EET/EET.TP2~ #0 #0\n~SUBRACE/SUBRACE.TP2~ #1 #200\n")
    assert C.main([str(e), "--aplicar"]) == 2
