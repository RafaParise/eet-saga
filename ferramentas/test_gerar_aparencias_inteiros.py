import os
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace as N

import gerar_aparencias as g


def test_o_inteiro_vence_o_do_jogo(tmp_path, monkeypatch):
    """o quadro inteiro do BG1 entra na leitura, para os corpos das racas e os mantos copiarem dele"""
    monkeypatch.setattr(g, "GUARDA_INTEIROS", tmp_path / "_bam-inteiros")
    monkeypatch.setattr(g, "K", lambda pasta: N(ler=lambda n, t: b"INTEIRO"))
    p = g.inteiro("CHMW4A6")
    assert p.read_bytes() == b"INTEIRO" and [x.name for x in p.parent.iterdir()] == ["CHMW4A6.BAM"]
    p.write_bytes(b"GUARDADO")
    assert g.inteiro("CHMW4A6").read_bytes() == b"GUARDADO"  # nao le de novo


def test_eet_gerados_leva_corpos_e_mod_para_outra_pasta(tmp_path):
    """30/12: o montar apaga a pasta comum, e a leva de outra sessao podia estar lendo dela"""
    codigo = "import gerar_aparencias as g, gerar_corpos as c; print(g.CORPOS, c.SAIDA, g.MOD.parent, g.GUARDA_INTEIROS, sep='\\n')"
    casa = Path.home() / "Jogos"
    for valor, base in ((str(tmp_path), tmp_path), ("", casa)):
        r = subprocess.run([sys.executable, "-c", codigo], cwd=Path(__file__).parent, env={**os.environ, "EET_GERADOS": valor}, capture_output=True, text=True, check=True)
        assert r.stdout.split("\n")[:4] == [str(base / "_corpos")] * 2 + [str(base / "_mod-univo_aparencia"), str(casa / "_bam-inteiros")]
