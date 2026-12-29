#!/usr/bin/env python3
"""provar_bhaal_passagens.py - P223, numa COPIA: os poderes de filho de Bhaal atravessam as passagens de verdade da saga (28/12/2026).

O provar_bhaal.py cobre os Icewind Dale, o Black Pits 2 e o Spellhold. Aqui sao as outras duas viagens, pelas cenas do proprio jogo, com as partidas que ja existem:
  passagem   BG1 > palacio e emboscada de Dragonspear > masmorra do BG2 > escombros (provar_passagem.py)
  trono      fim do BG2 > Trono de Bhaal (provar_trono.py)
O protagonista recebe os sete poderes no comeco; a conta e lida em cada save, e a barra de poderes dele e fotografada na ultima parada.
Uso: ~/.cache/eet-vaga.sh python3 provar_bhaal_passagens.py COPIA DESTINO --base SAVE --equipe SAVE [--so passagem|trono] [--so-comparar]    (~6 min e ~2 min; duas copias = as duas juntas)
Saida 0 = nenhum poder se perdeu; 1 = perdeu; 2 = sem prova. A conta de itens e fichas e das duas outras provas e aqui nao vale.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_bhaal as b  # noqa: E402
import provar_passagem as pas  # noqa: E402
import provar_trono as tro  # noqa: E402

DA = " ".join(b.r.eval_(f'ActionOverride(Player1,AddSpecialAbility("{x}"))') for x in b.PODERES)
# fotografa a barra do protagonista; o botao dos poderes especiais muda de lugar com a classe, por isso o registro diz o tipo de cada um
BARRA = """
function uvPoderes()
  Infinity_OnPortraitLClick(0)
  local t = {}
  for i = 0, 11 do t[#t + 1] = i .. '=' .. tostring(buttonArray:GetButtonSequence(i)) end
  uvLog('poderes. ' .. table.concat(t, ' '))
end
function uvAbre()
  for i = 0, 11 do if tostring(buttonArray:GetButtonSequence(i)) == '38' then buttonArray:OnLButtonPressed(i) end end
  uvLog('abriu.')
end
"""
PROVAS = {"passagem": (pas, [n for n, _ in pas.PARADAS]), "trono": (tro, [n for n, _ in tro.PARADAS])}


# quem chega ao Trono pela saga tem ENDOFBG1 em 2; com 0 a AR4000 roda o bloco de JOGO NOVO, que limpa os poderes com a K#REMBHA (28/12, 22h46: a 1a rodada perdeu os sete assim)
SAGA = {"trono": b.r.eval_('SetGlobal("ENDOFBG1","GLOBAL",2)'), "passagem": ""}


def com_poderes(fases, antes=""):
    """as mesmas etapas, com os poderes dados na primeira"""
    (ms, x), *resto = fases
    return [(ms, f"{antes} {x} {DA}"), *resto, (3000, "uvPoderes()"), (3000, "uvAbre()"), (4000, "uvLog('acabou.')")]


def comparar(paradas, lidas):
    """[defeito]; a primeira parada e a referencia"""
    a = lidas[paradas[0]][0]
    if a != sorted(b.PODERES):
        return [f"sem prova: no comeco ele tem {a}"]
    return [f"{n} ({lidas[n][1]}): perdeu {', '.join(f)}" for n in paradas[1:] if (f := [x for x in b.PODERES if x not in lidas[n][0]])]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so", choices=PROVAS)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    pior = 0
    for nome in [a.so] if a.so else PROVAS:
        m, paradas = PROVAS[nome]
        onde = a.destino / nome
        if not a.so_comparar:
            de_antes = m.fases, m.lua, m.passos
            m.fases = lambda *x: com_poderes(de_antes[0](*x), SAGA[nome])
            m.lua = lambda *x: de_antes[1](*x) + BARRA
            m.passos = lambda *x: [*de_antes[2](*x), *"log:UVREF.poderes[.] log:UVREF.abriu[.] espera:1 foto:poderes".split()]
            try:
                m.main([str(a.copia), str(onde), "--base", str(a.base), "--equipe", str(a.equipe)])
            finally:
                m.fases, m.lua, m.passos = de_antes
        lidas = {}
        for n in paradas:
            if not (s := b.v.ultimo(onde / "partida" / n)):
                print(f"SEM PROVA: {nome} nao chegou a {n}")
                pior = 2
                break
            lidas[n] = b.do_save(s)
            print(f"{nome}, {n}: {lidas[n][1]}, {len(lidas[n][0])} poderes")
        else:
            ruim = comparar(paradas, lidas)
            print(*ruim or [f"{nome}: os sete poderes chegaram ao fim"], sep="\n")
            pior = max(pior, 2 if ruim and ruim[0].startswith("sem prova") else int(bool(ruim)))
    return pior


if __name__ == "__main__":
    sys.exit(main())
