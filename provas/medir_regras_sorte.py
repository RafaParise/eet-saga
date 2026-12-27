#!/usr/bin/env python3
"""medir_regras_sorte.py - P276, numa COPIA: regras de dado do Player's Handbook contadas em muitas repeticoes, pela vida do alvo no save.

- resistencia a magia de 50%: 200 magias de 1 ponto de dano; o livro espera 100 barradas
  (o alvo fica neutro ate a ultima etapa: hostil, o guarda da cidade batia nele e entrava na conta)
- salvamento: com valor impossivel so o 20 passa, com valor facilimo so o 1 falha (200 magias cada; o livro espera 10)
- varios niveis de uma vez: experiencia para muitos niveis dada de um golpe; o livro para um ponto antes do segundo nivel
- acerto causa ao menos 1: Forca 3 (dano -1) com adaga; o 1 no dado do dano daria 0
Uso: python3 medir_regras_sorte.py COPIA_DO_JOGO DESTINO [--so-comparar]   (~5 min)
Saida 0 = tudo medido (a linha diz se e igual ao livro); 2 = alguma regra ficou sem medida.
"""
import argparse
import re
import struct
import sys
from pathlib import Path

import medir_regras_combate as mc
import medir_regras_vida as mv

d, p, r, v, luta, des = mc.d, mc.p, mc.r, mc.v, mc.luta, mv.des
ALVO, VEZES, XP = mc.ALVO, 200, 2000000
PARADAS = ("antes", "resiste", "dificil", "facil")
BATE = "UVT1"  # o ladrao, com a adaga


def dano(salva=0):
    """1 ponto de dano magico num alvo dado; passa pela resistencia; salva = 1 (contra feitico), que anula"""
    b = bytearray(luta.no_alvo(des.magia(12, 1, 0)))
    b[0x9A + 3], b[0x9A + 0xC], b[0x9A + 0xD] = 3, 1, 1  # 3o circulo e permanente, como as do jogo; com poder 0 o salvamento nem era pedido (27/12); a resistencia a magia vale
    struct.pack_into("<I", b, 0x9A + 0xE, 0)
    struct.pack_into("<I", b, 0x34, 3)
    struct.pack_into("<I", b, 0x9A + 0x24, salva)
    return bytes(b)


def magias():
    alvo = {"UVRVIDA": des.magia(18, 1000, 0), "UVRRES50": des.magia(166, 50, 1), "UVRRES0": des.magia(166, 0, 1), "UVRRUIM": des.magia(37, 40, 1), "UVRBOM": des.magia(37, -20, 1),
            "UVRABRE": des.magia(0, -30, 0)}
    return {**{n: luta.no_alvo(b) for n, b in alvo.items()}, "UVRFRACA": des.magia(44, 3, 1), "UVRDANO": dano(), "UVRSALVA": dano(1)}


def fases():
    ev = r.eval_

    def em(quem, *acoes):
        return " ".join(ev(f'ActionOverride("{quem}",{a})') for a in acoes)

    def poe(*spl):
        return em("UVT0", *(f'ApplySpellRES("{s}","{ALVO}")' for s in spl))

    def chuva(spl):
        quem = ("UVT0", "UVT1", "UVT2", "UVT3")
        return " ".join(f"for i = 1, {VEZES // len(quem)} do " + em(q, f'ApplySpellRES("{spl}","{ALVO}")') + " end" for q in quem)
    salva = (12000, ev("SaveGame(1)"))
    x, y = mc.ONDE
    parado = [f'ChangeAIScript("",{n})' for n in ("OVERRIDE", "CLASS", "RACE", "GENERAL", "DEFAULT")]
    cria = f"if game:GetPartyAI() then game:ToggleAI() end C:CreateCreature('OGRE01') {em(ALVO, *parado, f'JumpToPoint([{x}.{y}])', 'ChangeEnemyAlly(Myself,NEUTRAL)')} " + ev(f"MoveViewPoint([{x}.{y}],INSTANT)")
    return [(4000, cria), (4000, poe("UVRVIDA", "UVRRES50")), salva, (30000, chuva("UVRDANO")), salva,
            (4000, poe("UVRRES0", "UVRRUIM") + " " + em("UVT3", f'AddXPObject("UVT3",{XP})')), (30000, chuva("UVRSALVA")), salva, (4000, poe("UVRBOM")), (30000, chuva("UVRSALVA")), salva,
            (3000, em(BATE, 'ApplySpellRES("UVRFRACA",Myself)', 'CreateItem("DAGG01",1,0,0)', f"JumpToPoint([{x - 60}.{y}])") + " " + poe("UVRABRE")),
            (3000, em(BATE, 'XEquipItem("DAGG01",Myself,SLOT_WEAPON0,EQUIP)', "SelectWeaponAbility(SLOT_WEAPON0,0)")),
            (90000, "uvLog('ETAPA fraca') " + em(ALVO, "ChangeEnemyAlly(Myself,ENEMY)") + " " + em(BATE, f'Attack("{ALVO}")')), (1000, "uvLog('ETAPA fim') uvLog('fim')")]


def lua():
    return r.MOTOR + mc.OUVE + "uvP = {\n" + "".join(f"  {{{ms}, function() {p.PRONTO}{x} end}},\n" for ms, x in fases()) + "}\n"


def passos():
    fs = fases()
    onde = [i for i, (_, x) in enumerate(fs, 1) if "SaveGame" in x]
    return (v.ABRE + " ".join(f"pula:UVREF.fase.{i}[.] espera:3 saves:{nome},1" for nome, i in zip(PARADAS, onde))
            + f" pula:UVREF.fase.{len(fs) - 1}[.] espera:20 foto:fraca pula:UVREF.fase.{len(fs)}[.]").split()


def ler(save):
    """(vida do alvo, experiencia de UVT3)"""
    x = luta.ler(save)
    return x["inimigos"].get(ALVO), mv.ler(save)["xp"][4]


def golpes(log, nome):
    """[(dado do dano, Forca, dano que saiu)] dos golpes de `nome` na etapa da Forca 3"""
    trecho = re.sub(r"\^0x[0-9A-Fa-f]{8}|\^-", "", log.partition("UVREF ETAPA fraca")[2])
    return [(int(a), int(b), int(c)) for a, b, c in re.findall(re.escape(nome) + r": Roll:(\d+) +\+DamageMod.*?\+Strength:(-?\d+).*?" + re.escape(nome) + r" causou (\d+) de dano", trecho)]


def comparar(s, fraco, niveis):
    """niveis = (experiencia para o proximo nivel, para o seguinte) de quem ganhou de uma vez"""
    (v0, x0), (v1, _), (v2, x2), (v3, _) = (s[q] for q in PARADAS)
    out = []

    def conta(nome, esperado, medido, folga):
        out.append((nome, f"{esperado} de {VEZES}", medido, medido is not None and abs(medido - esperado) <= folga))
    conta("resistencia de 50%: magias barradas", VEZES // 2, VEZES - (v0 - v1) if v0 > v1 else None, 25)  # 3,5 desvios
    pediu = v2 - v3 < VEZES  # com valor facilimo nenhuma passou: a magia nao pediu salvamento, e nada se mede
    conta("salvamento impossivel: so o 20 passa", VEZES // 20, VEZES - (v1 - v2) if v1 > v2 and pediu else None, 9)
    conta("salvamento facilimo: so o 1 falha", VEZES // 20, v2 - v3 if pediu else None, 9)
    out.append(("um nivel por vez: experiencia guardada", f"ate {niveis[1] - 1}", x2 if x2 > x0 else None, x0 < x2 < niveis[1]))
    um = [c for a, b, c in fraco if a + b < 1]
    out.append(("acerto causa ao menos 1 (dado 1, Forca -1)", "1", sorted(set(um)) or None, set(um) == {1}))
    return out


def niveis(copia, xp):
    from chave_jogo import K
    linha = next(x.split()[1:] for x in K(copia).pega("XPLEVEL", 0x3F4).decode("latin-1").splitlines() if x.upper().startswith("FIGHTER"))
    acima = [int(x) for x in linha if int(x) > xp]
    return acima[0], acima[1]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar and not mv.jogar(a, magias(), lua(), passos()):
        return 2
    log = (a.destino / "partida/jogo.log").read_text(encoding="utf-8", errors="replace")
    print(*re.findall(r"UVREF ERRO.*", log), sep="\n")
    s = {}
    for nome in PARADAS:
        x = v.ultimo(a.destino / "partida" / nome)
        if not x or ler(x)[0] is None:
            print(f"SEM PROVA: a partida nao chegou a {nome}, ou o alvo sumiu")
            return 2
        s[nome] = ler(x)
    print(s)
    quem = next(n for n, c in mc.nomes(v.gam_de(mc.ida.equipe()).read_bytes()).items() if c == "ladrao")
    linhas = comparar(s, golpes(log, quem), niveis(a.copia, s["antes"][1]))
    for regra, livro, medido, igual in linhas:
        print("SEM MEDIDA" if medido is None else "igual    " if igual else "DIFERENTE", "|", regra, "| livro:", livro, "| jogo:", medido)
    return 2 if any(z[2] is None for z in linhas) else 0


if __name__ == "__main__":
    sys.exit(main())
