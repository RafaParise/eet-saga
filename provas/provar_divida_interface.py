#!/usr/bin/env python3
"""provar_divida_interface.py - P82, numa COPIA com o 1650: por que a interface some depois da volta do Icewind Dale, e se o conserto da biblioteca segura.

O motor conta em CScreenWorld+0xb08 as vezes em que uma conversa ou uma pausa mostrou a interface escondida; UnhideGUI nao zera a conta, e a conversa seguinte, ou a despausa,
esconde tudo de novo. Aqui roda a provar_ida_ao_vale.py do parise-linux (--recruta volta: dispensa o Kivan pela conversa depois da volta) e o log anota cada mudanca da conta.
Uso: python3 provar_divida_interface.py COPIA DESTINO [--so BIBLIOTECA.so] [--segunda] [--so-comparar]      ~4 min
     sem --so vale a biblioteca da fonte da EET; ela precisa da funcao uvConvDivida (convidados_mostra.patch)
Saida 0 = depois da conversa a interface esta a vista e a conta em 0; 1 = sumiu ou sobrou divida; 2 = sem prova
"""
import os
import re
import sys
from pathlib import Path

import provar_ida_ao_vale as ida  # poe as ferramentas da EET no caminho
import convidados  # noqa: E402,I001

MEDE = """
uvTickSemDivida = uvTick
function uvTick()
  if uvConvDivida then
    local n, h = uvConvDivida()
    local s = n .. ' ' .. tostring(h)
    if s ~= uvDividaVista then uvDividaVista = s uvLog('divida ' .. s) end
  else uvLog('ERRO sem uvConvDivida') end
  return uvTickSemDivida()
end
"""
lua_dele = ida.lua


def lua(*a, **k):
    texto = lua_dele(*a, **k)
    i = texto.rindex("uvP = {")
    return texto[:i] + MEDE + texto[i:]


def comparar(log, n):
    """n = 1 ou 2, a rota. A conta que vale e a ultima, depois da conversa"""
    i = log.find(f"UVVOLTOU{n},m_nValue=1")
    if i < 0:
        return [f"SEM PROVA: a volta do Vale {n} nao aconteceu"]
    contas = [int(x) for x in re.findall(r"UVREF divida (-?\d+) ", log)]
    if not contas:
        return ["SEM PROVA: a biblioteca nao contou"]
    ruim = []
    if contas[-1]:
        ruim.append(f"sobrou divida de interface: {contas[-1]} (as contas vistas: {contas})")
    if s := ida.sumiu_depois(log, n):
        ruim.append(f"a interface sumiu: {s} s de jogo sem ela ate o fim")
    return ruim


def main(argv):
    if len([x for x in argv if not x.startswith("-")]) < 2:
        print(__doc__)
        return 2
    i = argv.index("--so") if "--so" in argv else len(argv)
    resto = argv[:i] + argv[i + 2:]
    so = Path(argv[i + 1] if i < len(argv) else convidados.compilar())
    if not so.is_file():
        print("SEM PROVA: a biblioteca nao existe:", so)
        return 2
    os.environ["UVABRIU_SO"] = str(so)
    ida.lua = lua
    ida.main([*resto, "--recruta", "volta", "--sem-convidados", "--sem-familiares"])
    registro = Path(resto[1]) / "partida" / "jogo.log"
    if not registro.is_file():
        print(f"SEM PROVA: não há jogo.log em {registro.parent}")
        return 2
    log = registro.read_text(encoding="utf-8", errors="replace")
    print("---- divida\n" + "contas:", " ".join(re.findall(r"UVREF divida (-?\d+ \w+)", log)))
    ruim = comparar(log, 2 if "--segunda" in resto else 1)
    print(*ruim or ["depois da volta e da conversa a interface esta a vista, sem divida"], sep="\n")
    return 2 if any(x.startswith("SEM PROVA") for x in ruim) else int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
