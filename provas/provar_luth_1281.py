#!/usr/bin/env python3
"""provar_luth_1281.py - numa COPIA: a equipe vence, fala com Luth na taverna, deixa itens e ouro com ele, diz "ainda nao", fala de novo e volta a saga? (P282, P284, P287; pc-linux, 27/12/2026)

A ida e a de verdade (provar_ida_ao_vale.py: criados, convidados, familiares). No lugar da cena que a prova da EET dispara, quem pede a volta e a conversa do univo_vidente (fatia 3).
O heroi ganha no Vale 40 flechas, uma varinha com 3 cargas, 5 pocoes e um amuleto; tudo vai ao bau, e o ouro tambem.
Uso: ~/.cache/eet-vaga.sh python3 provar_luth_1281.py COPIA DESTINO [--so-comparar] [--sem-convidados] [--sem-familiares]      ~5 min
Saida 0 = bau e ouro com ele no save da volta, "ainda nao" nao viajou, e a equipe voltou inteira; 1 = nao; 2 = sem prova
"""
import argparse
import re
import sys
import tempfile
from pathlib import Path

import provar_bau_luth as b
import provar_ida_ao_vale as t

sys.path.insert(0, str(Path(__file__).with_name("univo_vidente")))
from instalar import na_copia  # noqa: E402

E, ROTA = t.r.eval_, t.vi.ROTAS[False]
DADOS = [(n, q) for n, q in b.DADOS if not n.startswith("BAG")] + [("AMUL14", 0)]
OURO, PREMIO = 777, 10000
NA_MAO, BOLSA = "SW1H05", "BAG02"  # ganhos depois de fechar o bau: a espada o conduto toma, a bolsa Luth guarda (fatia 2)
FALA = E('ActionOverride("uvluth1",StartDialogNoSet(Player1))')
# cada etapa: o que responder. A resposta mais especifica fica por ultimo no menu e ganha (uvFala olha de baixo para cima)
DEIXA = "'Para casa', 'Longe', 'Temos coisas', 'Para quem vier', 'Vai demorar'"
PEDE_OURO = "'Guarde também o ouro'"
FICA = "'só isso. Obrigado', 'Ainda não. Há o que fazer'"
VAI = "'só isso. Obrigado', 'Esperar a última noite'"


NO_BAU = ("uvPoe()", "OnSellItemButtonClick", "uvLog('fecha.')")  # com o bau aberto a tela nao e a do mundo, e o relogio das outras fases para (luth/v6, 27/12)


# a tela fechada derruba o jogo neste botao (EET 0232, 27/12): so aperta com o bau aberto
DEPOSITA = "if e:GetActiveEngine() == storeScreen then uvLog('deposita') storeScreen:OnSellItemButtonClick() else uvLog('ERRO o bau fechou antes do deposito') end"
VIGIA = "t - uvForaDoMundo > 10000"  # o vigia das telas esquecidas (provar_ida_ao_vale.PULSO) fechava o bau antes do deposito (luth/v7, 27/12)
FIM = "Infinity_GetScriptVarInt('FC_GLOBAL_IWD_VARIABLE') ~= %d"


def sem_vigia(texto, n):
    """o vigia deixa o bau em paz, e o save da volta espera o velho acabar de devolver (UVLUTHR volta a 0)"""
    assert VIGIA in texto and FIM % (6 * n) in texto, "a prova da ida mudou: acertar esta"
    return texto.replace(VIGIA, VIGIA + " and e:GetActiveEngine() ~= storeScreen").replace(FIM % (6 * n), FIM % (6 * n) + " or Infinity_GetScriptVarInt('UVLUTHR') ~= 0")


def etapas():
    """[(ms, Lua)] no lugar da cena da volta"""
    salva = lambda n: (4000, f"uvLog('{n}.') " + E("SaveGame(1)"))  # noqa: E731
    da = " ".join(E(f'GiveItemCreate("{n}",Player1,{q},0,0)') for n, q in DADOS) + " " + E(f"GiveGoldForce({OURO})")
    return [(6000, " ".join(E(f'SetGlobal("{g}","GLOBAL",1)') for g in ROTA["fim"]) + " " + E('SetGlobal("UVTEMPO","GLOBAL",1)') + " " + da),
            (4000, "uvLog('luth ' .. tostring(Infinity_GetScriptVarInt('UVLUTH1')))"),
            (2000, f"uvAcha = {{{DEIXA}}} " + FALA), (12000, "uvPoe()"), (3000, DEPOSITA), (3000, f"uvAcha = {{{PEDE_OURO}}} uvLog('fecha.')"),
            (14000, f"uvAcha = {{{FICA}}} uvLog('ouro ' .. tostring(Infinity_GetScriptVarInt('UVOURO1')))"), (2000, FALA), (12000, "uvLog('ficou') " + E(f'GiveItemCreate("{NA_MAO}",Player2,1,0,0)') + " " + E(f'GiveItemCreate("{BOLSA}",Player2,1,0,0)') + " " + E("GiveGoldForce(55)")), salva("ficou"),
            (4000, f"uvAcha = {{{VAI}, 'lá antes de partir'}} uvLog('pede') " + FALA)]


def fases(**quem):
    f = t.fases(ROTA, **quem)
    i = next(k for k, (_, x) in enumerate(f) if f'StartCutScene("{ROTA["cena"]}")' in x)
    return f[:i] + [(8000, "uvLog('comeca')"), *etapas()] + f[i + 1:]


def lua(**quem):
    base = t.lua(ROTA, **quem)
    return sem_vigia(base[:base.index("uvP = {")] + b.LUA + "uvP = {\n" + "".join(f"  {{{ms}, function() {'' if any(z in x for z in NO_BAU) else t.p.PRONTO}{x} end}},\n" for ms, x in fases(**quem)) + "}\n", 1)


def passos():
    ida = " ".join(t.passos(ROTA)).split("foto:chegada saves:chegada,0")[0]
    return (ida + "foto:chegada saves:chegada,0 log:UVREF.comeca log:UVREF.luth espera:2 foto:luth log:UVREF.deposita espera:1 foto:bau "
            f"log:UVREF.fecha[.] clique:{b.co.PRONTO} log:UVREF.ouro espera:2 foto:ouro log:UVREF.ficou[.] espera:4 foto:ficou saves:ficou,0 log:UVREF.pede espera:40 foto:voltando espera:20 foto:voltou " + f"clique:{b.co.PRONTO} "
            + "log:UVREF.fim espera:3 foto:volta saves:volta,0").split()


def ler(save):
    s = b.pas.ler_sav(b.pas.arquivo(save, "baldur.sav").read_bytes())
    x, g = b.pas.ler(save), t.p.ler(save)
    return {"area": x["area"].upper(), "equipe": len(x["fichas"]), "ouro": x["ouro"], "globais": {k.lower(): v for k, v in g["globais"].items()}, "cinco": {k: y["area"].upper() for k, y in t.os_cinco(g).items()},
            "itens": {i.upper() for i in x["itens"]}, "bau": b.da_loja(s["UVBAU1.STO"]) if "UVBAU1.STO" in s else {}}


def julgar(x, log, cinco=5):
    if falta := [n for n in ("antes", "chegada", "ficou", "volta") if n not in x]:
        return [f"SEM PROVA: a partida nao chegou a {falta[0]}"]
    ruim = [f"o Lua errou: {z}" for z in re.findall(r"UVREF ERRO (.*)", log)[:2]]
    for n, area in (("chegada", "ID1006"), ("ficou", "ID1006"), ("volta", ROTA["de"])):
        if x[n]["area"] != area:
            ruim.append(f"{n}: a equipe esta em {x[n]['area']}, esperava {area}")
        if fora := {k: a for k, a in x[n]["cinco"].items() if a != area}:
            ruim.append(f"{n}: ficaram para tras {fora}")
        if x[n]["equipe"] != x["chegada"]["equipe"] or len(x[n]["cinco"]) != cinco:
            ruim.append(f"{n}: {x[n]['equipe']} na equipe e {len(x[n]['cinco'])} convidados e familiares")
    for n in ("ficou", "volta"):
        ruim += [f"{n}: nao esta no bau: {i}" for i, _q in DADOS if i not in {z[0] for z in x[n]["bau"]}]
    g = x["volta"]["globais"]
    guardou = x["ficou"]["globais"].get("uvouro1", 0)
    if guardou < OURO:
        ruim.append(f"o ouro com Luth e {guardou}, esperava {OURO} ou mais")
    if g.get("uvouro1", 0) or x["volta"]["ouro"] != x["antes"]["ouro"] + guardou + PREMIO:
        ruim.append(f"a equipe voltou com {x['volta']['ouro']} de ouro, esperava {x['antes']['ouro']} de antes, {guardou} guardados e {PREMIO} de recompensa; ainda com ele {g.get('uvouro1', 0)}")
    if x["ficou"]["ouro"] != 55:
        ruim.append(f"depois de contar o ouro sobrou com a equipe {x['ficou']['ouro'] - 55}")
    if falta := {NA_MAO, BOLSA} - x["ficou"]["itens"]:
        return [f"SEM PROVA: a equipe nao recebeu {sorted(falta)}"]
    if NA_MAO in x["volta"]["itens"]:
        ruim.append(f"o conduto nao tomou {NA_MAO}")
    if BOLSA not in x["volta"]["itens"] or g.get(f"uvb1{BOLSA.lower()}") != 0:
        ruim.append(f"o velho nao devolveu a bolsa; marca {g.get(f'uvb1{BOLSA.lower()}')}")
    if "UVLIVR6" not in x["volta"]["itens"]:
        ruim.append("o livro do Vale nao voltou com a equipe")
    if x["volta"]["bau"] != x["ficou"]["bau"]:
        ruim.append("o bau mudou durante a volta")
    return ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=t.BASE)
    ap.add_argument("--equipe", type=Path, default=t.equipe())
    ap.add_argument("--sem-convidados", action="store_true")
    ap.add_argument("--sem-familiares", action="store_true")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        with tempfile.TemporaryDirectory(dir=Path.home() / ".cache") as tmp, na_copia(a.copia, Path(tmp) / "jogo"):
            t.p.jogar(a, lua(convidados=not a.sem_convidados, familiares=not a.sem_familiares), passos(), 4)
    registro = a.destino / "partida" / "jogo.log"
    if not registro.is_file():
        print(f"SEM PROVA: não há jogo.log em {registro.parent}")
        return 2
    log = registro.read_text(encoding="utf-8", errors="replace")
    x = {n: ler(s) for n in ("antes", "chegada", "ficou", "volta") if (s := b.ultimo(a.destino / "partida" / n))}
    for n, z in x.items():
        print(f"{n}: {z['area']}, {z['equipe']} na equipe, {z['cinco']}, ouro {z['ouro']}, com Luth {z['globais'].get('uvouro1', 0)}, bau {sorted(z['bau'])}")
    ruim = julgar(x, log, 2 * (not a.sem_convidados) + 3 * (not a.sem_familiares))
    print(*ruim or ["guardou itens e ouro com Luth, ficou quando quis e voltou pela conversa"], sep="\n")
    return 2 if any(z.startswith("SEM PROVA") for z in ruim) else int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
