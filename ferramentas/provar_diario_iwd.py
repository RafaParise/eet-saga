#!/usr/bin/env python3
"""provar_diario_iwd.py - P232, numa COPIA: vencer o Icewind Dale 1, o Heart of Winter e o Icewind Dale 2 com o diario cheio, com e sem o diario_iwd.tph.

  python3 provar_diario_iwd.py ~/Jogos/_prova-X DESTINO [--so-comparar]      ~3 min por caso

A equipe leva tudo o que os tres roteiros de fim citam, uma nota do jogador no diario, uma anotacao emendada por ele e uma nota no mapa. Entra em cada area de fim com a
vitoria marcada e grava. Os filmes e as cenas de volta nao rodam: aqui se prova so o diario. O caso `sem` e o controle: tem de perder, senao a prova nao mede nada.
Saida 0 = com o conserto nada se perde e as missoes ficam concluidas; 1 = perdeu ou ficou aberta; 2 = sem prova.
"""
import argparse
import random
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import diario_saga as d  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_cancoes as can  # noqa: E402
import provar_estresse_feiticos as ef  # noqa: E402
import provar_estresse_itens as pe  # noqa: E402
import provar_gatilhos_area as ga  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

TPH = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib/diario_iwd.tph"
ROTEIROS, E = ("id1105", "id9603", "iw6300"), p.r.eval_
PARADAS = ("antes", *ROTEIROS)
# a chegada ao Icewind Dale abre a tela do Prologo e leva a equipe a taverna, onde Hrothgar puxa conversa: com a fala aberta o jogo fica parado e nenhuma troca de area acontece (26/12)
GANCHOS = {**p.CAPITULO, "name 'WORLD_DIALOG_CONFIRM'": p.r.GANCHOS["name 'WORLD_DIALOG_CONFIRM'"]}
# vitoria marcada; o que segura a cena seguinte (Move_To_HoW e GAME_OVER) ja vai ligado
PREPARO = {"id1105": {"IWDEET_IWD1_COMPLETE": 1, "IWDEET_HOW_COMPLETE": 1, "Move_To_HoW": 1}, "id9603": {}, "iw6300": {"SH_LeaveSeveredHand": 1}}
LUA = """
uvVoltas = 0
function uvPoe(nome, x) uvA('SetGlobal("' .. nome .. '","GLOBAL",' .. x .. ')') end
function uvPega()  -- o bloco do fim roda e passa a variavel para 2; ali ela sai do caminho, antes de o filme comecar
  if uvLe('SH_LeaveSeveredHand') == 2 then uvPoe('SH_LeaveSeveredHand', 9) uvLog('fim do iwd2 rodou') return false end
  uvVoltas = uvVoltas + 1
  if uvVoltas > 200 then uvLog('fim do iwd2 nao rodou') return false end
  uvN, uvQ = uvN - 1, Infinity_GetClockTicks() + 50
  return true
end
"""


def citadas(bcs):
    """as anotacoes que o roteiro tira (263) ou conclui (235)"""
    return sorted({int(x) for x in re.findall(r"(?<!\d)(?:263|235)OB\r?\n(?:.*\n){5}(\d+) ", bcs.decode("latin1"))})


def fases(refs):
    salva = E("SaveGame(1)")
    fs = [(3000, "uvA('ClearActions(Player1)')")]
    fs += [(700, " ".join(E(f"AddJournalEntry({r},QUEST)") for r in refs[k:k + 20])) for k in range(0, len(refs), 20)]
    fs += [(4000, ""), (5000, salva), (500, "uvLog('antes')")]
    for n in ROTEIROS:
        poe = " ".join(f"uvPoe('{k}',{x})" for k, x in PREPARO[n].items())
        if n != "iw6300":
            fs += [(1000, poe)]
        fs += [(9000, f"C:MoveToArea('{n.upper()}')")]
        if n == "iw6300":
            fs += [(300, poe), (300, "if uvPega() then return end")]
        fs += [(5000, ""), (5000, salva), (500, f"uvLog('{n}')")]
    return [(ms, pe.SOLTA + x) for ms, x in [*fs, (9000, "uvLog('fim')"), (15000, "")]]


def julgar(caso, saves, refs, por=None):
    """(sem prova?, [problema]); por = {roteiro: anotacoes dele}: roteiro que nao mexeu em nenhuma das suas nao rodou, e ai nada foi provado"""
    if any(saves.get(n) is None for n in PARADAS):
        return True, ["a partida nao gravou em " + ", ".join(n for n in PARADAS if saves.get(n) is None)]
    a, z = saves["antes"], saves["iw6300"]
    if falta := [r for r in refs if r not in a["diario"]]:
        return True, [f"{len(falta)} anotacoes nao entraram no diario: {falta[:6]}"]
    if parados := [n for n, rs in (por or {}).items() if rs and all(z["diario"].get(r) == a["diario"][r] for r in rs)]:
        return True, ["o fim nao rodou em " + ", ".join(parados)]
    perdas = d.comparar(a, z)
    if caso == "sem":
        return len(perdas) < len(refs) // 2, [f"controle: {len(perdas)} perdas de {len(refs)}"]
    abertas = [r for r in refs if z["diario"].get(r, (2,))[0] != 2]
    return False, perdas + ([f"{len(abertas)} missoes seguem abertas: {abertas[:6]}"] if abertas else [])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    l, over = Leitor(o.copia), o.copia / "override"
    por = {n: citadas(l.ler(n, "bcs")) for n in ROTEIROS}
    refs = sorted({r for rs in por.values() for r in rs})
    if not o.so_comparar:
        sys.path.insert(0, str(Path.home() / "Projetos/univo-core/entregas-eet"))
        import roteiro_consertado
        com = {n: x[0] for n, x in roteiro_consertado.consertar(o.copia, TPH, list(ROTEIROS)).items()}
        cheia, base = o.destino / "cheia", o.destino / "partida"
        for x in (cheia, base):
            shutil.rmtree(x, ignore_errors=True)
        cheia.mkdir(parents=True)
        arquivos = ef.montar(can.BASE, l, 3, random.Random(232))
        for x in can.BASE.iterdir():
            (cheia / x.name).write_bytes(arquivos.get(x.name) or x.read_bytes())
        d.marcar(cheia, base)
        passos = "".join(f"log:UVREF.{n} log:UVREF.{n} log:UVREF.{n} saves:{n},{k} " for k, n in enumerate(PARADAS, 1)) + "log:UVREF.fim tecla:j espera:4 foto:diario"
        antes = {x: x.read_bytes() for x in over.iterdir() if x.name.lower() in {f"{n}.bcs" for n in ROTEIROS} | {"id9603.are"}}
        novos = {next((x for x in antes if x.name.lower() == n), over / n): b
                 for n, b in {**{f"{n}.bcs": b for n, b in com.items()}, "id9603.are": ga.com_variaveis(l.ler("id9603", "are"), {"GAME_OVER": 1})}.items()}
        try:
            for caso in ("sem", "com"):
                for x, b in novos.items():
                    if caso == "com" or x.suffix.lower() == ".are":
                        x.write_bytes(b)
                r = p.rodar(o.copia, o.destino, {caso: fases(refs)}, {caso: passos}, base=base, ganchos=GANCHOS, extra=LUA, juntos=1, prazo=600)
                print(caso, *(x for x in r[caso] if re.match("ERRO|fim|nao veio", x)))
        finally:
            for x in novos:
                x.write_bytes(antes[x]) if x in antes else x.unlink(missing_ok=True)
    saida = 0
    for caso in ("sem", "com"):
        saves, ultimo = {}, None
        for n in PARADAS:
            s = pe.novo_em(o.destino / caso / n, ultimo) if (o.destino / caso / n).is_dir() else None
            saves[n], ultimo = d.ler(s) if s else None, o.destino / caso / n
        print(caso, "|", *(f"{n}: {d.total(s)['diario'] if s else '?'}" for n, s in saves.items()))
        sem, ruim = julgar(caso, saves, refs, por)
        print("SEM PROVA" if sem else "PERDEU" if ruim and caso == "com" else "ok", *ruim[:12], sep="\n  ")
        saida = 2 if sem or saida == 2 else 1 if ruim and caso == "com" else saida
    return saida


if __name__ == "__main__":
    sys.exit(main())
