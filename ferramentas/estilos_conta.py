#!/usr/bin/env python3
"""estilos_conta.py - P313: dano dado e dano levado por rodada de cada estilo de luta, com a mesma ficha, nos niveis 1, 10 e 20 (so conta, sem jogo, ~1 s). A partida que confere a conta: provar_estilos.py

A mesma pessoa (guerreiro, a Forca de FORCA, a mesma armadura) muda so o que tem nas maos. Tabelas: wspecial.2da e wspatck.2da do jogo e estilos_do_livro.CERTO (componente 2120) e forca_duas_maos (2580).
Inimigo de cada nivel = mediana dos inimigos do jogo daquela altura da saga (balanco_armas.alcance): nivel 1 = BG1, 10 = BG2, 20 = Trono.
Uso: python3 ferramentas/estilos_conta.py [--grande PARTE]     Saida 1 = algum estilo com 2 pontos e dominado (outro estilo da mais de 10% a mais de dano E leva tanto ou menos)
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from estilos_do_livro import CERTO  # noqa: E402
from forca_duas_maos import a_mais  # noqa: E402

# nivel: ataques com a pericia, acerto e dano da pericia, encanto da arma, CA do escudo, CA sem escudo, (TAC0, CA, dano por golpe, golpes, parte de projetil) do inimigo
NIVEIS = {1: (1.5, 1, 2, 0, 1, 4, (15, 5, 5.5, 1, .25)), 10: (2, 2, 4, 2, 3, 0, (11, 5, 8.5, 1.5, .2)), 20: (2.5, 2, 4, 4, 5, -4, (9, 3, 11, 2, .15))}
FORCA = {1: (18, 1, 2), 10: (19, 3, 7), 20: (22, 4, 10)}  # Forca, acerto e dano (strmod.2da): a de quem comeca, a do cinto do gigante e a do fim da saga (18 e 22: os cenarios do P342)
EMPATE = 0.10  # ate 10% de diferenca de dano e empate (a mesma folga do dado da arma; com 0 a conta trocaria o dominado de lado a cada arma nova)
# arma: dado medio e dano a mais contra grandes (docs/ARMAS-LIVROS.md)
MAOS = {"arma unica (longa)": ("SINGLEWEAPON", 4.5, 2, None), "escudo (longa)": ("SWORDANDSHIELD", 4.5, 2, None), "duas maos (montante)": ("TWOHANDED", 5.5, 5, None),
        "duas maos (alabarda)": ("TWOHANDED", 5.5, 2, None), "duas maos (lanca)": ("TWOHANDED", 5.5, 2, None), "duas armas (longa e curta)": ("TWOWEAPON", 4.5, 2, (3.5, 1))}


def chance(tac0, ca):
    """parte dos golpes que acerta: 1 sempre erra, 20 sempre acerta"""
    return min(19, max(1, 21 - (tac0 - ca))) / 20


def golpe(tac0, ca, dano, critico):
    """dano medio de uma jogada: o critico dobra"""
    return dano * (chance(tac0, ca) + min(chance(tac0, ca), (1 + critico) / 20))


def conta(nivel, maos, pontos, grande=0.3, com_2580=True):
    """(dano dado, dano levado) por rodada"""
    atk, ac_p, dn_p, enc, escudo, ca, (tac0_i, ca_i, dano_i, golpes_i, proj) = NIVEIS[nivel]
    estilo, dado, mais, outra = MAOS[maos]
    dd, de, ad, ae, base, ca_proj, _vel, crit = CERTO[f"{estilo}-{pontos}"]
    forca, f_acerto, f_dano = FORCA[nivel]
    tac0 = 21 - nivel - f_acerto - ac_p - enc
    inteira = f_dano + (a_mais(forca) if estilo == "TWOHANDED" and com_2580 else 0)
    dado_ = atk * golpe(tac0 + ad, ca_i, dado + mais * grande + dn_p + enc + inteira + dd, crit)
    if outra:
        dado_ += golpe(tac0 + ae, ca_i, outra[0] + outra[1] * grande + dn_p + enc + f_dano + de, crit)
    ca += base - (escudo if estilo == "SWORDANDSHIELD" else 0)
    levado = golpes_i * dano_i * ((1 - proj) * (chance(tac0_i, ca) + .05) + proj * (chance(tac0_i, ca + ca_proj) + .05))
    return round(dado_, 1), round(levado, 1)


def dominados(t):
    """[(quem, por quem)] de {maos: (dado, levado)}"""
    return [(a, b) for a, x in t.items() for b, y in t.items() if y[0] > x[0] * (1 + EMPATE) and y[1] <= x[1] and MAOS[a][0] != MAOS[b][0]]


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--grande", type=float, default=0.3, help="parte dos inimigos que e grande")
    a.add_argument("--sem-2580", action="store_true", help="a conta de antes, com a Forca simples nas duas maos")
    o = a.parse_args(argv)
    g, ruins, com = o.grande, 0, not o.sem_2580
    for n in NIVEIS:
        print(f"nivel {n:2}: dado e levado por rodada com 0, 1 e 2 pontos no estilo; vale = quantos pontos de vida de inimigo por ponto perdido")
        for m in MAOS:
            v = [conta(n, m, p, g, com) for p in (0, 1, 2)]
            print(f"  {m:28}" + "  ".join(f"{d:5.1f} / {x:4.1f} (vale {d / x:4.1f})" for d, x in v))
        ruim = dominados({m: conta(n, m, 2, g, com) for m in MAOS})
        ruins += len(ruim)
        print(*(f"  DOMINADO: {x} por {y}" for x, y in ruim), sep="\n")
    return int(bool(ruins))


if __name__ == "__main__":
    raise SystemExit(main())
