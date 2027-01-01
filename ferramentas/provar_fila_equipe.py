#!/usr/bin/env python3
"""provar_fila_equipe.py - P166, numa COPIA: a fila de quem espera vaga na equipe cheia fica suja, e isso derruba o jogo ao carregar?

O motor guarda quem chegou com a equipe cheia numa fila (CInfGame+0x6670) que so anda quando alguem SAI, e que carregar um jogo nao limpa: o numero que sobra passa a ser de outra pessoa,
e quem sair depois puxa essa pessoa; sem area, o jogo cai (CGameSprite::Select, 25/12/2026). Casos, todos ao alcance de quem joga:
  dois     dois entram juntos (Khalid e Jaheira) com a equipe cheia; o jogador tira dois
  desiste  um entra e o jogador tira o proprio que chegou
  carrega  a janela "Remover membros" esta aberta e o CONSOLE carrega um jogo: cai sempre (defeito do motor), e o jogador nao chega la, a tecla e ignorada (`tecla`, 01/01/2027). So roda pedido: --casos carrega
  volta    como `dois`, e depois carrega um jogo
  tecla    como `carrega`, mas pela tecla L de verdade (o `carrega` usa o Lua, que o jogador nao tem); se o jogo ignora a tecla, a janela fica e o jogador tira Khalid
  controle a mesma tecla SEM a janela: Branwen sai, L, e ela tem de voltar (sem isto, "ignorada" podia ser tecla que nunca funcionou)
Depois de cada um, um da equipe e dispensado: ninguem que nao foi chamado pode entrar, e o jogo tem de seguir vivo.
Uso: python3 ferramentas/provar_fila_equipe.py COPIA DESTINO [--casos dois,volta] [--juntos 1] [--so-comparar]    (~2 min por caso). Saida 0 = certo; 1 = fila suja ou queda; 2 = sem prova
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prova_rapida as p  # noqa: E402
import provar_cancoes as can  # noqa: E402
import provar_estresse_recrutas as pe  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

E = p.r.eval_
AREA = "ID1000"  # Easthaven, sem inimigo
CINCO, NOVOS = ["kagain", "eldoth", "viconia", "branwen", "keldorn"], ["khalid", "jaheira"]
CASOS = {"dois": 2, "desiste": 1, "carrega": 1, "volta": 2, "tecla": 1, "controle": 0}
CARREGA = "loadScreen:LoadGame('000000001-(Abdel)-Gravação-Rápida')"
# tira pelos retratos de nome dado, na mesma ordem dos cliques: retrato, Remover, ..., Pronto
TIRA = r"""
function uvTira2(quais)
  uvLog('janela ' .. tostring(Infinity_IsMenuOnStack('WORLD_PICKPARTY')))
  for _, q in ipairs(quais) do
    for i = 0, 7 do if string.find(string.lower(tostring(worldScreen:GetPickPartyPortrait(i))), q, 1, true) then
      worldScreen:OnPickPartyPortraitButtonClick(i) worldScreen:RemoveCharacterFromParty() uvLog('tirou ' .. q) break end end
  end
  uvLog('pronto ' .. tostring(worldScreen:IsPickPartyDoneButtonClickable()))
  worldScreen:OnPickPartyDoneButtonClick()
end
"""


def fases(caso, postos):
    um = lambda q, a: E(f'ActionOverride("{q}",{a})')  # noqa: E731
    salva = lambda n: E(f'SetGlobal("{pe.MARCA}","GLOBAL",{n})') + " " + E("SaveGame(1)")  # noqa: E731
    x0, y0 = postos[0]
    out = [(12000, f"uvA('SetGlobal(\"UVP166\",\"GLOBAL\",1)') uvC:MoveToArea('{AREA}')"), (2500, E(f"ActionOverride(Player1,JumpToPoint([{x0}.{y0}]))"))]
    for q, (x, y) in zip(CINCO + NOVOS, postos[1:]):
        out.append((600, E(f'MoveGlobal("{AREA}","{q}",[{x}.{y}])')))
    out += [(3000, " ".join(um(q, "SetNumTimesTalkedTo(1)") for q in CINCO + NOVOS))]
    out += [(1200, um(q, "JoinParty()")) for q in CINCO] + [(5000, salva(1)), (300, "uvLog('cheia')")]
    out += [(2500, " ".join(um(q, "JoinParty()") for q in NOVOS[:CASOS[caso]]) or um("branwen", "LeaveParty()"))]
    volta = [(16000, CARREGA), (300, "uvLog('recarregou')")]
    if caso == "carrega":
        out += [(500, "uvLog('janela ' .. tostring(Infinity_IsMenuOnStack('WORLD_PICKPARTY')))")] + volta
    elif caso == "controle":
        out += [(22000, "uvLog('aperte')"), (300, "uvLog('tecla sem janela')")]
    elif caso == "tecla":
        out += [(22000, "uvLog('aperte')"), (300, "uvLog('tecla ' .. (Infinity_IsMenuOnStack('WORLD_PICKPARTY') and 'ignorada' or 'carregou'))"),
                (3500, "if Infinity_IsMenuOnStack('WORLD_PICKPARTY') then uvTira2({'khalid'}) end")]
    else:
        out += [(3500, "uvTira2({%s})" % ("'khalid'" if caso == "desiste" else "'kagain', 'eldoth'"))]
    out += [(5000, salva(2)), (300, "uvLog('trocou')")]
    if caso == "volta":
        out += volta
    out += [(3000, um("branwen", "LeaveParty()")), (3000, um("keldorn", "LeaveParty()")), (5000, salva(3)), (300, "uvLog('saiu')")]
    return [(ms, "uvSolta() " + x) for ms, x in out] + [(500, "uvLog('fim')")]


def passos(caso):
    carga = "log:UVREF.recarregou " * 2
    return ("log:UVREF.cheia " * 4 + "saves:s1,1 " + (carga if caso == "carrega" else "log:UVREF.aperte espera:2 tecla:l log:UVREF.tecla " if caso in ("tecla", "controle") else "") + "log:UVREF.trocou saves:s2,1 " + (carga if caso == "volta" else "")
            + "log:UVREF.saiu saves:s3,1 foto:fim log:UVREF.fim")


def espera(caso):
    """[equipe certa no save 1, 2, 3]"""
    um = ["none", *CINCO]
    dois = {"dois": [q for q in um if q not in ("kagain", "eldoth")] + NOVOS, "desiste": um, "carrega": um, "tecla": um, "controle": um}.get(caso) or [q for q in um if q not in ("kagain", "eldoth")] + NOVOS
    base = um if caso == "volta" else dois
    return [set(um), set(dois), {q for q in base if q not in ("branwen", "keldorn")}]


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("copia", type=Path)
    a.add_argument("destino", type=Path)
    a.add_argument("--base", type=Path, default=can.BASE)
    a.add_argument("--casos", type=lambda s: s.split(","), default=[c for c in CASOS if c != "carrega"])
    a.add_argument("--juntos", type=int, default=1)
    a.add_argument("--so-comparar", action="store_true")
    a = a.parse_args(argv)
    linhas = {}
    if not a.so_comparar:
        postos = pe.lugares(Leitor(a.copia), AREA.lower(), 1 + len(CINCO + NOVOS))
        linhas = p.rodar(a.copia, a.destino, {c: fases(c, postos) for c in a.casos}, {c: passos(c) for c in a.casos}, base=a.base, ganchos=pe.GANCHOS, juntos=a.juntos, extra=pe.AJUDA + TIRA)
    ruim = falta = 0
    for c in a.casos:
        log = linhas.get(c) or pe.linhas_de(a.destino / c)
        print(f"{c}: {[x for x in log if x.startswith(('janela', 'tecla', 'tirou', 'pronto', 'ERRO'))]}")
        for n, certo in enumerate(espera(c), 1):
            s = pe.do_bloco(a.destino / c / f"s{n}", n)
            if s is None:
                print(f"  save {n}: a partida nao chegou aqui" + (" (queda? ver memoria/crashes)" if n > 1 else ""))
                falta += 1
                break
            tem = set(pe.ler(s)["equipe"])
            print(f"  save {n}: " + ("certo" if tem == certo else f"ERRADO, faltam {sorted(certo - tem)}, a mais {sorted(tem - certo)}"))
            ruim += tem != certo
    print(f"{len(a.casos)} casos: {ruim} save(s) com a equipe errada, {falta} partida(s) que nao acabaram")
    return 1 if ruim else 2 if falta else 0


if __name__ == "__main__":
    sys.exit(main())
