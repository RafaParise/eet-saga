import vozes_mudas as v


def test_donos_em_ordem_e_sem_o_numero_da_passada(tmp_path):
    (tmp_path / ".p78-c#husam-1.log").write_text("x [lang/dialog.tlk] created, 200 string entries")
    (tmp_path / ".p78-adrian-2.log").write_text("[a/dialog.tlk] created, 90 e\n[a/dialog.tlk] created, 100 e")
    (tmp_path / ".p78-vazio-1.log").write_text("nada")
    assert v.donos(tmp_path) == [(100, "adrian"), (200, "c#husam")]


def test_no_pacote_diz_todas_as_pastas(tmp_path):
    for q in ("adrian/audio/phaelin/rh#ad1.ogg", "adrian/audio/tatter/RH#AD1.WAV", "adrian/leia.txt"):
        (tmp_path / q).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / q).write_text("")
    assert v.no_pacote(tmp_path) == {"RH#AD1": {"adrian/audio/phaelin", "adrian/audio/tatter"}}
