#!/usr/bin/env python3
"""medir_regras_combate.py - P276, numa COPIA: regras de ataque do Player's Handbook, lidas na conta que o proprio motor escreve de cada golpe.

Com "Extra Feedback" ligado, o registro da tela traz o dado, a pericia, a Forca, a mao, o alcance e o alvo invisivel. Seis em volta de um alvo que nao morre, cada um com uma
arma que NAO aprendeu, em sete etapas: sem armadura, blindado, arremessando adaga, com uma adaga em cada mao, atacante invisivel, atacante cego e alvo atordoado.
Golpe que acerta e seguido da conta do dano: dai sai o que o 1 e o 20 fazem. O registro usa nomes de gente; aqui so sai a classe.
Uso: python3 medir_regras_combate.py COPIA_DO_JOGO DESTINO [--tph ARQUIVO.tph ...] [--so-comparar]   (~7 min)
     --tph: poe os itens e a STYLBONU que o .tph muda so durante a partida (duas_armas.tph, forca_arremesso.tph)
Saida 0 = tudo medido (a linha diz se e igual ao livro); 2 = alguma regra ficou sem medida.
"""
import argparse
import re
import struct
import sys
from collections import Counter, defaultdict
from pathlib import Path

import medir_regras_vida as mv
import provar_convidado_luta as luta

d, p, r, v, ida, des = luta.d, luta.p, luta.r, luta.v, luta.ida, mv.des
ALVO, ONDE = "Ogre", (1310, 500)
ETAPA = 42000
VOLTA = ((-70, 0), (70, 0), (0, -50), (0, 50), (-55, 40), (55, 40))  # em volta do alvo, na rua onde a prova da luta ja mostrou que se chega
# quem ataca (nome nos roteiros), classe, arma que ele nao aprendeu, penalidade do livro
GENTE = (("UVT0", "druida", "DAGG01", -3), ("UVT1", "ladrao", "DAGG01", -3), ("UVT2", "clerigo", "BLUN04", -3), ("UVT3", "guerreiro", "SW1H01", -2), ("UVT4", "guerreiro 2", "SW1H01", -2), ("DYNAHEIR", "maga", "STAF01", -5))
ETAPAS = ("nu", "blindado", "arremesso", "duas", "invisivel", "cegos", "atordoado")  # atordoado por ultimo: contra ele o motor nem joga o dado
ARREMESSO, DUAS = "DAGG05", ("UVT1", "UVT3", "UVT4")  # quem pode lutar com duas armas: ladrao e guerreiros
OUVE = """
uvVisto = ''
uvTickOuve = uvTick
function uvTick()
  local t = worldMessageBoxText or ''
  if t ~= uvVisto then
    local novo = t
    if t:sub(1, #uvVisto) == uvVisto then novo = t:sub(#uvVisto + 1)
    else  -- o quadro corta o comeco quando enche: vale a ULTIMA vez que o fim antigo aparece
      local fim, i, z = uvVisto:sub(-300), 0, nil
      while #fim > 0 do
        local a, b = t:find(fim, i + 1, true)
        if not a then break end
        i, z = a, b
      end
      if z then novo = t:sub(z + 1) end
    end
    uvLog('REG ' .. (novo:gsub('[\\r\\n]+', ' // ')))
    uvVisto = t
  end
  return uvTickOuve()
end
"""


def magias():
    return {"UVRCEGO": des.magia(74, 0, 0), "UVRSOME": des.magia(20, 0, 0),
            **{n: luta.no_alvo(b) for n, b in {"UVRVIVE": des.magia(208, 1, 0), "UVRABRE": des.magia(0, -30, 0), "UVRBLIND": des.magia(0, 80, 0), "UVRATORD": des.magia(45, 0, 0)}.items()}}


def fases():
    ev = r.eval_

    def em(quem, *acoes):
        return " ".join(ev(f'ActionOverride("{quem}",{a})') for a in acoes)

    def no_alvo(*spl):
        return em("UVT0", *(f'ApplySpellRES("{s}","{ALVO}")' for s in spl))

    def todos(faz):
        return " ".join(em(q, *faz(q, a)) for q, _, a, _ in GENTE)
    x, y = ONDE
    cria, vira = d.fases()[1:3]
    parado = [f'ChangeAIScript("",{n})' for n in ("OVERRIDE", "CLASS", "RACE", "GENERAL", "DEFAULT")]
    alvo = f"C:CreateCreature('OGRE01') {em(ALVO, *parado, f'JumpToPoint([{x}.{y}])')} {no_alvo('UVRVIVE', 'UVRABRE')} " + ev(f"MoveViewPoint([{x}.{y}],INSTANT)")
    perto = " ".join(em(q, "ClearActions(Myself)", f"JumpToPoint([{x + a}.{y + b}])") for (q, *_), (a, b) in zip(GENTE, VOLTA))

    def pega(item, lugar="SLOT_WEAPON0"):
        return (f'XEquipItem("{item}",Myself,{lugar},EQUIP)', "SelectWeaponAbility(SLOT_WEAPON0,0)")

    def etapa(nome, antes=""):
        return [(3000, f"{antes} {perto}"), (ETAPA, f"uvLog('ETAPA {nome}') " + todos(lambda q, a: (f'Attack("{ALVO}")',)))]
    return [(cria[0], cria[1]), (vira[0], vira[1]), (4000, "if game:GetPartyAI() then game:ToggleAI() end " + alvo), (3000, todos(lambda q, a: (f'CreateItem("{a}",1,0,0)',))),
            (4000, todos(lambda q, a: pega(a))), *etapa("nu"), *etapa("blindado", no_alvo("UVRBLIND") + " " + todos(lambda q, a: pega(a))),
            (3000, todos(lambda q, a: (f'CreateItem("{ARREMESSO}",40,0,0)',))), *etapa("arremesso", todos(lambda q, a: pega(ARREMESSO))),
            (3000, " ".join(em(q, 'CreateItem("DAGG01",1,0,0)', 'CreateItem("DAGG02",1,0,0)') for q in DUAS)),
            *etapa("duas", " ".join(em(q, *pega("DAGG01"), 'XEquipItem("DAGG02",Myself,SLOT_SHIELD,EQUIP)') for q in DUAS)),
            *etapa("invisivel", todos(lambda q, a: ('ApplySpellRES("UVRSOME",Myself)',))), *etapa("cegos", todos(lambda q, a: ('ApplySpellRES("UVRCEGO",Myself)',))),
            *etapa("atordoado", no_alvo("UVRATORD")),
            (1000, "uvLog('ETAPA fim') uvLog('fim')")]


def lua():
    return r.MOTOR + OUVE + "uvP = {\n" + "".join(f"  {{{ms}, function() {p.PRONTO}{x} end}},\n" for ms, x in fases()) + "}\n"


def passos():
    fs = fases()
    mostra = [i for i, (_, x) in enumerate(fs, 1) if "uvLog('ETAPA" in x]
    return (v.ABRE + "".join(f"log:UVREF.fase.{i}[.] espera:20 foto:{nome} " for nome, i in zip(ETAPAS, mostra)) + f"pula:UVREF.fase.{len(fs)}[.]").split()


NUM = r"([+-]?\d+)"


def registro(log, quem):
    """[(etapa, classe, {parte: valor}, acertou?)] de cada golpe de quem esta em `quem` ({nome: classe}); a conta do dano logo depois diz que acertou"""
    out, onde = [], None
    for x in log.splitlines():
        if m := re.search(r"UVREF ETAPA (\w+)", x):
            onde = m[1]
        elif onde and (m := re.search(r"UVREF REG (.*)", x)):
            for y in re.sub(r"\^0x[0-9A-Fa-f]{8}|\^-", "", m[1]).split("//"):
                nome, _, resto = y.strip().partition(": ")
                if nome not in quem or not resto.startswith("Roll:"):
                    continue
                conta = {k.strip(): int(n) for k, n in re.findall(r"([A-Z][A-Za-z ]*?) ?:?" + NUM, resto)}
                if "DamageMod" in conta:
                    ult = next((g for g in reversed(out) if g[1] == quem[nome]), None)
                    if ult and ult[3] is None and ult[0] == onde:
                        ult[3], ult[4] = True, conta
                    else:  # dano sem jogada antes: acertou sem dado
                        out.append([onde, quem[nome], {}, True, conta])
                else:
                    out.append([onde, quem[nome], conta, None, {}])
    return [(o, q, c, bool(a), dano) for o, q, c, a, dano in out]


def nomes(gam):
    """{nome na tela: classe} dos seis da prova: o nome de cada vaga esta no save"""
    o, n = struct.unpack_from("<II", gam, 0x20)
    vagas = {struct.unpack_from("<H", gam, e + 2)[0]: gam[e + 0xC0:e + 0xE0].split(b"\0")[0].decode("utf-8", "replace") for e in range(o, o + 352 * n, 352)}
    return {vagas.get(int(q[3:]) + 1) if q.startswith("UVT") else q.capitalize(): classe for q, classe, *_ in GENTE}


def valores(golpes, etapa, parte, dano=False):
    """{classe: valores vistos} de uma parte da conta, numa etapa"""
    out = defaultdict(set)
    for o, q, c, _, dn in golpes:
        c = dn if dano else c
        if o == etapa and parte in c:
            out[q].add(c[parte])
    return {q: sorted(x) for q, x in out.items()}


PARTES = ("Weapon Bonus", "Proficiency", "STR", "STREX", "Dex", "Missile", "Melee bonus", "Fist bonus", "Racial", "Effects")


def multa(golpes, mao):
    """{classe: [valores]}: o que o estilo de duas armas tira da mao; o motor da o total da mao e as partes, e a multa e a diferenca"""
    out = defaultdict(set)
    for o, q, c, _, _ in golpes:
        if o == "duas" and mao in c and "Missile" not in c and q in ("ladrao", "guerreiro", "guerreiro 2"):
            out[q].add(c[mao] - sum(c.get(x, 0) for x in PARTES))
    return {q: sorted(x) for q, x in out.items()}


def comparar(golpes):
    """[(regra, livro, medido, igual?)]; medido None = sem golpe para dizer"""
    out = []
    pen = valores(golpes, "nu", "Proficiency")
    for _, classe, _, livro in GENTE:
        out.append((f"arma que nao aprendeu, {classe}", livro, pen.get(classe), livro in pen.get(classe, ())))  # outro numero ao lado: golpe com o punho ou a arma de antes
    for nome, dado, certo in (("o 1 erra sempre", 1, False), ("o 20 acerta sempre", 20, True)):
        vistos = [a for o, _, c, a, _ in golpes if c.get("Roll") == dado and o in ("nu", "blindado")]
        out.append((nome, "acerta" if certo else "erra", f"{sum(vistos)} acertos em {len(vistos)}" if vistos else None, set(vistos) == {certo}))
    tonto = ["Roll" in c for o, _, c, _, _ in golpes if o == "atordoado"]
    out.append(("alvo atordoado", "+4 no acerto, com jogada", f"{tonto.count(False)} de {len(tonto)} golpes acertaram sem jogada" if tonto else None, bool(tonto) and all(tonto)))
    joga = [g for g in golpes if g[0] == "arremesso" and "Missile" in g[2]]
    forca = {q: sorted({c.get("STR", 0) + c.get("STREX", 0) for _, w, c, _, _ in joga if w == q}) for q in {g[1] for g in joga}}
    out.append(("adaga arremessada, Forca no acerto", "a da ficha", forca or None, any(any(n) for n in forca.values())))
    x = valores(golpes, "arremesso", "Strength", True)
    out.append(("adaga arremessada, Forca no dano", "a da ficha", x or None, any(any(n) for n in x.values())))
    for mao, livro in (("Right", -2), ("Left", -4)):
        x = multa(golpes, mao)
        out.append((f"duas armas sem ponto no estilo, mao {'principal' if mao == 'Right' else 'segunda'}", livro, x or None, bool(x) and all(n == [livro] for n in x.values())))
    for etapa, parte in (("invisivel", "Invisible"), ("cegos", "Invisible Target")):
        x = valores(golpes, etapa, parte)
        out.append((f"atacante {etapa.rstrip('s')}: {parte}", {"invisivel": 2, "cegos": -4}[etapa], x or None, None))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--tph", type=Path, nargs="*", default=[])
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    ov, velho = a.copia / "override", {}
    if not a.so_comparar:
        try:
            for f in a.tph:
                for nome, b in posto(a.copia, f).items():
                    alvo = next((z for z in ov.iterdir() if z.name.lower() == nome), ov / nome)
                    velho.setdefault(alvo, alvo.read_bytes() if alvo.exists() else None)
                    alvo.write_bytes(b)
            if not mv.jogar(a, magias(), lua(), passos()):
                return 2
        finally:
            for alvo, b in velho.items():
                alvo.write_bytes(b) if b is not None else alvo.unlink(missing_ok=True)
    log = (a.destino / "partida/jogo.log").read_text(encoding="utf-8", errors="replace")
    print(*re.findall(r"UVREF ERRO.*", log), sep="\n")
    golpes = registro(log, nomes(v.gam_de(ida.equipe()).read_bytes()))
    for nome in ETAPAS:
        print(nome, "golpes:", dict(Counter(q for o, q, *_ in golpes if o == nome)), "acertos:", sum(x[3] for x in golpes if x[0] == nome))
    linhas = comparar(golpes)
    for regra, livro, medido, igual in linhas:
        print("SEM MEDIDA" if medido is None else {True: "igual    ", False: "DIFERENTE", None: "medido   "}[igual], "|", regra, "| livro:", livro, "| jogo:", medido)
    return 2 if any(z[2] is None for z in linhas) else 0


MUDA = {"duas_armas.tph": ("stylbonu.2da",), "forca_arremesso.tph": ("dagg05.itm",)}  # o que cada conserto muda do que esta prova usa


def posto(copia, tph):
    """{arquivo: bytes} do conserto `tph` nesta copia, feito num jogo de rascunho"""
    import roteiro_consertado as rc
    novo = rc.consertar(copia, tph, ("bd0103",), outros=MUDA[tph.name])
    return {n: novo[n][0] for n in MUDA[tph.name]}


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
