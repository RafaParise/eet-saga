"""o julgador e as leituras do provar_plano_de_bolso.py, sem abrir o jogo"""
import struct
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_plano_de_bolso as b  # noqa: E402

CERTO = {n: (1, 1, "AR4500" if plano else "AR5500") for n, (_, _, plano) in b.ESPERA.items()} | {101: (0, 0, "AR5500"), 131: (0, 0, "AR5500")}


def gam(sabe=(), prontas=(), var=1):
    """um .gam minimo: cabecalho, um membro, a ficha dele e uma variavel"""
    membro, ficha, glob = 0x100, 0x200, 0x800
    g = bytearray(0x900)
    struct.pack_into("<I", g, 0x20, membro)
    struct.pack_into("<II", g, membro + 4, ficha, 0x600)
    g[ficha:ficha + 8] = b"CRE V1.0"
    struct.pack_into("<II", g, 0x38, glob, 1)
    g[glob:glob + 15] = b"GAVEPOCKETPLANE"
    struct.pack_into("<i", g, glob + 0x28, var)
    struct.pack_into("<6I", g, ficha + 0x2A0, 0x2D4, len(sabe), 0, 0, 0x3D4, len(prontas))
    for k, n in enumerate(sabe):
        g[ficha + 0x2D4 + 12 * k:ficha + 0x2D4 + 12 * k + len(n)] = n
    for k, (n, pode) in enumerate(prontas):
        o = ficha + 0x3D4 + 12 * k
        g[o:o + len(n)] = n
        g[o + 8] = pode
    return bytes(g)


def test_conta_o_poder_na_ficha_e_o_que_ainda_se_usa():
    assert b.poderes(gam([b"SPIN101", b"SPIN649"], [(b"SPIN649", 1), (b"SPIN101", 1)])) == (1, 1)
    assert b.poderes(gam([b"spin649", b"SPIN649"], [(b"SPIN649", 0)])) == (2, 0)
    assert b.poderes(gam()) == (0, 0)


def test_ficha_fora_do_lugar_reclama_em_vez_de_contar_lixo():
    g = bytearray(gam([b"SPIN649"]))
    struct.pack_into("<I", g, 0x200 + 0x2A4, 0xFFFFFFFF)  # 01/01/2027: o endereco errado lia -1 feiticos e prendia o leitor
    with pytest.raises(ValueError):
        b.poderes(bytes(g))


def test_controle_zera_so_a_variavel():
    g = gam([b"SPIN649"])
    z = b.sem_variavel(g)
    assert len(z) == len(g) and [k for k in range(len(g)) if g[k] != z[k]] == [0x800 + 0x28]
    with pytest.raises(ValueError):
        b.sem_variavel(g.replace(b"GAVEPOCKETPLANE", b"OUTRAVARIAVEL__"))


def test_tudo_certo_sai_0_e_diz_quem_tira():
    saida, linhas = b.julgar(CERTO)
    assert saida == 0 and "TIRA" in linhas[-1] and "NAO tira" in b.julgar(CERTO | {131: (1, 1, "AR5500")})[1][-1]


@pytest.mark.parametrize("bloco, visto", [(111, (0, 0, "AR5500")), (111, (2, 2, "AR5500")), (111, (1, 0, "AR5500")), (112, (1, 1, "AR5500")), (122, (1, 1, "AR4500")), (103, (0, 0, "AR5500"))])
def test_sumiu_dobrou_ou_nao_levou_reprova(bloco, visto):
    assert b.julgar(CERTO | {bloco: visto})[0] == 1


def test_sem_save_ou_controle_furado_nao_prova():
    assert b.julgar(CERTO | {113: None})[0] == 2
    assert b.julgar(CERTO | {101: (1, 1, "AR5500")})[0] == 2


def test_cada_caso_grava_os_blocos_que_a_tabela_espera():
    for c, (de, ate) in b.CASOS.items():
        txt = " ".join(x for _, x in b.fases(c))
        assert [n for n in b.ESPERA if f"bloco {n}'" in txt] == list(range(de, ate + 1))
        assert ate - de < 4  # o jogo so guarda quatro gravacoes rapidas


def test_gravacao_recusada_no_plano_vale_a_outra_da_mesma_visita():
    for falta, outra in b.OUTRA.items():
        saida, linhas = b.julgar(CERTO | {falta: None})
        assert saida == 0 and any(x.startswith(str(falta)) and "recusou" in x for x in linhas)
        assert b.julgar(CERTO | {falta: None, outra: None})[0] == 2
        assert b.ESPERA[falta][2] and b.ESPERA[outra][2]  # so dentro do Plano
    assert b.julgar(CERTO | {104: None, 112: (1, 1, "AR5500")})[0] == 1  # a outra gravou fora do Plano: nao levou


def test_save_de_tentativa_anterior_nao_vira_resultado(tmp_path, monkeypatch):
    """02/01/2027: sem o 104 o no-plano nem comecou, e a prova mostrou os blocos 121 a 123 de outra rodada"""
    velho = tmp_path / "no-plano/s/000000001-velho"
    velho.mkdir(parents=True)
    monkeypatch.setattr(b.i.pe, "do_bloco", lambda pasta, n: None)
    monkeypatch.setattr(b.p, "rodar", lambda *a, **k: {"dar": []})
    assert b.main([str(tmp_path), str(tmp_path), "--base", str(tmp_path)]) == 2 and not velho.exists()
