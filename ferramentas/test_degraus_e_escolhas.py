"""As tres vermelhas falsas da zero (02/01/2027), sem jogo: degrau que substitui o anterior, vida que entra por dentro de outro poder, forma que pede escolha, nome trocado pelo 2750."""
import struct

import auditar_progressao as a
import provar_classes as pc
import provar_dupla as d
import provar_progressao as p
import provar_surtos as s
import pytest


def spl(*efeitos):
    """magia de mentira: uma habilidade no nivel 1 e os efeitos (op, p1, p2, tempo, recurso)"""
    b = bytearray(0x72 + 40)
    struct.pack_into("<IHI", b, 0x64, 0x72, 1, len(b))
    struct.pack_into("<H", b, 0x72 + 0x10, 1)
    struct.pack_into("<HH", b, 0x72 + 0x1E, len(efeitos), 0)
    for op, p1, p2, tempo, rec in efeitos:
        e = bytearray(48)
        struct.pack_into("<H", e, 0, op)
        struct.pack_into("<iI", e, 4, p1, p2)
        e[0xC], e[0x12] = tempo, 100
        e[0x14:0x14 + len(rec)] = rec.encode()
        b += e
    return bytes(b)


class Jogo:
    def __init__(self, **magias):
        self.m, self.k = magias, self

    def tem(self, n, tipo):
        return tipo == a.SPL and n in self.m

    def existe(self, n, _):
        return n in self.m

    def pega(self, n, tipo):
        return self.m[n]

    def do_jogador(self):
        return list(self.m)


DEGRAUS = Jogo(**{n: spl((321, 0, 0, 1, "UVA"), (321, 0, 0, 1, "UVB"), (37, 1, 0, 9, "")) for n in ("UVA", "UVB")}, SOMA=spl((37, 1, 0, 9, "")), SO=spl((321, 0, 0, 1, "SO"), (37, 1, 0, 9, "")))


def test_o_degrau_novo_tira_o_velho_e_quem_soma_continua_somando():
    assert p.os_que_valem(DEGRAUS, ["UVA", "UVA", "SOMA", "UVB", "SOMA"]) == {"UVA": 0, "UVB": 1, "SOMA": 2}
    assert p.os_que_valem(DEGRAUS, ["UVB", "UVA"]) == {"UVA": 1, "UVB": 0}  # vale a ordem dos niveis, nao a do nome
    assert p.os_que_valem(DEGRAUS, ["SO", "SO", "SO"]) == {"SO": 1}


def test_vida_por_dentro_de_outro_poder_so_conta_para_a_classe_dele():
    x = Jogo(FORA=spl((326, 3, 105, 1, "DENTRO")), DENTRO=spl((18, 1, 0, 9, "")), OUTRA=spl((326, 3, 110, 1, "DENTRO")))
    assert p.vida_do_poder(x, "FORA", 3) == 1 and p.vida_do_poder(x, "FORA", 2) == 0 == p.vida_do_poder(x, "FORA")
    assert p.vida_do_poder(x, "OUTRA", 3) == 0  # outra condicao nao e classe


def test_forma_que_pede_escolha_vira_uma_linha_por_escolha(monkeypatch):
    x = Jogo(FORMA=spl((326, 225, 110, 1, "URSO"), (326, 226, 110, 1, "LOBO")), URSO=spl((53, 0x7201, 2, 1, "")), LOBO=spl((53, 0x7B00, 2, 1, "")),
             LISTA=spl(), ESCA=spl((328, 0, 225, 9, "")), ESCB=spl((328, 0, 226, 9, "")), SOLTA=spl((53, 0x7F0B, 2, 1, "")))
    monkeypatch.setattr(s, "escolhas", lambda _, n: ["ESCA", "ESCB", "3"] if n == "LISTA" else [])
    assert s.com_escolha(x, "FORMA") == [("FORMA+ESCA", ["0x7201"]), ("FORMA+ESCB", ["0x7b00"])]
    assert s.com_escolha(x, "SOLTA") == []


def test_a_escolha_entra_antes_do_primeiro_save_e_a_magia_depois():
    roteiro = [str(acao) for _, acao in s.fases([("FORMA+ESCA", ["0x7201"])], True)]
    onde = lambda t: next(i for i, z in enumerate(roteiro) if t in z)  # noqa: E731
    assert onde("ESCA") < onde("pronta") < onde("FORMA") < onde("surto") and not any("+" in z for z in roteiro if "ApplySpellRES" in z)


def test_o_nome_de_hoje_herda_a_licenca_e_a_forma_nao_tem_licenca(monkeypatch):
    monkeypatch.setattr(s, "trocados", lambda _: {"spwm183": "spwi415"})
    monkeypatch.setattr(s, "FICA", {"SPWM183": {"itens", "efeitos"}})
    monkeypatch.setattr(s, "SEM_MARCA", set())
    s.traduz("copia")
    antes, depois = {"itens": [], "vida maxima": 9}, {"itens": ["SQUIRP"], "vida maxima": 8}
    assert s.conferir("SPWI415", antes, depois) == ["vida maxima: 9 -> 8"]
    assert len(s.conferir("SPWI415", antes, depois, True)) == 2


# a XP em que cada nivel da lista comeca, e a do seguinte, das duas classes da vez (XPLEVEL)
DEGRAU = {16: ((125000, 250000), (200000, 300000)), 18: ((225000, 450000), (300000, 600000)), 9: ((125000, 250000), (220000, 440000)), 13: ((135000, 250000), (220000, 440000))}


@pytest.mark.parametrize("pct", (100, 110))
def test_o_nivel_ve_a_xp_da_lista_com_ou_sem_o_bonus_do_humano(monkeypatch, pct):
    monkeypatch.setattr(pc, "PCT_XP", pct)
    for q in d.com_a_xp_do_humano(d.CASOS_SEM_KIT):
        assert q[4] < q[5] and all(de <= q[5] * pct // 100 < ate for de, ate in DEGRAU[q[0]]), (pct, q)


def test_sem_o_desconto_o_humano_passa_do_nivel():
    assert any(not de <= q[5] * 110 // 100 < ate for q in d.CASOS_SEM_KIT for de, ate in DEGRAU[q[0]])


def test_a_raca_leva_os_tracos_que_o_2870_separou():
    import provar_poderes_racas as r
    magia = "UVR" + r.gr.RACAS["hobgoblin"][0]
    junto = lambda ps: "\n".join(str(z) for _, z in r.fases_equipe(ps))  # noqa: E731
    assert magia in junto({}) and "UVTRC071" not in junto({})
    com = junto({magia.lower(): ["uvtrc035", "uvtrc071"]})
    assert com.index(magia) < com.index("UVTRC035") < com.index("UVTRC071") and com.count("UVTRC071") == 1


def test_a_equipe_das_racas_tem_prazo_para_o_meio():
    """02/01/2027: com os tracos do 2870 o meio so sai aos 47 s, e um log: espera 40"""
    import re
    from pathlib import Path

    import provar_poderes_racas as pr
    tracos = {f"uvr{pr.gr.RACAS[n][0].lower()}": ["uvtrc001"] * 7 for n, _ in pr.EQUIPE}
    gasta = 0
    for ms, x in pr.fases_equipe(tracos):
        gasta += ms
        if "'meio'" in x:
            break
    vezes = len(re.findall(r"log:UVREF\.meio", Path(pr.__file__).read_text(encoding="utf-8")))
    assert gasta / 1000 < 40 * vezes
