#!/usr/bin/env python3
"""provar_ressuscita_pacotes.py - P104, numa COPIA: o corpo novo volta depois de morrer e ressuscitar? (pc-linux, 26/12/2026)

Quatro pessoas com corpo dos pacotes morrem e voltam, duas pela SPPR504 e duas pela SPPR712; depois levam, vivas, a BDRESURR da passagem para Dragonspear. Em cada par, uma tem a marca do
gerar_corpo_fica.py da EET e a outra NAO. As marcadas tem de ficar com o corpo em tudo; as outras mostram onde a marca faz falta (1a rodada, 26/12: na SPPR712 nao fez).
As marcas saem das contas da EET, em memoria: o docs/modelos-marca.json dela nao e escrito. Tudo entra no override da copia so durante a partida.
Uso: ~/.cache/eet-vaga.sh python3 provar_ressuscita_pacotes.py COPIA DESTINO [--instalado] [--so-comparar]      1 partida de ~3 min; a base e a do provar_pacotes.py (DESTINO/base-mo2)
Saida 0 = as marcadas ficam com o corpo em tudo, e a marca faz falta em algum passo; 1 = alguma marcada perdeu; 2 = falta prova. OLHAR ressuscita/passagem.png.
"""
import sys
from pathlib import Path

import pacotes_modelos as pm
import provar_pacotes
import provar_saidas as q
import gerar_corpo_fica as gf
import provar_corpo_fica as pf

p, E = q.p, q.E
PESSOAS = {2: 13, 3: 14, 4: 15, 5: 13}  # vaga na equipe -> corpo (posicao em CORPOS), como em provar_pacotes.CASOS["mo2"]
SEM_MARCA, VOLTA = (3, 5), {2: "sppr504", 3: "sppr504", 4: "sppr712", 5: "sppr712"}
PARADAS = ("inicio", "morreu", "voltou", "passagem")


def marcas():
    return gf.marcas([pm.NUMERO + i for i in range(16)], gf.ler_marcas())


def magias(jogo):
    """{arquivo: bytes}: as marcas dos 16 e a UVCORPO que tenta tambem por eles, com os estados que a copia ja usa"""
    f = pm.g.Fonte(jogo)
    ids = gf.ids(f.k.pega("SPLSTATE", gf.gr.IDS).decode("latin1"))
    tab = gf.linhas_2da(f.k.pega("SPLPROT", gf.gr.DOISDA).decode("latin1"))
    todas = gf.magias(marcas(), [ids[f"UV_CORPO{j}"] for j in range(gf.BITS)], tab.index(gf.IGUAL), tab.index(gf.DIFERE))
    novos = {f"UV{x}{n:03d}" for x in "BC" for i, n in marcas().items() if pm.NUMERO <= i < pm.NUMERO + 16}
    return {f"{n}.SPL": b for n, b in todas.items() if n in novos or n == "UVCORPO"}


VE = "game:SelectAll() game:CenterOnGroupLeader() "


def fases():
    m = marcas()
    out = [(1500, "uvLog('comeca')"), (4000, " ".join(E(f'ActionOverride(Player{v},ApplySpellRES("UVB{m[pm.NUMERO + i]:03d}",Myself))') for v, i in PESSOAS.items() if v not in SEM_MARCA))]
    out += [(4000, E("SaveGame(1)")), (500, VE + "uvLog('inicio.')")]
    out += [(6000, " ".join(E(f"ActionOverride(Player{v},Kill(Myself))") for v in PESSOAS)), (4000, E("SaveGame(1)")), (500, "uvLog('morreu.')")]
    for v, magia in VOLTA.items():
        out += [(14000, E(f'ActionOverride(Player1,ReallyForceSpellRES("{magia}",Player{v}))')), (300, f"uvLog('volta{v}.')")]
    out += [(4000, E("SaveGame(1)")), (500, VE + "uvLog('voltou.')"), (6000, " ".join(E(f'ActionOverride(Player{v},ApplySpellRES("bdresurr",Myself))') for v in PESSOAS))]
    return out + [(4000, E("SaveGame(1)")), (500, VE + "uvLog('passagem.')"), (6000, "uvLog('fim')")]


PASSOS = ("log:UVREF.comeca log:UVREF.inicio[.] foto:inicio saves:inicio,0 log:UVREF.morreu[.] foto:morreu saves:morreu,0 " + " ".join(f"log:UVREF.volta{v}[.]" for v in VOLTA)
          + " log:UVREF.voltou[.] foto:voltou saves:voltou,0 log:UVREF.passagem[.] foto:passagem saves:passagem,0 log:UVREF.fim")


def julgar(st):
    """(saida, linhas); st = {parada: [(raca, corpo, morto?)] da equipe}"""
    if any(not st.get(x) for x in PARADAS):
        return 2, ["falta save: " + ", ".join(x for x in PARADAS if not st.get(x))]
    linhas, ruim, falta = [], False, []
    for v, i in PESSOAS.items():
        a, m, *depois = (st[x][v - 1] for x in PARADAS)
        if a[1] != pm.NUMERO + i or not m[2] or any(d[2] for d in depois):
            return 2, [f"pessoa {v}: corpo 0x{a[1]:04X} no inicio, morreu {m[2]}, viva depois {[not d[2] for d in depois]}: a partida nao mostra o que devia"]
        perdeu = [x for x, d in zip(PARADAS[2:], depois) if d[1] != a[1]]
        ruim |= bool(perdeu) and v not in SEM_MARCA
        falta += perdeu if v in SEM_MARCA else []
        linhas.append(f"{pm.CORPOS[i][1]}, {VOLTA[v]}, {'SEM marca' if v in SEM_MARCA else 'marcada'}: " + " > ".join(f"0x{d[1]:04X}" for d in (a, *depois)))
    return 1 if ruim else 0 if falta else 2, [*linhas, "a marca faz falta em: " + (", ".join(sorted(set(falta))) or "nenhum passo visto")]


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    copia, destino = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
    if not copia.name.startswith("_prova"):
        sys.exit("so em copia _prova-*")
    if "--so-comparar" not in sys.argv:
        novos = {} if "--instalado" in sys.argv else provar_pacotes.arquivos(copia) | magias(copia)
        antes = {x.name.upper(): (x, x.read_bytes()) for x in (copia / "override").iterdir() if x.name.upper() in novos}
        if set(antes) - {"UVCORPO.SPL"}:  # essa a copia ja tem, para os modelos antigos: sai por cima e volta no fim
            sys.exit(f"ja existe no override: {sorted(antes)[:5]}")
        try:
            for n, b in novos.items():
                (antes[n][0] if n in antes else copia / "override" / n).write_bytes(b)
            for z in p.rodar(copia, destino, {"ressuscita": fases()}, {"ressuscita": PASSOS}, base={"ressuscita": destino / "base-mo2"}, juntos=1, extra=q.TELA).values():
                print(*(y[:200] for y in z if y.startswith(("ERRO", "nao"))), sep="\n")
        finally:
            for n in novos:
                if n in antes:
                    antes[n][0].write_bytes(antes[n][1])
                else:
                    (copia / "override" / n).unlink(missing_ok=True)

    def ler(x):
        d = destino / "ressuscita" / x
        s = max((g for g in d.rglob("*") if g.name.lower() == "baldur.gam"), key=lambda g: g.stat().st_mtime, default=None)
        return pf.equipe(s.parent) if s else None
    saida, linhas = julgar({x: ler(x) for x in PARADAS})
    print(*linhas, {0: "certo", 1: "ERRADO", 2: "SEM PROVA"}[saida], sep="\n")
    return saida


if __name__ == "__main__":
    sys.exit(main())
