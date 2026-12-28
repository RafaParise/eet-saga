#!/usr/bin/env python3
"""provar_rupert.py - P128, P131, P132 numa COPIA: a janela do Rupert, clicada de verdade, e o que ficou no save.

  python3 ferramentas/provar_rupert.py COPIA [DESTINO] [--casos fala,fala2,fala3,fala4,pinta,troca,leva,pobre] [--so-comparar]
Casos (partidas ao mesmo tempo, ~2 min; fala2 a fala4 = os vendedores do BG2 e do ToB): fala = a conversa com o Rupert abre a janela e Cancelar nao cobra; pinta = Imoen, a segunda da equipe, pintada na hora; troca = o mesmo com a Imoen posta na frente dos retratos;
leva = compra duas tintas (uma dele e uma cor nova), Cancelar guarda, usar gasta; pobre = 130 de ouro para sete partes de 20: a janela diz quanto falta, e nem Pintar nem Levar funcionam. Ouro, mochila e cores conferidos no save. As fotos ficam em DESTINO/CASO.
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prova_rapida as p  # noqa: E402
import provar_equipe as q  # noqa: E402
from provar_aparencia import tintas  # noqa: E402
from provar_reforma import eval_  # noqa: E402

LOJA = eval_('ActionOverride(Player1,StartStore("UVRUPERT",Player1))')
RICO = eval_("ActionOverride(Player1,GiveGoldForce(500))") + " uvLog('ouro ' .. game:GetPartyGold())"
SALVA = eval_("SaveGame(1)")
PINTA, CANCELA, LEVA, OUTRA = "clique:803,674", "clique:640,674", "clique:1006,674", "clique:268,674"
TEXTO = "uvLog('janela ' .. tostring(uvModo ~= nil) .. ' ' .. (uvModo and uvModoTexto() or ''))"
ESCOLHE = """for i, v in ipairs(worldPlayerDialogChoices) do
  if string.find(v.text, 'Quero ver a cor em mim', 1, true) then uvLog('fala achada') worldScreen:OnDialogReplyClick(v.marker) return end end
  for i, v in ipairs(worldPlayerDialogChoices) do if string.find(v.text, 'comprar algo', 1, true) then worldScreen:OnDialogReplyClick(v.marker) return end end
  worldScreen:StepDialog()"""

# a Imoen puxa conversa assim que a loja fecha, e quem conversa so executa a fila depois: responder a primeira opcao ate acabar
RESPONDE = """if #worldPlayerDialogChoices > 0 then worldScreen:OnDialogReplyClick(worldPlayerDialogChoices[1].marker) else worldScreen:StepDialog() end"""


def marca(*pares):
    return "".join(f"uvAparParte({i}) uvAparPinta(uvLugar[{c}]) " for i, c in pares)


def usa(res):
    return f"for k, v in pairs(characters[id].equipment) do if v.item and v.item.res == '{res}' then showItemDescriptionInventory(k) break end end"


CASOS = {
    "fala": [(1500, RICO), (1500, eval_('ActionOverride(Player1,CreateCreatureObjectOffset("JL#RUPRT",Myself,[30.30]))')),
             (2500, eval_('ActionOverride("JL#RUPRT",StartDialogueNoSet(Player1))')), *[(1300, ESCOLHE)] * 4, (1500, TEXTO), (200, marca((3, 40))), (9000, TEXTO),
             (1500, "uvLog('fechou ' .. tostring(uvModo == nil and e:GetActiveEngine() == worldScreen) .. ' ouro ' .. game:GetPartyGold())"), (500, "uvLog('fim')")],
    "pinta": [(1500, RICO), (3000, eval_('ActionOverride(Player1,CreateCreatureObjectOffset("IMOEN1",Myself,[30.30]))')), (3000, eval_('ActionOverride("IMOEN2",JoinParty())')), (2500, LOJA), (6000, TEXTO),
              (200, "uvLog('cores ' .. uvPaleta[uvEsc.H] .. ' ' .. uvPaleta[uvEsc.S] .. ' ' .. uvPaleta[uvEsc.P] .. ' ' .. uvPaleta[uvEsc.N]) " + marca((1, 200), (3, 40), (5, 96), (7, 47)) + TEXTO), (9000, "uvLog('marcou')"),
              (3000, "uvLog('fechou ' .. tostring(uvModo == nil and e:GetActiveEngine() == worldScreen) .. ' ouro ' .. game:GetPartyGold())"), (4000, 'uvLog("conversa")'), *[(1300, RESPONDE)] * 8, (4000, 'uvLog("conversou")'), (6000, SALVA), (500, "uvLog('fim')")],  # 28/12: o save saia antes da cobranca, preso na conversa da Imoen
    "leva": [(1500, RICO), (2500, LOJA), (200, marca((1, 200), (3, 40)) + TEXTO), (9000, "uvLog('marcou')"),
             (2500, "uvLog('fechou ' .. tostring(uvModo == nil) .. ' ouro ' .. game:GetPartyGold())"), (3500, SALVA),
             (2000, "e:SelectEngine(inventoryScreen)"), (300, usa("UVTHC8")), (7500, "uvLog('descricao')"),
             (300, usa("UVTHC8")), (7000, "uvLog('de novo')"), (2500, "uvLog('mundo ' .. tostring(e:GetActiveEngine() == worldScreen))"), (3500, SALVA), (500, "uvLog('fim')")],
    # Imoen entra por ultimo e vai para a frente: o primeiro retrato passa a ser ela, e a tinta tem de seguir o retrato (25/12: ia para o protagonista)
    "troca": [(1500, RICO), (3000, eval_('ActionOverride(Player1,CreateCreatureObjectOffset("IMOEN1",Myself,[30.30]))')), (3000, eval_('ActionOverride("IMOEN2",JoinParty())')),
              (1500, "worldScreen:SwapPortraits(0,1)"), (500, "uvLog('retratos ' .. uvAparNaVaga(0) .. '/' .. uvAparNaVaga(1))"), (6000, LOJA),
              (200, marca((1, 200), (3, 40), (5, 96), (7, 47)) + TEXTO), (9000, "uvLog('marcou')"),
              (3000, "uvLog('fechou ' .. tostring(uvModo == nil and e:GetActiveEngine() == worldScreen) .. ' ouro ' .. game:GetPartyGold())"), (4000, 'uvLog("conversa")'), *[(1300, RESPONDE)] * 8, (4000, 'uvLog("conversou")'), (6000, SALVA), (500, "uvLog('fim')")],
    "pobre": [(1500, "uvLog('ouro ' .. game:GetPartyGold())"), (2500, LOJA), (200, marca(*((i, 40) for i in range(1, 8))) + TEXTO), (9000, "uvLog('marcou')"),
              (6000, TEXTO.replace("'janela '", "'janela2 '")), (8000, "uvLog('clicou')"), (6000, "uvLog('fechou ' .. tostring(uvModo == nil) .. ' ouro ' .. game:GetPartyGold())"), (3500, SALVA), (500, "uvLog('fim')")],
}
for _n in (2, 3, 4):  # os outros vendedores da saga: BG2, Saradush e Amkethran (este, a Claire Awl); mesma loja, conversa propria
    CASOS[f"fala{_n}"] = [(ms, x.replace('"JL#RUPRT",Myself', f'"JL#RUPR{_n}",Myself')) for ms, x in CASOS["fala"]]
USAR = "clique:641,551 espera:1.5"
PASSOS = {
    "fala": f"log:UVREF.janela.true espera:1.5 foto:janela {CANCELA} espera:0.2 {p.FIM} foto:depois",
    "pinta": f"log:UVREF.janela.true {OUTRA} espera:1 foto:pessoa log:UVREF.marcou espera:1 foto:marcado {PINTA} {p.FIM} foto:depois saves:save,1",
    "troca": f"log:UVREF.marcou espera:1 foto:marcado {PINTA} {p.FIM} foto:depois saves:save,1",
    "leva": f"log:UVREF.marcou espera:1 foto:marcado {LEVA} espera:1 foto:levou {CANCELA} log:UVREF.fechou log:UVREF.descricao espera:0.5 foto:descricao {USAR} foto:usando {CANCELA} "
            f"log:UVREF.de.novo espera:0.5 {USAR} {PINTA} {p.FIM} foto:depois saves:save,2",
    "pobre": f"log:UVREF.marcou espera:1 foto:marcado {PINTA} espera:0.5 {LEVA} log:UVREF.clicou foto:clicou {CANCELA} {p.FIM} foto:depois saves:save,1",
}
PASSOS |= {f"fala{n}": PASSOS["fala"] for n in (2, 3, 4)}


def equipe(gam):
    o, n = struct.unpack_from("<II", gam, 0x20)
    return [gam[a:a + t] for a, t in (struct.unpack_from("<II", gam, o + 0x160 * i + 4) for i in range(n))]


def itens(cre):
    o, n = struct.unpack_from("<II", cre, 0x2BC)
    return sorted(x for x in (cre[o + 20 * i:o + 20 * i + 8].rstrip(b"\0").decode("latin1").upper() for i in range(n)) if x.startswith(("UVT", "JL#P")))


CORES_DA_IMOEN = [4, 157, 132, 151]  # cabelo, pele, principal e secundaria da ficha dela


def conferir(nome, linhas, destino):
    """[falhas]"""
    out = [x for x in linhas if x.startswith("ERRO")] + ([] if "fim" in linhas else ["nao chegou ao fim"])
    ouro = {x.split()[0]: int(x.split()[-1]) for x in linhas if " ouro " in f" {x}" and x.split()[-1].isdigit() and x.split()[0] in ("ouro", "fechou")}
    if not any(x.startswith("fechou true") for x in linhas):
        out.append("a janela ou a loja nao fechou")
    gasto = {"pinta": 80, "troca": 80, "leva": 40}.get(nome, 0)
    tem = 130 if nome == "pobre" else 630 + (2 if nome in ('pinta', 'troca') else 0)  # RICO loga antes de o ouro chegar
    if nome.startswith("fala"):
        out += [] if ouro.get("fechou") == tem else [f"ouro: {ouro}, esperado {tem}"]
        return out + ([] if "fala achada" in linhas else ["a fala nova nao apareceu"])
    saves = sorted(q.lidos(destino / nome), key=lambda g: struct.unpack_from("<I", g, 8)[0])
    n = {"pinta": 1, "troca": 1, "leva": 2, "pobre": 1}[nome]
    if len(saves) != n + 1:  # a partida de onde se partiu tambem esta na pasta
        return out + [f"{len(saves) - 1} saves"]
    saves = saves[1:]
    pagou = struct.unpack_from("<I", saves[0], 0x18)[0]  # no save: uma conversa que comeca na hora atrasa a cobranca em alguns segundos
    out += [] if pagou == tem - gasto else [f"ouro no save: {pagou}, esperado {tem - gasto}"]
    if nome == "troca":
        r = next((x[9:].split("/") for x in linhas if x.startswith("retratos ")), ["", ""])
        out += [] if r[0] == "Imoen" and r[1] not in ("", "Imoen") else [f"os retratos nao trocaram: {r}"]
        t = {c[0x280:0x2A0].split(b"\0")[0].decode("latin1").upper(): tintas(c) for c in equipe(saves[0])}
        imoen = t.pop("IMOEN2", None)
        out += [] if imoen == {0: [96], 2: [40], 5: [47], 6: [200]} else [f"cores da Imoen {imoen}"]
        out += [f"pintou quem nao devia: {k or 'protagonista'} {v}" for k, v in t.items() if v]
    elif nome == "pobre":
        avisos = [x.partition(" ")[2] for x in linhas if x.startswith(("janela ", "janela2 "))]  # nomes diferentes: rodar() junta linhas iguais
        out += [] if len(avisos) == 2 and all(x.startswith("true") and "7 partes, 140 de ouro. Faltam 10." in x for x in avisos) else [f"aviso de falta de ouro: {avisos}"]
        cre = q.protagonista(saves[0])
        out += [] if not itens(cre) and not tintas(cre) else [f"levou ou pintou sem ouro: {itens(cre)} {tintas(cre)}"]
    elif nome == "pinta":
        eq = equipe(saves[0])
        lidas = next((list(map(int, x.split()[1:])) for x in linhas if x.startswith("cores ")), [])
        out += [] if lidas == CORES_DA_IMOEN else [f"a janela abriu com as cores {lidas}, esperado {CORES_DA_IMOEN}"]
        t = tintas(eq[1]) if len(eq) > 1 else {}
        quer = {0: [96], 2: [40], 5: [47], 6: [200]}
        out += [] if t == quer else [f"cores da Imoen {t}, esperado {quer}"]
        out += [] if not tintas(eq[0]) else [f"pintou quem nao devia: {tintas(eq[0])}"]
    else:
        antes, depois = (q.protagonista(g) for g in saves)
        for quando, cre, i, t in (("antes", antes, ["JL#PA040", "UVTHC8"], {}), ("depois", depois, ["JL#PA040"], {6: [200]})):
            out += [] if itens(cre) == i else [f"mochila {quando}: {itens(cre)}, esperado {i}"]
            out += [] if tintas(cre) == t else [f"cores {quando}: {tintas(cre)}, esperado {t}"]
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path, nargs="?", default=Path.home() / "Jogos/_fotos-provas/rupert")
    ap.add_argument("--casos", default=",".join(CASOS))
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if set(a.casos.split(",")) - set(CASOS):
        ap.error(f"caso que nao existe: {a.casos}. Existem: {','.join(CASOS)}")
    casos = {n: CASOS[n] for n in a.casos.split(",")}
    if a.so_comparar:
        linhas = {n: [x.split("UVREF ")[1] for x in (a.destino / n / "jogo.log").read_text(errors="replace").splitlines() if "UVREF " in x] for n in casos}
    else:
        linhas = p.rodar(a.copia, a.destino, casos, PASSOS, ganchos={"name 'STORE_BUYSELL'": "uvTick()"})
    ruim = 0
    for n, x in linhas.items():
        falhas = conferir(n, x, a.destino)
        ruim |= bool(falhas)
        print(f"{n}: {'; '.join(falhas) or 'ok'}")
        if falhas:
            print("   ", *(y for y in x if not y.startswith("fase ")), sep="\n    ")
    return ruim


if __name__ == "__main__":
    sys.exit(main())
