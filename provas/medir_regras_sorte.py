#!/usr/bin/env python3
"""medir_regras_sorte.py - P276, numa COPIA: regras de dado do Player's Handbook contadas em muitas repeticoes, pela vida do alvo no save.

- salvamento contra feitico, 200 magias de 1 ponto de dano por valor: 11 salva metade; 40 so com o 20; 1 so falha no 1; 1 com +10 de bonus (abaixo de zero) idem
  UMA MAGIA POR VEZ: no mesmo instante o motor reusa a rolagem (27/12: "100 de 200" e "182 de 200" para a mesma regra). A resistencia a magia e do provar_resistencias.py (P163)
  (o alvo fica neutro ate a ultima etapa: hostil, o guarda da cidade batia nele e entrava na conta)
- varios niveis de uma vez: experiencia para muitos niveis dada de um golpe; o livro para um ponto antes do segundo nivel
- acerto causa ao menos 1: Forca 3 (dano -1) com adaga; o 1 no dado do dano daria 0
Uso: python3 medir_regras_sorte.py COPIA_DO_JOGO DESTINO [--so-comparar]   (~6 min)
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
PARADAS = ("antes", "meio", "dificil", "facil", "negativo")
PASSO = 220  # ms entre uma magia e outra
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
    alvo = {"UVRVIDA": des.magia(18, 1000, 0), "UVRRES0": des.magia(166, 0, 1), "UVRMEIO": des.magia(37, 11, 1), "UVRRUIM": des.magia(37, 40, 1), "UVRBOM": des.magia(37, 1, 1), "UVRBONUS": des.magia(37, 10, 0),
            "UVRABRE": des.magia(0, -30, 0)}
    return {**{n: luta.no_alvo(b) for n, b in alvo.items()}, "UVRFRACA": des.magia(44, 3, 1), "UVRSALVA": dano(1)}


def fases():
    ev = r.eval_

    def em(quem, *acoes):
        return " ".join(ev(f'ActionOverride("{quem}",{a})') for a in acoes)

    def poe(*spl):
        return em("UVT0", *(f'ApplySpellRES("{s}","{ALVO}")' for s in spl))

    gotas = (3000, f"uvGota = {VEZES}")
    salva = (12000, ev("SaveGame(1)"))
    x, y = mc.ONDE
    parado = [f'ChangeAIScript("",{n})' for n in ("OVERRIDE", "CLASS", "RACE", "GENERAL", "DEFAULT")]
    cria = f"if game:GetPartyAI() then game:ToggleAI() end C:CreateCreature('OGRE01') {em(ALVO, *parado, f'JumpToPoint([{x}.{y}])', 'ChangeEnemyAlly(Myself,NEUTRAL)')} " + ev(f"MoveViewPoint([{x}.{y}],INSTANT)")
    return [(4000, cria), (4000, poe("UVRVIDA", "UVRRES0", "UVRMEIO")), salva, gotas, salva,
            (4000, poe("UVRRUIM") + " " + em("UVT3", f'AddXPObject("UVT3",{XP})')), gotas, salva, (4000, poe("UVRBOM")), gotas, salva, (4000, poe("UVRBONUS")), gotas, salva,
            (3000, em(BATE, 'ApplySpellRES("UVRFRACA",Myself)', 'CreateItem("DAGG01",1,0,0)', f"JumpToPoint([{x - 60}.{y}])") + " " + poe("UVRABRE")),
            (3000, em(BATE, 'XEquipItem("DAGG01",Myself,SLOT_WEAPON0,EQUIP)', "SelectWeaponAbility(SLOT_WEAPON0,0)")),
            (90000, "uvLog('ETAPA fraca') " + em(ALVO, "ChangeEnemyAlly(Myself,ENEMY)") + " " + em(BATE, f'Attack("{ALVO}")')), (1000, "uvLog('ETAPA fim') uvLog('fim')")]


GOTA = """
uvTickGota = uvTick
function uvTick()
  local t = Infinity_GetClockTicks()
  if uvGota and uvGota > 0 and t > (uvGotaT or 0) and e:GetActiveEngine() == worldScreen then
    uvGotaT = t + %d
    uvGota = uvGota - 1
    uvC:Eval('ActionOverride("UVT' .. (uvGota %% 4) .. '",ApplySpellRES("UVRSALVA","%s"))')
    if uvGota == 0 then uvLog('GOTAS todas') end
  end
  return uvTickGota()
end
""" % (PASSO, ALVO)


# com o PC cheio 200 magias nao cabem em 59 s (27/12): a etapa seguinte espera a leva acabar, em vez de contar o relogio
ESPERA = "if (uvGota or 0) > 0 then uvN = uvN - 1 uvQ = Infinity_GetClockTicks() + 1000 return end "


def lua():
    return r.MOTOR + mc.OUVE + GOTA + "uvP = {\n" + "".join(f"  {{{ms}, function() {p.PRONTO}{ESPERA}{x} end}},\n" for ms, x in fases()) + "}\n"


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
    trecho = re.sub(r"Golpe Crítico.*?causou \d+ de dano", "", trecho)  # o critico dobra: o minimo de 1 sai 2, e isso e o certo (29/12/2026)
    return [(int(a), int(b), int(c)) for a, b, c in re.findall(re.escape(nome) + r": Roll:(\d+) +\+DamageMod.*?\+Strength:(-?\d+).*?" + re.escape(nome) + r" causou (\d+) de dano", trecho)]


def comparar(s, fraco, niveis):
    """niveis = (experiencia para o proximo nivel, para o seguinte) de quem ganhou de uma vez"""
    (_, x0), _, (_, x2) = (s[q] for q in PARADAS[:3])
    salvou = [VEZES - (s[a][0] - s[b][0]) for a, b in zip(PARADAS, PARADAS[1:])]
    out = []

    def conta(nome, esperado, medido, folga):
        out.append((nome, f"{esperado} de {VEZES}", medido, medido is not None and abs(medido - esperado) <= folga))
    pediu = salvou[0] > 0  # com 11 nenhuma foi salva: a magia nao pediu salvamento, e nada se mede
    for nome, livro, n, folga in (("salvamento 11", VEZES // 2, salvou[0], 25), ("salvamento 40: so o 20 passa", VEZES // 20, salvou[1], 9),
                                  ("salvamento 1: so o 1 falha", VEZES - VEZES // 20, salvou[2], 9), ("salvamento 1 com +10 de bonus", VEZES - VEZES // 20, salvou[3], 9)):
        conta(nome + ": magias salvas", livro, n if pediu else None, folga)  # folga perto de 3 desvios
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
    if (n := log.count("UVREF GOTAS todas")) != len(PARADAS) - 1:
        print(f"SEM PROVA: {n} de {len(PARADAS) - 1} levas de magias acabaram; a que faltou contaria como salva")
        return 2
    quem = next(n for n, c in mc.nomes(v.gam_de(mc.ida.equipe()).read_bytes()).items() if c == "ladrao")
    linhas = comparar(s, golpes(log, quem), niveis(a.copia, s["antes"][1]))
    for regra, livro, medido, igual in linhas:
        print("SEM MEDIDA" if medido is None else "igual    " if igual else "DIFERENTE", "|", regra, "| livro:", livro, "| jogo:", medido)
    return 2 if any(z[2] is None for z in linhas) else 0


if __name__ == "__main__":
    sys.exit(main())
