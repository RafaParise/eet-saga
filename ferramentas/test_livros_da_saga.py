import collections
import re
import subprocess
from pathlib import Path

import bam_foto
import livros_da_saga as s
import pytest
from PIL import Image

LIB = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib"
V = collections.Counter


def test_o_lugar_manda_depois_a_missao_depois_o_vizinho():
    voto = {100: V(BG2=1), 200: V(BG2=2), 201: V(), 900: V(IWD1=1), 905: V(), 950: V(IWD1=1, BG2=1), 210: V()}
    jogo, como, dois = s.classificar(voto, {900: 7, 210: 7})  # a 210 esta no meio do BG2, mas e da missao 7, que e do IWD1
    assert jogo == {100: "BG2", 200: "BG2", 201: "BG2", 900: "IWD1", 905: "IWD1", 950: "IWD1", 210: "IWD1"}
    assert (como[201], como[210], como[900], dois) == ("vizinho", "missao", "lugar", [950])


def test_a_vizinhanca_e_posta_a_prova_sem_ver_a_resposta():
    jogo = {1: "BG2", 2: "BG2", 3: "ToB", 4: "BG2", 5: "BG2"}
    assert (3, "ToB", "BG2") in s.erro_do_vizinho(jogo, dict.fromkeys(jogo, "lugar"))


def test_tabela_vai_e_volta_e_cobre_quem_nasceu_depois():
    jogo = {10: "BG2", 11: "BG2", 20: "BP", 30: "BG2", 500: "IWD2"}
    fx = s.lida(s.tabela(s.faixas(jogo)))
    assert fx == [(10, "BG2"), (20, "BP"), (30, "BG2"), (500, "IWD2")]
    assert all(s.pela_tabela(fx, j) == g for j, g in jogo.items())
    assert s.pela_tabela(fx, 501) == "IWD2" and s.pela_tabela(fx, 9) is None


def test_a_arte_e_sempre_a_mesma_e_abre():
    e = Image.new("RGBA", (300, 300), (200, 30, 30, 255))
    a, b = (s.gravar_bam([[(s.livro(e, (90, 60, 40), 56, 60), 28, 30)], [(s.livro(e, (90, 60, 40), 32, 32), 0, 0)]]) for _ in range(2))
    assert a == b and bam_foto.ciclos(a) == [[0], [1]]
    q = bam_foto.quadro(a, 1)
    assert q.size == (32, 32) and q.getpixel((0, 0))[3] == 0 and q.getpixel((15, 15))[3] == 255


def lua(corpo):
    """roda o livros.lua com um diario de mentira, no mesmo formato do ui.menu"""
    base = """
const = {ENTRY_TYPE_NONE = 0}
ui2Ficha = print
textos = {[1] = 'Missao do Portao\\nresto', [100] = 'a cem', [205] = 'a duzentos e cinco', [300] = 'solta do Vale', [3000001] = 'minha nota', [3000002] = 'nota no Vale', [3000003] = 'a primeira de todas'}
function Infinity_FetchString(n) return textos[n] end
function Infinity_GetScriptVarInt() return 9 end
function Infinity_PushMenu(n) aberto = n end
uvGuiaDados = {[9] = {jogo = 'ToB'}}
uvLivroFaixas = {{50, 2}, {200, 6}}
quests = {{text = 1, objectives = {{entries = {{id = 100, stateType = 1, recvTime = 20, timeStamp = 'Dia 2'}}}, {entries = {{id = 205, stateType = 0}}}, {entries = {{id = 101}}}}}}
looseEntries = {{text = 300, recvTime = 40, timeStamp = 'Dia 4', stateType = 3}}
userNotes = {{text = 3000002, recvTime = 50, timeStamp = 'Dia 5'}, {text = 3000001, recvTime = 30, timeStamp = 'Dia 3'}, {text = 3000003, recvTime = 1, timeStamp = 'Dia 1'}}
"""
    r = subprocess.run(["luajit", "-"], input=base + (LIB / "livros.lua").read_text() + corpo, capture_output=True, text=True, check=False)
    assert r.returncode == 0, r.stderr
    return r.stdout.splitlines()


VER = "\nuvLivroAbre({n}) for _, x in ipairs(uvLivroLinhas) do print(x.texto) end print(uvLivroResumo(), aberto)"


def test_cada_livro_so_com_o_jogo_dele_em_ordem():
    assert lua(VER.format(n=2)) == ["Dia 1 - Nota sua", "a primeira de todas", "Dia 2 - Missao do Portao", "a cem", "Dia 3 - Nota sua", "minha nota", "3 anotações\tUV_LIVRO"]
    assert lua(VER.format(n=6)) == ["Dia 4", "solta do Vale", "Dia 5 - Nota sua", "nota no Vale", "2 anotações\tUV_LIVRO"]
    assert lua(VER.format(n=1)) == ["As páginas ainda estão em branco.\tUV_LIVRO"]


def test_so_com_notas_do_jogador_vale_o_lugar_da_equipe():
    assert lua("\nquests, looseEntries = {}, {}" + VER.format(n=5))[-1].startswith("3 anotações")


def test_nada_se_perde_entre_os_livros():
    assert lua("\nlocal t = 0 for n = 1, 7 do uvLivroMonta(n) t = t + uvLivroConta end print(t, #uvLivroTodas())") == ["5\t5"]


@pytest.mark.parametrize("res,espera", [("UVLIVR3", "3"), ("uvlivr7", "7"), ("UVLIVR8", "nil"), ("BOOK01", "nil")])
def test_so_os_nossos_livros_tem_o_botao(res, espera):
    assert lua(f"\nitemDesc = {{item = {{res = '{res}'}}}} print(uvLivroNaMao())") == [espera]


def test_sem_item_aberto_nao_quebra():
    assert lua("\nitemDesc = nil print(uvLivroNaMao()) itemDesc = {} print(uvLivroNaMao())") == ["nil", "nil"]


def test_o_livro_abre_na_pedra_do_iwd2_e_nada_sai_dela():
    """27/12: era a unica janela do jogo ainda na moldura azul (GUIJRNL; P83, P100). Agora e a mesma da descricao de item, com cada peca no lugar dela"""
    menu = (LIB / "livros.menu").read_text(encoding="utf-8")
    assert re.findall(r"mosaic (\w+)", menu) == ["UI2ITEM"] and "parchment" not in menu  # tinta escura some na pedra escura
    x, y, w, h = 184, 19, 657, 616
    pecas = [tuple(map(int, a)) for a in re.findall(r"area (\d+) (\d+) (\d+) (\d+)", menu)]
    dentro = [a for a in pecas if a[2] > 1 and a != (x, y, w, h)]
    assert len(dentro) == 5 and all(a[0] >= x and a[1] >= y and a[0] + a[2] <= x + w and a[1] + a[3] <= y + h for a in dentro)
    titulo, icone, texto, resumo, pronto = dentro
    assert titulo[0] + titulo[2] <= icone[0] and titulo[1] + titulo[3] <= texto[1] and texto[1] + texto[3] <= resumo[1] and resumo[0] + resumo[2] <= pronto[0]


def test_sem_a_interface_do_iwd2_o_livro_abre_no_pergaminho():
    """Revisao do Duet de 27/12: na interface classica as artes UI2 nao existem, e a janela saia sem fundo, sem barra e sem botao"""
    menu = (LIB / "livrosescuro.menu").read_text(encoding="utf-8")
    assert re.findall(r"mosaic (\w+)", menu) == ["GUIJRNL"] and "UI2" not in menu and 'style "normal"' not in menu  # letra clara some no pergaminho
    pecas = [tuple(map(int, a)) for a in re.findall(r"area (\d+) (\d+) (\d+) (\d+)", menu)][1:]
    assert len(pecas) == 5 and all(a[0] + a[2] <= 864 and a[1] + a[3] <= 710 for a in pecas)
    titulo, icone, resumo, texto, pronto = pecas
    assert titulo[1] + titulo[3] <= icone[1] and icone[0] + icone[2] <= resumo[0] and max(icone[1] + icone[3], resumo[1] + resumo[3]) <= texto[1] and texto[1] + texto[3] <= pronto[1]
    pedra = (LIB / "livros.menu").read_text(encoding="utf-8")
    funcoes = lambda s: sorted(set(re.findall(r"uvLivro\w+", s)))  # noqa: E731
    assert funcoes(menu) == funcoes(pedra)  # as duas mostram a mesma coisa


def test_a_janela_e_a_da_interface_que_esta_no_jogo():
    assert lua("\nuvLivroAbre(1) print(aberto) ui2Ficha = nil uvLivroAbre(1) print(aberto)") == ["UV_LIVRO", "UV_LIVRO_ESCURO"]
    menus = LIB.parent.parent / "iwd2_ui/menus"
    assert "\nfunction ui2Ficha" in (menus / "CHARACTER.menu").read_text(encoding="utf-8")  # o nome de que a escolha depende


MAGO = """
textos = {[60] = 'antes de tudo', [900] = 'recusei', [901] = 'aceitei', [205] = 'no Vale 1', [902] = 'voltei do 1', [903] = 'recusei a segunda', [904] = 'aceitei a segunda',
  [305] = 'no Vale 2', [905] = 'voltei do 2', [61] = 'depois', [3000001] = 'nota apos recusar', [3000002] = 'nota no Vale', [3000003] = 'nota ao voltar'}
uvLivroFaixas = {{50, 2}, {200, 6}, {300, 7}, {400, 2}}
uvLivroPaginas = {[900] = {'abre'}, [901] = {'abre'}, [903] = {'abre'}, [904] = {'abre'}, [902] = {'fecha', 6}, [905] = {'fecha', 7}}
quests, looseEntries, userNotes = {}, {}, {}
function anota(...) for i, r in ipairs({...}) do table.insert(r < 3000000 and looseEntries or userNotes, {text = r, recvTime = i * 10}) end end
function livro(n) uvLivroMonta(n) local t = {} for _, x in ipairs(uvLivroLinhas) do if not x.titulo then t[#t + 1] = x.texto end end print(table.concat(t, '|')) end
"""


def livros(ordem, *quais):
    return lua(MAGO + f"anota({', '.join(map(str, ordem))})\n" + "\n".join(f"livro({n})" for n in quais))


def test_o_mago_abre_e_fecha_o_livro_de_cada_vale():
    """Rafael, 26/12 (P290 e P291): as paginas do mago se escrevem fora do Vale, e caiam no livro do Baldur's Gate"""
    tudo = (60, 900, 3000001, 901, 205, 3000002, 902, 3000003, 903, 904, 305, 905, 61)
    assert livros(tudo, 2, 6, 7) == ["antes de tudo|nota apos recusar|nota ao voltar|depois", "recusei|aceitei|no Vale 1|nota no Vale|voltei do 1", "recusei a segunda|aceitei a segunda|no Vale 2|voltei do 2"]


def test_quem_recusa_e_nunca_vai_nao_perde_a_pagina():
    assert livros((60, 900, 61), 2, 6) == ["antes de tudo|recusei|depois", ""]  # sem viagem nao ha livro do Vale: fica no do jogo em que recusou
    assert livros((60, 901, 205, 902, 903, 61), 6, 7) == ["aceitei|no Vale 1|voltei do 1|recusei a segunda", ""]


def test_so_a_pagina_do_mago_e_mais_nada():
    assert livros((900,), 5) == ["recusei"]  # sem nenhuma outra anotacao: o lugar da equipe
    assert livros((901, 205), 6) == ["aceitei|no Vale 1"]


def test_no_mesmo_instante_a_abertura_vem_antes_e_o_fecho_depois():
    corpo = MAGO + "anota(904, 305, 905) for _, e in ipairs(looseEntries) do e.recvTime = 5 end livro(7)"
    assert lua(corpo) == ["aceitei a segunda|no Vale 2|voltei do 2"]


def test_a_tabela_de_paginas_e_conferida_com_quem_escreve():
    assert s.paginas_lidas("uvLivroPaginas[10] = {'abre'}\nuvLivroPaginas[11] = {'fecha', 6}") == {10: ("abre", None), 11: ("fecha", "IWD1")}
    assert s.conferir_paginas({10: ("abre", None), 11: ("fecha", "IWD1"), 12: ("fecha", "IWD2")}, {10, 11, 12}, {10, 11, 12}) == []
    assert len(s.conferir_paginas({10: ("abre", None), 12: ("fecha", "IWD2")}, {10, 12, 13}, {10, 12, 13})) == 2  # a 13 do mago ficou fora, e falta o fecho do IWD1
    assert len(s.conferir_paginas({10: ("abre", None), 11: ("fecha", "IWD1"), 12: ("fecha", "IWD2")}, {10, 11, 12}, {10, 11})) == 1  # ninguem escreve a 12


def test_pagina_do_mago_dentro_do_vale_fica_na_ordem_dela():
    corpo = MAGO + "textos[950] = 'nao falei com ele' uvLivroPaginas[950] = {'meio', 6} anota(60, 901, 950, 205, 902, 61) "
    assert lua(corpo + "livro(6) livro(2)") == ["aceitei|nao falei com ele|no Vale 1|voltei do 1", "antes de tudo|depois"]
    assert s.paginas_lidas("uvLivroPaginas[950] = {'meio', 6}") == {950: ("meio", "IWD1")}
