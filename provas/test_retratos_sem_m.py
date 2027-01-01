import struct

import retratos_sem_m as R


def cre(retrato, conversa):
    b = bytearray(0x2D4)
    b[:8] = b"CRE V1.0"
    b[0x34:0x3C], b[0x2CC:0x2D4] = retrato.encode().ljust(8, b"\0"), conversa.encode().ljust(8, b"\0")
    return bytes(b)


def bmp(altura):
    return b"BM" + bytes(16) + struct.pack("<ii", 54, altura)


def montar(j, no_bif, soltos):
    """um jogo de brinquedo: um BIF com as fichas e os nomes do chitin.key"""
    (j / "data").mkdir(parents=True)
    (j / "override").mkdir()
    itens = [(n, R.CRE, b) for n, b in no_bif.items()] + [("UMAS", R.BMP, bmp(84)), ("UMAM", R.BMP, bmp(266)), ("SOS", R.BMP, bmp(84)), ("REGIS", R.BMP, bmp(-266)), ("SEMS", R.BMP, bmp(84)), ("CURTO", R.BMP, bmp(84)), ("FALA", R.DLG, b"x")]
    corpo, tabela, chave = b"", b"", b""
    for i, (n, t, b) in enumerate(itens):
        tabela += struct.pack("<IIIHH", i, 20 + 16 * len(itens) + len(corpo), len(b), t, 0)
        chave += struct.pack("<8sHI", n.encode().ljust(8, b"\0"), t, i)
        corpo += b
    (j / "data/A.bif").write_bytes(b"BIFFV1  " + struct.pack("<3I", len(itens), 0, 20) + tabela + corpo)
    nome = b"DATA\\a.bif\0"
    (j / "chitin.key").write_bytes(b"KEY V1  " + struct.pack("<4I", 1, len(itens), 24, 36 + len(nome)) + struct.pack("<IIHH", 0, 36, len(nome), 1) + nome + chave)
    for n, b in soltos.items():
        (j / "override" / n).write_bytes(b)


def rodar(monkeypatch, j):
    monkeypatch.setattr(R.sys, "argv", ["x", str(j)])
    return R.main()


def test_vale_a_altura_do_desenho_e_nao_o_nome(monkeypatch, tmp_path, capsys):
    """REGIS acaba em S e tem o tamanho certo; CURTO nao acaba em S e e pequeno"""
    montar(tmp_path / "a", {"BOA": cre("UMAS", "FALA"), "RUIM": cre("SOS", "FALA"), "NOME": cre("REGIS", "FALA"), "OUTRO": cre("CURTO", "FALA"), "MUDA": cre("SOS", ""), "SEMDLG": cre("SOS", "NAOHA")}, {})
    assert rodar(monkeypatch, tmp_path / "a") == 1
    dito = capsys.readouterr().out
    assert "esticado: SOS (84 de altura) em 1: RUIM" in dito and "esticado: CURTO (84 de altura) em 1: OUTRO" in dito
    assert "com conversa: 4" in dito and "inteiro: 2 retrato(s), 2 ficha(s)" in dito and "REGIS" not in dito


def test_o_override_vale_mais(monkeypatch, tmp_path):
    montar(tmp_path / "b", {"RUIM": cre("SOS", "FALA")}, {"ruim.cre": cre("UMAS", "FALA")})
    assert rodar(monkeypatch, tmp_path / "b") == 0
    montar(tmp_path / "c", {"RUIM": cre("SOS", "FALA")}, {"soM.bmp": bmp(266)})
    assert rodar(monkeypatch, tmp_path / "c") == 0


def test_cada_grupo_no_seu_lugar():
    g = R.separar({"A": ("umas", "FALA"), "B": ("XIS", "FALA"), "C": ("None", "FALA"), "D": ("UMAM", "fala"), "E": ("UMAS", "FALA")}, {"UMAS": 84, "UMAM": 266}, {"FALA"}, 141)
    assert {k: dict(v) for k, v in g.items() if v} == {"esticado": {"UMAS": ["A"]}, "sem arquivo": {"XIS": ["B"]}, "sem retrato": {"NONE": ["C"]}, "inteiro": {"UMAM": ["D", "E"]}}  # s minusculo: o ui.menu nao troca


def test_sem_jogo_nao_leu(monkeypatch, tmp_path):
    assert rodar(monkeypatch, tmp_path) == 2
