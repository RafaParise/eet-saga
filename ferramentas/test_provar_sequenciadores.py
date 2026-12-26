import struct

import provar_sequenciadores as s


def linhas(**troca):
    out = {}
    for n, q in s.SEQ.items():
        out[n] = [f"montou {n} {q}/{q} true", f"guarda {n} seq 1 cont 0 {n} ", f"guarda {n}-solto seq 0 cont 0  "]
    for k, (n, q) in enumerate(s.CONT.items()):
        out[n] = [f"montou {n} {q}/{q} true", f"guarda {n} seq 0 cont {k + 1}  {n}"]
    out["fim"] = ["guarda recarregou seq 0 cont 2  SPWI617,SPWI908", "fim"]
    out.update(troca)
    return [x for z in out.values() for x in z]


def estados(ls):
    return {e for e, _ in s.conferir(ls)}


def test_os_seis_certos():
    assert estados(linhas()) == {"ok"}


def test_janela_que_nao_abre_e_sequenciador_que_nao_solta_reprovam():
    assert "ERRO" in estados(linhas(SPWI420=["montou SPWI420 sem janela"]))
    assert "ERRO" in estados(linhas(SPWI710=["montou SPWI710 2/3 false"]))
    assert "ERRO" in estados(linhas(SPWI809=["montou SPWI809 3/3 true", "guarda SPWI809 seq 1 cont 0 x ", "guarda SPWI809-solto seq 1 cont 0 x "]))


def test_contingencia_que_some_ao_recarregar_reprova_e_partida_curta_nao_prova():
    assert "ERRO" in estados(linhas(fim=["guarda recarregou seq 0 cont 1  SPWI617"]))
    assert "SEM PROVA" in estados(linhas(fim=[]))


def test_livro_novo_aponta_para_as_magias_certas():
    b = s.por_livro(bytes(0x300))
    (sab, ns), (vag, nv), (rez, nr) = (struct.unpack_from("<II", b, c) for c in (0x2A0, 0x2A8, 0x2B0))
    assert (ns, nv, nr) == (2, 17, 20) and b[sab:sab + 7] == b"SPWI112"
    n, q, _, tipo, ini, quantas = struct.unpack_from("<HHHHII", b, vag + 16 * 8)  # mago, 2o nivel
    assert (n, q, tipo, ini, quantas) == (1, 6, 1, 14, 6) and b[rez + 12 * ini:rez + 12 * ini + 7] == b"SPWI212"


def test_acha_quem_lanca_por_nome_e_por_numero():
    z = "OB 0 0 0 0 0 0 0 0 0 0 0 0 \"\"OB " * 3  # como o historia_intacta.bcs entrega
    assert s.lanca_um_dos_seis(f'31{z}2420 0 0 0 0"" "" AC', {31}) == "SPWI420"
    assert s.lanca_um_dos_seis(f'31{z}0 0 0 0 0"spwi908" "" AC', {31}) == "SPWI908"
    assert s.lanca_um_dos_seis(f'31{z}2304 0 0 0 0"" "" AC', {31}) is None
    assert s.lanca_um_dos_seis(f'30{z}2420 0 0 0 0"" "" AC', {31}) is None


def test_feitico_sem_linha_na_tabela_da_janela_e_acusado(tmp_path):
    """26/12: o Sequenciador Menor do Paladino de Mystra fechava o jogo"""
    d = bytearray(0x72 + 48)
    struct.pack_into("<I", d, 0x6A, 0x72)
    struct.pack_into("<H", d, 0x72, 257)
    lua = tmp_path / "bgee.lua"

    class L:
        over = {"bgee.lua": lua}
        nomes = staticmethod(lambda ext: ["spwi420", "ohpmys6"])
        ler = staticmethod(lambda n, ext: bytes(d))
    lua.write_text("mageBookStrings = {\n\tSPWI420 = {tip = 1},\n}\n")
    assert s.sem_linha(L)[1] == ["OHPMYS6"]
    lua.write_text(lua.read_text() + "mageBookStrings.OHPMYS6 = mageBookStrings.SPWI420\n")
    assert s.sem_linha(L)[1] == []


def feitico(*ef):
    d = bytearray(0x72 + 48 * len(ef))
    struct.pack_into("<I", d, 0x6A, 0x72)
    for i, (op, r) in enumerate(ef):
        struct.pack_into("<H", d, 0x72 + 48 * i, op)
        d[0x72 + 48 * i + 20:0x72 + 48 * i + 28] = r.encode().ljust(8, b"\0")
    return bytes(d)


def test_par_que_solta_o_sequenciador_de_outro_e_acusado():
    """26/12: o OHPMYS6D mandava soltar o spwi420, e o do paladino ficava montado para sempre"""
    arqs = {"spwi420": feitico((257, "")), "spwi420d": feitico((258, "spwi420"), (172, "spwi420d")),
            "ohpmys6": feitico((257, "")), "ohpmys6d": feitico((258, "spwi420"), (172, "spwi420d")), "spwi112": feitico((12, ""))}

    class L:
        nomes = staticmethod(lambda ext: list(arqs))
        ler = staticmethod(lambda n, ext: arqs[n])
    assert s.solta_outro(L) == {"OHPMYS6": {258: "SPWI420", 172: "SPWI420D"}}
    arqs["ohpmys6d"] = feitico((258, "ohpmys6"), (172, "ohpmys6d"))
    assert s.solta_outro(L) == {}
    del arqs["ohpmys6d"]
    assert s.solta_outro(L) == {"OHPMYS6": {}}


def test_todo_feitico_tem_marco_no_caminho_e_espera_o_lancamento():
    assert all(s.PASSOS.count(f"log:UVREF.montou.{x} ") == 2 for x in {**s.SEQ, **s.CONT})
    lanca = [ms for ms, x in s.fases() if "ForceSpellRES" in x and 'uvalvoa' not in x]
    assert len(lanca) == 6 and min(lanca) >= 8000  # 5,4 s de lancamento e a janela ainda tem de abrir
