#!/usr/bin/env python3
"""provar_fossos.py - P5 e P6, numa COPIA com o componente 880: do fim dos Fossos Negros (Black Pits) ao comeco do BG1 com a mesma equipe.

Parte da gravacao automatica do proprio Rafael no fim dos Fossos (Baeloth derrotado, seis pessoas; so a COPIA dela e usada). O Najim conversa, a prova
escolhe a resposta nova, e a equipe tem de chegar a Fortaleza da Vela (BG2600) com os mesmos itens (dentro das bolsas tambem), ouro, XP, niveis e abates.
Uso: python3 ferramentas/provar_fossos.py COPIA DESTINO [--save SAVE] [--base X e --equipe X, ignorados] [--so-comparar]   (~2 min)
Saida 0 = tudo certo; 1 = perdeu ou mudou algo; 2 = a partida nao acabou.
"""
import argparse
import re
import shutil
import signal
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from devolve import devolve, lembra  # noqa: E402
import comparar_personagem as c  # noqa: E402
import provar_convite as conv  # noqa: E402
import provar_familiar as p  # noqa: E402
import provar_passagem as pas  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402

FALA = "Fortaleza da Vela"
PARADAS = (("antes", "OH9310"), ("chegada", "BG2600"))
TIRADOS = {"bprng1"}  # o Anel Escravo: Candlekeep o recolhe, e assim que o original quer


def achar_save():
    ps = sorted(Path.home().glob("Jogos/_saves-do-windows/*/bpsave/000000000-*Autom*"))
    return ps[0] if ps else None


def fases():
    ev = r.eval_
    salva = p.OLHA + ev("SaveGame(1)")
    espera = "if Infinity_GetScriptVarInt('UVFOSSOS') ~= 2 then uvN = uvN - 1 uvQ = Infinity_GetClockTicks() + 1000 return end "
    bolsa = " ".join(ev(f'ActionOverride(Player{i},CreateItem("BAG01",0,0,0))') for i in (4,))
    return [(3000, bolsa), (6000, salva), (15000, ev('ActionOverride("BPNAJIM",StartDialogNoSet(Player1))')), (6000, espera + salva), (1000, "uvLog('fim')")]


def lua():
    fala = re.sub(r"uvAcha = \{.*?\}", lambda _: f"uvAcha = {{'{FALA}'}}", conv.FALA, count=1)
    return r.MOTOR + fala + "uvP = {\n" + "".join(f"  {{{ms}, function() {p.PRONTO}{x} end}},\n" for ms, x in fases()) + "}\n"


def bolsas(save, itens):
    """{bolsa que a equipe carrega: o que tem dentro}; a bolsa nunca aberta nao esta no save, e continua como o jogo a fez"""
    s = pas.ler_sav(pas.arquivo(save, "baldur.sav").read_bytes())
    nomes = {(i[0] if isinstance(i, tuple) else i).upper() for i in itens}
    return {n: pas.itens_sto(b) for n, b in s.items() if n.endswith(".STO") and n[:-4] in nomes}


def diferencas(a, d, tirados=frozenset()):
    """[o que mudou] entre duas paradas de jogos diferentes: equipe, ficha, XP, abates de sempre, itens, bolsas e ouro"""
    ruim = []
    if list(a["fichas"]) != list(d["fichas"]):
        ruim.append(f"equipe {list(a['fichas'])} -> {list(d['fichas'])}")
    for q, x in a["fichas"].items():
        if y := d["fichas"].get(q):
            ruim += [f"{q}: {t}" for t in c.diferencas(x, y)] + ([f"{q}: xp {x['xp']} -> {y['xp']}"] if x["xp"] != y["xp"] else [])
            # feitos = (o mais forte), (xp e abates do capitulo, xp e abates de sempre): os do capitulo zeram quando o outro jogo comeca
            if (x["feitos"][0], x["feitos"][1][2:]) != (y["feitos"][0], y["feitos"][1][2:]):
                ruim.append(f"{q}: feitos {x['feitos']} -> {y['feitos']}")
    falta = {i: n for i, n in pas.perdidos(a, d, set()).items() if (i[0] if isinstance(i, tuple) else i).lower() not in tirados}
    if not a.get("bolsas"):
        ruim.append("a equipe partiu sem bolsa: a prova nao vale para o que vai dentro dela")
    if falta:
        ruim.append(f"sumiu {falta}")
    for n, x in a.get("bolsas", {}).items():
        if x != d.get("bolsas", {}).get(n):
            ruim.append(f"bolsa {n} mudou: {x} -> {d.get('bolsas', {}).get(n)}")
    if d["ouro"] < a["ouro"]:
        ruim.append(f"ouro {a['ouro']} -> {d['ouro']}")
    return ruim


def comparar(lidas, log):
    ruim = [f"{n}: a equipe esta em {lidas[n]['area']}, esperava {area}" for n, area in PARADAS if lidas[n]["area"] != area]
    return ruim + diferencas(lidas["antes"], lidas["chegada"], TIRADOS) + ([] if re.search("responde .*" + FALA, log) else ["a resposta nova nao apareceu"])


def com_bolsa(copia, base):
    """poe no save `base` o conteudo de uma BAG01 cheia; quem joga ainda precisa dar a bolsa a alguem"""
    sav = pas.arquivo(base, "baldur.sav")
    sav.write_bytes(pas.por_no_sav(sav.read_bytes(), "BAG01.STO", pas.encher(pas.arquivo(copia / "override", "bag01.sto").read_bytes(), pas.NA_BOLSA)))


def ler_paradas(destino, paradas):
    """{nome: leitura} ou None, com uma linha impressa por parada"""
    lidas = {}
    for nome, _ in paradas:
        s = v.ultimo(destino / "partida" / nome)
        if not s:
            print(f"SEM PROVA: a partida nao chegou a {nome}")
            return None
        x = lidas[nome] = pas.ler(s)
        x["bolsas"] = bolsas(s, x["itens"])
        print(nome, x["area"], "ouro", x["ouro"], "itens com a equipe", sum(x["itens"].values()), "bolsas", {n: sum(b.values()) for n, b in x["bolsas"].items()},
              "xp", {q: y["xp"] for q, y in x["fichas"].items()})
    return lidas


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--save", type=Path)
    ap.add_argument("--base")
    ap.add_argument("--equipe")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        save = a.save or achar_save()
        if not save:
            sys.exit("sem a gravacao do fim dos Fossos")
        if not a.copia.resolve().name.startswith("_prova"):
            sys.exit("so roda numa copia chamada _prova-*: mexe no override")
        menu, alvo = a.copia / "override" / "ui.menu", a.copia / "override" / r.LUA
        if alvo.exists():
            sys.exit("outra prova esta usando esta copia")
        shutil.rmtree(a.destino, ignore_errors=True)
        # o save dele nao tem bolsa: entra uma cheia, que a fase 1 da a equipe
        base = a.destino / "base"
        shutil.copytree(save, base)
        com_bolsa(a.copia, base)
        original = lembra(menu)
        from uma_saida import uma_saida
        signal.signal(signal.SIGTERM, uma_saida)
        roteiro = (v.ABRE + "log:UVREF.fase.2[.] espera:4 foto:antes saves:antes,0 log:UVREF.fase.3[.] espera:6 foto:conversa espera:10 foto:texto "
                   "pula:UVREF.fase.4[.] espera:4 foto:chegada saves:chegada,0 log:UVREF.fim foto:fim")
        try:
            alvo.write_text(lua(), encoding="utf-8")
            menu.write_bytes(r.gancho(original.decode("utf-8")).encode("utf-8"))
            v.partida(a.copia, a.destino / "partida", base, "uvN=1", roteiro.split(), ["--sem-depuracao"])
        finally:
            devolve(menu, original)
            alvo.unlink(missing_ok=True)
    lidas = ler_paradas(a.destino, PARADAS)
    if not lidas:
        return 2
    ruim = comparar(lidas, (a.destino / "partida" / "jogo.log").read_text(encoding="utf-8", errors="replace"))
    print(*ruim or ["dos Fossos a Fortaleza da Vela: equipe, niveis, abates, ouro e itens iguais"], sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
