#!/usr/bin/env python3
"""provar_poderes_passagens.py - P370 e P378, numa COPIA com o 2740: os 18 poderes dos seis atravessam a saga sem sumir e sem dobrar.

Pelas passagens de verdade do jogo, com as partidas que ja existem:
  passagem   BG1 > palacio e emboscada de Dragonspear > masmorra do BG2 > escombros (provar_passagem.py)
  trono      fim do BG2 > Trono de Bhaal (provar_trono.py; ela leva tres dos seis)
Em cada parada, cada um dos seis tem o poder e o feitico dele uma vez so, a passiva uma vez so, e a Bodil o numero 236; mais ninguem tem nada disso.
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_poderes_passagens.py COPIA DESTINO --base SAVE --equipe SAVE [--so passagem|trono] [--so-comparar]    (~6 min e ~2 min)
  --equipe: um save em que os seis ja receberam os poderes (a parada "entrega" do provar_poderes_dos_seis.py)
Saida 0 = tudo uma vez em toda parada; 1 = sumiu ou dobrou; 2 = sem prova. A conta de itens e de fichas e das outras duas provas e aqui nao vale.
"""
import argparse
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_bhaal_passagens as bp  # noqa: E402
import provar_poderes_dos_seis as ps  # noqa: E402


def do_save(pasta):
    """[leitura da ficha de cada um na equipe]"""
    gam = next(f for f in pasta.iterdir() if f.name.lower() == "baldur.gam").read_bytes()
    o, n = struct.unpack_from("<II", gam, 0x20)
    return [ps.ler(gam[a:a + k]) for a, k in (struct.unpack_from("<II", gam, o + 0x160 * i + 4) for i in range(n))]


def quem(x):
    """1 a 6, ou 0: a variavel UVSEIS da ficha"""
    return next((e[1] for e in x["efs"] if e[0] == 187 and e[5] == "UVSEIS"), 0)


def defeitos(equipe):
    """[defeito] numa parada"""
    ruim = []
    for x in equipe:
        i, tem = quem(x), sorted(z for z in x["sabe"] if re.fullmatch("UVS[1-6][HF]", z))
        passiva = [e[3] for e in x["efs"] if e[0] == 206 and re.fullmatch("UVS[1-6]P", e[3])]
        nome = ps.NOMES[i - 1] if i else "quem nao e dos seis"
        if tem != (ps.esperado(i, x["nivel"]) if i else []):
            ruim.append(f"{nome}: tem {tem}")
        if passiva != ([f"UVS{i}P"] if i else []):
            ruim.append(f"{nome}: passiva {passiva}")
        if (x["spec"] == 236) != (i == 6):
            ruim.append(f"{nome}: numero {x['spec']}")
    return ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so", choices=bp.PROVAS)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    pior = 0
    for nome in [a.so] if a.so else bp.PROVAS:
        m, paradas = bp.PROVAS[nome]
        onde = a.destino / nome
        if not a.so_comparar:
            de_antes = m.fases
            m.fases = lambda *x: [(de_antes(*x)[0][0], f"{bp.SAGA[nome]} {de_antes(*x)[0][1]}"), *de_antes(*x)[1:]]
            try:
                m.main([str(a.copia), str(onde), "--base", str(a.base), "--equipe", str(a.equipe)])
            finally:
                m.fases = de_antes
        for n in paradas:
            s = bp.b.v.ultimo(onde / "partida" / n)
            eq = do_save(s) if s else []
            seis = [ps.NOMES[quem(x) - 1] for x in eq if quem(x)]
            if not seis:
                print(f"SEM PROVA: {nome}, {n}: {'nenhum dos seis na equipe' if s else 'a partida nao chegou'}")
                pior = 2
                break
            ruim = defeitos(eq)
            print(f"{nome}, {n}: {', '.join(seis)}: {'; '.join(ruim) or 'tudo uma vez so'}")
            pior = max(pior, int(bool(ruim)))
    return pior


if __name__ == "__main__":
    sys.exit(main())
