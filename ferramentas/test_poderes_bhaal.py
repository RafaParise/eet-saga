import struct

import poderes_bhaal as b


def acao(n, num=0, nome=""):
    v = "0 0 0 0 0 0 0 0 0 0 0 0 0 \"\"OB\n"
    return f"AC\n{n}OB\n{v}OB\n{v}OB\n{v}{num} 0 0 0 0\"{nome}\" \"\" AC\n"


def bloco(acoes, cond="16399 1 0 0 0 \"GLOBALX\" \"\" OB\n"):
    return f"CR\nCO\nTR\n{cond}TR\nCO\nRS\nRE\n100{acoes}RE\nRS\nCR\n"


def magia(*efs):
    d = bytearray(0x72 + 48 * len(efs))
    d[:4] = b"SPL "
    struct.pack_into("<I", d, 0x6A, 0x72)
    for i, (op, r) in enumerate(efs):
        struct.pack_into("<H", d, 0x72 + 48 * i, op)
        d[0x72 + 48 * i + 20:0x72 + 48 * i + 20 + len(r)] = r.encode()
    return bytes(d)


ROUBO = {"spin838": (set(), {"spin101", "spin102"})}


def test_le_os_efeitos_que_dao_e_tiram():
    assert b.dados_e_tirados(magia((172, "SPIN101"), (171, "SPIN822"), (172, "SPWI101"))) == ({"spin822"}, {"spin101"})


def test_roubo_fora_de_campanha_avulsa_reprova():
    assert b.julgar(ROUBO, [("ohbcut00", bloco(acao(181, 3838)))]) == [("ohbcut00 lanca spin838", {"spin101", "spin102"}, "")]


def test_campanha_avulsa_recarga_e_copia_passam():
    zero = '16399 0 0 0 0 "GLOBALENDOFBG1" "" OB\n'
    m = {"k#rembha": (set(), {"spin101"}), "spin822": ({"spin822"}, {"spin822"}), "simulacr": (set(), {"spin822"})}
    r = b.julgar(m, [("ar0602", bloco(acao(181, 0, "K#REMBHA"), zero))])
    assert sorted(x[2] for x in r) == ["AVULSA", "COPIA", "RECARGA"]
    nao_zero = zero.replace("16399 0 0", "16399 0 1")
    assert b.julgar({"k#rembha": m["k#rembha"]}, [("ar0602", bloco(acao(181, 0, "K#REMBHA"), nao_zero))])[0][2] == ""


def test_plano_de_bolso_so_passa_se_volta():
    tira = ("cut248a", bloco(acao(147, 3649)))
    volta = ("baldur25", bloco(acao(181, 0, "K#IN649")))
    m = {"k#in649": ({"spin649"}, {"spin649"})}
    assert [x[2] for x in b.julgar(m, [tira]) if "tira" in x[0]] == [""]
    assert [x[2] for x in b.julgar(m, [tira, volta]) if "tira" in x[0]] == ["DEVOLVIDO"]


def test_so_a_cena_do_spellhold_e_historia():
    assert b.julgar(ROUBO, [("cut41i", bloco(acao(181, 3838)))])[0][2] == "HISTORIA"


def test_a_conta_de_brynnlaw_so_passa_com_o_descanso():
    conta = ("cut41c", bloco(acao(147, 0, "SPIN101") + acao(30, 0, "UVBHCON")))
    descanso = ("uvbhcon", bloco(acao(96)))
    assert [x[2] for x in b.julgar({}, [conta])] == [""]
    assert [x[2] for x in b.julgar({}, [conta, descanso])] == ["CONTA"]
    assert [x[2] for x in b.julgar({}, [("outro", bloco(acao(147, 0, "SPIN101"))), descanso])] == [""]


def test_limpar_e_dar_no_mesmo_bloco_reprova():
    zero = '16399 0 0 0 0 "GLOBALENDOFBG1" "" OB\n'
    m = {"k#rembha": (set(), {"spin101", "spin822"})}
    r = b.julgar(m, [("ar4000", bloco(acao(181, 0, "K#REMBHA") + acao(279, 0, "SPIN822"), zero))])
    assert ("ar4000 lanca k#rembha e da em seguida, no mesmo bloco", {"spin822"}, "") in r
    assert all(x[2] for x in b.julgar(m, [("ar4000", bloco(acao(181, 0, "K#REMBHA"), zero))]))
