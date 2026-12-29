#!/usr/bin/env python3
"""sondar_perto_ao_sair.py - P341 (EET, recado 0338): quem SAI da equipe com a arma de arremesso na mao, e depois volta. Em partida, numa COPIA _prova-*. (parise-linux, 29/12/2026)

O bloco do ataque a mais so alcanca Player1 a Player6: ao sair, a pessoa leva o UVPERTO consigo e ninguem mais o tira. Tres pessoas entram, saem, trocam de modo la fora, voltam e trocam de novo; outras tres, com as mesmas
armas e as mesmas trocas, nunca entram: sao a medida de "como e hoje". O proprio jogo diz se cada uma esta na equipe e se a arma esta no arremesso; sem isso a leitura nao vale.
Certo na equipe: 1 ataque de perto, 2 de longe, 1 com outra arma. Certo fora: nunca MENOS que isso (de perto, 1 ou 2: o bloco nao alcanca quem esta fora).
Uso: ~/.cache/eet-vaga.sh python3 sondar_perto_ao_sair.py COPIA DESTINO [--instalado | --vence] [--so-comparar]      ~1 min
Saida 0 = tudo certo; 1 = diferente; 2 = falta medida
"""
import argparse
import re
import struct
import sys
from pathlib import Path

import medir_arma_vigiada as g
import medir_arremesso_de_perto as mp
import medir_ataques_arco as m
import sondar_ataque_de_perto as s
from provar_chamados import fases as cena_de
from sondar_arma_de_longe import partida

PERTO, LONGE, OUTRA = 1, 0, "outra arma"  # a habilidade 1 da UVDAGG2 e o golpe de mao, a 0 o arremesso
ETAPAS = ("na equipe", "saiu", "trocou fora", "trocou de volta fora", "voltou", "trocou na equipe")
DENTRO = (True, False, False, False, True, True)
# (nome, habilidade em cada etapa). Ao sair e ao voltar ninguem troca: a etapa repete a anterior
CASOS = (("sai de perto", (PERTO, PERTO, LONGE, PERTO, PERTO, LONGE)), ("sai de longe", (LONGE, LONGE, PERTO, LONGE, LONGE, PERTO)), ("sai de perto, outra arma", (PERTO, PERTO, OUTRA, PERTO, PERTO, OUTRA)))
ENTRAM = len(CASOS)
N = 2 * ENTRAM
CERTO = {PERTO: 1, LONGE: 2, OUTRA: 1}
LIDAS = (64, 20, 44, 20, 20, 20)  # vezes 250 ms: a primeira pega uma renovacao (12 s); "saiu" mais "trocou fora" passam dos 14 s em que o UVPERTO de --vence acaba sozinho
ASSENTA = 2.5  # segundos que a ficha pode levar, na equipe; mais que isso e piscada na renovacao
QUEM = [f'"uvza{i:02}"' for i in range(N)]
VARS = [f"UVN{x}{i:02}" for x in "AML" for i in range(N)]  # ataques, modo (1 longe, 2 perto), lugar (1 equipe, 2 fora)


def sim_nao(var, pergunta):
    return "".join(f'IF\n  !Global("{var}","GLOBAL",{n})\n  {nao}{pergunta}\nTHEN\n  RESPONSE #100\n    SetGlobal("{var}","GLOBAL",{n})\n    Continue()\nEND\n' for n, nao in ((1, ""), (2, "!")))


def global_(instalado=False):
    nosso = "" if instalado else "".join(s.bloco(f"Player{i + 1}", f"UVNB{i:02}") for i in range(6))
    return nosso + "".join(s.le_ataques(q, f"UVNA{i:02}") + sim_nao(f"UVNM{i:02}", f"IsWeaponRanged({q})") + sim_nao(f"UVNL{i:02}", f"InParty({q})") for i, q in enumerate(QUEM))


def vence(magia, some=14, estado=12):
    """o UVPERTO que acaba sozinho: o estado vence antes, o bloco lanca de novo (e o proprio feitico tira o velho), e quem saiu da equipe volta ao normal em ate `some` segundos"""
    out = s.feiticos(magia)
    b = bytearray(out["uvperto.spl"])
    for z, dura in ((len(b) - 96, some), (len(b) - 48, estado)):
        b[z + 0xC] = 0
        struct.pack_into("<I", b, z + 0xE, dura)
    return out | {"uvperto.spl": bytes(b)}


def fases(E, cria):
    le = lambda k: (s.PASSO, f"uvLog('le {k} '" + "".join(f"..Infinity_GetScriptVarInt('{x}')..' '" for x in VARS) + ")")  # noqa: E731
    lidas = lambda e: [*(le(100 * e + k) for k in range(LIDAS[e])), (300, f"uvLog('etapa{e}.')")]  # noqa: E731
    muda = lambda e: [(300, " ".join(E(f"ActionOverride({q},SelectWeaponAbility({'SLOT_WEAPON1,0' if h == OUTRA else f'SLOT_WEAPON0,{h}'}))") for q, h in ((q, CASOS[i % ENTRAM][1][e]) for i, q in enumerate(QUEM))))]  # noqa: E731
    entra = [(700, " ".join(E(f"ActionOverride({q},{x})") for x in ("SetNumTimesTalkedTo(1)", "JoinParty()"))) for q in QUEM[:ENTRAM]]
    sai = [(700, " ".join(E(f"ActionOverride({q},{x})") for x in ("LeaveParty()", 'SetDialog("")'))) for q in QUEM[:ENTRAM]]  # sem dialogo: a conversa de despedida que o jogo abre sozinho congela as ordens de todos (29/12, 17h42)
    *antes, fim = cena_de(E, cria, [])
    return [*antes, *entra, (3000, "uvLog('entraram')"), *muda(0), *lidas(0), *sai, *lidas(1), *muda(2), *lidas(2), *muda(3), *lidas(3), *entra, *lidas(4), *muda(5), *lidas(5), fim]


PASSOS = "log:UVREF.entraram " + " ".join(f"log:UVREF.etapa{e}[.]" + (" foto:saiu" if e == 1 else " foto:voltou" if e == 4 else "") for e in range(len(ETAPAS))) + " log:UVREF.fim"


def leituras(linhas):
    """{numero da leitura: [(ataques, de longe?, na equipe?) por pessoa]}"""
    out = {}
    for x in linhas:
        if z := re.match(r"le (\d+) ([\d. ]+)$", x):
            v = [int(float(y)) for y in z[2].split()]
            if len(v) == 3 * N:
                out[int(z[1])] = [(m.ATAQUES.get(v[i] - 50) if v[i] else None, {1: True, 2: False}.get(v[N + i]), {1: True, 2: False}.get(v[2 * N + i])) for i in range(N)]
    return out


def ficou(por, e, i):
    """(como a pessoa ficou no fim da etapa, segundos ate ficar assim)"""
    v = [por[100 * e + k][i] for k in range(LIDAS[e]) if 100 * e + k in por]
    if len(v) < LIDAS[e] or None in v[-1]:
        return None, None
    k = LIDAS[e]
    while k and v[k - 1] == v[-1]:
        k -= 1
    return v[-1], round(k * s.PASSO / 1000, 2)


def julgar(por):
    out, falta, erro = [], 0, 0
    for i in range(N):
        nome, modos = CASOS[i % ENTRAM]
        out.append(f"{'' if i < ENTRAM else 'NUNCA ENTROU: '}{nome}")
        for e, modo in enumerate(modos):
            fim, seg = ficou(por, e, i)
            dentro = DENTRO[e] and i < ENTRAM
            if fim is None or fim[1:] != (modo == LONGE, dentro):
                falta += 1
                out.append(f"  SEM MEDIDA {ETAPAS[e]}: {'nao leu' if fim is None else f'o jogo diz de longe={fim[1]}, na equipe={fim[2]}'}")
                continue
            certos = {CERTO[modo]} | ({2} if modo == PERTO and not dentro else set())
            ruim = fim[0] not in certos or dentro and seg > ASSENTA
            erro += ruim
            out.append(f"  {'DIFERENTE ' if ruim else 'certo     '} {ETAPAS[e]}, {'de perto' if modo == PERTO else 'de longe' if modo == LONGE else modo}: {fim[0]} ataques (certo {' ou '.join(map(str, sorted(certos)))}), em {seg} s")
    return out, falta, erro


def pessoas(d, l):
    arq, cria, molde = {}, [], d.mm.alvo(l, "a")
    ficha = {**d.FICHA, 0x234: 1, 0x235: 0, 0x236: 0, 0x238: 16, 0x239: 0, 0x23C: 10, 0x271: 1, 0x272: 1, 0x273: 2, 0x275: 1}
    for i in range(N):
        f = bytearray(g.com_pilha(d.pt.bicho(molde, f"uvza{i:02}", [(233, 1, p) for p in mp.PONTOS], ficha=ficha, itens=[(d.pt.ARMA1, "UVARR1"), (d.pt.ARMA2, "HAMM01")]), "UVARR1", 40))
        struct.pack_into("<II", f, 8, *[g.NOMES[i]] * 2)
        arq[f"uvza{i:02}.cre"] = bytes(f)
        cria.append((f"uvza{i:02}", m.LUGARES[i]))
    return arq, cria


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--instalado", action="store_true", help="a copia ja tem o 2330 da EET: nada dele e trocado")
    ap.add_argument("--vence", action="store_true", help="o conserto: UVPERTO de 14 s, renovado a cada 12 s")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia, a.destino = a.copia.resolve(), a.destino.resolve()
    if not a.copia.name.startswith("_prova"):
        sys.exit("so em copia _prova-*")
    if not a.so_comparar:
        import provar_talentos_dados as d
        a.destino.mkdir(parents=True, exist_ok=True)
        l = d.mm.gm.Leitor(a.copia)
        arq, cria = pessoas(d, l)
        arma = l.ler(s.ARMAS["UVARR1"].lower(), "itm")
        if a.instalado:
            if not all((a.copia / "override" / z).is_file() for z in ("uvperto.spl", "uvlonge.spl")):
                sys.exit("a copia nao tem o componente 2330 (uvperto.spl, uvlonge.spl)")
            arq["uvarr1.itm"] = arma
        else:
            arq |= {"uvarr1.itm": s.com_marca(arma)} | (vence if a.vence else s.feiticos)(d.pr.magia)
        arq["baldur.bcs"] = s.junta(d.compilar(a.copia, lambda: global_(a.instalado)), l.ler("baldur", "bcs"))
        partida(d, a.copia, a.destino, "sai", arq, fases(d.E, cria), PASSOS)
    linhas = (a.destino / "sai/linhas.txt").read_text(encoding="utf-8").splitlines()
    print(*(f"   {y}" for y in linhas if y.startswith(("ERRO", "nao"))), sep="\n")
    out, falta, erro = julgar(leituras(linhas))
    print(*out, sep="\n")
    return 2 if falta else 1 if erro else 0


if __name__ == "__main__":
    sys.exit(main())
