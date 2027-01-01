#!/usr/bin/env python3
"""provar_cais.py - numa COPIA: no Icewind Dale 2, o homem do cais fala, o caixote do navio guarda, a vitoria devolve ao navio, a narracao deixa ficar ou partir, e o velho devolve tudo? (P282, P284, fatias 5 e 6 do univo_vidente; pc-linux, 27/12/2026)

A ida e a vitoria sao as de verdade (feitico do velho em AR0406; SH_LeaveSeveredHand = 1 no IW6300, que passa o filme). O caixote se abre com o mouse.
Dois casos a mais (P293; sexta rodada, 28/12/2026):
  --morto  o protagonista morre em outra area depois da vitoria e fica la: o caixote, a narracao e a volta andam sem ele, e ele volta de pe com a equipe (a partida do Icewind Dale segue com ele morto),
  --andar  depois da vitoria (no navio) e antes de pedir a volta, a equipe passa por tres areas (AREAS; uma gravacao em cada), fecha uma missao que ficou aberta,
           pela variavel dela (MISSAO, ou --missao VAR:ABERTA:FECHADA) e volta ao navio
  --nada   o caixote abre e fecha vazio antes da vitoria; depois, "ainda nao" e a volta, como sempre. Nada no caixote, e a mochila volta sem o que e daquele ano
Os nomes das areas e da missao e de onde sairam: DUVIDAS-P293.md.
NAO RODEI a partida (precisa do jogo, do eet-vaga.sh e da tela): so o julgar() e o Lua/passos gerados, pelo test_provar_cais.py, numa copia do pacote de 28/12.
Uso: ~/.cache/eet-vaga.sh python3 provar_cais.py COPIA DESTINO [--so-comparar] [--sem-convidados] [--sem-familiares] [--sem-1281] [--andar [--missao VAR:ABERTA:FECHADA]] [--nada] [--morto]      ~7 min (+1 com --andar)
Saida 0 = guardou (com --nada: nada no caixote), voltou ao navio, ficou quando quis, partiu, e o velho devolveu itens, bolsa e ouro (com --nada: nada do Vale na mochila); 1 = nao; 2 = sem prova
"""
import argparse
import re
import shutil
import struct
import sys
import tempfile
from pathlib import Path

import provar_luth_1281 as m
from provar_vitoria_hjollder import OUVE

b, t, E = m.b, m.t, m.E
ROTA = t.vi.ROTAS[True]
CAIXOTE = "640,360"  # MoveViewPoint poe o caixote no meio da tela
PRIMEIRA, SEGUNDA = "'Seguir em frente'", "'Ainda não. Há o que fazer'"
FALA = E('ActionOverride("uvluth2",StartDialogNoSet(Player1))')
MIRA = E("MoveViewPoint([2565.925],INSTANT)")
FOI = 'SetGlobal("UVTEMPO","GLOBAL",1)'
NOVO = ("Eu achei que os conhecia", "Talvez não fosse você", "A lei do conduto é uma só")
DE_QUEM_FOI = ("Ainda falta uma viagem", "o que veio de 1281")
PARADAS = {"antes": "AR0406", "chegada": "IW1000", "guardou": "IW1000", "navio": "IW1000", "ficou": "IW1000", "volta": "AR0406"}
# P293 --andar: tres areas do Icewind Dale 2 (a cidade de Targos, uma casa dela e uma de Kuldahar, calmas em provar_casas.py; em IW5000 os lobos matavam familiares e convidados e a prova media outra coisa, 29/12)
AREAS = ("IW1100", "IW1006", "IW6006")
MISSAO = ("Garradun_Quest", 1, 3)  # a de Targos, opcional: 1 = pedida, 3 = paga (11GARRAD.DLG, estados 3 e 11; lido no jogo em 28/12)


# os lobos de IW5000 mataram o protagonista e dois convidados no passeio (29/12, 00:57), e a prova passou a medir outra coisa: quem ataca some na chegada, em duas voltas
LIMPA = [(3000, " ".join(E(f'ActionOverride({q}NearestEnemyOf(Player1),DestroySelf())') for q in ("", "Second", "Third", "Fourth", "Fifth", "Sixth", "Seventh", "Eighth", "Ninth", "Tenth")))] * 2
# pede ao robo que espere a tela do caixote, como em 1281: 9 s fixos chegavam antes dela e nada era guardado (29/12)
POE = m.POE.replace("UVGUARDA1", "UVGUARDA2")


# --morto: vencida a campanha, o protagonista cai em outra area e fica la (sem area no save); a equipe volta ao navio sem ele
MORRE = [(9000, "game:SelectAll() uvC:MoveToArea('IW1100')"), (3000, E("ActionOverride(Player1,Kill(Myself))")), (9000, "game:SelectAll() uvC:MoveToArea('IW1000')"), (3000, "uvLog('morreu.')")]
VIDA = 400


def forte(base, onde, todos=False):
    """copia do save-base com vida de sobra no protagonista (todos = em cada um da equipe): com 11 os goblins do passeio o mataram (29/12, 01:55)"""
    shutil.copytree(base, onde)
    f = t.v.gam_de(onde)
    g = bytearray(f.read_bytes())
    o, n = struct.unpack_from("<II", g, 0x20)
    for q in range(o, o + 352 * (n if todos else 1), 352):
        c, = struct.unpack_from("<I", g, q + 4)
        struct.pack_into("<HH", g, c + 0x24, VIDA, VIDA)
    f.write_bytes(g)
    return onde


def etapas(andar=None, nada=False, morto=False):
    """[(ms, Lua)] no lugar da cena da volta. andar = a missao (variavel, aberta, fechada) do --andar, ou None; nada = o caixote fecha vazio"""
    salva = lambda n: (4000, f"uvLog('{n}.') " + E("SaveGame(1)"))  # noqa: E731
    da = " ".join(E(f'GiveItemCreate("{n}",Player1,{q},0,0)') for n, q in m.DADOS) + " " + E(f"GiveGoldForce({m.OURO})")
    abre = " " + E(f'SetGlobal("{andar[0]}","GLOBAL",{andar[1]})') if andar else ""
    poe = [(8000, "uvLog('fecha.')")] if nada else [(1000, POE), (3000, m.DEPOSITA), (3000, "uvLog('fecha.')")]  # vazio: so o tempo de a foto ver o caixote aberto
    mao = "" if nada else E(f'GiveItemCreate("{m.NA_MAO}",Player2,1,0,0)') + " " + E(f'GiveItemCreate("{m.BOLSA}",Player2,1,0,0)') + " "
    return [(4000, da + abre + f" uvAcha = {{{PRIMEIRA}}} uvLog('homem ' .. tostring(Infinity_GetScriptVarInt('UVLUTH2'))) " + FALA),
            (9000, MIRA), (3000, "uvLog('caixote.')"), *poe, salva("guardou"),
            (5000, "game:SelectAll() uvC:MoveToArea('IW1100')"), (9000, "uvLog('cidade ' .. tostring(Infinity_GetScriptVarInt('UVLUTHS')))"),
            (3000, E('SetGlobal("IWD_CHAPTER","GLOBAL",6)') + " game:SelectAll() uvC:MoveToArea('IW6300')"), (9000, "uvLog('vence.') " + E('SetGlobal("SH_LeaveSeveredHand","GLOBAL",1)')),
            (9000, "uvLog('espera o navio')"),
            (9000, "uvLog('navio ' .. tostring(Infinity_GetScriptVarInt('IWDEET_IWD2_COMPLETE')))"), salva("navio"),
            *(m.andanca(AREAS, andar, "IW1000", limpa=LIMPA) if andar else []), *(MORRE if morto else []),
            (4000, mao + f"uvAcha = {{{SEGUNDA}}} " + MIRA), (3000, "uvLog('fechado.')"),
            (20000, "uvLog('ficou')"), salva("ficou"), (4000, "uvAcha = {'Esperar a última noite'} " + MIRA), (3000, "uvLog('parte.')")]


def fases(andar=None, nada=False, morto=False, **quem):
    f = t.fases(ROTA, **quem)
    i = next(k for k, (_, x) in enumerate(f) if f'StartCutScene("{ROTA["cena"]}")' in x)
    return f[:i] + [(8000, "uvLog('comeca')"), *etapas(andar, nada, morto)] + f[i + 1:]


def lua(nunca=False, andar=None, nada=False, morto=False, **quem):
    """nunca = a equipe nunca foi a 1281: a rota a poe em Athkatla com UVTEMPO 1"""
    base = t.lua(ROTA, **quem)
    return m.sem_vigia(base[:base.index("uvP = {")] + b.LUA + OUVE + "uvP = {\n" + "".join(f"  {{{ms}, function() {'' if any(z in x for z in m.NO_BAU) else t.p.PRONTO}{x} end}},\n" for ms, x in fases(andar, nada, morto, **quem)) + "}\n", 2).replace(*((FOI, FOI.replace(',1)', ',0)')) if nunca else ("", "", 0)))


def paradas(andar=None):
    return m.paradas(tuple(PARADAS), andar, "navio", len(AREAS))


def passos(andar=False):
    pronto = f"clique:{b.co.PRONTO} "
    abre = lambda n, marca: f"log:UVREF.{marca}[.] espera:1 foto:{n} clique:{CAIXOTE} espera:4 foto:{n}-aberto "  # noqa: E731
    ida = " ".join(t.passos(ROTA)).split("foto:chegada saves:chegada,0")[0]
    return (ida + "foto:chegada saves:chegada,0 log:UVREF.comeca log:UVREF.homem espera:2 foto:homem " + abre("caixote", "caixote") + "log:UVREF.fecha[.] espera:1 foto:guardado " + pronto
            + "log:UVREF.guardou[.] espera:4 saves:guardou,0 log:UVREF.cidade espera:1 foto:cidade log:UVREF.vence[.] pula:UVREF.navio espera:1 foto:navio log:UVREF.navio[.] espera:4 saves:navio,0 "
            + (m.passos_andar(AREAS) if andar else "") + abre("fechado", "fechado") + pronto + "espera:3 foto:narracao log:UVREF.ficou[.] espera:4 foto:ficou saves:ficou,0 " + abre("parte", "parte") + pronto
            + "espera:3 foto:partindo " + "log:UVLUTHR,m_nValue=2 " * 4 + "espera:6 foto:voltou " + pronto + "espera:4 " + pronto + "log:UVREF.fim espera:3 foto:volta saves:volta,0").split()


def ler(save):
    s = b.pas.ler_sav(b.pas.arquivo(save, "baldur.sav").read_bytes())
    x = m.ler(save)
    return x | {"bau": b.da_loja(s["UVBAU2.STO"]) if "UVBAU2.STO" in s else {}}


def julgar(x, log, cinco=5, nunca=False, andar=None, nada=False, morto=False):
    """andar = a missao (variavel, aberta, fechada) do --andar, ou None; nada = o caixote fechou vazio"""
    if falta := [n for n in paradas(andar) if n not in x]:
        return [f"SEM PROVA: a partida nao chegou a {falta[0]}"]
    x, ruim = m.so_quem_foi(x)
    ruim += [f"o Lua errou: {z}" for z in re.findall(r"UVREF ERRO (.*)", log)[:2]]
    if andar:
        ruim += m.andou(x, AREAS, "IW1000", andar)
    if morto and x["ficou"]["area"] != "NO_AREA":
        return [f"SEM PROVA: o protagonista nao ficou morto para tras, esta em {x['ficou']['area']}"]
    for n, area in PARADAS.items():
        if x[n]["area"] != area and not (morto and n == "ficou"):  # na volta ele tem de estar de pe, com a equipe
            ruim.append(f"{n}: a equipe esta em {x[n]['area']}, esperava {area}")
        if fora := {k: a for k, a in x[n]["cinco"].items() if a != area}:
            ruim.append(f"{n}: ficaram para tras {fora}")
        if x[n]["equipe"] != x["chegada"]["equipe"] or len(x[n]["cinco"]) != cinco:
            ruim.append(f"{n}: {x[n]['equipe']} na equipe e {len(x[n]['cinco'])} convidados e familiares")
    for n in ("guardou", "volta"):
        if nada:
            ruim += [f"{n}: nada foi deixado, e o caixote tem {tem}"] if (tem := sorted({z[0] for z in x[n]["bau"]} & {i for i, _q in m.DADOS})) else []  # as bolsas da equipe entram na volta (DESENHO.md:39)
        else:
            ruim += [f"{n}: nao esta no caixote: {i}" for i, _q in m.DADOS if i not in {z[0] for z in x[n]["bau"]}]
    ouviu = " ".join(re.findall(r"UVREF OUVIU (.*)", log))
    diz, cala = (NOVO, DE_QUEM_FOI) if nunca else (DE_QUEM_FOI, NOVO)
    ruim += [f"Luth nao disse: {z}" for z in diz if z not in ouviu] + [f"Luth disse o que era do outro caso: {z}" for z in cala if z in ouviu]
    if "UVREF homem 1" not in log:
        ruim.append("o homem do cais nao apareceu")
    if "UVREF cidade 1" not in log:
        ruim.append("a equipe entrou na cidade e o homem nao sumiu")
    if x["ficou"]["globais"].get("uvluthf2", 0):
        ruim.append('"ainda nao" pediu a volta')
    if nada:
        return ruim + vazio(x)
    if falta := {m.NA_MAO, m.BOLSA} - x["ficou"]["itens"]:
        return [*ruim, f"SEM PROVA: a equipe nao recebeu {sorted(falta)}"]
    v, g = x["volta"], x["volta"]["globais"]
    if m.NA_MAO in v["itens"]:
        ruim.append(f"o conduto nao tomou {m.NA_MAO}")
    if m.BOLSA not in v["itens"] or g.get(f"uvb2{m.BOLSA.lower()}") != 0:
        ruim.append(f"o velho nao devolveu a bolsa; marca {g.get(f'uvb2{m.BOLSA.lower()}')}")
    if "UVLIVR7" not in v["itens"]:
        ruim.append("o livro do Vale nao voltou com a equipe")
    if g.get("uvouro2", 0) or v["ouro"] != (certo := x["antes"]["ouro"] + x["ficou"]["ouro"] + m.PREMIO):
        ruim.append(f"a equipe voltou com {v['ouro']} de ouro, esperava {certo}; ainda com o velho {g.get('uvouro2', 0)}")
    if v["bau"] != x["ficou"]["bau"]:
        ruim.append("o caixote mudou durante a volta")
    return ruim


def vazio(x):
    """o que o --nada cobra depois da vitoria: a mochila volta sem o que era do Vale, com o livro, e o ouro que estava na mao (e o que o caixote contou, se contou)"""
    f, v, g = x["ficou"], x["volta"], x["volta"]["globais"]
    if falta := [i for i, _q in m.DADOS if i not in f["itens"]]:
        return [f"SEM PROVA: a equipe nao tinha na mochila {falta}"]
    ruim = [f"a mochila voltou com o que era do Vale: {ficou}"] if (ficou := [i for i, _q in m.DADOS if i in v["itens"]]) else []
    if "UVLIVR7" not in v["itens"]:
        ruim.append("o livro do Vale nao voltou com a equipe")
    certo = x["antes"]["ouro"] + f["ouro"] + f["globais"].get("uvouro2", 0) + m.PREMIO
    if g.get("uvouro2", 0) or v["ouro"] != certo:
        ruim.append(f"a equipe voltou com {v['ouro']} de ouro, esperava {certo}; ainda com o velho {g.get('uvouro2', 0)}")
    return ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=t.BASE)
    ap.add_argument("--equipe", type=Path, default=t.equipe())
    for x in ("--sem-convidados", "--sem-familiares", "--so-comparar", "--sem-1281", "--andar", "--nada", "--morto"):
        ap.add_argument(x, action="store_true")
    ap.add_argument("--missao", type=m.missao, default=MISSAO, help="VAR:ABERTA:FECHADA, a missao do Icewind Dale 2 que fica aberta (com --andar)")
    a = ap.parse_args(argv)
    andar = a.missao if a.andar else None
    if not a.so_comparar:
        with tempfile.TemporaryDirectory(dir=Path.home() / ".cache") as tmp, m.na_copia(a.copia, Path(tmp) / "jogo"):
            a.base = forte(a.base, Path(tmp) / "base")
            t.p.jogar(a, lua(a.sem_1281, andar, a.nada, a.morto, convidados=not a.sem_convidados, familiares=not a.sem_familiares), passos(a.andar), 4)
    registro = a.destino / "partida/jogo.log"
    if not registro.is_file():
        print(f"SEM PROVA: nao ha registro da partida em {registro}")
        return 2
    log = registro.read_text(encoding="utf-8", errors="replace")
    x = {n: ler(s) for n in paradas(andar) if (s := b.ultimo(a.destino / "partida" / n))}
    for n, z in x.items():
        print(f"{n}: {z['area']}, {z['equipe']} na equipe, {z['cinco']}, ouro {z['ouro']}, guardado {z['globais'].get('uvouro2', 0)}, caixote {sorted(z['bau'])}"
              + (f", missao {andar[0]} {z['globais'].get(andar[0].lower(), 0)}" if andar else ""))
    ruim = julgar(x, log, 2 * (not a.sem_convidados) + 3 * (not a.sem_familiares), a.sem_1281, andar, a.nada, a.morto)
    print(*ruim or [("fechou o caixote vazio, venceu, voltou ao navio, ficou quando quis, partiu e voltou sem o que era do Vale" if a.nada else "guardou no caixote, venceu, voltou ao navio, ficou quando quis, partiu e recebeu tudo do velho")
                    + (f"; andou por {', '.join(AREAS)} e fechou {andar[0]}" if andar else "")], sep="\n")
    return 2 if any(z.startswith("SEM PROVA") for z in ruim) else int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
