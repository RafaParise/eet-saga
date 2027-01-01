import componentes_velhos as c


def test_blocos_e_comentario():
    b = c.blocos("ALWAYS\nEND\nBEGIN @1 DESIGNATED 10\nA\n\nBEGIN @2 DESIGNATED 20 LABEL ~x~\nB\n")
    assert list(b) == [10, 20] and "A" in b[10] and "@2" not in b[10]
    assert c.limpo(b"// so nota\nCOPY a b\n\n", "x.tph") == c.limpo(b"COPY a b // \n".replace(b" // ", b""), "x.tph")
    assert c.limpo(b"\0\1", "x.spl") == b"\0\1"


def test_citados_segue_o_include_e_a_pasta(tmp_path):
    (tmp_path / "lib").mkdir()
    (tmp_path / "dados").mkdir()
    (tmp_path / "lib/a.tph").write_text("COPY ~univo_eet/dados~ ~override~")
    (tmp_path / "dados/x.spl").write_bytes(b"1")
    assert {f.name for f in c.citados("INCLUDE ~univo_eet/lib/a.tph~", tmp_path)} == {"a.tph", "x.spl"}


def test_geradores():
    g = c.geradores('    100) python3 "$AQUI/ferramentas/um.py" "$C" || exit 2;;\n    2000) rm x\n      python3 "$HOME/Projetos/univo-core/entregas-eet/dois.py" a;;\n  esac\n  python3 "$AQUI/ferramentas/fora.py"\n')
    assert [[f.name for _, f in g[n]] for n in (100, 2000)] == [["um.py"], ["dois.py"]]


def test_texto_novo_no_fim_nao_conta():
    assert c.igual(b"@1 = ~a~\n", b"@1 = ~a~\n@2 = ~b~\n", "setup.tra")
    assert not c.igual(b"@1 = ~a~\n", b"@1 = ~c~\n", "setup.tra")
    assert not c.igual(b"COPY a\n", b"COPY b\n", "x.tph")
