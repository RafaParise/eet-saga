"""P322: a comparacao da prova da biblioteca (29/12/2026)"""
import provar_biblioteca as b

CERTO = """cura 1 7 1 CLERIGO
chama 3 60 90 CONJURADOR
esculpe-dado 4 3 4 MAGO
esculpe-tempo 4 0 1200 MAGO
coragem 5 3 3 GUERREIRO
preciso 7 12 0 ESPADACHIM
caca 8 0 0 PATRULHEIRO
cura-propria 9 24 0 DRUIDA
cura-propria 10 0 1 METAMORFO
esconde 10 0 1 METAMORFO"""


def test_comparar():
    assert b.comparar(CERTO, {1: 2, 2: 1})[0] == 0
    assert b.comparar("", {})[0] == 2
    assert b.comparar(CERTO, {1: 2, 2: 2})[0] == 1
    assert b.comparar(CERTO + "\ncura 2 7 1 SACERDOTE", {1: 2, 2: 1})[0] == 1
    assert b.comparar(CERTO.replace("coragem 5 3 3", "coragem 5 5 5"), {1: 2, 2: 1})[0] == 1
    assert b.comparar("\n".join(CERTO.splitlines()[1:]), {1: 2, 2: 1})[0] == 1


def test_a_forma_cura_de_10_a_60_por_cento_do_que_se_perdeu():
    cinco = CERTO.replace("cura-propria 9 24 0", "cura-propria 9 5 0")
    assert b.comparar(cinco, {1: 2, 2: 1}, 45)[0] == 0  # 10% de 45, para cima
    assert b.comparar(cinco, {1: 2, 2: 1})[0] == 1
    assert b.comparar(cinco.replace(" 5 0 DRUIDA", " 28 0 DRUIDA"), {1: 2, 2: 1}, 45)[0] == 1


def test_decoradas():
    ficha = bytearray(0x2D4 + 17 * 16)
    ficha[0x2A8:0x2AC], ficha[0x2B0:0x2B4] = (0x2D4).to_bytes(4, "little"), len(ficha).to_bytes(4, "little")
    for i in range(17):
        ficha[0x2D4 + 16 * i] = i % 7
        ficha[0x2D4 + 16 * i + 6] = 0 if i < 7 else 1
    nova = b.decoradas(ficha)
    assert b.prontas(nova) == 2 and b.prontas(ficha) == 0
