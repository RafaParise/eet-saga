#!/usr/bin/env python3
"""provar_pergaminho_controle.py - por que o pergaminho de ressurreição não foi gasto na provar_morto_na_viagem.py --pergaminho? O controle, numa CÓPIA (P283; univo-core, 01/01/2027)

Uma partida, do mesmo save da chegada ao Vale, com QUATRO pergaminhos no lugar rápido da sacerdote e quatro medidas, cada uma com o alvo morto de novo antes:
  forca-seis  a mesma magia (SPPR504) forçada pelo Player1 no UVT3, achado pela vaga (Player5), como na provar_ressuscita_pacotes.py: a magia levanta?
  seis        botão do item (o aperto pelo Lua abre a mira: a seta muda, visto em 01/01), clique no retrato dele
  ela         o mesmo, com clique no retrato da convidada; antes, a seta sobre o do MINSC, convidado vivo (ela-mira-vivo.png): retrato de convidado aceita alvo?
  corpo       o mesmo, com clique no corpo da convidada
Com --equipe, a prova da versão final (componente 2900): só os seis, dentro do Vale, e no lugar das da convidada entra
  magia       a sacerdote lança a SPPR504 pelo LIVRO (o botão das magias, a magia) e clica no retrato dele; a ficha dela sobe ao nível 9, o do 5º círculo, e só essa magia fica memorizada. Como poder nato não servia: feitiço de sacerdote nessa lista não ganha botão (ensaio de 01/01)
  Saída com --equipe: 0 = as três levantam; 1 = gastou e não levantou, ou nem a forçada levanta: defeito; 2 = sem prova
O console do jogo executa a ordem na criatura que está sob o mouse: com ele parado no retrato de um morto da equipe, que não tem área, mover a câmera DERRUBA o jogo (17h29 de 01/01). Por isso o mouse sai dali depois de cada clique, e cada um morre por ordem própria (ActionOverride), não pelo Kill("NOME") solto de 01/01, 17h37, em que nem a magia forçada levantou o UVT3.
Uso: python3 provar_pergaminho_controle.py COPIA DESTINO [--segunda] [--equipe] [--roteiro BCS] [--biblioteca SO] [--so-comparar]     ~3 min; DESTINO é o da viagem (tem partida/chegada); a partida fica em DESTINO-controle
Saída 0 = o caminho do jogador vale para a convidada (pelo retrato ou pelo corpo gasta um e ela vive); 1 = vale para um dos seis e não para ela: defeito do jogo; 2 = sem prova
"""
import argparse
import os
import re
import shutil
import struct
import sys
from pathlib import Path

import provar_levanta_onde as onde_
import provar_morto_na_viagem as m

ida = m.ida
UM_DOS_SEIS = "clique:1030,553"  # o quinto retrato, o UVT3
UM_DOS_SEIS_VAGA = "Player5"
VIVO = "aponta:1235,484"  # o retrato do Minsc, ao lado do dela
LONGE = "aponta:900,260"  # parede, longe de retrato e de criatura
# nome, lê o pergaminho?, quem morre e volta, onde se clica
MEDIDAS = (("forca-seis", False, m.CONTROLE, ""), ("seis", True, m.CONTROLE, UM_DOS_SEIS), ("ela", True, m.MORTA, m.CONVIDADA), ("corpo", True, m.MORTA, m.CORPO))
EQUIPE = (("forca-seis", False, m.CONTROLE, ""), ("magia", "magia", m.CONTROLE, UM_DOS_SEIS), ("seis", True, m.CONTROLE, UM_DOS_SEIS))
MAGIA = "SPPR504"
LIVRO = 6  # o botão das magias na barra da sacerdote (foto de 01/01/2027: máscaras, arma, item, caveira, duas magias rápidas, a lua)
FOTOS = 4  # uma a cada 3 s depois do clique


def com_livro(cre, magia, circulo=5, nivel=9, xp=225000):
    """a ficha da sacerdote no nível 9 (clérigo: 225.000 XP), sabendo a magia e com ela sozinha memorizada: assim é o primeiro botão do livro"""
    b = bytearray(cre)
    ko, kn, io, n, _, _ = struct.unpack_from("<6I", b, 0x2A0)
    nome = magia.encode().ljust(8, b"\0")
    sabe = b[ko:ko + 12 * kn] + nome + struct.pack("<HH", circulo - 1, 0)
    info = [list(struct.unpack_from("<HHHHII", b, io + 16 * k)) for k in range(n)]
    if not any(x[0] == circulo - 1 and x[3] == 0 for x in info):
        info.append([circulo - 1, 0, 0, 0, 0, 0])
    linhas, onde = b"", 0
    for x in info:
        dela = x[0] == circulo - 1 and x[3] == 0
        linhas += struct.pack("<HHHHII", x[0], *([max(v, 1) for v in x[1:3]] if dela else x[1:3]), x[3], onde, int(dela))
        onde += int(dela)
    b[0x234] = nivel
    struct.pack_into("<I", b, 0x18, max(xp, struct.unpack_from("<I", b, 0x18)[0]))
    for campo, dado, quantos in ((0x2A0, sabe, len(sabe) // 12), (0x2A8, linhas, len(info)), (0x2B0, nome + struct.pack("<I", 1), 1)):
        struct.pack_into("<II", b, campo, len(b), quantos)
        b += dado
    return bytes(b)


def com_magia(equipe, destino):
    """cópia da pasta da equipe em que a sacerdote (o 3º criado, UVT2) tem a MAGIA no livro"""
    shutil.rmtree(destino, ignore_errors=True)
    shutil.copytree(equipe, destino)
    arq = ida.v.gam_de(destino)
    b = bytearray(arq.read_bytes())
    o, n = struct.unpack_from("<II", b, 0x20)
    q = [q for q in range(o, o + 352 * n, 352) if struct.unpack_from("<H", b, q + 2)[0] and ida.c.txt(b[q + 0xC0:q + 0xE0])][2]
    co, ct = struct.unpack_from("<II", b, q + 4)
    if b[co + 0x273] != 3:
        raise SystemExit(f"o 3º da equipe não é sacerdote: classe {b[co + 0x273]}")
    nova = com_livro(b[co:co + ct], MAGIA)
    struct.pack_into("<II", b, q + 4, len(b), len(nova))
    arq.write_bytes(bytes(b) + nova)
    return destino


def lua(onde, medidas=MEDIDAS):
    ev, (x, y) = ida.r.eval_, onde
    ve = ev(f"MoveViewPoint([{x}.{y}],INSTANT)")
    fs = [(1500, ev(f'ActionOverride("{m.LEITOR}",GiveItemCreate("{m.PERGAMINHO}",Myself,{len(medidas)},0,0))')),
          (1500, ev(f'ActionOverride("{m.LEITOR}",XEquipItem("{m.PERGAMINHO}",Myself,SLOT_MISC0,EQUIP))')),
          (2000, ev(f'ActionOverride("{m.LEITOR}",JumpToPoint([{x + 100}.{y + 90}]))') + " " + " ".join(ev(f'ActionOverride({q},JumpToPoint([{x - 110}.{y + 20}]))') for q in ("Player1", '"UVT0"', '"UVT1"', '"UVT3"')))]
    for n, (_, le, quem, _) in enumerate(medidas, 1):
        age = (f"if buttonArray:GetButtonEnabled({m.ITEM_RAPIDO}) then buttonArray:OnLButtonPressed({m.ITEM_RAPIDO}) else uvLog('ERRO a barra não tem o item rápido na medida {n}') end" if le is True
               else f"if buttonArray:GetButtonEnabled(0) then buttonArray:OnLButtonPressed(0) else uvLog('ERRO a barra não tem a magia na medida {n}') end" if le
               else ev(f'ActionOverride(Player1,ReallyForceSpellRES("SPPR504",{UM_DOS_SEIS_VAGA}))'))
        fs += [(3000, ev(f'ActionOverride("{quem}",Kill(Myself))')), (4500, ev("SaveGame(1)") + f" uvLog('morto{n}.')"), (3500, ve + f" uvLog('retrato{n}.')"),
               *([(1500, f"if buttonArray:GetButtonEnabled({LIVRO}) then buttonArray:OnLButtonPressed({LIVRO}) else uvLog('ERRO sem o botão das magias na medida {n}') end")] if le == "magia" else []),
               (18000, age + f" uvLog('age{n}.')"),
               (5000, ev("SaveGame(1)") + f" uvLog('gravou{n}.')")]
    fs += [(1000, "uvLog('fim')")]
    return ida.r.MOTOR + "uvP = {\n" + "".join(f"  {{{ms}, function() {ida.p.PRONTO}{z} end}},\n" for ms, z in fs) + "}\n"


def passos(medidas=MEDIDAS):
    t = ida.v.ABRE + LONGE + " "
    for n, (nome, le, _, alvo) in enumerate(medidas, 1):
        t += (f"log:UVREF.morto{n}[.] espera:1.5 saves:{nome}-antes,1 log:UVREF.retrato{n}[.] {m.RETRATO} {LONGE} log:UVREF.age{n}[.] "
              + (f"espera:0.5 {f'{VIVO} ponteiro:ela-mira-vivo ' if nome == 'ela' else ''}{alvo.replace('clique', 'aponta')} ponteiro:{nome}-mira {alvo} espera:0.3 {LONGE} " if le else "")
              + "".join(f"espera:2.5 foto:{nome}-{k} " for k in range(1, FOTOS + 1)) + f"log:UVREF.gravou{n}[.] espera:1.5 saves:{nome},1 ")
    return (t + "log:UVREF.fim").split()


def sobram(save, o_que=True):
    """quantas peças do pergaminho a leitora tem (a pilha conta peças, não lugares), ou quantas vezes a MAGIA está pronta"""
    g = ida.v.gam_de(save).read_bytes()
    o, n = struct.unpack_from("<II", g, 0x20)
    for q in range(o, o + 352 * n, 352):
        co, ct = struct.unpack_from("<II", g, q + 4)
        b = g[co:co + ct]
        if ida.c.txt(b[0x280:0x2A0]).upper() == m.LEITOR:
            if o_que == "magia":
                so, k = struct.unpack_from("<II", b, 0x2B0)
                return sum(struct.unpack_from("<I", b, z + 8)[0] & 1 for z in range(so, so + 12 * k, 12) if ida.c.txt(b[z:z + 8]).upper() == MAGIA)
            io, k = struct.unpack_from("<II", b, 0x2BC)
            return sum(struct.unpack_from("<H", b, z + 10)[0] for z in range(io, io + 20 * k, 20) if ida.c.txt(b[z:z + 8]).upper() == m.PERGAMINHO)
    return 0


def morto(save, quem):
    """True, False, ou None se ele não está uma vez só no save (a convidada só conta como convidada)"""
    x = [q for q in m.ler(save).get(quem, []) if quem != m.MORTA or q[2] == ida.FAMILIAR]
    return x[0][3] if len(x) == 1 else None


def medida(antes, depois, gasta=1):
    """antes e depois = (peças, morto?); gasta = 0 na magia forçada, que não usa pergaminho: 'valeu', 'não valeu', ou o motivo de não haver medida"""
    if antes[1] is not True or antes[0] < 1:
        return f"sem medida: começa com {antes[0]} pergaminho(s), morto = {antes[1]}"
    if depois == (antes[0] - gasta, False):
        return "valeu"
    return "não valeu" if depois == antes else f"estranho: {antes} > {depois}"


def veredito(r):
    """r = {medida: resultado}"""
    if "valeu" in (r["ela"], r["corpo"]):
        return 0, f"o pergaminho lido pelo caminho do jogador levanta a convidada (retrato: {r['ela']}; corpo: {r['corpo']})"
    if r["seis"] == "valeu" and r["ela"] == r["corpo"] == "não valeu":
        return 1, "o mesmo gesto levanta um dos seis e não a convidada: defeito do jogo"
    return 2, "SEM PROVA: o controle não valeu, a culpa pode ser da prova; olhar as fotos *-mira.png e as numeradas"


def veredito_equipe(r):
    """r = {medida: (antes, depois)}, cada um (peças, morto?) ou None"""
    if any(not a or not d or a[1] is not True or a[0] < 1 or d[1] is None for a, d in r.values()):
        return 2, "SEM PROVA: falta save, ou o alvo não começou morto"
    if r["forca-seis"][1][1]:
        return 1, "nem a magia forçada levanta um dos seis no Vale: o defeito do P283 está aqui"
    gastou = {n: d[0] == a[0] - 1 for n, (a, d) in r.items() if n != "forca-seis"}
    ruins = [n for n in gastou if gastou[n] and r[n][1][1]]
    if ruins:
        return 1, f"gastou e não levantou: {', '.join(ruins)}"
    if not all(gastou.values()):
        return 2, f"SEM PROVA: o clique não valeu em {', '.join(n for n in gastou if not gastou[n])}; olhar as fotos *-mira.png"
    return 0, "no Vale, um dos seis se levanta pela magia forçada, pela magia lançada e pelo pergaminho"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--segunda", action="store_true")
    ap.add_argument("--equipe", action="store_true")
    ap.add_argument("--roteiro", type=Path, help="este baldur.bcs no lugar do da cópia durante a partida")
    ap.add_argument("--biblioteca", type=Path, help="esta biblioteca (ex.: a convidados.so de um ramo) no lugar da de mesmo nome que o lançador liga")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    pasta, medidas = a.destino.with_name(a.destino.name + ("-equipe" if a.equipe else "-controle")), EQUIPE if a.equipe else MEDIDAS
    if not a.so_comparar:
        chegada = ida.v.ultimo(a.destino / "partida/chegada")
        onde = chegada and m.lugar(chegada)
        if not onde or not m.convidados.serve(a.copia):
            print("SEM PROVA: falta em DESTINO o save da chegada com a convidada, ou a cópia não serve")
            return 2
        os.environ["UVABRIU_SO"] = str(a.biblioteca.resolve(strict=True) if a.biblioteca else m.convidados.compilar())
        gente = com_magia(ida.equipe(), a.destino.with_name(a.destino.name + "-gente")) if a.equipe else ida.equipe()
        try:
            with onde_.roteiro_trocado(a.copia, (lambda b: a.roteiro.read_bytes()) if a.roteiro else None):
                ida.p.jogar(argparse.Namespace(copia=a.copia, destino=pasta, base=chegada, equipe=gente), lua(onde, medidas), passos(medidas), 4)
        except SystemExit as e:
            print("SEM PROVA: a partida não aconteceu:", e)
            return 2
    log = (pasta / "partida/jogo.log").read_text(encoding="utf-8", errors="replace") if (pasta / "partida/jogo.log").is_file() else ""
    print(*re.findall(r"UVREF (ERRO .*)|(nao veio no log.*)", log), sep="\n")
    r, pares = {}, {}
    for nome, le, quem, _ in medidas:
        s = [ida.v.ultimo(pasta / "partida" / x) for x in (f"{nome}-antes", nome)]
        a_, d_ = pares[nome] = tuple((sobram(x, le or True), morto(x, quem)) if x else None for x in s)
        r[nome] = medida(a_, d_, int(bool(le))) if all(s) else "sem medida: falta save"
        print(f"{nome}: {r[nome]}")
    saida, texto = veredito_equipe(pares) if a.equipe else veredito(r)
    print(texto)
    return saida


if __name__ == "__main__":
    sys.exit(main())
