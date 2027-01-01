import provar_tamanho_retrato as P

BOTAO = "\tbutton\n\t{\n\t\tarea %s\n\t\tportrait %d\n\t}\n"
OUTRO = "\tlabel\n\t{\n\t\tarea 819 67 57 5\n\t\tbam UI2VIDA\n\t}\n\tbutton\n\t{\n\t\tarea 1 2 59 59\n\t\tbam X\n\t}\n"


def test_so_a_caixa_dos_retratos_muda_e_fica_no_centro():
    menu = "menu\n{\n" + "".join(BOTAO % (f"{800 + 63 * i} 5 59 59", i) + OUTRO for i in range(6)) + "}\n"
    novo, n = P.estreitar(menu)
    assert n == 6
    assert novo == "menu\n{\n" + "".join(BOTAO % (f"{810 + 63 * i} 5 38 59", i) + OUTRO for i in range(6)) + "}\n"


def test_sem_barra_nao_muda():
    assert P.estreitar(OUTRO) == (OUTRO, 0)


def test_conversa_certa_e_o_m_e_so_ele():
    m, s, pouco = (12690, (0, 0, 90, 141)), (12000, (0, 0, 90, 141)), (900, (0, 0, 30, 30))
    assert P.julgar_conversa({"M": m})[0] == 0
    assert P.julgar_conversa({"M": m, "S": pouco})[0] == 0
    assert P.julgar_conversa({"S": s})[0] == 1
    assert P.julgar_conversa({"M": m, "S": s})[0] == 1
    assert P.julgar_conversa({})[0] == P.julgar_conversa({"S": pouco})[0] == 2


def test_a_conversa_sai_dos_passos_da_eet_sem_esperar_save(monkeypatch, tmp_path):
    import foto_jogo
    import prova_rapida
    vistos = []
    monkeypatch.setattr(prova_rapida, "jogar", lambda cmd, prazo: vistos.append(cmd))
    assert P.conversar(tmp_path, tmp_path / "d", "OGBERSER") == tmp_path / "d/conversa.png"
    passos = vistos[0][vistos[0].index(P.FALA) + 1:]
    assert passos[-5:] == ["console:1", "espera:1.5", "tecla:Escape", "espera:4", "foto:conversa"] and not [x for x in passos if x.startswith("saves:")]
    for x in passos:
        foto_jogo.ler_passo(x)


def test_trocar_nao_mexe_na_copia_que_partilha_o_arquivo(tmp_path):
    a, b = tmp_path / "a.bmp", tmp_path / "b.bmp"
    a.write_bytes(b"velho")
    b.hardlink_to(a)
    P.trocar(a, b"novo")
    assert (a.read_bytes(), b.read_bytes()) == (b"novo", b"velho")
    assert sorted(x.name for x in tmp_path.iterdir()) == ["a.bmp", "b.bmp"]


def test_prazo_estourado_e_sem_medida_e_nao_reprova(monkeypatch, tmp_path):
    import subprocess

    import prova_rapida

    def estoura(cmd, prazo):
        raise subprocess.TimeoutExpired(cmd, prazo)
    monkeypatch.setattr(prova_rapida, "jogar", estoura)
    assert not P.conversar(tmp_path, tmp_path / "d", "OGBERSER").is_file()
