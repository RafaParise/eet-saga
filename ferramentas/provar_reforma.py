#!/usr/bin/env python3
"""provar_reforma.py - P32 pelo caminho que o Rafael usa, numa COPIA: equipe CHEIA de criados, recruta alguem, o jogo abre "Remover membros",
sai um criado; salva, recarrega dentro da partida, descansa; o criado volta e o recrutavel sai pela mesma tela. Tres trocas de cada vez.

Sem teclado nem console: um texto invisivel posto no ui.menu da copia chama uvTick() a cada quadro, e as fases andam sozinhas (o ui.menu volta ao fim).
Uso: python3 ferramentas/provar_reforma.py COPIA_DO_JOGO DESTINO --base SAVE_DO_EET --equipe SAVE [--equipe OUTRO] [--so-comparar]
Uma partida por --equipe, duas ao mesmo tempo. Saida 0 = fichas iguais; 1 = quebrou; 2 = alguma partida nao acabou.
"""
import argparse
import concurrent.futures
import re
import shutil
import signal
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from devolve import devolve, lembra  # noqa: E402
import comparar_personagem as c  # noqa: E402
import foto_jogo as f  # noqa: E402
import provar_volta as v  # noqa: E402

LUA = "M_UVREF.lua"
RECRUTAS = (("Xzar", "xzar6"), ("Montaron", "montar6"), ("Kivan", "kivan6"))
SAEM = (2, 3, 4)  # sem contar o protagonista, sai sempre a vaga 2: na ida Astrid, Kaira e Bodil; na volta Xzar, Montaron e Kivan
GANCHOS = {"name 'LEFT_SIDEBAR'": "uvTick()", "name 'WORLD_DIALOG_CONFIRM'": "uvFala()"}

MOTOR = r"""
uvN, uvQ, uvD = uvN or 1, uvQ or 0, uvD or 0
function uvLog(t) Infinity_Log('UVREF ' .. t) end
function uvA(a) if not uvC then uvC = C or CLUAConsole:new() uvLog('console ' .. type(C) .. ' depuracao ' .. tostring(Infinity_GetINIValue and Infinity_GetINIValue('Program Options', 'Debug Mode', -1))) end uvC:Eval(a) end
function uvFala()
  local t = Infinity_GetClockTicks()
  if t - uvD < 700 then return '' end
  uvD = t
  local n = #worldPlayerDialogChoices
  if n > 0 then worldScreen:OnDialogReplyClick(worldPlayerDialogChoices[n].marker) else worldScreen:StepDialog() end
  return ''
end
function uvTira(vaga)
  for i = 0, 5 do uvLog('vaga ' .. i .. ' ' .. tostring(worldScreen:GetPickPartyCharacterId(i)) .. ' [' .. tostring(worldScreen:GetPickPartyPortrait(i)) .. ']') end
  worldScreen:OnPickPartyPortraitButtonClick(vaga)
  uvLog('tirando ' .. tostring(worldScreen:GetPickPartyRemoveCharacterId()))
  worldScreen:RemoveCharacterFromParty()
end
function uvTick()
  local t = Infinity_GetClockTicks()
  if uvQ == 0 then uvQ = t + 3000 end
  local p = uvP[uvN]
  if not p or t < uvQ or t - uvD < 1500 then return '' end
  uvN = uvN + 1
  uvQ = t + p[1]
  local ok, e = pcall(p[2])
  if not ok then uvLog('ERRO ' .. tostring(e)) end
  uvLog('fase ' .. (uvN - 1) .. '.')
  return ''
end
"""


def eval_(acao):
    return f"uvA([[{acao}]])"


def fases():
    """[(ms de folga DEPOIS, Lua)]"""
    salva = eval_("SaveGame(1)")
    out = [(6000, salva)]
    for nome, cre in RECRUTAS:
        out += [(2500, f"C:CreateCreature('{cre}') " + eval_(f'ActionOverride("{nome}",JoinParty())')), (1200, f"uvTira(2)"),
                (2500, "worldScreen:OnPickPartyDoneButtonClick()")]
    out += [(2500, eval_('SetGlobal("UVIDA","GLOBAL",1)')), (6000, salva), (1000, eval_('SetGlobal("UVSUJO","GLOBAL",1)')),
            (12000, "loadScreen:LoadGame(uvNovo())"), (9000, eval_("ActionOverride(Player1,RestParty())"))]
    for (nome, _), i in zip(RECRUTAS, SAEM):
        out += [(2500, eval_(f'ActionOverride("{v.MARCA}{i}",JoinParty())')), (1200, f"uvTira(2)"), (2500, "worldScreen:OnPickPartyDoneButtonClick()")]
    return out + [(3000, "uvLog('voltaram')"), (6000, salva), (1000, "uvLog('fim')")]


def lua():
    t = MOTOR + "function uvNovo() return uvSave end\nuvSave = '000000001-(Abdel)-Gravação-Rápida-2'\n"
    corpo = "".join(f"  {{{ms}, function() {x} end}},\n" for ms, x in fases())
    return t + "uvP = {\n" + corpo + "}\n"


def gancho(menu, ganchos=None):
    """o texto entra antes do 1o elemento do menu: antes do align/onOpen o motor recusa o arquivo inteiro e o jogo trava na abertura"""
    for onde, chama in (ganchos or GANCHOS).items():
        assert menu.count(onde) == 1, onde
        i = menu.index(onde)
        # CHOOSE_SPELLS fecha a si mesmo pelo gancho: ele vai no FIM, senao o resto do menu ainda se desenha depois de fechado e o botao pergunta pelo circulo 10, que derruba o jogo (25/12)
        i += re.search(r"^}" if "CHOOSE_SPELLS" in onde else r"^[ \t]*(label|button|text|list|edit)[ \t]*$", menu[i:], re.M).start()
        menu = menu[:i] + "\tlabel\n\t{\n\t\tarea 0 0 1 1\n\t\ttext lua \"" + chama + "\"\n\t\ttext style \"label\"\n\t}\n" + menu[i:]
    return menu


def passos(n):
    def fase(i):
        return f"log:UVREF.fase.{i}[.] "
    volta = 1 + 3 * 3
    return (v.ABRE + fase(1) + "saves:antes,1 " + fase(2) + "espera:1 foto:tela " + fase(volta) + "espera:1 foto:sairam " + fase(volta + 2) + "saves:fora,2 "
            + fase(volta + 4) + "espera:7 foto:recarregou " + fase(volta + 5) * 2 + "espera:3 foto:descansou " + fase(n - 2) * 3 + "foto:voltaram "
            + fase(n - 1) + "saves:volta,3 foto:fim").split()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path, action="append", default=[])
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        if not a.copia.resolve().name.startswith("_prova"):
            sys.exit("so roda numa copia chamada _prova-*: mexe no override")
        shutil.rmtree(a.destino, ignore_errors=True)
        for i, e in enumerate(a.equipe, 1):
            shutil.copytree(a.base, a.destino / f"base{i}")
            gam = v.gam_de(a.destino / f"base{i}")
            gam.write_bytes(v.montar(gam.read_bytes(), v.criados(v.gam_de(e).read_bytes())))
        menu, alvo = a.copia / "override" / "ui.menu", a.copia / "override" / LUA
        original = lembra(menu)
        from uma_saida import uma_saida
        signal.signal(signal.SIGTERM, uma_saida)  # senao o finally nao roda e o menu da copia fica com o gancho
        try:
            alvo.write_text(lua(), encoding="utf-8")
            menu.write_bytes(gancho(original.decode("utf-8")).encode("utf-8"))
            with concurrent.futures.ThreadPoolExecutor(2) as x:
                list(x.map(lambda i: v.partida(a.copia, a.destino / f"partida{i}", a.destino / f"base{i}", "uvN=1", passos(len(fases()))),
                           range(1, len(a.equipe) + 1)))
        finally:
            devolve(menu, original)
            alvo.unlink(missing_ok=True)
    ruim = 0
    for pasta in sorted(a.destino.glob("partida*")):
        antes = v.fichas(v.ultimo(pasta / "antes"))
        fora, fim = v.ultimo(pasta / "fora"), v.ultimo(pasta / "volta")
        if not (antes and fora and fim):
            print(f"{pasta.name}: SEM PROVA, a partida nao chegou ao fim")
            return 2
        marcas = v.gam_de(fim).read_bytes().upper()
        if b"UVSUJO" in marcas or b"UVIDA" not in marcas:
            print(f"{pasta.name}: SEM PROVA, a recarga nao aconteceu ou veio do save errado")
            return 2
        for rotulo, save in (("fora", fora), ("volta", fim)):
            print(f"## {pasta.name} {rotulo}")
            depois = v.fichas(save)
            for i, (n, (_, x)) in enumerate(antes.items()):
                dentro, y = depois.get(n, (None, None))
                deve = rotulo == "volta" or i - 1 not in SAEM
                if y is None or dentro != deve:
                    print(f"  {n}: {'SUMIU' if y is None else 'esta na equipe, devia estar fora' if dentro else 'esta fora, devia estar na equipe'}")
                    ruim = 1
                    continue
                dif = c.diferencas(x, y)
                novo = c.so_fonte_nova(x, y)
                ruim |= bool(dif) and not novo
                print(f"  {n}:", "igual" if not dif else "so entrou o que a tabela de classe desta instalacao da" if novo else f"MUDOU {dif}")
    return int(ruim)


if __name__ == "__main__":
    sys.exit(main())
