"""o instalador da copia recusa o que nao deve tocar e nao toma aviso do WeiDU por instalado"""
import luth_na_copia as l


def jogo(p, log=""):
    (p / "override").mkdir(parents=True)
    (p / "WeiDU.log").write_text(log)
    return p


def test_recusa(tmp_path):
    bom = jogo(tmp_path / "eet")
    assert l.recusa(bom, tmp_path / "_prova-x") == ""
    assert "chamar" in l.recusa(bom, tmp_path / "eet2")
    assert "existe" in l.recusa(bom, jogo(tmp_path / "_prova-y"))
    assert "montado" in l.recusa(tmp_path / "nada", tmp_path / "_prova-x")
    assert "ja tem" in l.recusa(jogo(tmp_path / "com", "~UNIVO_VIDENTE/UNIVO_VIDENTE.TP2~ #0 #0\n"), tmp_path / "_prova-x")


def test_simular_nao_cria(tmp_path):
    assert l.main([str(jogo(tmp_path / "eet")), str(tmp_path / "_prova-x")]) == 0
    assert not (tmp_path / "_prova-x").exists()


def test_so_vale_sem_aviso_e_no_log():
    log = "~UNIVO_VIDENTE/UNIVO_VIDENTE.TP2~ #0 #0 // vidente\n"
    assert l.deu_certo("SUCCESSFULLY INSTALLED vidente", log)
    assert not l.deu_certo("SUCCESSFULLY INSTALLED vidente", "")
    assert not l.deu_certo("WARNING: x\nSUCCESSFULLY INSTALLED vidente", log)
    assert not l.deu_certo("INSTALLED WITH WARNINGS vidente", log)


def test_refazer_so_em_copia_e_com_o_mod_por_ultimo(tmp_path):
    v, o = "~UNIVO_VIDENTE/UNIVO_VIDENTE.TP2~ #0 #0 // vidente\n", "~OUTRO/OUTRO.TP2~ #0 #0\n"
    assert l.recusa_refazer(jogo(tmp_path / "_prova-a", o + v)) == ""
    assert "ultimo" in l.recusa_refazer(jogo(tmp_path / "_prova-b", v + o)) and "ultimo" in l.recusa_refazer(jogo(tmp_path / "_prova-c"))
    assert "so em copia" in l.recusa_refazer(jogo(tmp_path / "eet", v))


def test_refazer_tira_e_poe(tmp_path, monkeypatch):
    v = "~UNIVO_VIDENTE/UNIVO_VIDENTE.TP2~ #0 #0 // vidente\n"
    c, feito = jogo(tmp_path / "_prova-a", v), []
    (c / "univo_vidente/backup").mkdir(parents=True)

    def falso(copia, *op):
        feito.append(op[0])
        (copia / "WeiDU.log").write_text("" if op[0] == "--force-uninstall" else v)
        assert (copia / "univo_vidente/backup").exists() == (op[0] == "--force-uninstall")  # o backup so sai depois de usado
        return "SUCCESSFULLY INSTALLED vidente"
    monkeypatch.setattr(l, "weidu", falso)
    monkeypatch.setattr(l, "grafia", lambda _c, op: feito.append(op))
    assert l.main(["--refazer", str(c)]) == 0 and feito == []
    assert l.main(["--refazer", str(c), "--aplicar"]) == 0 and feito == ["--desfazer", "--force-uninstall", "--force-install", "--aplicar"]
    assert (c / "univo_vidente/lib/guardado.tph").is_file()
    monkeypatch.setattr(l, "weidu", lambda *_a: "nao tirou")
    assert l.main(["--refazer", str(c), "--aplicar"]) == 1 and (c / "univo_vidente/lib").is_dir()


def test_a_tabela_dos_livros_se_refaz_depois_do_mod(tmp_path, monkeypatch):
    c = jogo(tmp_path / "_prova-a")
    posta, falso = c / "override/M_UVLIVD.lua", tmp_path / "livros.py"
    monkeypatch.setattr(l, "LIVROS", falso)
    assert l.livros(c)  # sem o 1760 nao ha o que refazer
    falso.write_text("import sys\nfrom pathlib import Path\nj, op = Path(sys.argv[1]), sys.argv[2]\n"
                     "if op == '--montar':\n    (Path(sys.argv[3]) / 'm_uvlivd.lua').write_text('nova')\n"
                     "else:\n    sys.exit((j / 'override/M_UVLIVD.lua').read_text() != 'nova')\n")
    posta.write_text("velha")
    assert l.livros(c) and posta.read_text() == "nova"
    falso.write_text("import sys\nsys.exit(1)\n")
    posta.write_text("velha")
    assert not l.livros(c) and posta.read_text() == "velha"
