"""P304: quem domina quem, a leitura dos efeitos e o conserto com o WeiDU de verdade numa copia das magias do jogo."""
import shutil
import tempfile
from pathlib import Path

import pytest

import juiz_racas as j
import provar_racas_consertadas as pr

JOGOS = Path.home() / "Jogos"
ANTES = [JOGOS / n for n in ("_prova-luth5", "_prova-luth4", "_prova-virtude")]  # cópias de ANTES do conserto: numa já consertada o teste não prova nada
COPIA = next((c for c in ANTES if c.is_dir()), ANTES[0])  # sumiram todas: falha, não pula (01/01/2027)


def test_domina_so_quem_nao_perde_em_nada():
    assert j.vence({"a": 1, "b": 1}, {"a": 1}) == ["b"]
    assert j.vence({"a": 1}, {"a": 1}) is None                      # igual nao domina
    assert j.vence({"a": 2}, {"a": 1, "b": 1}) is None              # perde em b
    assert j.vence({"a": 1}, {"a": 1, "pena": -1}) == ["pena"]      # nao ter a pena tambem e vantagem
    assert j.vence({"a": 2}, {"a": 1, "l": 5}, {"l"}) == ["a"]


def test_dentro_e_fora_da_raca():
    r = j.julgar({"x1": ("X", {"a": 1}), "x2": ("X", {"a": 2}), "y": ("Y", {"b": 1})})
    assert [(d, q, m) for d, q, _, m in r] == [("x1", "x2", True)]


def test_efeitos_e_limite_de_atributo():
    o, aj = {}, [0] * 6
    j.aplicar(o, aj, [(44, 1, 0, "", 0), (219, 5, 3, "", 4), (0, 5, 16, "", 0), (171, 0, 0, "P", 0), (171, 0, 0, "P", 0), (104, 90, 2, "", 0)])
    assert aj[0] == 1 and o == {"CA contra gigantes": 2, "CA natural": 5, "poder P": 2, "experiência": 90}
    t = {}
    j.aplicar(t, [0] * 6, [(278, -1, 0, "", 0), (0, -1, 0, "", 0), (0, 7, 16, "", 0)])  # raca grande: o tamanho pesa contra, a armadura natural segue a parte
    assert t == {"acerto pelo tamanho": -1, "armadura pelo tamanho": -1, "CA natural": 3} and j.vence({}, {"acerto pelo tamanho": -1}) == ["acerto pelo tamanho"]
    with pytest.raises(ValueError):
        j.aplicar({}, aj, [(999, 0, 0, "", 0)])
    j.notas(o, [3] * 6, [18] * 6, aj, False)
    assert o["Força com 18"] == 19
    j.notas(o, [6] * 6, [18] * 6, aj, True)
    assert o["Força com 18"] == 18 and o["Força com 3"] == 6


@pytest.mark.skipif(not shutil.which("weidu") or not JOGOS.is_dir(), reason="precisa do WeiDU e do jogo")
def test_o_conserto_deixa_zero_dominada_e_nao_soma_na_segunda_vez(monkeypatch):
    with tempfile.TemporaryDirectory(prefix="racas-", dir=Path.home() / ".cache") as t:  # o dialog.tlk e grande para o /tmp, que mora na memoria
        voltas = pr.instalar(COPIA, t + "/j", 2)
    assert voltas[0] == voltas[1]
    import auditar_subracas as aud
    mudou = {n.removeprefix("override/") for n in voltas[0]}
    assert mudou <= {"uvs_leve.spl", "sr_hlgho.spl", "uvs_mlua.spl", "uvs_mbos.spl", "sr_drow.spl", "sr_svirf.spl", "uvsvrm.spl", "uvsvrm.eff", "uvpasso.spl", "splprot.2da", pr.FALAS} | {f"uvsvr{n}.spl" for n in range(3, 9)}
    magias = {n.removeprefix("override/").removesuffix(".spl"): b for n, b in voltas[0].items() if n.endswith(".spl")}
    ef = {n: [e[:4] for e in aud.efeitos(b)] for n, b in magias.items()}
    assert ef["uvs_leve"][0] == (6, 1, 0, "") and ef["sr_hlgho"][0] == (49, 1, 0, "") and ef["uvs_mlua"][0] == (171, 0, 0, "UVDLUZ") and ef["uvs_mbos"][0] == (171, 0, 0, "UVPASSO")
    assert ef["uvpasso"] == [(321, 0, 0, "UVPASSO"), (176, 2, 0, "")]
    assert len(ef["sr_hlgho"]) == 5 and len(ef["uvs_leve"]) == len(ef["uvs_mlua"]) == 2
    assert [e[1] for e in ef["sr_drow"] if e[0] == 104] == [80]
    assert [e[1] for e in ef["sr_svirf"] if e[0] == 166] == [20] and ef["sr_svirf"].count((272, 6, 3, "UVSVRM")) == 1
    assert ef["uvsvr3"] == [(321, 0, 0, "UVSVR3"), (166, 5, 0, "")]
    assert [(op, n, r) for op, n, _, r in ef["uvsvrm"]] == [(326, n, f"UVSVR{n}") for n in range(3, 9) for _ in range(3)]
    # as tres perguntas apontam para "nivel 1, 2 ou 3 maior que n"
    tab = voltas[0].get("override/splprot.2da") or next(p for p in (COPIA / "override").iterdir() if p.name.lower() == "splprot.2da").read_bytes()
    linhas = [x.split()[1:] for x in tab.decode("latin1").splitlines()[3:] if x.split()]
    assert {tuple(linhas[p2]) for _, _, p2, _ in ef["uvsvrm"]} == {("34", "-1", "3"), ("68", "-1", "3"), ("69", "-1", "3")}
    assert voltas[0]["override/uvsvrm.eff"][0x30:0x38] == b"UVSVRM\0\0"
    novas = pr.falas(voltas[0][pr.FALAS], 301909, 301913, 301915, 306255, 306250, 306256, 301053, 301066, 301072, 301055, 301067, 301073)
    assert "sem outras" not in novas[0] + novas[1] and novas[6:] == ["HALFLING CORAÇÃO-FORTE", *["Halfling Coração-Forte"] * 2, "HALFLING FANTASMA", *["Halfling Fantasma"] * 2]
    for texto, trecho in zip(novas, ("+1 Carisma", "Luzes Dançantes 1/dia", "Passo Ligeiro 1/dia", "+1 Sabedoria", "80% da experiência", "20% Resistência à Magia, mais 5% por nível acima do 3º, até 50%")):
        assert texto.count(trecho) == 1, texto
    import medir_classes as mc
    Medidor = mc.Medidor

    def com_conserto(jogo):
        m = Medidor(jogo)
        ler = m.l.ler
        m.l.ler = lambda n, tipo: magias.get(n.lower()) if tipo == "spl" and n.lower() in magias else ler(n, tipo)
        return m
    monkeypatch.setattr(mc, "Medidor", com_conserto)
    racas = j.ler_jogo(COPIA)
    assert len(racas) >= 31 and [x[:2] for x in j.julgar(racas) if x[3]] == []
    assert [x[:2] for x in j.julgar(racas, j.SO_LADRAO) if x[3]] == []


def test_a_prova_em_partida_reprova_quem_nao_ganhou():
    f = lambda **k: {"atributos": (9, 0, 9, 9, 9, 9, 9), "efeitos": {}} | k  # noqa: E731
    assert pr.julgar("pes-leves", "Destreza: 12|Carisma: 8|", f()) == [] == pr.julgar("fantasma", "Sabedoria: 8|", f())
    assert pr.julgar("pes-leves", "Carisma: 9|", f()) and pr.julgar("fantasma", "", f())
    assert pr.julgar("drow", "", f(efeitos={(104, 80, ""): 1})) == [] and pr.julgar("drow", "", f(efeitos={(104, 90, ""): 1}))
    assert pr.julgar("gnomo-das-profundezas", "", f(efeitos={(166, 20, ""): 1}, passageiros={})) == []
    assert pr.julgar("gnomo-das-profundezas", "", f(efeitos={(166, 20, ""): 1}, passageiros={(166, 5, "UVSVR3"): 1}))


def test_moral_e_labirinto_do_minotauro_tem_regra():
    import juiz_racas as jr
    olhos = {}
    jr.aplicar(olhos, {}, [(23, 3, 0, "", 0), (101, 0, 213, "", 0), (101, 0, 109, "", 0)])
    assert olhos == {"moral": 3, "imune a labirinto": 1, "imune a paralisia": 1}


def test_o_vigor_do_orc_e_poder_e_outro_326_ainda_derruba():
    import juiz_racas as j
    olhos = {}
    j.aplicar(olhos, {}, [(326, 0, 0, "UVRPORC", 0)])
    assert olhos == {"poder UVRPORC": 1}
    try:
        j.aplicar(olhos, {}, [(326, 0, 0, "OUTRO", 0)])
    except ValueError:
        return
    raise AssertionError("efeito sem regra passou")


@pytest.mark.skipif(not JOGOS.is_dir(), reason="precisa do jogo")
def test_na_leva_com_o_2460_nenhuma_raca_e_dominada():
    racas = j.ler_jogo(JOGOS / "_prova-leva21")
    assert len(racas) >= 33 and [x[:2] for x in j.julgar(racas) if x[3]] == []
