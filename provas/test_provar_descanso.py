import provar_descanso as d


def test_recusado_e_o_que_nao_anda_o_relogio():
    horas, h = [], 100
    for i in range(d.VEZES + 1):
        horas.append(h)
        h += 90 if i == 3 else 8 * d.HORA + 90
    log = "\n".join(f"sAchieveID=NONE,m_sGlobalName=UVR{i:02d},m_nValue={x}" for i, x in enumerate(horas))
    r = d.ler(log)
    assert len(r) == d.VEZES and [i for i, x in enumerate(r) if not x] == [3]
    assert len(d.ler("\n".join(log.splitlines()[:10]))) == 9


def test_so_o_parado_mexe_no_giro():
    assert "UVQGIRO" not in str(d.fases("ligado")) and str(d.fases("parado")).count("UVQGIRO") == 1


def test_nenhuma_espera_passa_de_40_segundos():
    for c in d.CASOS:
        x = d.fases(c)
        assert all(f"fase.{i}[.]" in d.passos(c) for i in range(4, len(x) + 1)) and max(ms for ms, _ in x) < 20000
