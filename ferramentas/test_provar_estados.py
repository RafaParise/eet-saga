"""provar_estados.py (P391): a conta da memoria do mago, o contador do feitico e o julgamento, sem abrir o jogo"""
import json
import struct
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import medir_estados as me  # noqa: E402
import provar_estados as p  # noqa: E402


def cre(vida=100, magias=()):
    b = bytearray(0x2D4)
    struct.pack_into("<HH", b, 0x24, vida, vida)
    struct.pack_into("<II", b, 0x2B0, len(b), len(magias))
    return bytes(b) + b"".join(n.encode().ljust(8, b"\0") + struct.pack("<I", f) for n, f in magias)


def test_so_petrifica_e_a_conta_do_que_ele_lancou():
    d = p.so_petrifica(cre(magias=[("SPWI104", 1), ("SPWI612", 1), ("SPWI605", 0)]))
    assert [d[0x2D4 + 12 * i:0x2DC + 12 * i].rstrip(b"\0") for i in range(3)] == [b"SPWI104", b"SPWI604", b"SPWI604"]
    assert [struct.unpack_from("<I", d, 0x2DC + 12 * i)[0] for i in range(3)] == [0, 1, 1] and p.lancou(d) == 0
    gasto = bytearray(d)
    struct.pack_into("<I", gasto, 0x2DC + 12, 0)
    assert p.lancou(bytes(gasto)) == 1


def mago(roteiro, nivel=20, lugares=6, anim=0x6210):
    b = bytearray(cre(magias=[("SPWI605", 1)] * lugares))
    b[0x234], b[0x273] = nivel, 1
    struct.pack_into("<H", b, 0x28, anim)
    p.nome_em(b, p.SCRIPTS[-1], roteiro)
    return bytes(b)


class Jogo:
    def __init__(self, **arq):
        self.arq = {k.replace("__", "#"): v for k, v in arq.items()}

    def nomes(self, ext):
        return [k for k, v in self.arq.items() if (v[:2] == b"SC") == (ext == "bcs")]

    def ler(self, nome, ext):
        return self.arq.get(nome)


def test_o_mago_sai_do_conteudo_e_nao_do_nome():
    petrifica, outro = b"SC 2604", b"SC 2609"
    todos = {f"dw#mg{i}.bcs" for i in (149, 2, 3, 4)}
    gente = dict(fsmage04=mago("DW#MG149"), abmago=mago("DW#MG2"), aalich=mago("DW#MG3", anim=0x7F0D), aanovo=mago("DW#MG4", nivel=14))
    sorteado = Jogo(**gente, dw__mg149=outro, dw__mg2=petrifica, dw__mg3=petrifica, dw__mg4=petrifica)
    assert p.mago_que_petrifica(sorteado, todos) == ("abmago", "dw#mg2")  # o caso da _prova-zero
    assert p.mago_que_petrifica(Jogo(**gente, dw__mg149=petrifica, dw__mg2=petrifica), todos) == ("fsmage04", "dw#mg149")  # havendo, o de sempre
    with pytest.raises(LookupError):  # sem o roteiro de antes nao ha com que comparar
        p.mago_que_petrifica(sorteado, {"dw#mg149.bcs"})


def test_o_contador_entra_no_fim_do_feitico():
    spl = p.cl.cabeca([(1, me.ef(142))], alvo=5, alcance=1)
    novo = p.com_conta(spl, "UVX")
    oh = struct.unpack_from("<I", novo, 0x64)[0]
    assert struct.unpack_from("<H", novo, oh + 0x1E)[0] == struct.unpack_from("<H", spl, oh + 0x1E)[0] + 1
    assert struct.unpack_from("<HB", novo, len(novo) - 48) == (265, 1) and len(novo) == len(spl) + 48


def cena(mago_v=4, mago_n=1, solto=4, nevoa=(3, 1), golpe=(20, 0), por_s=(4, 2), antes=(0, 0, 30), agora=(30, 0, 0), canta=5, cantando=10, lobo=""):
    mem = lambda k: cre(400, [("SPWI604", int(i >= k)) for i in range(6)])  # noqa: E731
    saves, linhas = {}, {}
    for i, (v, m) in enumerate((("v", mago_v), ("n", mago_n))):
        saves[v] = [(100, {f"uvqb{v}": cre(20)}), (130, {f"uvqb{v}": cre(20 + 30 * por_s[i]), f"uvqm{v}": mem(m), "uvqalvo": cre(3000)}), (145, {f"uvqg{v}": cre(30), "uvqalvo": cre(3000)})]
        linhas[v] = [f"nevoa {nevoa[i]}.", "antes 7.", f"atacou {7 + golpe[i]}."]
    hp, fila = [3000] * 3, []
    for tirou in (antes, agora, (cantando, 0, 0)):
        hp = [a - b for a, b in zip(hp, tirou)]
        fila.append((0, {f"uvqi{k + 1}": cre(x) for k, x in enumerate(hp)}))
    saves["c"], linhas["c"] = [(0, {"uvqmn": mem(solto)}), *fila], [f"cantou {canta}."]
    for k in lobo:
        saves[k][-1][1]["estranhos"] = [cre()]
    return [x for x, _ in p.julgar(saves, linhas)]


def test_inimigo_de_fora_tira_a_prova_e_a_imagem_do_genio_nao():
    assert cena(lobo="n") == cena(lobo="v") == [True, None, True, True, True]
    assert cena(lobo="c") == [True, True, True, None]
    def ser(nome, lado):
        b = bytearray(cre())
        b[0x270], b[0x280:0x280 + len(nome)] = lado, nome
        return bytes(b)
    lobo = ser(b"None", 255)
    assert p.estranhos([ser(b"COPY", 255), lobo, ser(b"Gorion", 128)]) == [lobo]


def test_bardo_atira_sem_o_modo_de_cantar():
    fases = [x for _, x in p.fases("c")]
    for s in ("uvbardov", "bdeldotc"):
        i = next(i for i, x in enumerate(fases) if s in x)
        assert "BDAI_SKILL_MODE" in fases[i - 1] and '"LOCALS",0' in fases[i - 1] and "BDAI_INIT_NPC" in fases[i - 1]  # sem o INIT o roteiro volta ao 3


def test_bardo_para_de_atirar_antes_do_save():
    """01/01/2027: o velho atirava mais uns 3 s depois do save, e o dano no 3o entrava na conta do novo (164, 0, 83)"""
    fases = [x for _, x in p.fases("c")]
    for i in (1, 2):
        fim = next(k for k, x in enumerate(fases) if f"cena{i}." in x)
        assert fases[fim - 1] == p.SALVA and 'ChangeAIScript("",CLASS)' in fases[fim - 2] and "ClearActions" in fases[fim - 2]


def test_julgar():
    assert cena() == [True] * 5
    assert cena(mago_n=3)[0] is False
    assert cena(mago_v=1)[0] is None and cena(solto=0)[0] is None  # sem o defeito no velho, ou com o mago calado, nada se prova
    assert cena(golpe=(0, 0))[1] is None  # o velho tem de atacar em nevoa
    assert cena(golpe=(20, 5))[1] is False and cena(nevoa=(3, 2))[1] is False and cena(nevoa=(3, 0))[1] is None
    assert cena(por_s=(4, 4))[2] is False
    assert cena(agora=(0, 0, 30))[3] is False and cena(antes=(0, 0, 0))[3] is None
    assert cena(canta=0)[4] is False and cena(cantando=0)[4] is False


def test_partida_incompleta_nao_prova():
    assert {x for x, _ in p.julgar({"v": [], "n": [], "c": []}, {"v": [], "n": [], "c": []})} == {None}


def test_todo_estado_que_voltou_e_medido():
    """estado novo em docs/estados-fontes.json (volta e canta) sem caso no medir_estados.py reprova; os desvios sao medidos nas MARCAS"""
    d = json.loads((Path(__file__).resolve().parent.parent / "docs/estados-fontes.json").read_text(encoding="utf-8"))
    voltam = {x for r in d["volta"] if not set(r["arquivos"]) & set(me.MARCAS) for x in r["estados"]} | set(d["canta"])
    assert voltam == {x for xs in me.POSTOS.values() for x in xs}


def test_depressa_muda_so_os_ataques_por_rodada():
    d = bytes(range(256)) * 3
    x = p.depressa(d)
    assert x[0x53] == 5 and [i for i in range(len(d)) if d[i] != x[i]] == [0x53]


def test_flecha_envenenada_nao_entra_na_prova_do_bardo():
    """02/01/2027: a AROW14 do Eldoth tira vida por 40 s; o veneno que restava no 3o alvo (69, 52 e 63 pontos) caiu na conta do roteiro novo, que nunca atirou nele"""
    d = bytearray(0x2D4 + 60)
    struct.pack_into("<II", d, 0x2BC, 0x2D4, 3)
    for i, (n, q) in enumerate(((b"BOW17", 0), (b"AROW14", 80), (b"arow14", 20))):
        struct.pack_into("<8sHH", d, 0x2D4 + 20 * i, n, 0, q)
    x = p.flecha_comum(bytes(d))
    itens = [struct.unpack_from("<8sHH", x, 0x2D4 + 20 * i) for i in range(3)]
    assert [(n.split(b"\0")[0].lower(), q) for n, _, q in itens] == [(b"bow17", 0), (b"arow01", 80), (b"arow01", 20)]
    assert len(x) == len(d) and x[:0x2D4] == d[:0x2D4]
    assert "flecha_comum(ficha(l.ler(\"eldoth\"" in Path(p.__file__).read_text(encoding="utf-8")  # a ficha da cena passa por ela
