#!/usr/bin/env python3
"""provar_neera_sai.py - P33, P228, numa COPIA com 6 na equipe e a Neera convidada: (1) sai pela tela de reformar a equipe; (2) e chamada de volta como convidada; (3) morre: continua convidada, para o templo a trazer?
A saida pela conversa e do provar_convite.py da EET. Le no save: alianca, conversa que ficou com ela, UVCONVNEERA, NEERAPARTY; no log, a lista de convidados.
Uso: ~/.cache/eet-vaga.sh python3 provar_neera_sai.py COPIA DESTINO [--so-comparar]     ~3 min, com UVABRIU_SO = as bibliotecas do jogo de verdade
Saida 0 = tudo certo; 1 = diferente; 2 = sem prova
"""
import argparse
import re
import sys
from pathlib import Path

import provar_ida_ao_vale as ida  # noqa: E402  (poe o caminho da EET)
import provar_convite as cv  # noqa: E402
import provar_saida_convidado as sc  # noqa: E402

p, r, v = cv.p, cv.r, cv.v
PARADAS = ("antes", "convidada", "tela", "volta", "morta")
QUEM = "uvLog('lista {} ' .. (function() local t = {{}} for _, x in ipairs(uvConvidados()) do t[#t + 1] = string.upper(x.retrato) .. '=' .. x.vida end return #t .. ' ' .. table.concat(t, ' ') end)())"


def fases():
    """[(ms de folga DEPOIS, so no mundo?, Lua)]"""
    ev = r.eval_
    ate = cv.fases()[:4]  # ate ela aceitar o convite; a primeira etapa e a que cria o uvC
    salva = lambda n: (6000, True, QUEM.format(n) + " " + p.OLHA + ev("SaveGame(1)"))  # noqa: E731
    fala = ev('ActionOverride("NEERA",StartDialogNoSet(Player1))')
    return [*((ms, True, x) for ms, x in ate), salva("convidada"),
            (2500, True, "e:SelectEngine(characterScreen)"), (3000, False, "characterScreen:OnReformPartyButtonClick()"), (1500, False, "uvAcha = {'encontremos novamente'} uvSai('NEERA')"),
            (8000, False, "uvFalas = 0 worldScreen:OnPickPartyDoneButtonClick()"),
            # colada no grupo a despedida pode ficar na fila ate o heroi andar (provar_despedida.py, 27/12); e ela que zera NEERAPARTY, como no jogo original
            (15000, True, "uvLog('sem andar ' .. uvFalas .. ' ') " + ev("ActionOverride(Player1,MoveToPoint([700.500]))")),
            (10000, True, "uvLog('andando ' .. uvFalas .. ' ') if uvFalas == 0 then " + fala + " end"), salva("tela"),
            (12000, True, "uvAcha = {'como convidada'} " + fala), salva("volta"), (7000, True, ev('Kill("NEERA")')), salva("morta"), (1000, True, "uvLog('fim')")]


def lua():
    return r.MOTOR + cv.FALA.replace("uvLog('responde '", "uvFalas = (uvFalas or 0) + 1 uvLog('responde '") + sc.TIRA + "uvP = {\n" + "".join(f"  {{{ms}, function() {p.PRONTO if mundo else ''}{x} end}},\n" for ms, mundo, x in fases()) + "}\n"


def passos():
    t, nomes = v.ABRE, iter(PARADAS)
    for i, (_, _, x) in enumerate(fases(), 1):
        t += f"log:UVREF.fase.{i}[.] " * 2
        if "SaveGame" in x:
            n = next(nomes)
            t += f"espera:3 foto:{n} saves:{n},0 "
    return t.split()


def comparar(s, log):
    """s = {parada: (ficha dela fora da equipe ou None, globais)}"""
    ruim = []

    def cobra(certo, texto):
        if not certo:
            ruim.append(texto)
    listas = {n: x for n, x in re.findall(r"UVREF lista (\w+) (\d+[^\r\n]*)", log)}
    if not s["convidada"][0] or s["convidada"][0]["ea"] != cv.FAMILIAR:
        return ["SEM PROVA: ela nao virou convidada"]
    if faltam := [q for q in ("tela", "volta", "morta") if q not in listas]:
        return [f"SEM PROVA: a lista de convidados nao foi ao log em {', '.join(faltam)}"]  # sem a linha, "ela nao esta na lista" passava sozinho (Duet, 27/12)
    for quando, dentro in (("tela", 0), ("volta", 1)):
        x, g = s[quando]
        if not x:
            ruim.append(f"{quando}: ela sumiu do save")
            continue
        cobra(x["ea"] == (cv.FAMILIAR if dentro else cv.NEUTRO), f"{quando}: alianca {x['ea']}")
        cobra(("NEERA" in listas.get(quando, "")) == bool(dentro), f"{quando}: lista de convidados {listas.get(quando)}")
        for n in ("uvconvneera", "neeraparty"):
            cobra(g.get(n, 0) == dentro, f"{quando}: {n.upper()} = {g.get(n, 0)}, esperava {dentro}")
        cobra(x["fala"].upper().startswith("NEERAJ" if dentro else "NEERAP"), f"{quando}: conversa {x['fala']}")
    cobra(re.search(r"NEERA\w*=(0|-\d+)", listas.get("morta", "")), f"morta: ela devia continuar na lista, para o templo a trazer: {listas.get('morta')}")
    return ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        a.base, a.equipe = ida.BASE, ida.equipe()
        p.jogar(a, lua(), passos(), 5)
    registro = a.destino / "partida/jogo.log"
    if not registro.is_file():  # sem partida nao ha o que julgar: saida 2, e nao o erro do Python, que sai 1 e parece defeito do jogo
        print(f"SEM PROVA: nao ha registro da partida em {registro}")
        return 2
    log = registro.read_text(encoding="utf-8", errors="replace")
    print(*re.findall(r"UVREF ((?:lista|sem andar|andando|escolha|tirou|responde|ERRO).*)", re.sub(r"\^0x[0-9A-Fa-f]{8}|\^-", "", log)), sep="\n")
    s = {}
    for n in PARADAS:
        if not (q := v.ultimo(a.destino / "partida" / n)):
            print(f"SEM PROVA: a partida nao chegou a {n}")
            return 2
        x = p.ler(q)
        s[n] = (x["fora"].get("NEERA"), x["globais"])
        print(n, {k: s[n][0][k] for k in ("area", "vida", "ea", "fala")} if s[n][0] else None, {k: z for k, z in s[n][1].items() if k in ("uvconvneera", "neeraparty")})
    ruim = comparar(s, log)
    print(*ruim or ["a Neera sai pela tela, volta como convidada e, morta, continua com a equipe"], sep="\n")
    return 2 if any(x.startswith("SEM PROVA") for x in ruim) else int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
