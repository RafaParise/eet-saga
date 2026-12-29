#!/usr/bin/env python3
"""provar_cena_chegada.py - P50, numa COPIA: na chegada ao Icewind Dale 1 a interface volta sempre depois da conversa com o Hrothgar?

  python3 provar_cena_chegada.py COPIA DESTINO --base SAVE_NA_ID1006 [--escape | --varre 0.25 [--inicio 2.6]] [--conserto] [--vezes 8] [--so-comparar]     ~1 min por vez

Uma partida recarrega o save da chegada, rearma o texto do capitulo e a cena, e repete a conversa (a viagem inteira leva 5 min por amostra). O relogio da prova mora na barra do jogo: se a interface nao volta
(EHHROTHC), ele para e a vez nao e anotada. --escape aperta Escape de 3 em 3 s desde que a conversa abre, como o jogador impaciente; --conserto joga com o chegada_do_vale.tph, posto e tirado do override.
O save: a pasta `chegada` que o provar_viagem.py guarda, a gravacao mais nova.
Saida 0 = a interface voltou todas as vezes; 1 = sumiu e nao voltou; 2 = sem prova: a conversa nao terminou.
"""
import argparse
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path.home() / "Projetos/univo-core/entregas-eet"))
import prova_rapida as p  # noqa: E402

TPH = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib/chegada_do_vale.tph"
GANCHOS = {"name 'WORLD_DIALOG_CONFIRM'": "uvFala()", **p.CAPITULO}
# o save foi gravado com a cena ja disparada, e cena nao vai para o save: sem isto a conversa nunca abre (26/12, 1a rodada sem prova). A ordem importa: o capitulo primeiro
ARMA = ("if uvLe('KNOW_HROTHGAR') == 1 then uvN = uvN - 1 uvQ = Infinity_GetClockTicks() + 500 return end "
        """uvA([[SetGlobal("CHAPTER_BREAK_0","GLOBAL",0)]]) uvA([[SetGlobal("CDOpeningCut","ID1006",0)]]) uvLog('armou')""")
JANELA = 20000  # ms olhando a barra depois que ela volta: na candidata ela some 1 a 8 s depois (pc-linux, 26/12); com 14000 se olhava 13,3 a 14,4 s
SABE = "KNOW_HROTHGAR,m_nValue=1"
# uvFalou: a conversa desta vez abriu (logo depois do LoadGame a variavel ainda vale 1, da vez passada). vivo: a barra do jogo esta na tela
LUA = """
local fala, tique, pulso, fora, vez, adeus = uvFala, uvTick, 0, 0, 0, 0
function uvFala() if not uvFalou then uvFalou = true vez = vez + 1 uvLog('fala ' .. vez) end
  local q = worldPlayerDialogChoices and worldPlayerDialogChoices[#worldPlayerDialogChoices]
  local ouviu = q and string.find(q.text, 'logo') and Infinity_GetClockTicks() - uvDito >= 700  -- e neste chamado que o motor da o "Ate logo"
  local r = fala()
  if ouviu then adeus = Infinity_GetClockTicks() uvLog('adeus ' .. vez) end
  return r
end
function uvTick()
  local t = Infinity_GetClockTicks()
  if adeus > 0 then uvLog('barra ' .. vez .. ' ' .. t - adeus .. ' ms') adeus = 0 end
  if uvFalou and uvLe('KNOW_HROTHGAR') == 1 and t - pulso > 1000 then pulso = t uvLog('vivo ' .. t) end
  -- fora da cena o Escape abre as Opcoes, e o mundo para: fecha, como o jogador faria
  if e:GetActiveEngine() == worldScreen then fora = 0 elseif fora == 0 then fora = t uvLog('menu aberto') elseif t - fora > 2000 then fora = 0 uvLog('fecha o menu') e:SelectEngine(worldScreen) end
  return tique()
end
"""


# a conta que o motor guarda de quantas vezes mostrou a interface escondida (univo-core, provar_divida_interface.py): anota cada mudanca e a que havia ao armar cada chegada
MEDE = """
local semDivida, vista = uvTick, nil
function uvTick()
  if uvConvDivida then
    local n, h = uvConvDivida()
    local s = n .. ' ' .. tostring(h)
    if s ~= vista then vista = s uvLog('divida ' .. s) end
  elseif not vista then vista = '' uvLog('ERRO sem uvConvDivida') end
  return semDivida()
end
"""


def dividas(log):
    """[a conta (vezes, escondida?) que valia quando cada chegada foi armada]"""
    out, atual = [], None
    for m in re.finditer(r"UVREF (?:divida (-?\d+ \w+)|(armou))", log):
        if m[2]:
            out.append(atual)
        else:
            atual = m[1]
    return out


def fases(vezes, save):
    fs = [(500, "uvLog('comeca')")]
    for k in range(1, vezes + 1):
        if k > 1:
            fs.append((6000, f"uvFalou = false loadScreen:LoadGame('{save}')"))
        fs += [(3000, ARMA), (JANELA, "if not uvFalou or uvLe('KNOW_HROTHGAR') ~= 1 then uvN = uvN - 1 uvQ = Infinity_GetClockTicks() + 500 return end"), (500, f"uvLog('volta {k}')")]
    return [*fs, (500, "uvLog('fim')")]


def passos(vezes, escape, varre=None, inicio=0.0):
    if varre is not None:  # um Escape so por vez, cada vez mais tarde depois do "Ate logo"
        return "".join(f"log:UVREF.fala.{k}[^0-9]* " * 3 + f"log:UVREF.adeus.{k}[^0-9]* " * 2 + f"espera:{inicio + (k - 1) * varre + 0.01:g} tecla:Escape " + f"log:UVREF.volta.{k}[^0-9]* " * 3 for k in range(1, vezes + 1)) + "foto:fim"
    aperta = "tecla:Escape espera:3 " * 15 if escape else ""
    return "".join(f"log:UVREF.fala.{k}[^0-9]* " * 3 + aperta + f"log:UVREF.volta.{k}[^0-9]* " * 4 for k in range(1, vezes + 1)) + "foto:fim"


def devolvida(parte, buraco=5000):
    """a barra calou, o conserto repetiu a devolucao (UVCHEGA1 = 2) e ela voltou? Menu aberto e fechado cala no maximo 2 s; a interface sumida, ate a repeticao (26/12: 9,6 s)"""
    antes, marca, depois = parte.partition("UVCHEGA1,m_nValue=2")
    a, d = (re.findall(r"UVREF vivo (\d+)", x) for x in (antes, depois))
    return bool(marca and d) and (not a or int(d[0]) - int(a[-1]) > buraco)


def julgar(log, vezes):
    """(sem prova?, vezes com a interface, vezes em que ela so voltou pela repeticao do conserto)"""
    partes = log.split(SABE)[1:]
    n = sum(f"UVREF volta {k}\n" in log for k in range(1, vezes + 1))
    salvas = sum(devolvida(x) for x in partes)
    return n < vezes and len(partes) <= n, n, salvas


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, required=True)
    ap.add_argument("--escape", action="store_true")
    ap.add_argument("--varre", type=float, metavar="S", help="um Escape so por vez, S segundos mais tarde a cada vez, a contar do Ate logo")
    ap.add_argument("--inicio", type=float, default=0.0, metavar="S", help="com --varre: o primeiro Escape S segundos depois do Ate logo (a interface some perto de 2,76: 26/12)")
    ap.add_argument("--conserto", action="store_true")
    ap.add_argument("--vezes", type=int, default=8)
    ap.add_argument("--so-comparar", action="store_true")
    ap.add_argument("--so", type=Path, help="biblioteca dos convidados com uvConvDivida: joga com ela e anota a conta da interface")
    o = ap.parse_args(argv)
    if o.so:
        if not o.so.is_file():
            sys.exit(f"SEM PROVA: a biblioteca nao existe: {o.so}")
        os.environ["UVABRIU_SO"] = str(o.so.resolve())
    gam = o.base / "BALDUR.gam"  # 29/12: a pasta-mae no lugar do save abriu o jogo na lista vazia, duas vezes
    if not o.so_comparar and (not gam.is_file() or gam.read_bytes()[0x40:0x46].upper() != b"ID1006"):
        sys.exit(f"SEM PROVA: --base nao e um save na ID1006: {o.base}")
    nome = ("com" if o.conserto else "sem") + ("-varre" if o.varre is not None else "-escape" if o.escape else "")
    if not o.so_comparar:
        over, antes, b = o.copia / "override", None, None
        if o.conserto:
            import roteiro_consertado as rc
            b = rc.consertar(o.copia, TPH, ["id1006"])["id1006"][0]
        arq = next(x for x in over.iterdir() if x.name.lower() == "id1006.bcs")
        antes = arq.read_bytes()
        try:
            if b:
                p.troca(arq, b)
            p.rodar(o.copia, o.destino, {nome: fases(o.vezes, o.base.name)}, {nome: passos(o.vezes, o.escape, o.varre, o.inicio)}, base=o.base, ganchos=GANCHOS, extra=LUA + (MEDE if o.so else ""), juntos=1, prazo=150 + 110 * o.vezes)
        finally:
            p.troca(arq, antes)
    log = (o.destino / nome / "jogo.log").read_text(encoding="utf-8", errors="replace")
    sem, n, salvas = julgar(log, o.vezes)
    if o.so:
        print("conta da interface ao armar cada chegada:", dividas(log))
    print(f"{nome}:", f"SEM PROVA, parou na {n + 1}a vez antes do fim da conversa" if sem else f"a interface voltou {n} de {o.vezes}" + ("" if n == o.vezes else f"; sumiu na {n + 1}a") + (f"; {salvas} pela repeticao do conserto" if o.conserto else ""))
    return 2 if sem else int(n < o.vezes)


if __name__ == "__main__":
    sys.exit(main())
