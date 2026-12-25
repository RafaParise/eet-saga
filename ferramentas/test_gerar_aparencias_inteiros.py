from types import SimpleNamespace as N

import gerar_aparencias as g


def test_o_inteiro_vence_o_do_jogo(tmp_path, monkeypatch):
    """o quadro inteiro do BG1 entra na leitura, para os corpos das racas e os mantos copiarem dele"""
    monkeypatch.setattr(g, "CORPOS", tmp_path / "_corpos")
    monkeypatch.setattr(g, "K", lambda pasta: N(ler=lambda n, t: b"INTEIRO"))
    p = g.inteiro("CHMW4A6")
    assert p.read_bytes() == b"INTEIRO" and [x.name for x in p.parent.iterdir()] == ["CHMW4A6.BAM"]
    p.write_bytes(b"GUARDADO")
    assert g.inteiro("CHMW4A6").read_bytes() == b"GUARDADO"  # nao le de novo
