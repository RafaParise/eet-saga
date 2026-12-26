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
