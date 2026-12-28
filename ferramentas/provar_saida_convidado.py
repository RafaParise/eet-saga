#!/usr/bin/env python3
"""provar_saida_convidado.py - P227, numa COPIA com o 1650 e 6 na equipe: o convidado sai como qualquer um da equipe.

O Minsc e o Coran entram como 7o e 8o (a Dynaheir nao serve: no roteiro original o Minsc, ao sair, a leva com ele). Depois: (1) o Minsc sai pela tela "quem sai?" aberta pelo jogo; (2) o Xzar entra no lugar dele; (3) o Kivan chega com 8:
o Coran sai pela mesma tela e ele entra no lugar dele sem outro clique; (4) o Xzar sai por roteiro, LeaveParty();
(5) um dos seis sai e o Kivan, convidado, passa a ser da equipe; (6) o Coran volta como convidado e o Kivan sai no meio de uma cena: ele so entra na vaga depois dela;
(7) o Coran sai e, 1 segundo depois, o Xzar, que era o convidado: ele nao pode voltar para a vaga.
Cobra de cada um que saiu: fora da lista, alianca neutra, a conversa de despedida que a PDIALOG.2DA manda e o roteiro WTASIGHT, que o motor so da a quem sai de uma
vaga de verdade; e a equipe com as mesmas 6 pessoas ate a (5), que troca uma so; no fim, os cinco que ficaram.
Uso: python3 ferramentas/provar_saida_convidado.py COPIA_DO_JOGO DESTINO --base SAVE_DO_EET --equipe SAVE [--so-comparar]   (~3 min)
Saida 0 = tudo isso; 1 = algo diferente; 2 = a partida nao acabou. As fotos (escolha, escolha8) se olham a mao.
"""
import argparse
import os
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import convidados  # noqa: E402
import provar_dois_convidados as d  # noqa: E402
import provar_familiar as p  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402

QUEM = {"MINSC": d.DOIS["MINSC"], "CORAN": "coran5", "XZAR": "xzar6", "KIVAN": "kivan6"}
PARADAS = ("antes", "subiu", "fim")
NEUTRO = 128
TIRA = """
function uvSai(nome)
  local m = {}
  for i = 0, 9 do local id = worldScreen:GetPickPartyCharacterId(i) if id ~= -1 then m[#m + 1] = tostring(id) .. '[' .. tostring(worldScreen:GetPickPartyPortrait(i)) .. ']' end end
  uvLog('escolha ' .. table.concat(m, ' '))
  for i = 0, 9 do
    if string.upper(tostring(worldScreen:GetPickPartyPortrait(i))):find(nome, 1, true) == 1 then
      worldScreen:OnPickPartyPortraitButtonClick(i)
      worldScreen:RemoveCharacterFromParty()
      uvLog('tirou ' .. nome .. ' da casa ' .. i)
      return
    end
  end
  uvLog('ERRO ' .. nome .. ' nao esta na tela')
end
function uvQuem(rotulo) local t = {} for _, x in ipairs(uvConvidados()) do t[#t + 1] = string.upper(x.retrato) end table.sort(t) uvLog(rotulo .. ' ' .. #t .. ' ' .. table.concat(t, ' ')) uvLog('estado ' .. rotulo .. ' ' .. uvConvDiag()) end
"""


def fases():
    """[(ms de folga DEPOIS, so no mundo?, Lua)]"""
    ev = r.eval_

    def cria(q, i):
        return f"C:CreateCreature('{QUEM[q]}') " + ev(f'ActionOverride("{q}",ClearActions(Myself))') + " " + ev(f'ActionOverride("{q}",JumpToPoint([{1000 + 60 * i}.740]))')

    def entra(q):
        return (4000, True, ev(f'ActionOverride("{q}",ClearActions(Myself))') + " " + ev(f'ActionOverride("{q}",JoinParty())'))
    leva = (3000, False, "uvConvConvida()")
    pronto = (6000, False, "worldScreen:OnPickPartyDoneButtonClick()")
    abre = (2500, True, "e:SelectEngine(characterScreen)"), (3000, False, "characterScreen:OnReformPartyButtonClick()")
    return [(3000, True, ev("SaveGame(1)")), (3000, True, " ".join(cria(q, i) for i, q in enumerate(QUEM))),  # 1 2
            entra("MINSC"), leva, entra("CORAN"), leva, (500, True, "uvQuem('dois')"),  # 3 a 7
            *abre, (1500, False, "uvSai('MINSC')"), pronto, (500, True, "uvQuem('semMinsc')"),  # 8 a 12
            entra("XZAR"), leva, (500, True, "uvQuem('comXzar')"),  # 13 a 15
            entra("KIVAN"), (1500, False, "uvLog('botao ' .. uvConvPode()) uvSai('CORAN')"), pronto, (500, True, "uvQuem('comKivan')"),  # 16 a 19
            (6000, True, ev('ActionOverride("XZAR",LeaveParty())')), (500, True, "uvQuem('semXzar')"),  # 20 21
            (3000, True, ev('ActionOverride("UVT0",LeaveParty())')), (1000, True, "uvT = (uvT or 0) + 1 if #uvConvidados() > 0 and uvT < 20 then uvN = uvN - 1 uvQ = Infinity_GetClockTicks() + 2000 return end uvLog('esperou ' .. uvT)"),  # quem sai se despede numa conversa, e nela ninguem sobe  # 22 23
            (4000, True, "uvQuem('subiu') " + p.OLHA + ev("SaveGame(1)")),  # 24
            entra("CORAN"), leva, (500, True, "uvQuem('volta')"),  # 25 a 27
            # a cena esconde os menus, e a prova anda por um deles: quem a fecha, 7 s depois, e o Minsc, que ja saiu
            (1000, True, ev('ActionOverride("MINSC",Wait(7))') + " " + ev('ActionOverride("MINSC",EndCutSceneMode())') + " " + ev("StartCutSceneMode()") + " " + ev('ActionOverride("KIVAN",LeaveParty())')),  # 28
            (500, False, "uvQuem('emCena')"), (8000, False, "uvLog('cena acabou')"), (500, True, "uvQuem('depoisCena')"),  # 29 a 31
            entra("XZAR"), leva, (500, True, "uvQuem('dupla')"),  # 32 a 34
            (1000, True, ev('ActionOverride("CORAN",LeaveParty())')), (7000, False, ev('ActionOverride("XZAR",LeaveParty())')), (500, False, "uvQuem('ninguem')"),  # 35 a 37
            (4000, True, p.OLHA + ev("SaveGame(1)")), (1000, False, "uvLog('fim')")]  # 38 39


def lua():
    return r.MOTOR + TIRA + "uvP = {\n" + "".join(f"  {{{ms}, function() {p.PRONTO if mundo else ''}{x} end}},\n" for ms, mundo, x in fases()) + "}\n"


def passos():
    def fase(i):
        return f"log:UVREF.fase.{i}[.] "
    return (v.ABRE + fase(1) + "saves:antes,1 " + fase(9) + "espera:1 foto:escolha " + fase(11) + "espera:2 foto:despedida " + fase(16) + "espera:1 foto:escolha8 " + fase(20)
            + "espera:2 foto:roteiro " + fase(24) + "espera:3 saves:subiu,2 foto:subiu " + fase(28) + "espera:4 foto:cena " + fase(38) + "espera:3 saves:fim,3 foto:fim").split()


def dobrados(save):
    """[nome] gravado mais de uma vez no mesmo lugar, fora da equipe: ao carregar nasceria um clone"""
    g = v.gam_de(save).read_bytes()
    o, n = struct.unpack_from("<II", g, 0x30)
    vistos = {}
    for q in range(o, o + 352 * n, 352):
        co, = struct.unpack_from("<I", g, q + 4)
        nome = p.c.txt(g[co + 0x280:co + 0x2A0]).upper()
        if nome not in ("", "NONE"):
            vistos.setdefault((nome, g[q + 0x18:q + 0x24]), []).append(q)
    return sorted({nome for (nome, _), x in vistos.items() if len(x) > 1})


def daqui(save, lida):
    """so quem esta na area da equipe: o save tem tambem o recrutavel original, com o mesmo nome, no mapa dele"""
    g, area = v.gam_de(save).read_bytes(), lida["equipe"]["Player1"]["area"]
    o, n = struct.unpack_from("<II", g, 0x30)
    perto = {}
    for q in range(o, o + 352 * n, 352):
        co, = struct.unpack_from("<I", g, q + 4)
        if p.c.txt(g[q + 0x18:q + 0x20]).upper() == area:
            b = g[co:]
            perto[p.c.txt(b[0x280:0x2A0]).upper()] = {"ea": b[0x270], "fala": p.c.txt(b[0x2CC:0x2D4]).upper(), "roteiros": [p.c.txt(b[k:k + 8]).upper() for k in range(0x248, 0x270, 8)]}
    return perto


def despedidas(jogo):
    """{nome: conversa de despedida} da PDIALOG.2DA"""
    arq = next(x for x in (jogo / "override").iterdir() if x.name.lower() == "pdialog.2da")
    return {c[0].upper(): c[1].upper() for c in (x.split() for x in arq.read_text(encoding="latin-1").splitlines()) if len(c) > 1}


def comparar(s, log, conversa):
    ruim = []

    def cobra(certo, texto):
        if not certo:
            ruim.append(texto)
    a, m, z = (s[x] for x in PARADAS)
    ficaram = set(a["equipe"]) - {"UVT0"}
    cobra(len(a["equipe"]) == 6 and set(m["equipe"]) == ficaram | {"KIVAN"}, f"a equipe mudou: {sorted(a['equipe'])} -> {sorted(m['equipe'])}")
    cobra(set(z["equipe"]) == ficaram, f"no fim deviam ser {sorted(ficaram)}, sao {sorted(z['equipe'])}")
    for rotulo, deve in (("dois", "CORAN MINSC"), ("semMinsc", "CORAN"), ("comXzar", "CORAN XZAR"), ("comKivan", "KIVAN XZAR"), ("semXzar", "KIVAN"), ("subiu", ""),
                         ("volta", "CORAN"), ("emCena", "CORAN"), ("depoisCena", ""), ("dupla", "XZAR"), ("ninguem", "")):
        lido = re.search(rf"UVREF {rotulo} \d+(?:\.0)? ?(.*)", log)
        achado = lido[1].split() if lido else None
        cobra(achado is not None and len(achado or []) == len(deve.split()) and all(x.startswith(q) for x, q in zip(achado, deve.split())), f"{rotulo}: deviam ser {deve}, sao {achado}")
    cobra(re.search(r"UVREF botao 0", log), "com 7o e 8o, a tela ofereceu um terceiro lugar")
    # o roteiro do proprio Minsc troca a MINSCP pela MINSCP_ quando ele sai
    fora = z["daqui"]
    for q in QUEM:
        x = fora.get(q)
        cobra(x and x["ea"] == NEUTRO, f"{q} devia estar fora e neutro: {x and x['ea']}")
        cobra(x and x["fala"].rstrip("_") == conversa[q], f"{q}: conversa de despedida {x and x['fala']}, devia ser {conversa[q]}")
        cobra(x and x["roteiros"][3] == "WTASIGHT", f"{q}: roteiros {x and x['roteiros']}")
    x = m["equipe"].get("KIVAN")
    cobra(x and x["ea"] == 2, f"KIVAN devia estar na equipe como qualquer um: {x}")
    return ruim + re.findall(r"UVREF ERRO (.*)", log) + re.findall(r"UVCONV vaga.*", log)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        if not convidados.serve(a.copia) or "uvConvAbreEscolha" not in (a.copia / "override" / "ui.menu").read_text(encoding="utf-8", errors="replace"):
            sys.exit("a copia nao tem o componente 1650 com a saida, ou a biblioteca nao conhece o executavel dela")
        os.environ["UVABRIU_SO"] = str(convidados.compilar())
        p.jogar(a, lua(), passos(), 5)
    registro = a.destino / "partida" / "jogo.log"
    if not registro.is_file():
        print(f"SEM PROVA: não há jogo.log em {registro.parent}")
        return 2
    log = (a.destino / "partida" / "jogo.log").read_text(encoding="utf-8", errors="replace")
    print(*re.findall(r"(?:UVREF (?:dois|sem|com|subiu|volta|emCena|depois|dupla|ninguem|estado|escolha|tirou|botao|ERRO)|UVCONV).*", log), sep="\n")
    lidas = {}
    for nome in PARADAS:
        s = v.ultimo(a.destino / "partida" / nome)
        if not s:
            print(f"SEM PROVA: a partida nao chegou a {nome}")
            return 2
        lidas[nome] = p.ler(s)
        lidas[nome].update(dobrados=dobrados(s), daqui=daqui(s, lidas[nome]))
    ruim = comparar(lidas, log, despedidas(a.copia)) + [f"{n}: em dobro no save: {x['dobrados']}" for n, x in lidas.items() if x["dobrados"]]
    print(*ruim or ["o convidado sai pela tela e por roteiro com a conversa de despedida dele, e quem chega entra no lugar"], sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
