#!/usr/bin/env python3
"""sondar_perto_no_grupo.py - P341 (EET): os casos que o sondar_ataque_de_perto.py nao viu: Player2 a Player6, duas armas na mao, e gravar e carregar no meio. PROTOTIPO em partida, numa COPIA _prova-*. (parise-linux, 29/12/2026)

O mesmo bloco, a mesma marca e os mesmos feiticos do sondar_ataque_de_perto.py. Cinco pessoas entram na equipe; outras duas, com as mesmas armas, ficam FORA do bloco: sao a medida de "como e hoje".
  junta    lutam 48 s no primeiro modo (golpes contados), trocam de modo lutando, e a partida e gravada ali, no meio da luta
  recarga  OUTRA partida, aberta desse save: a ficha e lida assim que o mapa abre, antes de qualquer troca; lutam 48 s, e trocam de volta
Uso: ~/.cache/eet-vaga.sh python3 sondar_perto_no_grupo.py COPIA DESTINO [--instalado] [--so junta|recarga] [--so-comparar]      ~2 min cada partida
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
from provar_chamados import fases as cena_de, salva

ADAGA = "DAGG02"  # +1: a comum QUEBRA no meio da luta (crise do ferro do BG1) e a mao esquerda para de bater (29/12, 16h59)
ESCUDO = 2  # lugar da mao esquerda na ficha
FORA = "como fora do bloco"
# (o que e, na mao direita, na esquerda, habilidades nos tres momentos, ataques certos nos tres momentos; None = so medir). Os cinco primeiros viram Player2 a Player6
CASOS = (("duas adagas +1", ADAGA, ADAGA, (0, 0, 0), (2, 2, 2)), ("arremesso +2 e adaga na esquerda", "UVARR1", ADAGA, (1, 0, 1), (2, FORA, 2)), ("adaga e arremesso +2 na esquerda", ADAGA, "UVARR1", (0, 0, 0), (2, 2, 2)),
         ("arremesso +2 sozinho", "UVARR1", "", (0, 1, 0), (2, 1, 2)), ("a que volta, sozinha", "UVARR2", "", (1, 0, 1), (1, 2, 1)),
         ("FORA: arremesso +2 e adaga na esquerda", "UVARR1", ADAGA, (1, 0, 1), (None,) * 3), ("FORA: adaga e arremesso +2 na esquerda", ADAGA, "UVARR1", (0, 0, 0), (None,) * 3))
N, ENTRAM, HEROI = len(CASOS), 5, (1, 0, 1)
IGUAL_A = {1: 5}  # quem se compara com quem ficou fora
QUEM = [f"Player{i + 2}" if i < ENTRAM else f'"uvza{i:02}"' for i in range(N)] + ["Player1"]
ATAQUES, DISPAROS = [f"UVNA{i:02}" for i in range(N + 1)], [f"UVNB{i:02}" for i in range(N + 1)]
IDA, ABRIU, VOLTA, LIDAS = 100, 200, 300, 24
SAVES = " ".join(f"log:UVREF.espera{k}[.]" for k in range(m.LUTA))
PASSOS = {"junta": f"log:UVREF.entraram foto:entraram log:UVREF.salvo1[.] saves:s1,0 {SAVES} log:UVREF.salvo2[.] saves:s2,0 log:UVREF.salvo3[.] saves:s3,0 log:UVREF.fim",
          "recarga": f"log:UVREF.aberta foto:aberta log:UVREF.salvo1[.] saves:s1,0 {SAVES} log:UVREF.salvo2[.] saves:s2,0 log:UVREF.fim"}


def global_(instalado=False):
    return "".join((s.bloco(q, b) if q.startswith("Player") and not instalado else "") + s.le_ataques(q, a) for q, a, b in zip(QUEM, ATAQUES, DISPAROS))


def pecas(E):
    junto = lambda xs: [(100, " ".join(E(x) for x in xs[i:i + 12])) for i in range(0, len(xs), 12)]  # noqa: E731
    le = lambda k: (s.PASSO, f"uvLog('le {k} '" + "".join(f"..Infinity_GetScriptVarInt('{x}')..' '" for x in ATAQUES + DISPAROS) + ")")  # noqa: E731
    muda = lambda k: junto([f"ActionOverride({q},SelectWeaponAbility(SLOT_WEAPON0,{h[k]}))" for q, h in zip(QUEM, [c[3] for c in CASOS] + [HEROI])])  # noqa: E731
    luta = junto([f'ActionOverride({q},Attack("uvzc{i:02}"))' for i, q in enumerate(QUEM[:N])])
    guarda = lambda k: [(z, x or E("SaveGame(1)")) for z, x in salva(k)]  # noqa: E731
    conta = [*guarda(1), *((16000, f"uvLog('espera{k}.')") for k in range(m.LUTA)), *guarda(2)]
    return junto, le, muda, luta, guarda, conta


def fases_junta(E, cria):
    junto, le, muda, luta, guarda, conta = pecas(E)
    *antes, fim = cena_de(E, cria, [])
    entra = [(700, " ".join(E(f'ActionOverride("uvza{i:02}",{x})') for x in ("SetNumTimesTalkedTo(1)", "JoinParty()"))) for i in range(ENTRAM)]
    return [*antes, *entra, (3000, "uvLog('entraram')"), (1500, E('GiveItemCreate("UVARR1",Player1,40,0,0)')), (3000, E('ActionOverride(Player1,XEquipItem("UVARR1",Myself,SLOT_WEAPON0,EQUIP))')),
            *muda(0), (4000, "uvLog('armados')"), le(0), *luta, (7000, "uvLog('lutam')"), *conta, le(1), *muda(1), *luta, *(le(IDA + k) for k in range(LIDAS)), *guarda(3), fim]


def fases_recarga(E):
    _, le, muda, luta, _, conta = pecas(E)
    return [(100, "uvLog('aberta')"), *(le(ABRIU + k) for k in range(LIDAS)), *luta, (7000, "uvLog('lutam')"), *conta, le(1), *muda(2), *luta, *(le(VOLTA + k) for k in range(LIDAS)), (400, "uvLog('fim')")]


def saves(d, pasta):
    """[(hora do jogo, pasta)] em ordem: cada gravacao rapida ganha numero novo (16h56: a primeira da lista era a velha, de antes da troca)"""
    return sorted((struct.unpack_from("<I", d.v.gam_de(z).read_bytes(), 8)[0], z) for z in pasta.glob("000000001-*"))


def leituras(linhas):
    """{numero da leitura: (ataques por pessoa, disparos por pessoa)}"""
    out = {}
    for x in linhas:
        if z := re.match(r"le (\d+) ([\d. ]+)$", x):
            v = [int(float(y)) for y in z[2].split()]
            if len(v) == 2 * (N + 1):
                out[int(z[1])] = [m.ATAQUES.get(y - 50) if y else None for y in v[:N + 1]], v[N + 1:]
    return out


def ficou(por, de, i):
    """(numero em que a ficha ficou, segundos ate ficar, o que se viu)"""
    v = [por[de + k][0][i] for k in range(LIDAS) if de + k in por]
    if len(v) < LIDAS or v[-1] is None:
        return None, None, []
    k = LIDAS
    while k and v[k - 1] == v[-1]:
        k -= 1
    return v[-1], round(k * s.PASSO / 1000, 2), sorted({x for x in v if x is not None})


def julgar(junta, recarga, golpes):
    """golpes = [por pessoa no primeiro modo, por pessoa depois de carregar] (golpes por rodada). Devolve (linhas, faltas, erros)"""
    out, falta, erro, visto = [], 0, 0, {}
    for i in range(N + 1):
        ini = junta.get(1, ([None] * (N + 1),))[0][i]
        visto[i] = [(ini, 0.0, [ini]), ficou(junta, IDA, i), ficou(recarga, ABRIU, i), ficou(recarga, VOLTA, i)]
    for i in range(N + 1):
        a, b, c, d = visto[i]
        nome, certo = (f"{QUEM[i]} {CASOS[i][0]}", list(CASOS[i][4])) if i < N else ("Player1 arremesso +2", [a[0], None if a[0] is None else a[0] + 1, a[0]])
        if i in IGUAL_A:
            certo[1] = visto[IGUAL_A[i]][1][0]
        medidas = [x[0] for x in (a, b, c, d)]
        quer = [certo[0], certo[1], certo[1], certo[2]]
        bate = [None if i >= N else golpes[k][i] for k in (0, 1)]
        sem = None in medidas or i < N and None in bate
        ruim = not sem and quer[0] is not None and (medidas != quer or i < N and any(abs(r - q) > q * mp.FOLGA for r, q in zip(bate, (quer[0], quer[1]))))
        falta, erro = falta + sem, erro + ruim
        tiros = [t.get(k, (0, [None] * (N + 1)))[1][i] for t, k in ((junta, 1), (junta, IDA + LIDAS - 1), (recarga, ABRIU + LIDAS - 1), (recarga, VOLTA + LIDAS - 1))]
        out.append(f"{'SEM MEDIDA' if sem else 'DIFERENTE ' if ruim else 'so medido ' if quer[0] is None else 'certo     '} {nome}: ficha {medidas} (certo {quer}), golpes por rodada {bate}; trocou em {b[1]} s, ao abrir o save {c[1]} s (viu {c[2]}), de volta em {d[1]} s; disparos {tiros}")
    return out, falta, erro


def pessoas(d, l):
    arq, cria, molde = {}, [], d.mm.alvo(l, "a")
    ficha = {**d.FICHA, 0x234: 1, 0x235: 0, 0x236: 0, 0x238: 16, 0x239: 0, 0x23C: 10, 0x271: 1, 0x272: 1, 0x273: 2, 0x275: 1}
    for i, (_, direita, esquerda, _, _) in enumerate(CASOS):
        x, y = m.LUGARES[i]
        f = d.pt.bicho(molde, f"uvza{i:02}", [(233, 1, p) for p in mp.PONTOS], ficha=ficha, itens=[(d.pt.ARMA1, direita), *([(ESCUDO, esquerda)] if esquerda else [])])
        for arma in {direita, esquerda} & {"UVARR1"}:
            f = g.com_pilha(f, arma, 40)
        f = bytearray(f)
        struct.pack_into("<II", f, 8, *[g.NOMES[i]] * 2)
        arq |= {f"uvza{i:02}.cre": bytes(f), f"uvzc{i:02}.cre": d.pt.bicho(molde, f"uvzc{i:02}", d.pt.IMORTAL)}
        cria += [(f"uvza{i:02}", (x, y)), (f"uvzc{i:02}", (x, y + 45))]
    return arq, cria


def jogar(d, copia, destino, extra, so=None, instalado=False):
    l = d.mm.gm.Leitor(copia)
    arq, cria = pessoas(d, l)
    if instalado:  # a arma, os feiticos e o roteiro da propria copia; so entra quem le a ficha
        if not all((copia / "override" / z).is_file() for z in ("uvperto.spl", "uvlonge.spl")):
            sys.exit("a copia nao tem o componente 2330 (uvperto.spl, uvlonge.spl)")
        arq |= {f"{n.lower()}.itm": l.ler(de.lower(), "itm") for n, de in s.ARMAS.items()}
    else:
        arq |= {f"{n.lower()}.itm": s.com_marca(l.ler(de.lower(), "itm")) for n, de in s.ARMAS.items()} | s.feiticos(d.pr.magia)
    arq["baldur.bcs"] = s.junta(d.compilar(copia, lambda: global_(instalado)), l.ler("baldur", "bcs"))
    over, base = copia / "override", destino / "base"
    s.partida.__globals__["t"].por_base(d, base)
    existe = {z.name.lower(): z for z in over.iterdir()}
    antes = {existe.get(n, over / n): existe[n].read_bytes() if n in existe else None for n in arq}
    try:
        for n, z in arq.items():
            existe.get(n, over / n).write_bytes(z)
        for nome, cena in (("junta", fases_junta(d.E, cria)), ("recarga", fases_recarga(d.E))):
            if nome == "recarga":
                achou = saves(d, destino / "junta/s3")
                if not achou:
                    print("sem o save do meio da luta: a recarga nao foi feita")
                    break
                base = achou[-1][1]
            if so not in (None, nome):
                continue
            linhas = d.p.rodar(copia, destino, {nome: cena}, {nome: PASSOS[nome]}, base=base, juntos=1, extra=extra)[nome]
            (destino / nome / "linhas.txt").write_text("\n".join(linhas), encoding="utf-8")
    finally:
        for z, b in antes.items():
            z.write_bytes(b) if b is not None else z.unlink(missing_ok=True)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so", choices=("junta", "recarga"), help="repetir uma partida so; a recarga parte do save que a junta deixou")
    ap.add_argument("--instalado", action="store_true", help="a copia ja tem o 2330 da EET: nada dele e trocado (os disparos nao se contam)")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia, a.destino = a.copia.resolve(), a.destino.resolve()
    if not a.copia.name.startswith("_prova"):
        sys.exit("so em copia _prova-*")
    import medir_regras_combate as mc
    import provar_talentos_dados as d
    if not a.so_comparar:
        a.destino.mkdir(parents=True, exist_ok=True)
        jogar(d, a.copia, a.destino, mc.OUVE, a.so, a.instalado)
    nomes, por, golpes = [g.nome_na_tela(a.copia, z) for z in g.NOMES[:N]], [], []
    for x in ("junta", "recarga"):
        aqui = a.destino / x
        linhas = (aqui / "linhas.txt").read_text(encoding="utf-8").splitlines() if (aqui / "linhas.txt").is_file() else []
        print(*(f"   {x}: {y}" for y in linhas if y.startswith(("ERRO", "nao"))), sep="\n")
        horas = [saves(d, aqui / f"s{k}")[-1:] for k in (1, 2)]
        seg = horas[1][0][0] - horas[0][0][0] if all(horas) else 0
        conta = mp.rolagens((aqui / "jogo.log").read_text(encoding="utf-8", errors="replace"), nomes) if seg > 0 else {}
        por.append(leituras(linhas))
        golpes.append([round(conta[n] * m.RODADA / seg, 2) if conta.get(n) else None for n in nomes])
        print(f"{x}: {seg} segundos de jogo, {len(por[-1])} leituras")
    linhas, falta, erro = julgar(*por, golpes)
    print(*linhas, sep="\n")
    return 2 if falta else 1 if erro else 0


if __name__ == "__main__":
    sys.exit(main())
