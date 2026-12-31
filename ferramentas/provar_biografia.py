#!/usr/bin/env python3
"""provar_biografia.py - P384, em partida, numa COPIA: cada um dos seis continua com a biografia dele?

Parte do save da equipe do Rafael (os seis com os numeros por lugar, como o motor os grava), com seis textos marcados. Tres partidas:
  nada    so salva (o texto marcado chega ao save?)
  lista   abre a lista de importar personagem (o que o botao "Arquivo de personagem" chama) e salva
  saida   o segundo sai da equipe e volta, a lista abre, e salva
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_biografia.py COPIA DESTINO [--sem] [--so-comparar]     ~1 min e meio
--sem = sem a biblioteca (biografia.so): tem de reprovar, senao a prova nao enxerga o defeito. Saida 0 = todos certos; 1 = alguem com texto errado; 2 = sem prova
"""
import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import biografia  # noqa: E402
import biografias_do_save as b  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_risco as r  # noqa: E402

FICHAS = next((Path.home() / "Jogos/_saves-do-windows").glob("Baldur's Gate - Enhanced Edition/characters"))  # as seis exportadas, com o .bio de cada uma
E = lambda a: f"uvA([[{a}]])"  # noqa: E731
LISTA = (1500, "local ok, e = pcall(function() createCharScreen:OnImportCharacterFileButtonClick() Infinity_PopMenu('CHARACTER_SELECT') end) uvLog('lista aberta ' .. tostring(ok) .. ' ' .. tostring(e))")
MARCA = (500, "for i = 0, 5 do OverrideStrings[15728653 + i] = 'BIOGRAFIA ' .. i end uvLog('marcados')")
SALVA = [(6000, E("SaveGame(1)")), (500, "uvLog('salvo')"), (500, "uvLog('fim')")]
CASOS = {
    "nada": [(1500, "uvLog('comeca')"), MARCA, *SALVA],
    "lista": [(1500, "uvLog('comeca')"), MARCA, LISTA, *SALVA],
    "saida": [(1500, "uvLog('comeca')"), MARCA, (5000, " ".join(E(f"ActionOverride(Player2,{x})") for x in ("LeaveParty()", "Wait(3)", "JoinParty()")) ), LISTA, *SALVA],
}


def julgar(antes, depois):
    """[erro]; antes = nomes na ordem do save de partida; depois = [(nome, numero, texto)]"""
    por = {n: t for n, _, t in depois}
    return [f"{n}: devia ter 'BIOGRAFIA {i}' e tem {(por.get(n, 'NAO ESTA NA EQUIPE') or '')[:60]!r}" for i, n in enumerate(antes) if por.get(n) != f"BIOGRAFIA {i}"]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--sem", action="store_true")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    base = r.equipe_padrao()
    nomes = [n for n, *_ in b.ler(base)]
    if not a.so_comparar:
        outras = os.environ.pop("UVABRIU_SO", "")  # as que o provar_final.sh pede
        if not a.sem:
            os.environ["UVABRIU_SO"] = f"{outras} {biografia.compilar()}".strip()
        os.environ["UVBIO_LOG"] = str(a.destino.resolve() / "trocas.txt")
        a.destino.mkdir(parents=True, exist_ok=True)
        (a.destino / "trocas.txt").unlink(missing_ok=True)
        for k, ls in p.rodar(a.copia, a.destino, CASOS, {k: "log:UVREF.salvo saves:fim,1 log:UVREF.fim" for k in CASOS}, base=base, perfil=[FICHAS]).items():
            (a.destino / k / "linhas.txt").write_text("\n".join(ls))
    fim = 0
    for k in CASOS:
        ls = (a.destino / k / "linhas.txt").read_text().splitlines()
        saves = sorted((x.parent for x in (a.destino / k / "fim").rglob("*") if x.name.lower() == "baldur.gam"), key=lambda x: x.stat().st_mtime)
        saves = [x for x in saves if x.name != base.name]
        if not saves or k != "nada" and "lista aberta true nil" not in ls:
            print(f"{k}: SEM PROVA", *(x for x in ls if "aberta" in x or x.startswith(("ERRO", "nao"))))
            fim = 2
            continue
        ruins = julgar(nomes, b.ler(saves[-1]))
        print(f"{k}: {'certo, os seis com a sua' if not ruins else 'ERRADO'}", *ruins, sep="\n   ")
        fim = fim or int(bool(ruins))
    return fim


if __name__ == "__main__":
    sys.exit(main())
