#!/usr/bin/env python3
"""provar_visao_e_raio.py - P391 e P176, numa COPIA: a Visao de Longa Distancia (efeito 239) abre o mapa? O raio do Guardiao Insone (BDUNSLGU) derruba o jogo? (01/01/2027)

  visao      fotos do mapa antes, lanca SPWI424, clica num ponto escuro do mapa (a magia pede o clique), fotos depois
  controle   o mesmo clique, sem lancar: o que mudar aqui nao e da magia
  raio-1     6 raios no Abdel de nivel 1 (falha mais na salvaguarda), com cura entre eles
  raio-6     2 raios em cada um da equipe de 6, por um Guardiao criado ao lado (--equipe PASTA_DO_SAVE)
  raio-alvo  1 raio so no PlayerN de --alvo, com uma foto a cada passo: morreu, saiu da equipe ou voltou? N e a ordem do registro no save, NAO a do retrato (01/01/2027: o 6 era a Corwin)
O raio so conta se todas as ordens sairam e o jogo chegou ao fim; se ele ACERTOU, quem diz e a foto com o texto do dano.
Uso: python3 ferramentas/provar_visao_e_raio.py COPIA DESTINO [--so CASO ...] [--clique X,Y] [--equipe PASTA]      (~2 min por caso, uma partida por vez)
Saida 0 = todo caso chegou ao fim; 1 = algum parou no meio (ver jogo.log). Se a visao abriu, le-se nas fotos.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import foto_jogo as f  # noqa: E402
import prova_rapida as p  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

A = lambda x: f"uvA([[{x}]])"  # noqa: E731
DIZ = lambda x: f"uvLog('{x}')"  # noqa: E731
CONFERE = "uvLog('dano extra desligado = ' .. tostring(Infinity_GetINIValue('Game Options', 'Suppress Extra Difficulty Damage', -1)))"
INI = ("Game Options/Suppress Extra Difficulty Damage=0",)


def guardiao(copia):
    """o Guardiao do jogo com nome de roteiro (o dele e vazio: nenhuma ordem chegaria) e sem roteiro proprio, para so lancar quando mandado"""
    b = bytearray(Leitor(copia).ler("bdunslgu", "cre"))
    b[0x248:0x270] = bytes(40)
    b[0x280:0x2A0] = b"uvguard".ljust(32, b"\0")
    return {copia / "override/uvguard.cre": bytes(b)}


def fases_visao(lanca):
    return [(14000, CONFERE + " " + DIZ("pronto")), (30000, (A('ActionOverride(Player1,ReallyForceSpellRES("SPWI424",Myself))') + " " if lanca else "") + DIZ("lancou")), (100, DIZ("fim"))]


def fases_raio(alvos, voltas):
    out = [(3000, CONFERE), (2500, A('ActionOverride(Player1,CreateCreatureObjectOffset("UVGUARD",Myself,[90.40]))')),
           (500, DIZ("guardiao criado"))]
    n = 0
    for _ in range(voltas):
        for i in alvos:
            n += 1
            out.append((5000, A(f'ActionOverride("uvguard",ReallyForceSpellRES("BDUNSLGU",Player{i}))') + " " + DIZ(f"raio {n} no {i}")))
            out.append((800, A(f'ActionOverride(Player{i},ApplySpellRES("SPPR607",Myself))')))
    return out + [(100, DIZ("fim"))], n


def passos_visao(x, y):
    return (f"log:UVREF.pronto {f.MAPA} espera:3 foto:1-mapa-antes tecla:Escape espera:2 log:UVREF.lancou espera:5 foto:2-lancada clique:{x},{y} espera:3 foto:3-clicada "
            f"tecla:Escape espera:2 foto:4-tela {f.MAPA} espera:3 foto:5-mapa-depois tecla:Escape {p.FIM} {p.FIM}")


PASSO_A_PASSO = f"log:UVREF.guardiao foto:0-antes log:UVREF.raio.1 espera:1.5 foto:1-raio espera:2 foto:2-antes-da-cura log:UVREF.fase.5 espera:0.3 foto:3-curado {p.FIM} espera:2 foto:4-depois"


def julga(linhas, raios):
    """o que faltou para o caso valer; lista vazia = chegou ao fim"""
    falta = [] if "fim" in linhas else ["nao chegou ao fim"]
    if "dano extra desligado = 0" not in linhas:
        falta.append("o jogo nao leu Suppress Extra Difficulty Damage = 0")
    saiu = sum(x.startswith("raio ") for x in linhas)
    return falta + ([f"sairam {saiu} de {raios} raios"] if saiu != raios else []) + [x for x in linhas if x.startswith("ERRO")]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so", nargs="+", default=["visao", "controle", "raio-1", "raio-6"])
    ap.add_argument("--clique", default="300,300")
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--alvo", type=int, default=5)
    o = ap.parse_args(argv)
    x, y = map(int, o.clique.split(","))
    casos, passos, base, raios = {}, {}, {}, {}
    for c in o.so:
        base[c] = p.BASE
        if c in ("visao", "controle"):
            casos[c], passos[c], raios[c] = fases_visao(c == "visao"), passos_visao(x, y), 0
            continue
        if c == "raio-alvo":
            if not o.equipe:
                ap.error("raio-alvo pede --equipe PASTA_DO_SAVE")
            casos[c], raios[c] = fases_raio((o.alvo,), 1)
            passos[c], base[c] = PASSO_A_PASSO, o.equipe
            continue
        casos[c], raios[c] = fases_raio((1,) if c == "raio-1" else range(1, 7), 6 if c == "raio-1" else 2)
        passos[c] = "log:UVREF.raio.3 foto:meio " + " ".join([p.FIM] * 4) + " foto:fim"
        if c == "raio-6":
            if not o.equipe:
                ap.error("raio-6 pede --equipe PASTA_DO_SAVE")
            base[c] = o.equipe
    saiu = p.rodar(o.copia, o.destino, casos, passos, base=base, juntos=1, ini=INI, postos=guardiao(o.copia))
    ruim = 0
    for c, linhas in saiu.items():
        falta = julga(linhas, raios[c])
        ruim += bool(falta)
        print(f"{c}: {'chegou ao fim' if not falta else '; '.join(falta)}")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
