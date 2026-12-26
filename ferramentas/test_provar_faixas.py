"""1290: a prova em jogo das faixas trocadas separa feitico que nao chegou de efeito que nao agiu. Sem jogo."""
import struct

import provar_faixas as f

CERTO = {n: (99 if a[0] == "lanca" or not a[4] and not a[3] else 100 if a[3] else 0, not a[4], {(0, -2), (8, 7)} if a[0] == "lanca" else set()) for n, a in f.ALVOS.items()}


def com(**k):
    return f.julgar(CERTO | k)


def test_certo_passa():
    assert com() == ([], [])


def test_acusa_efeito_que_nao_agiu():
    assert "sem os -2 de armadura" in com(uvfl1=(99, True, {(8, 7)}))[0][0]
    assert "devia morrer" in com(uvfn3=(90, True, set()))[0][0]
    assert "morreu e nao devia" in com(uvfn7=(0, False, set()))[0][0]


def test_quem_salva_se_julga_pelo_grupo():
    morto = (0, False, set())
    assert com(uvfs50=morto, uvfs51=morto, uvfs52=morto) == ([], [])  # azar no dado nao e defeito
    assert com(**{f"uvfs6{i}": morto for i in range(4)})[0] == ["nuvem, nivel 6, salva: nenhum dos 4 viveu"]
    assert com(**{f"uvfs5{i}": (100, True, set()) for i in range(4)})[1] == ["nuvem, nivel 5, salva: a nuvem nao chegou"]


def test_um_pulso_so_muda_alvo_e_projetil():
    d = bytearray(0x72 + 40 + 48)
    struct.pack_into("<IHI", d, 0x64, 0x72, 1, 0x72 + 40)
    d[0x72 + 0x0C] = 4
    struct.pack_into("<H", d, 0x72 + 0x26, 413)
    e = f.um_pulso(d)
    assert e[0x72 + 0x0C] == 1 and struct.unpack_from("<H", e, 0x72 + 0x26)[0] == 1
    assert [i for i in range(len(d)) if d[i] != e[i]] == [0x7E, 0x98, 0x99]


def test_golem_ferido_e_defeito():
    assert "o golem e imune" in com(uvfg5=(93, True, set()))[0][0]


def test_feitico_que_nao_chegou_nao_e_defeito():
    assert com(uvfl1=(100, True, set())) == ([], ["lanca, nivel 1, salva: o feitico nao chegou"])
    assert "a nuvem nao chegou" in com(uvfn9=(100, True, set()))[1][0]


def test_o_save_espera_a_lanca_chegar():
    fs = f.fases([(400 * i, 100) for i in range(7)])
    ultima = max(i for i, (_, x) in enumerate(fs) if "IWPR216" in x)
    save = next(i for i, (_, x) in enumerate(fs) if "SaveGame" in x)
    assert sum(ms for ms, _ in fs[ultima:save]) >= 5000  # o tempo de cada passo corre depois dele


def test_ficha_leva_nivel_salvamento_e_nome():
    c = f.ficha(bytes(0x2D4), "uvfg5", 5, f.SALVA, True)
    assert c[0x234] == 5 and 0 <= struct.unpack_from("<b", c, 0x54)[0] == f.SALVA and c[0x272] == 144 and c[0x280:0x286] == b"uvfg5\0"
