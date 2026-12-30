#!/usr/bin/env python3
"""sondar_ataque_de_perto.py - P341 (EET): um bloco no baldur.bcs tira o ataque a mais da arma de arremesso usada de perto? PROTOTIPO em partida, numa COPIA _prova-*. (parise-linux, 29/12/2026)

A arma fica como esta (o efeito "2 ataques" no vestir) e ganha uma marca (328, estado 230). O bloco, por pessoa: marca + !IsWeaponRanged + sem o estado 231 = lanca UVPERTO (1 ataque a menos e o estado 231);
com o 231 e (IsWeaponRanged ou sem a marca) = lanca UVLONGE, que tira o UVPERTO. So age quando o modo muda. Quem nao esta no bloco (inimigo) fica como hoje.
Doze herois lutam 48 s no primeiro modo (golpes contados no registro) e, ainda lutando, trocam de modo ou de arma e voltam: a ficha e lida 4 vezes por segundo. O Player1 troca tambem, sem lutar.
Uso: ~/.cache/eet-vaga.sh python3 sondar_ataque_de_perto.py COPIA DESTINO [--so-comparar]      ~2 min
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
from provar_chamados import fases as cena_de, salva
from sondar_arma_de_longe import partida

MARCA, PERTO = 230, 231
VAI, VEM = 100, 200  # numero da primeira leitura depois de cada troca
ARMAS = {"UVARR1": "UVDAGG2", "UVARR2": "DAGG11", "UVARR3": "Z0HAMT05"}
COMUM = "outra arma"
# (o que e, arma, habilidade no comeco, depois, nivel, pontos, a mais, ataques certos no comeco, depois). Com pressa so os golpes valem: a ficha mostra outro numero
CASOS = (("adaga comum", "DAGG01", 0, 0, 1, 1, "", 1, 1), ("arremesso +2, perto e longe", "UVARR1", 1, 0, 1, 1, "", 1, 2), ("arremesso +2, longe e perto", "UVARR1", 0, 1, 1, 1, "", 2, 1), ("a que volta, perto e longe", "UVARR2", 1, 0, 1, 1, "", 1, 2),
         ("martelo, perto e outra arma", "UVARR3", 1, COMUM, 1, 1, "", 1, 1), ("arremesso +2, longe e outra arma", "UVARR1", 0, COMUM, 1, 1, "", 2, 1), ("adaga comum", "DAGG01", 0, 0, 1, 1, "pressa", 2, None), ("arremesso +2, perto e longe", "UVARR1", 1, 0, 1, 1, "pressa", 2, None),
         ("arremesso +2, perto e longe", "UVARR1", 1, 0, 1, 1, "+1 ataque", 2, 3), ("arremesso +2, longe e perto", "UVARR1", 0, 1, 1, 1, "+1 ataque", 3, 2), ("arremesso +2, perto e longe", "UVARR1", 1, 0, 1, 1, "pressa maior", 2, None), ("arremesso +2, perto e longe", "UVARR1", 1, 0, 13, 2, "", 2.5, 3.5))
N, PASSO, LEITURAS = len(CASOS), 250, 48


def com_marca(b, estado=MARCA):
    """o item com o 328 no fim dos efeitos de vestir; os das habilidades que vem depois andam um"""
    b = bytearray(b)
    ha, hn, fo, fi, n = (*struct.unpack_from("<IH", b, 0x64), *struct.unpack_from("<IHH", b, 0x6A))
    if fo < ha:
        raise ValueError("efeitos antes das habilidades")
    for h in range(hn):
        k, i = struct.unpack_from("<HH", b, ha + 0x38 * h + 0x1E)
        if k and i >= fi + n:
            struct.pack_into("<H", b, ha + 0x38 * h + 0x20, i + 1)
    struct.pack_into("<H", b, 0x70, n + 1)
    z = fo + 48 * (fi + n)
    return bytes(b[:z]) + estado_328(estado, 2) + bytes(b[z:])


def estado_328(estado, modo):
    return struct.pack("<HBBiIBBIBB8sIIIII", 328, 1 if modo == 2 else 2, 0, 0, estado, modo, 0, 0, 100, 0, b"", 0, 0, 0, 0, 1)


def tem_2330(copia):
    """os dois feiticos do componente estao na copia? O WeiDU grava UVPERTO.spl, e no Linux maiuscula conta (29/12, 22h00: a sonda recusou uma copia certa)"""
    return {"uvperto.spl", "uvlonge.spl"} <= {z.name.lower() for z in (copia / "override").iterdir()}


def feiticos(magia):
    vazio = magia([])
    def faz(*efs):  # noqa: E306
        b = bytearray(vazio)
        struct.pack_into("<H", b, 0x72 + 0x1E, len(efs))
        return bytes(b) + b"".join(efs)
    tira = g.efeito(321, res="UVPERTO", modo=1)
    return {"uvperto.spl": faz(tira, g.efeito(1, -1, 0, modo=9), estado_328(PERTO, 9)), "uvlonge.spl": faz(tira)}


def bloco(quem, conta):
    """cada disparo soma 1 em `conta`: diz se o bloco repete e quando ele viu a troca"""
    return f"""IF
  CheckSpellState({quem},{MARCA})
  !CheckSpellState({quem},{PERTO})
  !IsWeaponRanged({quem})
THEN
  RESPONSE #100
    IncrementGlobal("{conta}","GLOBAL",1)
    ApplySpellRES("UVPERTO",{quem})
    Continue()
END
IF
  CheckSpellState({quem},{PERTO})
  OR(2)
    IsWeaponRanged({quem})
    !CheckSpellState({quem},{MARCA})
THEN
  RESPONSE #100
    IncrementGlobal("{conta}","GLOBAL",1)
    ApplySpellRES("UVLONGE",{quem})
    Continue()
END
"""


def le_ataques(quem, var):
    """mora no global: no roteiro do proprio heroi a resposta so sai quando ele para de atacar (16h34: a ficha parecia levar 12 s para mudar)"""
    return m.roteiro().replace("UVNAXX", var).replace("Myself", quem).replace("END\n", "    Continue()\nEND\n")


def global_():
    quem = [(f'"uvza{i:02}"', f"UVNA{i:02}") for i in range(N)] + [("Player1", "UVNAPP")]
    return "".join(bloco(q, f"UVNB{i:02}") + le_ataques(q, v) for i, (q, v) in enumerate(quem))


def junta(novo, velho):
    """os blocos de `novo` antes dos de `velho`"""
    a, b = re.fullmatch(rb"SC\r?\n(.*)SC\r?\n?", novo, re.S), re.match(rb"SC\r?\n", velho)
    if not a or not b:
        raise ValueError("roteiro com forma desconhecida")
    return velho[:b.end()] + a[1] + velho[b.end():]


def fases(E, cria):
    junto = lambda xs: [(100, " ".join(E(x) for x in xs[i:i + 12])) for i in range(0, len(xs), 12)]  # noqa: E731
    quem = [f'"uvza{i:02}"' for i in range(N)] + ["Player1"]
    var = [f"UVNA{i:02}" for i in range(N)] + ["UVNAPP"]
    le = lambda k: [(PASSO, f"uvLog('le {k} '" + "".join(f"..Infinity_GetScriptVarInt('{x}')..' '" for x in var) + ")")]  # noqa: E731
    muda = lambda k: junto([f"ActionOverride({q},SelectWeaponAbility({'SLOT_WEAPON1,0' if h == COMUM else f'SLOT_WEAPON0,{h}'}))" for q, h in zip(quem, [c[k] for c in CASOS] + [(1, 0)[k - 2]])])  # noqa: E731
    luta = junto([f'ActionOverride("uvza{i:02}",Attack("uvzc{i:02}"))' for i in range(N)])
    guarda = lambda k: [(z, x or E("SaveGame(1)")) for z, x in salva(k)]  # noqa: E731
    seguidas = lambda de: [y for k in range(LEITURAS) for y in le(de + k)]  # noqa: E731
    *antes, fim = cena_de(E, cria, [])
    return [*antes, (1500, E('GiveItemCreate("UVARR1",Player1,40,0,0)')), (3000, E('ActionOverride(Player1,XEquipItem("UVARR1",Myself,SLOT_WEAPON0,EQUIP))')), *muda(2), (4000, "uvLog('armados')"), *le(0), *luta, (7000, "uvLog('atiram')"),
            *guarda(1), *((16000, f"uvLog('espera{k}.')") for k in range(m.LUTA)), *guarda(2), *le(1), *muda(3), *luta, *seguidas(VAI), *muda(2), *luta, *seguidas(VEM), fim]


def leituras(linhas):
    out = {}
    for x in linhas:
        if z := re.match(r"le (\d+) ([\d. ]+)$", x):
            v = [int(float(y)) for y in z[2].split()]
            if len(v) == N + 1:
                out[int(z[1])] = [m.ATAQUES.get(y - 50) if y else None for y in v]
    return out


def virou(por, i, de, certo):
    """(em quantos segundos ficou no certo, o que se viu no caminho); None = nao ficou"""
    v = [por.get(de + k, [None] * (N + 1))[i] for k in range(LEITURAS)]
    if v[-1] != certo or certo is None:
        return None, sorted({x for x in v if x is not None})
    k = LEITURAS
    while k and v[k - 1] == certo:
        k -= 1
    return round((k + 1) * PASSO / 1000, 2), sorted({x for x in v if x is not None})


def julgar(por, rolou, segundos):
    out, falta, erro = [], 0, 0
    nada = [None] * (N + 1)
    for i, (que, _, _, _, nivel, pontos, mais, a, b) in enumerate(CASOS):
        ini, r = [por.get(k, nada)[i] for k in (0, 1)], round(rolou[i] * m.RODADA / segundos, 2) if segundos > 0 else None
        ida, volta = (virou(por, i, VAI, b), virou(por, i, VEM, a)) if b is not None else ((0, []), (0, []))
        fim = por.get(VEM + LEITURAS - 1, nada)[i]
        sem = None in ini or not r or fim is None
        bom = not sem and abs(r - a) <= a * mp.FOLGA and (b is None or set(ini) == {a} and ida[0] is not None and volta[0] is not None)
        falta, erro = falta + sem, erro + (not sem and not bom)
        out.append(f"{'SEM MEDIDA' if sem else 'certo     ' if bom else 'DIFERENTE '} {que}, nivel {nivel}{', ' + mais if mais else ''}: {r} golpes por rodada (certo {a}), ficha {ini}" + (f"; depois fica em {b} apos {ida[0]} s (viu {ida[1]}), volta a {a} apos {volta[0]} s (viu {volta[1]})" if b is not None else ""))
    ini = por.get(1, nada)[N]
    longe, perto = virou(por, N, VAI, ini + 1 if ini is not None else None), virou(por, N, VEM, ini)
    falta, erro = falta + (ini is None), erro + (ini is not None and None in (longe[0], perto[0]))
    return [*out, f"{'SEM MEDIDA' if ini is None else 'DIFERENTE ' if None in (longe[0], perto[0]) else 'certo     '} Player1: de perto {ini}, de longe 1 a mais apos {longe[0]} s (viu {longe[1]}), de perto de novo apos {perto[0]} s (viu {perto[1]})"], falta, erro


def pessoas(d, l):
    arq, cria, molde = {}, [], d.mm.alvo(l, "a")
    for i, (_, arma, _, _, nivel, pontos, mais, *_) in enumerate(CASOS):
        x, y = m.LUGARES[i]
        ficha = {**d.FICHA, 0x234: nivel, 0x235: 0, 0x236: 0, 0x238: 16, 0x239: 0, 0x23C: 10, 0x271: 1, 0x272: 1, 0x273: 2, 0x275: 1}
        f = bytearray(g.com_pilha(d.pt.bicho(molde, f"uvza{i:02}", [*((233, pontos, p) for p in mp.PONTOS), *m.MAIS[mais]], ficha=ficha, itens=[(d.pt.ARMA1, arma), (d.pt.ARMA2, "HAMM01")]), arma, 40 if arma in ("UVARR1", "UVARR3") else 0))
        struct.pack_into("<II", f, 8, *[g.NOMES[i]] * 2)
        arq |= {f"uvza{i:02}.cre": bytes(f), f"uvzc{i:02}.cre": d.pt.bicho(molde, f"uvzc{i:02}", d.pt.IMORTAL)}
        cria += [(f"uvza{i:02}", (x, y)), (f"uvzc{i:02}", (x, y + 45))]
    return arq, cria


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia, a.destino = a.copia.resolve(), a.destino.resolve()
    if not a.copia.name.startswith("_prova"):
        sys.exit("so em copia _prova-*")
    import medir_regras_combate as mc
    import provar_talentos_dados as d
    aqui = a.destino / "vira"
    if not a.so_comparar:
        a.destino.mkdir(parents=True, exist_ok=True)
        l = d.mm.gm.Leitor(a.copia)
        arq, cria = pessoas(d, l)
        arq |= {f"{n.lower()}.itm": com_marca(l.ler(de.lower(), "itm")) for n, de in ARMAS.items()} | feiticos(d.pr.magia)
        arq["baldur.bcs"] = junta(d.compilar(a.copia, global_), l.ler("baldur", "bcs"))
        partida(d, a.copia, a.destino, "vira", arq, fases(d.E, cria), m.PASSOS, mc.OUVE)
    ditas = (aqui / "linhas.txt").read_text(encoding="utf-8").splitlines()
    horas = sorted({struct.unpack_from("<I", d.v.gam_de(s).read_bytes(), 8)[0] for s in aqui.glob("s*/000000001-*")})
    nomes = [g.nome_na_tela(a.copia, z) for z in g.NOMES[:N]]
    conta = mp.rolagens((aqui / "jogo.log").read_text(encoding="utf-8", errors="replace"), nomes)
    seg = horas[-1] - horas[0] if len(horas) == 2 else 0
    disparos = [re.findall(rf"m_sGlobalName=UVNB{i:02},m_nValue=(\d+)", (aqui / "jogo.log").read_text(encoding="utf-8", errors="replace"))[-1:] or ["0"] for i in range(N + 1)]
    print("disparos do bloco por pessoa (o Player1 no fim):", *(x[0] for x in disparos))
    linhas, falta, erro = julgar(leituras(ditas), [conta[n] for n in nomes], seg)
    print(f"{seg} segundos de jogo", *linhas, sep="\n")
    return 2 if falta else 1 if erro else 0


if __name__ == "__main__":
    sys.exit(main())
