#!/usr/bin/env python3
"""provar_po_drow.py - o item drow dado ao 7o e ao 8o vira po na saida do Submundo, em partida, numa COPIA _prova-* com o 1650. (parise-linux, 30/12/2026)

Minsc e Dynaheir convidados levam, soltos, todos os itens que o ar2500.bcs troca por po, metade cada um. O protagonista leva um item solto e uma capa dentro de uma bolsa; o Minsc, outra capa numa bolsa.
A equipe entra na AR2500, a area de verdade, e o save diz o que cada um ficou levando. O roteiro da area, na mesma hora, responde se HasItem e PartyHasItem enxergam dentro da bolsa.
Entrar la abre a tela do Capitulo 6: a prova aperta PRONTO.
Uso: ~/.cache/eet-vaga.sh python3 provar_po_drow.py COPIA DESTINO [--trono] [--como-hoje] [--so-comparar]      ~1 min
     --trono: a saida do enclave de Sendai (AR6100) com o po_drow_trono.tph; a marca oh_drow_items_safe comeca em 1, como la dentro. So julga os convidados: a troca da equipe e do baldur25.bcs
     --como-hoje: sem o po_drow_convidados.tph, para ver o defeito (sai 1)
Saida 0 = os convidados ficam so com po, um por item; 1 = diferente; 2 = sem prova
"""
import argparse
import os
import re
import struct
import sys
import tempfile
import zlib
from collections import Counter
from pathlib import Path

import roteiro_consertado as rc

AQUI = Path(__file__).resolve().parent
CHEGA, PO, SOLTO, NABOLSA = "AR2500", "DWDUST", "DWSW1H01", "MISC9W"
DOIS = {"MINSC": ("MINSC4", (1010, 730)), "DYNAHEIR": ("DYNAHE4", (1230, 560))}
BOLSA = {"Player1": ("UVBOLS1", NABOLSA), "MINSC": ("UVBOLS2", "DWCLCK01")}
PERGUNTAS = {"uvqb1": f'HasItem("{NABOLSA}",Player1)', "uvqb2": f'PartyHasItem("{NABOLSA}")', "uvqb3": f'HasItem("{SOLTO}",Player1)', "uvqb4": 'HasItem("DWCLCK01","MINSC")'}
ANDA = "if worldScreen:CheckIfPaused() then uvLog('estava pausado') worldScreen:TogglePauseGame(true) end"  # a tela do capitulo deixa o jogo em pausa, com a troca do po pela metade
TRONO, SEGURO = "AR6100", "oh_drow_items_safe"
PASSOS_TRONO = "log:UVREF.salvou1[.] espera:2 foto:antes saves:antes,1 log:UVREF.salvou2[.] espera:2 foto:depois saves:depois,2 log:UVREF.fim"
PASSOS = "log:UVREF.salvou1[.] espera:2 foto:antes saves:antes,1 log:UVREF.vai[.] espera:14 foto:capitulo clique:501,657 log:UVREF.salvou2[.] espera:2 foto:depois saves:depois,2 log:UVREF.fim"


def itens_do_po(texto):
    return sorted({x.upper() for x in re.findall(r'(?i)TakeItemReplace\("DWDUST","([^"]+)",Player1\)', texto)})


def reparte(itens):
    """a capa da bolsa do Minsc vai solta com a Dynaheir: assim a pergunta sobre a bolsa dele nao se confunde"""
    minsc = [i for i in itens if i != BOLSA["MINSC"][1]][:len(itens) // 2]
    return {"MINSC": minsc, "DYNAHEIR": [i for i in itens if i not in minsc]}


def pergunta(var, gatilho):
    return f'IF\n  Global("DROWITEMCHECKDONE","GLOBAL",0)\n  !Global("{var}","GLOBAL",1)\n  {gatilho}\nTHEN\n  RESPONSE #100\n    SetGlobal("{var}","GLOBAL",1)\n    Continue()\nEND\n\n'


def cena(E, itens, trono=False):
    de = reparte(itens)
    em = lambda q, a: E(f"ActionOverride({q if q.startswith('Player') else chr(34) + q + chr(34)},{a})")  # noqa: E731
    da = lambda q, i: em(q, f'CreateItem("{i}",1,0,0)')  # noqa: E731  nao GiveItemCreate: dado assim a um convidado, o protagonista ficava com uma copia (30/12, 05h43 e 05h46)
    cria = " ".join(E(f'ActionOverride(Player1,CreateCreature("{f}",[{x}.{y}],0))') for f, (x, y) in DOIS.values())
    vira = " ".join(em(q, a) for q in DOIS for a in ("SetNumTimesTalkedTo(1)", "MakeGlobalOverride()", "ChangeEnemyAlly(Myself,FAMILIAR)", "AddFamiliar()", *(f'ChangeAIScript("",{n})' for n in ("OVERRIDE", "CLASS", "RACE", "GENERAL", "DEFAULT"))))
    return [(800, "uvLog('comeca')"), (300, E('ActionOverride("imoen2",DestroySelf())') + " " + E('SetGlobal("TalkedToGorion","GLOBAL",1)') + (" " + E(f'SetGlobal("{SEGURO}","GLOBAL",1)') if trono else "")), (2500, cria), (1500, vira),
            (1200, " ".join(em(q, "DestroyAllEquipment()") for q in DOIS)),
            *((900, " ".join(da(q, i) for i in lista[k:k + 4])) for q, lista in de.items() for k in range(0, len(lista), 4)),
            (900, " ".join(da(q, b) for q, (b, _) in BOLSA.items()) + " " + da("Player1", SOLTO)), (3000, "uvLog('deu')"), (3000, E("SaveGame(1)")), (4500, "uvLog('salvou1.')"),
            (9000, f"uvLog('vai.') game:SelectAll() uvC:MoveToArea('{TRONO if trono else CHEGA}')"), (3000, ANDA), (6000, "uvLog('andou')"), (1500, E("SaveGame(1)")), (4500, "uvLog('salvou2.')"), (400, "uvLog('fim')")]


def lojas(save):
    """{bolsa: itens dentro}, do que o save guardou; bolsa nunca aberta nao esta la e continua como nasceu"""
    b, k, out = next(x for x in save.iterdir() if x.name.lower() == "baldur.sav").read_bytes(), 8, {}
    while k < len(b):
        t, = struct.unpack_from("<I", b, k)
        nome = b[k + 4:k + 4 + t].split(b"\0")[0].decode("latin1").upper()
        _, c = struct.unpack_from("<II", b, k + 4 + t)
        k += 12 + t
        if nome.startswith("UVBOLS"):
            s = zlib.decompress(b[k:k + c])
            o, n = struct.unpack_from("<II", s, 0x34)
            out[nome[:-4]] = [s[o + 28 * i:o + 28 * i + 8].split(b"\0")[0].decode("latin1").upper() for i in range(n) if struct.unpack_from("<I", s, o + 28 * i + 20)[0]]  # estoque 0 = saiu, a linha fica
        k += c
    return out


def julgar(itens, a, d, bolsas, trono=False):
    """([linhas], saida). a e d: o save de antes e o de depois, como o provar_familiar.ler os da"""
    chega = TRONO if trono else CHEGA
    de, fora = reparte(itens), lambda s, q: next((x for n, x in s["fora"].items() if n.upper() == q), None)
    for q, lista in de.items():
        x, y = fora(a, q), fora(d, q)
        if not x or not y or x["ea"] != 3 or y["ea"] != 3:
            return [f"SEM PROVA: {q} nao esta como convidado nos dois saves"], 2
        falta = Counter(lista) - Counter(x["itens"])
        if falta:
            return [f"SEM PROVA: {q} nao recebeu {dict(falta)}: levava {x['itens']}"], 2
        if y["area"] != chega:
            return [f"SEM PROVA: {q} ficou em {y['area']}"], 2
    p, q1 = a["equipe"]["Player1"]["itens"], d["equipe"]["Player1"]
    if q1["area"] != chega or SOLTO not in p or any(b not in x for x, b in ((p, BOLSA["Player1"][0]), (fora(a, "MINSC")["itens"], BOLSA["MINSC"][0]))):
        return [f"SEM PROVA: o protagonista esta em {q1['area']}, com {p}"], 2
    alheio = [i for i in p if i in itens and i != SOLTO]
    if alheio:
        return [f"SEM PROVA: o protagonista ja levava item que era dos convidados: {alheio}"], 2
    g, ruim, out = d["globais"], [], []
    if trono and (a["globais"].get(SEGURO) != 1 or g.get(SEGURO)):
        return [f"SEM PROVA: a marca {SEGURO} devia ir de 1 a 0 na saida do enclave: {a['globais'].get(SEGURO)} e {g.get(SEGURO)}"], 2
    if not trono and SOLTO in q1["itens"] and PO not in q1["itens"]:  # a marca DROWITEMCHECKDONE nao serve: no ar2500.bcs o bloco antes dela nao tem Continue() e ela nunca vira 1
        return ["SEM PROVA: o roteiro da area nao passou pela troca do po"], 2
    if not trono and (SOLTO in q1["itens"] or q1["itens"].count(PO) != 1):
        ruim.append(f"o protagonista devia trocar o item solto por 1 po: {q1['itens']}")
    for q, lista in de.items():
        tem = fora(d, q)["itens"]
        sobra = [i for i in tem if i in itens]
        out.append(f"{q}: levou {len(lista)} itens drow, ficou com {len(sobra)} e {tem.count(PO)} po")
        if sobra or tem.count(PO) != len(lista):
            ruim.append(f"{q}: devia ficar com 0 itens e {len(lista)} po; ainda leva {sobra}")
    if trono:
        return out + ["DIFERENTE: " + x for x in ruim], int(bool(ruim))
    le = {k: bool(g.get(k)) for k in PERGUNTAS}
    if not le["uvqb3"] or not le["uvqb2"]:
        out.append(f"SEM MEDIDA da bolsa: os controles deviam dizer sim: {le}")
    else:
        out.append("dentro da bolsa: " + ", ".join(f"{PERGUNTAS[k]} diz {'SIM' if v else 'NAO'}" for k, v in le.items() if k != "uvqb3"))
    out.append(f"bolsas gravadas no save depois: {bolsas or 'nenhuma (nunca abertas: seguem como nasceram)'}")
    return out + ["DIFERENTE: " + x for x in ruim], int(bool(ruim))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--trono", action="store_true")
    ap.add_argument("--como-hoje", action="store_true")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia, a.destino = a.copia.resolve(), a.destino.resolve()
    if not a.copia.name.startswith("_prova"):
        sys.exit("so em copia _prova-*")
    import provar_talentos_dados as d
    import convidados
    import provar_familiar as pf
    from chave_jogo import K
    from provar_bolsa import loja_com
    from sondar_arma_de_longe import partida
    guarda = a.destino / "itens.txt"
    if not a.so_comparar:
        if not convidados.serve(a.copia):
            print("SEM PROVA: a biblioteca dos convidados nao conhece o executavel desta copia")
            return 2
        a.destino.mkdir(parents=True, exist_ok=True)
        os.environ["UVABRIU_SO"] = str(convidados.compilar())
        with tempfile.TemporaryDirectory(dir=Path.home() / ".cache") as t:
            nada = Path(t) / "nada.tph"
            nomes = ["ar6100", "ar4500", "baldur25"] if a.trono else ["ar2500"]
            nada.write_text("".join(f"COPY_EXISTING ~{n}.bcs~ ~override~\n" for n in nomes))
            saiu = rc.consertar(a.copia, nada if a.como_hoje else AQUI / ("po_drow_trono.tph" if a.trono else "po_drow_convidados.tph"), nomes, juntos=("pdialog.2da",))
        texto, itens = saiu[nomes[0]][1], itens_do_po(saiu[nomes[-1]][1])
        guarda.write_text("\n".join(itens))
        k = K(a.copia)
        arq = {f"{nomes[0]}.bcs": d.compilar(a.copia, lambda: "".join(pergunta(*x) for x in PERGUNTAS.items() if not a.trono) + texto)}
        modelo = next(x for x in (a.copia / "override").iterdir() if x.name.lower() == "bag04.sto").read_bytes()
        for b, dentro in BOLSA.values():
            arq |= {f"{b}.itm": k.pega("BAG04", 0x3ED), f"{b}.sto": loja_com(modelo, [dentro])}
        partida(d, a.copia, a.destino, "po", arq, cena(d.E, itens, a.trono), PASSOS_TRONO if a.trono else PASSOS)
    s = [d.v.ultimo(a.destino / "po" / n) for n in ("antes", "depois")]
    if not all(s):
        print("SEM PROVA: a partida nao gravou os dois saves")
        return 2
    linhas, saida = julgar(guarda.read_text().split(), *map(pf.ler, s), lojas(s[1]), a.trono)
    print(*linhas, sep="\n")
    return saida


if __name__ == "__main__":
    sys.exit(main())
