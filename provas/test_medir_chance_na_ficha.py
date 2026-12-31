import struct

import medir_chance_na_ficha as m


def leitura(vida, extra=None):
    """uma leitura inventada: vida(grupo, i) = quantos efeitos agiram"""
    out, vez = {}, {}
    for n, (g, atr, k, _) in m.grupos().items():
        i = vez[g] = vez.get(g, -1) + 1
        zero = {m.VIDA_MAX: 400, m.FORCA: 18, m.PUNHALADA: 0}[atr]
        passo = {m.VIDA_MAX: 1, m.FORCA: 5, m.PUNHALADA: 1}[atr]
        out[n] = (zero + passo * (vida(g, i, k) if k else 0), k)
    return {**out, **(extra or {})}


def linha(linhas, grupo):
    return next(x for x in linhas if x.startswith(grupo + " "))


def test_efeito_grava_chance_e_nivel_no_lugar():
    e = m.efeito(44, 5, 0, (0, 49), (1, 50))
    assert len(e) == 264
    assert struct.unpack_from("<II", e, 8) == (44, 1)  # em quem o tem
    assert struct.unpack_from("<I", e, 0x1C)[0] == 9
    assert struct.unpack_from("<HH", e, 0x24) == (49, 0)  # o de cima vem primeiro
    assert struct.unpack_from("<II", e, 0x30) == (1, 50)


def test_motor_que_nao_olha_a_chance():
    s, linhas = m.julgar(leitura(lambda g, i, k: k))
    assert s == 0
    assert "SEMPRE" in linha(linhas, "0 a 0") and "SEMPRE" in linha(linhas, "0 a 49")
    assert " AGE" in linha(linhas, "292, 0 a 0") and "NAO AGE" not in linha(linhas, "292, 0 a 0")


def test_sorteio_por_efeito_e_por_bicho():
    s, linhas = m.julgar(leitura(lambda g, i, k: {"0 a 49": 48 + i, "0 a 0": i % 2}.get(g, k)))
    assert s == 0 and "SORTEADO" in linha(linhas, "0 a 49") and "SORTEADO, 3 de 600" in linha(linhas, "0 a 0")
    _, linhas = m.julgar(leitura(lambda g, i, k: {"0 a 49": k * (i % 2), "0 a 0": 0}.get(g, k)))
    assert "POR BICHO" in linha(linhas, "0 a 49") and "NUNCA" in linha(linhas, "0 a 0")


def test_controle_errado_reprova_e_falta_nao_passa():
    s, linhas = m.julgar(leitura(lambda g, i, k: 0))
    assert s == 1 and "CONTROLE ERRADO" in linha(linhas, "0 a 100")
    s, linhas = m.julgar(leitura(lambda g, i, k: k, {"uvj00": (None, None)}))
    assert s == 2 and any(x.startswith("SEM MEDIDA  sem efeito") for x in linhas)


def test_o_leitor_cobre_o_valor_mais_alto():
    r = m.roteiro()
    assert f'CheckStat("uvj01",{m.VIDA + m.N},MAXHITPOINTS)' in r
    assert 'CheckStat("uvj00",400,MAXHITPOINTS)' in r and "23,STR)" in r


def test_nivel_so_em_efeito_sem_dado():
    for g, atr, _, ef in m.grupos().values():
        if ef and struct.unpack_from("<II", ef, 0x30) != (0, 0):
            assert atr != m.VIDA_MAX and "nivel" in g
    s, linhas = m.julgar(leitura(lambda g, i, k: 0 if "nivel" in g else k))
    assert s == 0 and "NAO AGE" in linha(linhas, "292, nivel maximo 1")
