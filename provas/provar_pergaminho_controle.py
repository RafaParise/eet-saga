#!/usr/bin/env python3
"""provar_pergaminho_controle.py - por que o pergaminho de ressurreição não foi gasto na provar_morto_na_viagem.py --pergaminho? O controle, numa CÓPIA (P283; univo-core, 01/01/2027)

Uma partida, do mesmo save da chegada ao Vale, com QUATRO pergaminhos no lugar rápido da sacerdote e quatro medidas, cada uma com o alvo morto de novo antes:
  lua-seis     aperto do botão pelo Lua, clique no retrato de um dos seis (UVT3)
  mouse-seis   aperto do botão pelo mouse, clique no mesmo retrato
  mouse-ela    aperto pelo mouse, clique no retrato da convidada
  mouse-corpo  aperto pelo mouse, clique no corpo da convidada
Uso: python3 provar_pergaminho_controle.py COPIA DESTINO [--segunda] [--so-comparar]     ~3 min; DESTINO é o da viagem (tem partida/chegada); a partida fica em DESTINO-controle
Saída 0 = o caminho do jogador vale para a convidada (mouse-ela gasta um e ela vive); 1 = vale para um dos seis e não para ela: defeito do jogo; 2 = sem prova
"""
import argparse
import os
import re
import struct
import sys
from pathlib import Path

import provar_morto_na_viagem as m

ida = m.ida
UM_DOS_SEIS = "clique:1030,553"  # o quinto retrato, o UVT3
BOTAO = "clique:584,557"  # a posição 8 da barra, o botao() da provar_convidado_luta.py
# nome, quem aperta, quem morre e volta, onde se clica
MEDIDAS = (("lua-seis", "lua", m.CONTROLE, UM_DOS_SEIS), ("mouse-seis", "mouse", m.CONTROLE, UM_DOS_SEIS),
           ("mouse-ela", "mouse", m.MORTA, m.CONVIDADA), ("mouse-corpo", "mouse", m.MORTA, m.CORPO))


def lua(onde):
    ev, (x, y) = ida.r.eval_, onde
    ve = ev(f"MoveViewPoint([{x}.{y}],INSTANT)")
    fs = [(1500, ev(f'ActionOverride("{m.LEITOR}",GiveItemCreate("{m.PERGAMINHO}",Myself,{len(MEDIDAS)},0,0))')),
          (1500, ev(f'ActionOverride("{m.LEITOR}",XEquipItem("{m.PERGAMINHO}",Myself,SLOT_MISC0,EQUIP))')),
          (2000, ev(f'ActionOverride("{m.LEITOR}",JumpToPoint([{x + 100}.{y + 90}]))') + " " + " ".join(ev(f'ActionOverride({q},JumpToPoint([{x - 110}.{y + 20}]))') for q in ("Player1", '"UVT0"', '"UVT1"', '"UVT3"')))]
    for n, (_, aperto, quem, _) in enumerate(MEDIDAS, 1):
        aperta = f"if buttonArray:GetButtonEnabled({m.ITEM_RAPIDO}) then {f'buttonArray:OnLButtonPressed({m.ITEM_RAPIDO})' if aperto == 'lua' else ''} else uvLog('ERRO a barra não tem o item rápido na medida {n}') end"
        fs += [(3000, ev(f'Kill("{quem}")')), (6000, ev("SaveGame(1)") + f" uvLog('morto{n}.')"), (6000, ve + f" uvLog('retrato{n}.')"), (22000, ve + " " + aperta + f" uvLog('aperto{n}.')"),
               (7000, ev("SaveGame(1)") + f" uvLog('gravou{n}.')")]
    fs += [(1000, "uvLog('fim')")]
    return ida.r.MOTOR + "uvP = {\n" + "".join(f"  {{{ms}, function() {ida.p.PRONTO}{z} end}},\n" for ms, z in fs) + "}\n"


def passos():
    t = ida.v.ABRE
    for n, (nome, aperto, _, alvo) in enumerate(MEDIDAS, 1):
        t += (f"log:UVREF.morto{n}[.] espera:3 saves:{nome}-antes,1 log:UVREF.retrato{n}[.] {m.RETRATO} log:UVREF.aperto{n}[.] " + (f"{BOTAO} " if aperto == "mouse" else "")
              + f"espera:0.7 {alvo.replace('clique', 'aponta')} espera:0.4 ponteiro:{nome}-mira {alvo} espera:1.5 foto:{nome}-clicou log:UVREF.gravou{n}[.] espera:3 saves:{nome},1 foto:{nome} ")
    return (t + "log:UVREF.fim").split()


def sobram(save):
    """quantas peças do pergaminho a leitora tem: a pilha conta peças, não lugares"""
    g = ida.v.gam_de(save).read_bytes()
    o, n = struct.unpack_from("<II", g, 0x20)
    for q in range(o, o + 352 * n, 352):
        co, ct = struct.unpack_from("<II", g, q + 4)
        b = g[co:co + ct]
        if ida.c.txt(b[0x280:0x2A0]).upper() == m.LEITOR:
            io, k = struct.unpack_from("<II", b, 0x2BC)
            return sum(struct.unpack_from("<H", b, z + 10)[0] for z in range(io, io + 20 * k, 20) if ida.c.txt(b[z:z + 8]).upper() == m.PERGAMINHO)
    return 0


def morto(save, quem):
    """True, False, ou None se ele não está uma vez só no save (a convidada só conta como convidada)"""
    x = [q for q in m.ler(save).get(quem, []) if quem != m.MORTA or q[2] == ida.FAMILIAR]
    return x[0][3] if len(x) == 1 else None


def medida(antes, depois):
    """antes e depois = (peças, morto?): 'valeu', 'não valeu', ou o motivo de não haver medida"""
    if antes[1] is not True or antes[0] < 1:
        return f"sem medida: começa com {antes[0]} pergaminho(s), morto = {antes[1]}"
    if depois == (antes[0] - 1, False):
        return "valeu"
    return "não valeu" if depois == antes else f"estranho: {antes} > {depois}"


def veredito(r):
    """r = {medida: resultado}"""
    if r["mouse-ela"] == "valeu":
        return 0, "o pergaminho lido pelo caminho do jogador levanta a convidada"
    if r["mouse-seis"] == "valeu" and r["mouse-ela"] == "não valeu":
        return 1, "o mesmo gesto levanta um dos seis e não a convidada: defeito do jogo"
    return 2, "SEM PROVA: o controle não valeu, a culpa pode ser da prova; olhar as fotos *-mira.png"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--segunda", action="store_true")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    pasta = a.destino.with_name(a.destino.name + "-controle")
    if not a.so_comparar:
        chegada = ida.v.ultimo(a.destino / "partida/chegada")
        onde = chegada and m.lugar(chegada)
        if not onde or not m.convidados.serve(a.copia):
            print("SEM PROVA: falta em DESTINO o save da chegada com a convidada, ou a cópia não serve")
            return 2
        os.environ["UVABRIU_SO"] = str(m.convidados.compilar())
        ida.p.jogar(argparse.Namespace(copia=a.copia, destino=pasta, base=chegada, equipe=ida.equipe()), lua(onde), passos(), 4)
    log = (pasta / "partida/jogo.log").read_text(encoding="utf-8", errors="replace") if (pasta / "partida/jogo.log").is_file() else ""
    print(*re.findall(r"UVREF (ERRO .*)|(nao veio no log.*)", log), sep="\n")
    r = {}
    for nome, _, quem, _ in MEDIDAS:
        s = [ida.v.ultimo(pasta / "partida" / x) for x in (f"{nome}-antes", nome)]
        r[nome] = medida(*((sobram(x), morto(x, quem)) for x in s)) if all(s) else "sem medida: falta save"
        print(f"{nome}: {r[nome]}")
    saida, texto = veredito(r)
    print(texto)
    return saida


if __name__ == "__main__":
    sys.exit(main())
