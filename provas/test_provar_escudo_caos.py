"""P205: leitura e julgamento da prova dos Escudos do Caos, sem abrir o jogo."""
import random
import shutil
import subprocess

import pytest

pytest.importorskip("provar_talentos")
import provar_escudo_caos as p  # noqa: E402

LETRAS = "abcdefghijklmnopqrstuvwxyz"
TLK = ["P" + LETRAS[i // 26] + LETRAS[i % 26] + "zzz" for i in range(600)]
N = p.POR_GRUPO * len(p.GRUPOS)


def lido(**troca):
    vale = {g: v for g, (_, _, v) in enumerate(p.GRUPOS)} | troca.get("vale", {})
    s = random.Random(7)
    rola = {i: [vale[i // p.POR_GRUPO] + s.randint(1, 100 - vale[i // p.POR_GRUPO]) for _ in range(p.RODADAS)] for i in range(N)}
    mod = {("rola", i): vale[i // p.POR_GRUPO] for i in range(N)}
    muda = [(i, 0) for i in range(N, N + 3 * len(p.PRAZOS))]
    for k, (f, _, _) in enumerate(p.PRAZOS):
        muda += [(N + 3 * k, p.VALE[f]), (N + 3 * k + 1, p.CURTO), (N + 3 * k + 2, p.LONGO)]
    for k in range(len(p.PRAZOS)):
        muda += [(N + 3 * k + z, 0) for z in troca.get("ordem", {}).get(k, (1, 0, 2))]
    prazo = {}
    for k, (f, _, d) in enumerate(p.PRAZOS):
        prazo |= {N + 3 * k: (p.VALE[f], 900 + 15 * troca.get("dura", {}).get(k, d)), N + 3 * k + 1: (p.CURTO, 900 + 15 * (d - 5)), N + 3 * k + 2: (p.LONGO, 900 + 15 * (d + 5))}
    return rola, mod, muda, prazo


def test_o_certo_passa():
    assert all(ok for ok, _ in p.julgar(lido()))


def test_somar_os_dois_escudos_reprova():
    assert [ok for ok, _ in p.julgar(lido(vale={3: 40}))].count(False) == 2  # o atributo e a rolagem


def test_escudo_sem_bonus_reprova():
    assert [ok for ok, _ in p.julgar(lido(vale={1: 0}))].count(False) == 2


def test_prazo_errado_reprova_e_falta_de_leitura_nao_passa():
    assert [ok for ok, _ in p.julgar(lido(ordem={0: (0, 1, 2)}))].count(False) == 1  # acabou antes da hora
    assert [ok for ok, _ in p.julgar(lido(dura={5: 120}))].count(False) == 1  # os "2 turnos" do texto antigo do Melhorado
    assert [ok for ok, _ in p.julgar(lido(ordem={0: (1,)}))].count(None) == 1
    r = lido()
    assert [ok for ok, _ in p.julgar((*r[:3], {}))].count(None) == len(p.PRAZOS)


def test_linha_lida_de_novo_nao_vale_como_rolagem():
    rola, *resto = lido()
    assert [ok for ok, _ in p.julgar(({i: r * 2 for i, r in rola.items()}, *resto))].count(None) == len(p.GRUPOS)


def test_le_a_caixa_com_e_sem_cor():
    linhas, magos, valores, _ = p.palavras(TLK)
    a, m, v = (next(k for k, z in d.items() if z == q) for d, q in ((linhas, 33), (magos, 5), (valores, 15)))
    log = f"X: UVREF PERGUNTA rola\nX: UVREF CAIXA ^0xff112233{m}^-: ^0xffd7c8a0{v}^-\nX: UVREF CAIXA ^0xff112233{m}^-: Onda Desvairada: {a}\n" * 2
    assert p.ler(log, TLK) == ({5: [33]}, {("rola", 5): 15}, [])


@pytest.mark.skipif(not shutil.which("luajit"), reason="sem luajit")
def test_a_caixa_que_desloca_e_lida_uma_vez_so():
    lua = "saiu = {} function uvLog(z) saiu[#saiu + 1] = z end combatLog = {}\n" + p.LUA + """
for i = 1, 500 do
  combatLog[#combatLog + 1] = 'linha ' .. i
  if #combatLog > 60 then table.remove(combatLog, 1) end
  if i % 7 == 0 then if #combatLog > 20 then combatLog[#combatLog - 3] = combatLog[#combatLog - 3] .. '!' end uvCaixa() end
end
print(#saiu, saiu[1], saiu[#saiu])"""
    s = subprocess.run(["luajit", "-"], input=lua, capture_output=True, text=True, timeout=20)
    assert s.stdout.split("\t") == ["497", "CAIXA linha 1", "CAIXA linha 497\n"], s.stderr
