import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import balanco_armas as b  # noqa: E402


def arma(p, dano, nome):
    return {"pericia": p, "enc": 1, "larga": True, "nome": nome, "golpes": [{"dano": dano}]}


def test_piso():
    ps = [p for p in b.PERICIAS if p not in b.MIRA]
    armas = {f"a{p}_{i}": arma(p, 3 if p == 101 else 8, f"n{p}{i}") for p in ps for i in range(5)}
    armas |= {f"forte{i}": arma(101, 9, f"maca {i}") for i in range(4)} | {"copia": arma(101, 9, "maca 0")}
    m = {"armas": armas, "alcance": {j: [] for j in b.JOGOS} | {"BG1": [n for n in armas if n[0] == "a"]}}
    [(jogo, corte, notas)] = b.piso(m)
    assert jogo == "BG1" and corte == 6.4 and [n for n, (x, _) in notas.items() if x < corte] == ["maca"]
    dep = b.piso(m, {"BG1": ["forte0", "forte1", "forte2", "forte3"]})[0][2]["maca"]
    assert dep == (7.8, 9)
    assert b.piso(m, {"BG1": ["forte0", "copia"]})[0][2]["maca"][1] == 6  # mesmo nome conta uma vez


def test_sorteio_e_loja_de_teste():
    """a arma do tesouro sorteado so entra com sorteio=True, linha dentro de linha tambem; a loja de depuracao nunca entrega nada"""
    import struct

    are = bytearray(0x200)
    are[:8] = b"AREAV1.0"
    struct.pack_into("<IH", are, 0x54, 0, 0)
    struct.pack_into("<HI", are, 0x76, 2, 0x150)
    are[0x94:0x9C] = b"BG2600\0\0"
    are[0x150:0x158], are[0x164:0x16C] = b"sorte1\0\0", b"certa\0\0\0"
    arq = {("bg2600", "are"): bytes(are), ("bg2600", "bcs"): b'"test"', ("rndtres", "2da"): b"2DA V1.0\n*\n  1 2\nsorte1 besta*2 sorte2\nsorte2 funda *\n"}

    class L:
        def nomes(self, e):
            return {"itm": ["certa", "besta", "funda", "demo"], "are": ["bg2600"], "sto": ["test"], "bcs": ["bg2600"]}.get(e, [])

        def ler(self, n, e):
            assert (n, e) != ("test", "sto")
            return arq.get((n, e), b"2DA V1.0\n*\n 1\n" if e == "2da" else b"")
    j = b.jogo_da_area("bg2600")
    assert b.alcance(L())[j]["itm"] == {"certa"}
    assert b.alcance(L(), True)[j]["itm"] == {"certa", "besta", "funda"}


def ac(num, *textos, objeto=""):
    """uma acao como o jogo a guarda no .bcs: tres objetos, os numeros e os textos"""
    ob = "OB\n0 0 0 0 0 0 0 0 0 0 0 0 " + f'"{objeto}"' + "OB\n"
    return f"AC\n{num}{ob}{ob}{ob}0 0 0 0 0" + " ".join(f'"{t}"' for t in textos) + " AC\n"


def test_so_o_que_a_acao_entrega_conta():
    """30/12/2026: o roteiro de combate da Viconia pergunta se alguem carrega a Ticao Espectral +5, e a conta a dava como achada em Dragonspear"""
    pergunta = 'CO\nTR\n16610 0 0 0 0 "PERGUNTA" "" OB\n0 0 ""OB\nTR\nCO\n'
    bcs = pergunta + ac(140, "DADA", "") + ac(82, "CRIADA", "") + ac(169, "DESTROI", "") + ac(116, "TIRA", "") + ac(278, "NOVA", "VELHA", objeto="TAZOK") + ac(356, "ANTES", "DEPOIS") + ac(363, "LOJA", "VENDIDA") + ac(256, "GLOBALX", "GLOBAL2")
    assert b.entrega(bcs.encode(), "bcs") == {"dada", "criada", "nova", "depois", "vendida", "global2"}
    dlg = b'PartyHasItem("PERGUNTA")TakePartyItem("TIRA")DestroyItem("DESTROI")ActionOverride("X",GiveItemCreate("DADA",LastTalkedTo(Myself),1,0,0))AddStoreItem("LOJA","VENDIDA",1,1)CreateItemGlobal("V","GLOBAL","GLOBAL2")TransformItem("ANTES","DEPOIS")giveitem("Minha",Player1)'
    assert b.entrega(dlg, "dlg") == {"dada", "vendida", "global2", "depois", "minha"}
    cena = ac(120, "PIPE04") + ac(140, "DADA")
    assert b.cenas(cena.encode(), "bcs") == b.cenas(b'StartCutSceneMode()StartCutScene("Pipe04")GiveItemCreate("X",Player1,1,0,0)', "dlg") == {"pipe04"}
    assert b.cenas((ac(127, "ATOR") + ac(121) + ac(60, "NOVO") + ac(352, "DAAREA")).encode(), "bcs") == {"novo", "daarea"}  # 127 e o CutSceneId, que so diz quem age
    assert b.entrega(b"", "bcs") == b.entrega(b"", "dlg") == set()


def test_a_arma_que_so_a_cena_entrega():
    """a Lilarcor sai da pipe04, chamada por conversa; a cena vale pelo que entrega, e nao pelas criaturas que mostra (elas podem ser de outro jogo)"""
    import struct

    are = bytearray(0x200)
    are[:8] = b"AREAV1.0"
    struct.pack_into("<IH", are, 0x54, 0, 0)
    struct.pack_into("<HI", are, 0x76, 0, 0x150)
    struct.pack_into("<HI", are, 0x5A, 1, 0x100)  # uma regiao, com o roteiro dela em 0x7C
    are[0x17C:0x184] = b"CANO\0\0\0\0"
    arq = {("bg2600", "are"): bytes(are), ("cano", "bcs"): ac(120, "pipe04").encode(), ("pipe04", "bcs"): (ac(140, "lilarcor") + ac(7, "bicho") + ac(120, "pipe05")).encode(), ("pipe05", "bcs"): ac(82, "outra").encode()}

    class L:
        def nomes(self, e):
            return {"itm": ["lilarcor", "outra", "garra"], "are": ["bg2600"], "cre": ["bicho"], "bcs": ["cano", "pipe04", "pipe05"]}.get(e, [])

        def ler(self, n, e):
            return arq.get((n, e), b"")
    a = b.alcance(L())[b.jogo_da_area("bg2600")]
    assert a["itm"] == {"lilarcor", "outra"} and a["cre"] == set()


def test_o_que_a_criatura_larga():
    """30/12/2026: o Preferido de Cyric leva um amuleto marcado para nao cair, e a conta o dava como da equipe; quem entra na equipe leva o que veste"""
    import struct

    d = bytearray(0x2D4 + 40)
    struct.pack_into("<II", d, 0x2BC, 0x2D4, 2)
    d[0x280:0x285] = b"Minsc"
    d[0x2D4:0x2DB], d[0x2E8:0x2ED] = b"CHALCY3", b"RING1"
    d[0x2D4 + 16], d[0x2E8 + 16] = 10, 3  # 8 = nao cai; 2 = nao se furta
    assert b.o_que_larga(bytes(d)) == ["ring1"]
    assert b.o_que_larga(bytes(d), {"minsc"}) == ["chalcy3", "ring1"]


def test_loja_que_so_perde_o_item_nao_e_alcancada():
    """01/01/2027: o 2920 tira o item vendido das outras lojas da saga, e BG1 passou a 'alcancar' as de BG2 (11 itens dominados sem motivo)"""
    acao = lambda n: b'AC\n%dOB\n0 0 ""OB\nOB\n0 0 ""OB\nOB\n0 0 ""OB\n1 0 0 0 0"ribald" "uvj007" AC\n' % n  # noqa: E731
    assert b.citados(acao(362), "bcs") == set() and {"ribald", "uvj007"} <= b.citados(acao(150), "bcs")
    assert b.citados(b'RemoveStoreItem("ribald","uvj007",1) StartStore("sarbar01",LastTalkedToBy())', "dlg") == {"sarbar01"}
