"""a ajuda da lista de sub-racas: clique no vazio da lista (linha 0 ou depois da ultima) cai no texto geral, em vez de erro de Lua (31/12, telas-menu semente 36)"""
import re
import shutil
import subprocess
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
LUA = shutil.which("luajit") or shutil.which("lua")


@pytest.mark.skipif(not LUA, reason="sem lua")
@pytest.mark.parametrize("arquivo", ["ferramentas/iwd2_criacao.py", "mods/iwd2_ui/menus/CHARGEN_RACE.menu"])
def test_linha_que_nao_existe_cai_no_texto_geral(arquivo):
    conta = re.search(r'lua "(SubRaceOrGeneralHelp\(.*?\))"', (RAIZ / arquivo).read_text(encoding="utf-8"))[1]
    lua = ("sbSubraceData = {{1, 'a'}, {2, 'b'}}\nfunction SubRaceOrGeneralHelp(n) if n == nil then return 'geral' end return sbSubraceData[n][2] end\n"
           f"for _, n in ipairs({{-1, 0, 1, 2, 3}}) do currChargenSubrace = n; io.write({conta}, ' ') end currChargenSubrace = nil; io.write({conta})")
    assert subprocess.run([LUA, "-e", lua], capture_output=True, text=True, check=True).stdout == "geral geral a b geral geral"
