import re

import emboscadas_montar as b

HORA = '''IF
  !GlobalTimerNotExpired("RandomSpawn","MYAREA")
  TimeGT(%d)
THEN
  RESPONSE #100
    SetGlobalTimer("RandomSpawn","MYAREA",EIGHT_HOURS)
%sEND
'''
HISTORIA = 'IF\n  !GlobalTimerNotExpired("RandomSpawn","MYAREA")\n  !Dead("Edwin")\nTHEN\n  RESPONSE #100\n    CreateCreature("BRENDA",[1.2],E)  // ~Brendan~\nEND\n'


def cria(c, n):
    return "".join(f'    CreateCreature("{c}",[{10 * i}.5],S)  // ~x~\n' for i in range(n))


BAF = HISTORIA + "\n" + HORA % (3, cria("OGRE", 2)) + "\n" + HORA % (9, cria("gibber", 8)) + "\n" + HORA % (12, cria("wyvern", 1)) + "\nIF\n  True()\nTHEN\n  RESPONSE #100\n    NoAction()\nEND\n"


class Fonte:
    inteiros = {"RDUOGRO": ["ogregr"] * 8, "RDUGIBBE": ["gibber"] * 8}
    PE = {"ogregr": (12, 270), "ogre": (12, 270), "gibber": (4, 35), "wyvern": (30, 1400)}

    def pe(self, c):
        return self.PE.get(c, (0, 0))

    def barata(self, c, preco):
        return f"{c}@"


def test_a_historia_fica_e_vem_antes():
    novo, contas = b.area(Fonte(), BAF, 0.5)
    assert len(contas) == 3 and HISTORIA.strip() in novo and novo.index("BRENDA") < novo.index("UVFORCA") < novo.index("True()")
    assert not b.sorteado(HISTORIA) and b.sorteado(HORA % (3, cria("OGRE", 2)))


def test_cada_hora_tem_as_oito_forcas_e_zera_depois():
    novo, _ = b.area(Fonte(), BAF, 0.5)
    for h in (3, 9, 12):
        assert novo.count(f"TimeGT({h})") == len(b.FORCAS)
    for x in b.blocos(novo):
        if "@" in x:
            assert all('SetGlobal("UVFORCA","MYAREA",0)' in r and "SetGlobalTimer" in r for r in x.split("RESPONSE")[1:])


def test_a_quantidade_cresce_com_a_equipe():
    f = Fonte()
    assert [len(b.quem(f, "RDUGIBBE", s, 8)) for s in (2, 6, 12, 90)] == [3, 8, 8, 8]
    assert [len(b.quem(f, "wyvern", s, 1)) for s in (6, 18, 90)] == [1, 3, 3]
    assert len(b.quem(f, "sempoder", 90, 4)) == 4


def test_equipe_fraca_nao_recebe_o_bicho_grande_do_vizinho():
    novo, _ = b.area(Fonte(), BAF, 0.5)
    fraco = next(x for x in b.blocos(novo) if "TimeGT(9)" in x and '"MYAREA",1)' in x)
    assert "wyvern" not in fraco and "gibber" in fraco
    forte = next(x for x in b.blocos(novo) if "TimeGT(9)" in x and '"MYAREA",8)' in x)
    assert {"wyvern@", "gibber@", "ogregr@"} <= set(re.findall(r'CreateCreature\("([^"]+)"', forte))


def test_a_forca_vai_do_maior_ao_menor():
    ks = [(int(re.search(r"LevelPartyGT\((-?\d+)", x)[1]), int(re.search(r"NumInPartyGT\((\d+)", x)[1]), int(re.search(r'"MYAREA",(\d)\)\nEND', x)[1])) for x in b.forca()]
    assert ks[0] == (13, 4, 7) and ks[-1] == (-1, 0, 1) and next(k for n, g, k in ks if n == 0 and g == 4) == 2


def test_acusa_a_ficha_que_o_jogo_nao_tem():
    class F:
        cre = {"uvencbm"}
    t = 'CreateCreature("uvencbc",[1.2],S)\nCreateCreature("uvencbm",[1.2],S)\nCreateCreature("uvz001",[1.2],S)\n'
    assert b.sem_ficha([t], F()) == {"uvencbc"}


def test_a_conta_e_por_especie():
    assert b.contagem(["BANDIT"] * 5 + ["bandita"] * 5) == [("RDUBANDI", 5), ("bandita", 5)]
    assert b.contagem(["hobgob", "hobgob_a"]) == [("RDUHOBGO", 2)]


def test_ler_baf_pela_pasta_de_atalhos_e_a_que_falta_fica_fora(tmp_path, monkeypatch):
    (tmp_path / "override").mkdir()
    monkeypatch.setattr(b.weidu_leitura, "citados", lambda copia, recursos: set())
    monkeypatch.setattr(b.weidu_leitura, "ler", lambda j, recursos: {"BG1.BAF": b"um", "BG3.BAF": b"tr\xeas"} if j != tmp_path else {})
    assert b.ler_baf(tmp_path, ["bg1", "bg2", "bg3"]) == {"bg1": "um", "bg3": "três"}
