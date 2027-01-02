"""python3 -m pytest -q ferramentas/test_provar_volta_no_caminho.py"""
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_volta_no_caminho as pv  # noqa: E402

TLK = ["Sim, volte.", "Não. Por enquanto não.", "Adeus, <CHARNAME>, meu corvo viajante!", "Fale mais."]


def tr(i, acao=""):
    return (i, 0, "", acao, "", -1)


def test_separa_quem_manda_embora_de_quem_traz_de_volta():
    estados = [(0, "", [tr(0, "JoinParty()"), tr(1)]), (0, "", [tr(2, 'EscapeAreaMove("AR0509",1,2,SE)')]), (0, "", [tr(3)]), (0, "", [tr(pv.hi.NENHUM, "EscapeArea()")])]
    assert pv.respostas(estados, TLK) == {"vem": ["Sim, volte."], "vai": [", meu corvo viajante!", "Não. Por enquanto não."]}


def test_segue_a_conversa_ate_quem_poe_na_equipe():
    # como o Yoshimo: "adeus" so manda andar dois passos adiante, "volte" so entra no passo seguinte; e a vizinha que nao leva a nada (fica parado) nao conta como despedida
    leva = lambda i, e: (i, 0, "", "", "YOSHP", e)  # noqa: E731
    estados = [(0, "", [leva(0, 1), leva(1, 3), leva(2, 2)]), (0, "", [tr(pv.hi.NENHUM, "JoinParty()")]), (0, "", [tr(pv.hi.NENHUM, "EscapeArea()")]), (0, "", [tr(3)])]
    assert pv.respostas(estados, TLK, "yoshp") == {"vem": ["Sim, volte."], "vai": [", meu corvo viajante!"]}
    assert pv.respostas(estados, TLK, "outro") == {"vem": [], "vai": []}


def test_queda_no_preparo_e_da_prova():
    linhas = ["foi falar a 300", "fala vem 1 Oi", "voltou a 300", "preparando a 900"]
    assert pv.julgar(linhas, ["a"], [300, 900], morreu=True) == [("a 300", "certo"), ("a 900", "sem prova: caiu no preparo, nao no caminho do jogador")]


def test_julga_volta_queda_e_falta_de_prova():
    linhas = ["andando a 300", "foi falar a 300", "fala vem 3 Oi", "voltou a 300", "foi falar a 900", "voltou a 900", "foi falar b 300", "desistiu volta b 300", "nao voltou b 300", "foi falar b 900"]
    assert pv.julgar(linhas, ["a", "b"], [300, 900], morreu=True) == [
        ("a 300", "certo"), ("a 900", "sem prova: voltou sem conversa"), ("b 300", "sem prova: desistiu volta b 300"), ("b 900", "caiu")]
    assert pv.julgar(linhas, ["a", "b"], [300, 900])[3] == ("b 900", "sem prova: a partida nao chegou aqui")


def test_quem_anda_pode_nao_atender_mas_tem_de_existir():
    base = ["foi falar a 300", "desistiu volta a 300", "nao voltou a 300", "achada a 300"]
    assert pv.julgar(base, ["a"], [300]) == [("a 300", pv.ANDOU)]
    assert pv.julgar([*base[:3], "nao parou a", base[3]], ["a"], [300]) == [("a 300", "sem prova: desistiu volta a 300")]  # ninguem a achou depois
    assert pv.julgar([base[0], "fala vem 1 Oi", *base[1:]], ["a"], [300]) == [("a 300", "sem prova: desistiu volta a 300")]  # conversou e nao entrou
    assert pv.julgar(base[:3], ["a"], [300]) == [("a 300", "sem prova: desistiu volta a 300")]
    assert pv.julgar([x.replace("300", "0") for x in base], ["a"], [0]) == [("a 0", "sem prova: desistiu volta a 0")]  # parada, tem de atender


def test_folga_zero_deixa_a_pessoa_parada():
    todos = [*pv.FIXOS, pv.NOVATO, "coran"]
    fs = [x for _, x in pv.fases("AR0300", [(i, i) for i in range(9)], ["coran"], [0, 300], {q: q for q in todos}, {q: [q] for q in todos}, {"vai": [], "vem": []}) if "KickedOut" in x]
    assert [("LOCALS\",1)" in x.replace("\\", "")) for x in fs] == [True, False]


def test_queda_depois_de_voltar_ainda_e_queda():
    assert pv.julgar(["foi falar a 300", "fala vem 1 Oi", "voltou a 300"], ["a"], [300], morreu=True) == [("a 300", "caiu")]


def test_cada_pessoa_pela_sua_partida(tmp_path):
    for q, texto in (("a", "UVREF foi falar a 300\n(o jogo morreu)\n"), ("b", "UVREF foi falar b 300\nUVREF fala vem 1 Oi\nUVREF voltou b 300\n")):
        (tmp_path / q).mkdir()
        (tmp_path / q / "jogo.log").write_text(texto, encoding="utf-8")
    assert pv.julgar_todos(tmp_path, ["a", "b", "c"], [300]) == [("a 300", "caiu"), ("b 300", "certo"), ("c 300", "sem prova: a partida nao chegou aqui")]


def test_clique_unico_e_o_padrao():
    todos = [*pv.FIXOS, pv.NOVATO, "coran"]
    volta = lambda **k: next(x for _, x in pv.fases("AR0300", [(i, i) for i in range(9)], ["coran"], [300], {q: q for q in todos}, {q: [q] for q in todos}, {"vai": [], "vem": []}, **k) if "'volta coran 300'" in x)  # noqa: E731
    conta = lambda x, vezes=90: sum(i % 15 == 14 and i < int(x.split("uvEsp < ")[1].split()[0]) for i in range(vezes))  # noqa: E731
    assert (conta(volta()), conta(volta(cliques=3))) == (0, 2)


def test_o_lua_das_fases_compila_e_a_fala_segue_a_intencao(tmp_path):
    luajit = shutil.which("luajit")
    if not luajit:
        pytest.skip("sem luajit")
    todos = [*pv.FIXOS, pv.NOVATO, "coran"]
    fs = pv.fases("AR0300", [(i, i) for i in range(9)], ["coran"], [300, 900], {q: q[:6] for q in todos}, {q: [q.title()] for q in todos}, {"vai": ["Adeus"], "vem": ["Sim, volte."]})
    casos = "".join(f"assert(loadstring([==[{x}]==]))\n" for _, x in fs)
    (tmp_path / "t.lua").write_text("""
agora, escolhida, log = 1000, nil, {}
function Infinity_GetClockTicks() return agora end
function uvLog(t) log[#log + 1] = t end
uvDito = 0
function uvA(t) pedido = t end
""" + pv.AJUDA + casos + """
worldNPCDialogText = 'Quer que eu va?'
worldPlayerDialogChoices = {{text = 'Sim, volte.', marker = 'volta'}, {text = 'Adeus', marker = 'tchau'}}
worldScreen = {OnDialogReplyClick = function(_, m) escolhida = m end, StepDialog = function() escolhida = 'segue' end}
uvCertas = {vai = {'Adeus'}, vem = {'Sim, volte.'}}
uvFala() assert(escolhida == 'tchau')
agora, uvModo = 2000, 'vem' uvFala() assert(escolhida == 'volta')
agora, uvModo, worldPlayerDialogChoices = 3000, 'vai', {{text = 'Sim, volte.', marker = 'volta'}, {text = 'Fale mais', marker = 'mais'}}
uvFala() assert(escolhida == 'mais')  -- sem despedida a vista, nunca a contraria
-- a janela so fecha no 2o Pronto, num quadro seguinte
uvN, uvQ, cliques = 9, 0, 0
function Infinity_IsMenuOnStack(m) return m == 'WORLD_PICKPARTY' and cliques < 2 end
worldScreen.IsPickPartyDoneButtonClickable = function() return true end
worldScreen.OnPickPartyDoneButtonClick = function() cliques = cliques + 1 end
voltas = 0
while uvFecha('coran') do voltas = voltas + 1 end
-- quem ainda anda (fila cheia) segura a fase; so solta depois de responder DUAS vezes
marca, trazido, giros = 0, 0, 0
function uvLe() return marca end
while uvParado('coran', function() trazido = trazido + 1 end) do
  giros, agora = giros + 1, agora + 200
  if giros == 20 or giros == 30 then marca = uvMarca end
end
assert(giros == 30 and trazido >= 3 and string.find(pedido, 'UVLcoran', 1, true))
assert(cliques == 2 and voltas > 1 and uvEsp == 0 and #log > 0 and not string.find(log[#log], 'desistiu'))
""", encoding="utf-8")
    subprocess.run([luajit, tmp_path / "t.lua"], check=True)


def test_quem_ja_saiu_do_mapa_nao_leva_clique():
    # 26/12: pelo nome o console abria a conversa de quem ja nao tinha mapa, e o motor caia. O jogador nao clica em quem nao ve
    base = ["foi falar a 300", "fora do mapa a 300", "desistiu volta a 300", "nao voltou a 300"]
    assert pv.julgar([*base, "achada a 300"], ["a"], [300]) == [("a 300", pv.SUMIU)]
    assert pv.julgar(base, ["a"], [300])[0][1].startswith("sem prova")
    assert pv.julgar(["foi falar a 300", "clicou a 300"], ["a"], [300], morreu=True) == [("a 300", "caiu")]


@pytest.mark.skipif(not (shutil.which("weidu") and (Path.home() / "Jogos/_prova-e/chitin.key").exists()), reason="precisa do weidu e da copia")
def test_o_bloco_do_clique_entra_na_frente_e_o_resto_fica_igual():
    velho = b"SC\nCR\nCO\nVELHO\nCR\nSC\n"
    novo = pv.com_clique(Path.home() / "Jogos/_prova-e", velho, ["cernd"])
    assert novo.startswith(b"SC\nCR\n") and novo.endswith(velho[3:]) and novo.count(b"SC\n") == 2
    assert novo.count(b"16587 ") == 2 and b"GLOBALUVCLICAcernd" in novo and novo.count(b'"cernd"') == 3


def test_fofoca_de_outros_dois_no_meio_da_volta_nao_e_resposta():
    nome = "fala vem {} ^0xff65b6fa{}^- ^0xffbed7d7Oi"
    volta = lambda quem: ["andando cernd 300", "foi falar cernd 300", "clicou cernd 300", "fala vem 1 ^0xff0000ff: Dia 0, Hora 7^-", nome.format(2, quem), "desistiu volta cernd 300", "nao voltou cernd 300", "achada cernd 300"]
    assert pv.julgar(volta("Mazzy"), ["cernd"], [300]) == [("cernd 300", pv.ANDOU)]
    assert pv.julgar(volta("Cernd"), ["cernd"], [300]) == [("cernd 300", "sem prova: desistiu volta cernd 300")]
    assert pv.quem_fala("fala vem 16 ") == ""


def test_o_rosto_vale_em_qualquer_tamanho():
    for na_ficha, na_janela in (("NVALYGAS", "nvalygamnvalygald"), ("NKELDORS", "nkeldorm"), ("nvalygas", "nvalygas")):
        assert na_janela.startswith(pv.sem_tamanho(na_ficha))
    todos = [pv.sem_tamanho(x) for x in ("NVALYGAS", "NNALIAS", "NANOMENS", "NCERNDS", "NYOSHIMS")]
    assert len(set(todos)) == 5 and not any(a != b and a.startswith(b) for a in todos for b in todos)
