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
    m, s, pouco = (12690, (0, 0, 90, 141)), (12000, (0, 0, 90, 141)), (2100, (770, 527, 815, 576))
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
    assert passos[-10:] == ["console:1", "espera:1.5", "tecla:Escape", "espera:3", "console:2", "espera:4", "foto:conversa", "tecla:Escape", "espera:4", "foto:depois"] and not [x for x in passos if x.startswith("saves:")]
    for x in passos:
        foto_jogo.ler_passo(x)


def test_quem_fala_e_um_morador_com_o_retrato_e_ele_sai_no_fim(monkeypatch, tmp_path):
    b = P.morador(bytes(0x2D4), "BERSES")
    assert (b[0x34:0x3C], b[0x270], b[0x280:0x287], b[0x2CC:0x2D4]) == (b"BERSES\0\0", 128, b"uvretr\0", b"uvretr\0\0")
    assert 'CreateCreatureObjectOffset("uvretr"' in P.CHAMA and '"uvretr",StartDialogNoSet(Player1)' in P.FALA
    o = tmp_path / "_prova-x/override"
    o.mkdir(parents=True)
    (tmp_path / "_prova-x/characters").mkdir()
    for base in P.QUEM.values():
        for t in "SML":
            (o / f"{base}{t}.bmp").write_bytes(b"velho")
    for nome in P.QUEM:
        (o / f"{nome}.chr").write_bytes(bytes(0x28) + (0x2C).to_bytes(4, "little") + bytes(0x100))
    (o / "BEORNEN.cre").write_bytes(bytes(0x2D4))
    vistos = []
    monkeypatch.setattr(P, "conversar", lambda j, d, n: vistos.append((o / "uvretr.cre").is_file() and (o / "uvretr.dlg").is_file()) or d / "nada.png")
    monkeypatch.setattr(P.sys, "argv", ["x", "--conversa", str(tmp_path / "_prova-x"), str(tmp_path / "d")])
    assert P.main() == 2
    assert vistos == [True] and not list(o.glob("uvretr.*")) and (o / "BERSES.bmp").read_bytes() == b"velho"


def test_a_conversa_comeca_por_um_estado_com_condicao():
    """sem condicao (gatilho -1) o motor nao comeca a conversa: a GORION3 deu 4 ensaios sem medida"""
    import struct
    b = P.conversa(7)
    n, estado, saidas, saida, gatilhos, quantos = struct.unpack_from("<6I", b, 8)
    fala, primeira, tem, gatilho = struct.unpack_from("<3Ii", b, estado)
    onde, tam = struct.unpack_from("<2I", b, gatilhos + 8 * gatilho)
    assert (n, saidas, quantos, fala, primeira, tem, gatilho) == (1, 1, 1, 7, 0, 1, 0)
    assert b[onde:onde + tam].strip() == b"True()" and onde + tam == len(b)
    assert struct.unpack_from("<2I", b, saida) == (9, 7)  # 1 = tem texto: segura a janela; 8 = encerra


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


def test_a_foto_de_antes_do_escape_vale_e_a_de_depois_e_a_reserva(monkeypatch, tmp_path):
    def medir(antes, depois):
        def joga(jogo, d, nome):
            d.mkdir(parents=True, exist_ok=True)
            (d / "conversa.png").write_bytes(b"")
            (d / "depois.png").write_bytes(b"")
            return d / "conversa.png"
        monkeypatch.setattr(P, "conversar", joga)
        monkeypatch.setattr(P, "cores", lambda p: {"conversa": antes, "depois": depois}[p.stem])
        destino = tmp_path / str(len(list(tmp_path.iterdir())))
        destino.mkdir()
        return P.medir_conversa(tmp_path, destino, {})
    m, s = {"M": (12690, None)}, {"S": (12690, None)}
    assert (medir(m, {}), medir({}, m), medir(s, m), medir({}, {})) == (0, 0, 1, 2)
