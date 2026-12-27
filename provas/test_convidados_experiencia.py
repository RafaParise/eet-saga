"""convidados_experiencia.patch: o Lua de verdade, com o jogo de mentira: anota na ida e na volta pelo nome, e tira so o que cada um ganhou (P292)"""
import re
import shutil
import subprocess
from pathlib import Path

import pytest

PATCH = Path(__file__).with_name("convidados_experiencia.patch")
JOGO = """
G, XP, ordem = {}, {[""]=100, KIVAN=5000, UVT0=223854}, {"", "KIVAN", "UVT0"}
function Infinity_GetScriptVarInt(n) return G[n] or 0 end
function uvConvXP() local t = {} for _, n in ipairs(ordem) do t[#t+1] = {nome=n, xp=XP[n]} end return t end
C = {Eval = function(_, a)
  local n, v = a:match('^SetGlobal%("(.-)","GLOBAL",(-?%d+)%)$')
  if n then assert(#n <= 32) if not (n == 'UVXPPEDE' and atrasa) then G[n] = tonumber(v) end return end
  local q, x = a:match('^ActionOverride%(.-,AddXPObject%((.-),(-%d+)%)%)$')
  q = q:gsub('"', '') if q == 'Player1' then q = '' end
  XP[q] = XP[q] + tonumber(x)
end}
local function pede(n) G.UVXPPEDE = n uvConvXPGiro() uvConvXPGiro() if atrasa then G.UVXPPEDE = 0 end uvConvXPGiro() end
"""


def corre(resto):
    fonte = "".join(x[1:] + "\n" for x in PATCH.read_text(encoding="utf-8").partition("+++ b/mods/")[2].split("\n") if x.startswith("+"))
    fonte = re.search(r"local uvConvXPOnde.*?function uvConvXPGiro\(\).*?\nend\n", fonte, re.S)[0]
    return subprocess.run([shutil.which("luajit") or shutil.which("lua"), "-e", fonte + JOGO + resto + " print(XP[''], XP.KIVAN, XP.UVT0, XP.NOVO)"], capture_output=True, text=True, check=True).stdout.split()


pytestmark = pytest.mark.skipif(not (shutil.which("luajit") or shutil.which("lua")), reason="precisa do lua")


@pytest.mark.parametrize("atrasa", ("false", "true"))
def test_tira_so_o_que_ganhou_la_uma_vez(atrasa):
    # trocou a ordem dos retratos la, ganhou, voltou, ganhou mais no presente; NOVO entrou la
    r = corre(f"atrasa = {atrasa} pede(1) XP[''] = 1100 XP.KIVAN = 6000 XP.NOVO = 9000 ordem = {{'UVT0', '', 'KIVAN', 'NOVO'}} pede(2) XP[''] = 1150 pede(3) pede(3)")
    assert r == ["150", "5000", "223854", "9000"]


def test_sem_pedido_nada_muda_e_vaga_emprestada_espera():
    assert corre("uvConvXPGiro() pede(3)") == ["100", "5000", "223854", "nil"]
    assert corre("local o = ordem ordem = {} G.UVXPPEDE = 1 uvConvXPGiro() assert(G.UVXPPEDE == 1) ordem = o uvConvXPGiro() assert(G.UVXPPEDE == 0 and G.UVXAKIVAN == 5001)") == ["100", "5000", "223854", "nil"]


def test_as_duas_viagens_somam_e_a_volta_repetida_vale_a_ultima():
    ida1 = "pede(1) XP.KIVAN = 6000 pede(2) XP.KIVAN = 6500 pede(2) XP.KIVAN = 7000 "  # 1500 na primeira; 500 no presente
    ida2 = "pede(11) XP.KIVAN = 7300 pede(12) XP.KIVAN = 7400 pede(12) XP.KIVAN = 8000 "  # 400 na segunda; 600 no presente
    assert corre(ida1 + ida2 + "pede(3) pede(3)")[1] == str(8000 - 1500 - 400)
    assert corre(ida1 + "pede(11) XP.KIVAN = 7300 pede(3)")[1] == str(7300 - 1500)  # morreu no meio da segunda: so a que tem as duas anotacoes
