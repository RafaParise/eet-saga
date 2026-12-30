#!/usr/bin/env python3
"""provar_espera_trono.py - numa COPIA: quem ficou esperando fora da equipe quando o BG2 vira Throne of Bhaal ainda volta? Lido no save (telemetria, 28/12/2026).

Item 3 do DUET-RECRUTAMENTO-SEM-PROVA. Quatro entram na equipe em Athkatla e sao dispensados: o Kivan na rua (AR0500), os outros na Coroa de Cobre (AR0406).
Passa a cena do proprio jogo (CUT100A), o grupo vai ao Plano de Bolso (AR4500) e pede cada um ao Espirito do Destino, pela resposta de verdade; depois os chama de volta.
  antes   = o jogo como esta na copia      depois = com o espirito_do_trono.tph posto so durante a partida (se a copia ja o tem, os dois saem iguais)
No "depois" o Ajantis chega ao Plano com o "nao" ja ouvido (AjantisSummoned=2), como numa partida comecada antes do conserto: a opcao tem de reabrir.
O Keldorn, do BG2, e o CONTROLE: tem de voltar nos dois. Se nao voltar, a partida nao prova nada.
Uso: ~/.cache/eet-vaga.sh python3 provar_espera_trono.py COPIA DESTINO [--casos antes,depois] [--so-comparar]     2 partidas de ~4 min. OLHAR AS FOTOS.
Saida 0 = no "depois" os quatro voltam; 1 = alguem se perdeu; 2 = falta prova.
"""
import argparse
import json
import sys
from pathlib import Path

import provar_risco as r  # poe a pasta de ferramentas da EET no caminho

import provar_boo as pb  # noqa: E402
import provar_estresse_recrutas as er  # noqa: E402
import provar_cenas_presas as cp  # noqa: E402
import provar_saidas as sd  # noqa: E402

p, E, eu = r.p, pb.E, pb.eu
TPH, ARQUIVOS = "espirito_do_trono.tph", ("fatesp.dlg", "ar4500.bcs")
# pessoa: (ficha se ela nao existe na partida-base, onde e dispensada, como o Espirito a chama, dialogos em que ela responde)
GENTE = {"Kivan": ("", "AR0500", "Traga-me Kivan", ["kivanp"]), "Ajantis": ("", "AR0406", "Traga-me Ajantis", ["ajantp"]),
         "Corwin": ("corwin7", "AR0406", "Traga-me Corwin", ["bdcorwin"]), "Keldorn": ("", "AR0406", "Traga-me Keldorn", ["keldorp"])}
CONTROLE = "Keldorn"
RECUSADO = "Ajantis"  # ja ouviu o nao do Espirito antes do conserto
CENA = E("StartCutSceneMode()") + " " + E('StartCutScene("CUT100A")')
PARADAS = ("rua", "espera", "trono", "plano", "volta")
PEDE = r"""
function uvPede(b)  -- a resposta com este pedaco; se nao esta na tela, diz e nao clica em nada
  for i, c in ipairs(worldPlayerDialogChoices or {}) do if string.find(c.text, b, 1, true) then uvLog('escolhe ' .. b) worldScreen:OnDialogReplyClick(worldPlayerDialogChoices[i].marker) return end end
  uvLog('SEM OPCAO ' .. b .. ' entre ' .. #(worldPlayerDialogChoices or {}))
end
function uvFecha()  -- segue; havendo respostas, a ultima (a do Espirito que nao pede ninguem)
  local n = worldPlayerDialogChoices and #worldPlayerDialogChoices or 0
  if n == 0 then worldScreen:StepDialog() else worldScreen:OnDialogReplyClick(worldPlayerDialogChoices[n].marker) end
end
function uvLivre()  -- true = o relogio do jogo anda (o UVQGIRO e do baldur.bcs). Parado: volta ao mundo, encerra a conversa aberta e olha de novo; 20 vezes e desiste, dizendo
  if e:GetActiveEngine() == optionsScreen then uvLog('fecha as Opcoes') e:SelectEngine(worldScreen) end
  local g = uvLe('UVQGIRO')
  if uvGiro and g ~= uvGiro then uvGiro = nil uvVez = 0 return true end
  if uvGiro then uvFecha() end
  uvGiro = g uvVez = (uvVez or 0) + 1
  if uvVez > 20 then uvLog('ERRO o relogio do jogo nao anda') uvGiro = nil uvVez = 0 return true end
  uvN = uvN - 1 uvQ = Infinity_GetClockTicks() + 1500
  return false
end
"""
LIVRE = (500, "if not uvLivre() then return end")


def larga(quem):
    """a dispensa do proprio jogo, sem a conversa: sai, passa a ter o dialogo de quem espera, e e isso que a resposta 'espere aqui' grava"""
    return eu(quem, "LeaveParty()", "SetLeavePartyDialogFile()", 'SetGlobal("KickedOut","LOCALS",1)', 'ChangeAIScript("",DEFAULT)')


def fases(caso="antes", postos=((0, 0),) * len(GENTE), roteiros=None):
    """postos e roteiros: a passagem do provar_estresse_recrutas. Quem e do BG1 e esta fora da equipe se apaga sozinho do capitulo 14 em diante; a historia tira esse roteiro na Coroa de Cobre,
    entao a prova o tira ANTES de por o capitulo (28/12: sem isso Kivan, Ajantis e Corwin sumiram antes de entrar).
    ENDOFBG1=2 e de quem atravessou a saga; com 0 o AR4000 trata como campanha comecada no Trono (NEWGAME_TOB=1): o Espirito nao move ninguem e cria um segundo Keldorn da ficha"""
    grava = "game:SelectAll() game:CenterOnGroupLeader() " + E("SaveGame(1)")
    vai = "game:SelectAll() uvC:MoveToArea('{}')".format
    para = lambda n: [(6000, grava), (500, f"uvLog('{n}.')")]  # noqa: E731
    traz = " ".join(E(f'MoveGlobal("AR0500","{q}",[2700.2600])') for q in GENTE)
    entra = " ".join(eu(q, "SetNumTimesTalkedTo(1)", "JumpToObject(Player1)", "JoinParty()") for q in GENTE)
    na = lambda a: " ".join(larga(q) for q, x in GENTE.items() if x[1] == a)  # noqa: E731
    out = [(1500, "if not uvC then uvC = C or CLUAConsole:new() end")]
    out += er.passagem({q: x[0] for q, x in GENTE.items()}, {q for q, x in GENTE.items() if not x[0]}, postos, roteiros or {q: {} for q in GENTE})
    out += [(9000, E('SetGlobal("ENDOFBG1","GLOBAL",2)') + " " + E('SetGlobal("Chapter","GLOBAL",14)') + " " + vai("AR0500")), LIVRE, (3000, traz), (6000, entra), LIVRE, *para("dentro")]
    out += [LIVRE, (8000, na("AR0500")), LIVRE, *para("rua"), LIVRE, (9000, vai("AR0406")), LIVRE, (8000, na("AR0406")), LIVRE, *para("espera"), LIVRE, (9000, vai("AR0500")), LIVRE]
    out += [(15000, CENA), (8000, "if Infinity_GetScriptVarInt('Chapter') ~= 20 then uvN = uvN - 1 uvQ = Infinity_GetClockTicks() + 1000 return end uvLog('chegou')"), LIVRE, *para("trono"), LIVRE]
    out += [(12000, E('SetGlobal("TalkedToFatesp","GLOBAL",1)') + " " + (E(f'SetGlobal("{RECUSADO}Summoned","GLOBAL",2)') + " " if caso == "depois" else "") + vai("AR4500")), LIVRE, (500, "uvLog('bolso.')")]
    for i, (q, (_f, _a, nome, _d)) in enumerate(GENTE.items()):  # um Espirito por pedido: ele some depois de atender
        out += [(4000, "uvC:CreateCreature('FATESP')"), (5000, eu("Fatesp", "StartDialogNoSet(Player1)")), (3000, f"uvPede({json.dumps(nome, ensure_ascii=False)})"),
                (300, f"uvVe('{q}') uvLog('pede{i}.')"), *[(1800, "uvFecha()")] * 4, (7000, "uvLog('espera')"), LIVRE]
    out += para("plano")
    for i, q in enumerate(GENTE):
        out += [(5000, eu(q, "StartDialogNoSet(Player1)")), (300, f"uvVe('volta {q}') uvLog('chama{i}.')"), *[(1800, "uvSegue()")] * 5]
    return out + [LIVRE, *para("volta"), (3000, "uvLog('fim')")]


def passos():
    """o filme do Trono passa dos 40 s do log: (28/12: a prova desistiu no meio dele); pula: aperta Escape ate a marca chegar, e o uvLivre fecha as Opcoes que o Escape a mais abre"""
    marca = lambda n: f"log:UVREF.{n} " * 3  # noqa: E731  repetido, soma os prazos: a conversa que o uvLivre encerra atrasa a marca
    grava = lambda n: marca(n + "[.]") + f"saves:{n},0"  # noqa: E731
    cena = next(i for i, x in enumerate(fases()) if x[1] == CENA) + 1  # a marca "fase n + 1" sai depois da fase n
    return " ".join([grava("dentro"), grava("rua"), grava("espera"), marca(f"fase.{cena}[.]") + "espera:4 pula:UVREF.chegou", grava("trono"), "foto:trono " + marca("bolso[.]"),
                     *(marca(f"pede{i}[.]") + f"foto:pede{i}" for i in range(len(GENTE))), grava("plano"), "foto:plano",
                     *(marca(f"chama{i}[.]") + f"foto:chama{i}" for i in range(len(GENTE))), grava("volta"), "log:UVREF.fim"])


def onde(destino, caso, parada, quem):
    """[(na equipe?, area)] de todos com esse nome no save; None = falta o save"""
    g = next(iter(sorted((x for x in (destino / caso / parada).rglob("*") if x.name.lower() == "baldur.gam"), key=lambda x: -x.stat().st_mtime)), None)
    return [(d, a) for d, a, _i, _c in pb.pessoas(g.read_bytes(), quem)] if g else None


def julgar(casos, estado):
    """[(certo? ou None, texto)]; estado(caso, parada, quem) = onde()"""
    out = []
    for caso in casos:
        st = {q: {x: estado(caso, x, q) for x in ("dentro", *PARADAS)} for q in GENTE}
        if any(x is None for y in st.values() for x in y.values()):
            out.append((None, f"{caso}: falta save"))
            continue
        voltou = {q: any(d for d, _a in y["volta"]) for q, y in st.items()}
        for q, y in st.items():
            falha = None
            if not any(d for d, _a in y["dentro"]):
                falha = "nem entrou na equipe"
            elif any(d for d, _a in y["espera"]):
                falha = "nem saiu da equipe"
            elif (la := y["rua" if GENTE[q][1] == "AR0500" else "espera"]) and not any(a == GENTE[q][1] for _d, a in la):  # da rua a Coroa de Cobre leva o Kivan sozinha
                falha = f"dispensado fora de {GENTE[q][1]}"
            elif q == CONTROLE and not voltou[q]:
                falha = "o controle nao voltou"
            elif not voltou[CONTROLE]:
                falha = "sem o controle nao prova"
            perdeu = next((x for x in PARADAS if not y[x]), None)
            texto = f"{caso}: {q} " + (f"SUMIU em '{perdeu}'" if perdeu else "voltou" if voltou[q] else "ficou para tras") + f"; {y}"
            dobro = len(y["volta"]) > 1
            out.append((None, f"{texto} ({falha})") if falha else (voltou[q] and not dobro, texto + (" DOIS iguais" if dobro else "")))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--casos", default="antes,depois")
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    o.copia, casos = o.copia.resolve(), o.casos.split(",")
    if not o.copia.name.startswith("_prova") or set(casos) - {"antes", "depois"}:
        ap.error("so em copia _prova-*; casos: antes, depois")
    if not o.so_comparar:
        from lojas_itens import Leitor
        leitor = Leitor(o.copia)
        bons = "uvBom = {" + ", ".join(json.dumps(x, ensure_ascii=False) for q in GENTE for x in sd.respostas_boas(leitor, GENTE[q][3])) + "}\n"
        postos = er.lugares(leitor, "bg2600", len(GENTE))
        roteiros = {q: er.roteiro_novo(leitor, q) if q != CONTROLE else {} for q in GENTE}  # o do Keldorn so troca no Trono, e e o jogo que troca
        base = o.destino / "base" / "000000007-Base"
        base.parent.mkdir(parents=True, exist_ok=True)
        pb.base_bg2(base)
        for caso in casos:
            troca = cp.consertados(o.copia, ARQUIVOS, TPH) if caso == "depois" else {}
            alvo = {n: sd.achar(o.copia / "override", n) for n in troca}
            velho = {n: f.read_bytes() for n, f in alvo.items()}
            try:
                for n, b in troca.items():
                    alvo[n].write_bytes(b)
                z = p.rodar(o.copia, o.destino, {caso: fases(caso, postos, roteiros)}, {caso: passos()}, base=base, juntos=1, extra=sd.TELA.replace("uvBom = {}\n", bons) + PEDE, prazo=1100)
                print(f"== {caso}", *(y[:200] for y in z[caso] if y.startswith(("FALA", "escolhe", "ERRO", "SEM OPCAO"))), sep="\n   ")
            finally:
                for n, b in velho.items():
                    alvo[n].write_bytes(b)
    js = julgar(casos, lambda c, q, n: onde(o.destino, c, q, n))
    print(*(f"{'SEM PROVA' if ok is None else 'ok' if ok else 'PERDEU':9} {z}" for ok, z in js), sep="\n")
    vale = [x for x in js if not x[1].startswith("antes")] or js
    return 2 if any(ok is None for ok, _ in js) else int(not all(ok for ok, _ in vale))


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
