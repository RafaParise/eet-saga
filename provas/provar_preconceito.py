#!/usr/bin/env python3
"""provar_preconceito.py - P301 e P305 em partida, numa COPIA com o 2470: quem estranha a raca comenta depois da conversa, uma vez, e nada mais muda (parise-linux, 30/12/2026)

Cinco pessoas de verdade do jogo, criadas ao lado do heroi. Partida 'racas': heroi drow, Minsc duergar e Dynaheir meia-orc, os dois na equipe. Partida 'humano': as mesmas falas, os tres humanos.
  morador  o heroi fala duas vezes (a 2a nao comenta de novo); a conversa dela poe registro no diario     padre  o Minsc fala      sacerdotisa  a Dynaheir fala
  mercador  e ELE que puxa a conversa com o heroi       lojista  o heroi abre a loja, fecha, e so entao vem o comentario
Pessoa que vai embora no fim da conversa (EscapeArea) nao serve: some do mapa, nao comenta, e falar com ela de novo derruba o jogo (a 1a rodada desta prova, 30/12, 07h26, so com humanos tambem).
A marca uvprec<raca> da ficha de cada um sai do save; as fotos mostram a fala acima da cabeca.
Uso: ~/.cache/eet-vaga.sh python3 provar_preconceito.py COPIA DESTINO [--so-comparar]      ~4 min
Saida 0 = marcas certas nas duas partidas, a loja abriu nas duas e o diario e o mesmo; 1 = algo diferente; 2 = sem prova
"""
import argparse
import sys
from pathlib import Path

from provar_registro_primeiro import diario, linhas_do_log

# papel: (ficha, nome interno, quem fala, lugar, marca esperada com as racas)
GENTE = {"morador": ("DETRAN", "DETRANION", "Player1", (960, 760), "drow"), "padre": ("HELMPR", "HELMPR", '"MINSC"', (1040, 790), "duergar"), "sacerdotisa": ("KELDDA", "KELDDA", '"DYNAHEIR"', (1100, 760), "meioorc"),
         "mercador": ("CRAGMOON", "CRAGMOON", None, (930, 710), "drow"), "lojista": ("HALBAZ", "HALBAZ", "Player1", (1000, 690), "drow")}
RACAS = ("drow", "duergar", "svirf", "meioorc", "goblin", "ogro", "tiefling", "meiodrow", "elfo", "meioelfo", "anao", "halfling", "gnomo")
COMPANHIA = (("MINSC4", "MINSC", (1070, 730), "DWARF", 6), ("DYNAHE4", "DYNAHEIR", (1090, 700), "HALFORC", 0))
FALA = """
uvVez, uvLoja = 0, 0
function uvFala()
  local t = Infinity_GetClockTicks()
  if t - uvVez < 500 then return '' end
  uvVez = t
  local n = #worldPlayerDialogChoices
  if n == 0 then worldScreen:StepDialog() else worldScreen:OnDialogReplyClick(worldPlayerDialogChoices[uvLoja > 0 and 1 or n].marker) end
  return ''
end
"""
BASES = ("OVERRIDE", "CLASS", "RACE", "GENERAL", "DEFAULT")


def cena(E, racas):
    diz = lambda papel: (6000, f"uvLog('diz {papel}.') " + E(f'ActionOverride({GENTE[papel][2]},PlayerDialogue("{GENTE[papel][1]}"))'))  # noqa: E731
    cria = " ".join(E(f'ActionOverride(Player1,CreateCreature("{f}",[{x}.{y}],0))') for f, _, (x, y), *_ in COMPANHIA)
    entra = " ".join(E(f'ActionOverride("{n}",{a})') for _, n, *_ in COMPANHIA for a in ("SetNumTimesTalkedTo(1)", *(f'ChangeAIScript("",{k})' for k in BASES), "JoinParty()"))
    gente = " ".join(E(f'ActionOverride(Player1,CreateCreature("{f}",[{x}.{y}],0))') for f, _, _, (x, y), _ in GENTE.values())
    muda = " ".join([E('ActionOverride(Player1,ChangeRace(Myself,ELF))'), E('ActionOverride(Player1,SetGlobal("SUBRACE","LOCALS",3))'), *(E(f'ActionOverride("{n}",ChangeRace(Myself,{r}))') for _, n, _, r, _ in COMPANHIA),
                     *(E(f'ActionOverride("{n}",SetGlobal("SUBRACE","LOCALS",{s}))') for _, n, _, _, s in COMPANHIA if s)])
    foto = lambda n: (4000, f"uvLog('foto {n}.')")  # noqa: E731
    return [(800, "uvLog('comeca')"), (300, E('ActionOverride("imoen2",DestroySelf())') + " " + E('SetGlobal("TalkedToGorion","GLOBAL",1)')), (2500, cria), (2500, entra), (2000, muda if racas else "uvLog('todos humanos')"), (1500, gente),
            (800, " ".join(E(f'ActionOverride("{d}",MakeGlobalOverride())') for _, d, *_ in GENTE.values())),
            diz("morador"), foto("morador"), (9000, "uvLog('espera')"), diz("morador"), foto("segunda"), diz("padre"), foto("padre"), diz("sacerdotisa"), foto("sacerdotisa"),
            (6000, "uvLog('diz mercador.') " + E('ActionOverride("CRAGMOON",StartDialogueNoSet(Player1))')), foto("mercador"),
            (200, "uvLoja = 1"), diz("lojista"), foto("loja"), (4000, "if e:GetActiveEngine() == storeScreen then uvLog('loja aberta') storeScreen:OnMainDoneButtonClick() end"), foto("lojista"),
            (2500, E("SaveGame(1)")), (4500, "uvLog('salvou.')"), (400, "uvLog('fim')")]


PASSOS = "".join(f"log:UVREF.foto.{n}[.] " * 2 + f"foto:{n} " for n in ("morador", "segunda", "padre", "sacerdotisa", "mercador", "loja", "lojista")) + "log:UVREF.salvou[.] " * 2 + "espera:2 saves:depois,1 log:UVREF.fim"


def julgar(marcas, diarios, base, lojas):
    """marcas = {partida: {papel: {raca: valor} ou None}}, diarios = {partida: [numeros]}, lojas = {partida: abriu?}"""
    falta = [f"{p}/{x}" for p, m in marcas.items() for x, v in m.items() if v is None]
    if falta:
        return [f"SEM PROVA: fora do save: {', '.join(falta)}"], 2
    casos = []
    for papel, (*_, quer) in GENTE.items():
        casos.append((f"racas: {papel} estranha {quer}", {r: v for r, v in marcas["racas"][papel].items() if v}, {quer: 1}))
        casos.append((f"humano: {papel} nada diz", {r: v for r, v in marcas["humano"][papel].items() if v}, {}))
    novos = {p: sorted(x for x in d if x not in base) for p, d in diarios.items()}
    casos += [("a loja abriu nas duas", lojas, {"racas": True, "humano": True}), ("o diario e o mesmo nas duas, com registro novo", (novos["racas"] == novos["humano"], bool(novos["humano"])), (True, True))]
    return [f"{'certo    ' if t == q else 'DIFERENTE'} {n}: {t if t != {} else 'nada'}" + ("" if t == q else f" (devia {q or 'nada'})") for n, t, q in casos], int(any(t != q for _, t, q in casos))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia, a.destino = a.copia.resolve(), a.destino.resolve()
    if not a.copia.name.startswith("_prova"):
        sys.exit("so em copia _prova-*")
    import provar_talentos_dados as d
    import provar_boo as boo
    from sondar_arma_de_longe import t
    if not a.so_comparar:
        if not (a.copia / "override/uvprec.bcs").is_file():
            print("SEM PROVA: a copia nao tem o componente 2470")
            return 2
        a.destino.mkdir(parents=True, exist_ok=True)
        t.por_base(d, a.destino / "base")
        cenas = {"racas": cena(d.E, True), "humano": cena(d.E, False)}
        d.p.rodar(a.copia, a.destino, cenas, dict.fromkeys(cenas, PASSOS), base=a.destino / "base", juntos=1, ganchos={**d.p.GANCHOS, "name 'WORLD_DIALOG_CONFIRM'": "uvFala()"}, extra=FALA, prazo=400)
    marcas, diarios, lojas = {}, {}, {}
    for p in ("racas", "humano"):
        s = d.v.ultimo(a.destino / p / "depois")
        if not s:
            print(f"SEM PROVA: a partida {p} nao gravou o save")
            return 2
        g = d.v.gam_de(s).read_bytes()
        diarios[p] = diario(g)
        marcas[p] = {papel: ({r: boo.local(x[-1], f"uvprec{r}") for r in RACAS} if (x := next(iter(boo.pessoas(g, dv)), None)) else None) for papel, (_, dv, *_) in GENTE.items()}
        lojas[p] = "loja aberta" in linhas_do_log((a.destino / p / "jogo.log").read_text(encoding="utf-8", errors="replace"))
    linhas, saida = julgar(marcas, diarios, diario(d.v.gam_de(a.destino / "base").read_bytes()), lojas)
    print(*linhas, sep="\n")
    return saida


if __name__ == "__main__":
    sys.exit(main())
