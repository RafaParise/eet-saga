#!/usr/bin/env python3
"""provar_diario_iwd.py - P232, numa COPIA: vencer o Icewind Dale 1, o Heart of Winter e o Icewind Dale 2 com o diario cheio, com e sem o diario_iwd.tph.

  python3 provar_diario_iwd.py ~/Jogos/_prova-X DESTINO [--fins id1105 id9603 iw6300] [--so-comparar]      ~2 min por partida, duas por fim

Cada fim e uma partida propria, saindo do mesmo save: os tres em sequencia partiam a equipe em duas areas e o Heart of Winter nunca era visitado (26/12). A equipe leva tudo o que
o roteiro daquele fim cita, uma nota do jogador no diario, uma anotacao emendada por ele e uma nota no mapa. Entra na area com a vitoria marcada e grava. Os filmes e as cenas de
volta nao rodam: aqui se prova so o diario. O caso `sem` e o controle: tem de perder, senao a prova nao mede nada.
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
# a chegada ao Icewind Dale abre a tela do Prologo e leva a equipe a taverna, onde Hrothgar puxa conversa: com a fala aberta o jogo fica parado e nenhuma troca de area acontece (26/12)
GANCHOS = {**p.CAPITULO, "name 'WORLD_DIALOG_CONFIRM'": p.r.GANCHOS["name 'WORLD_DIALOG_CONFIRM'"]}
# vitoria marcada; o que segura a cena seguinte (Move_To_HoW e GAME_OVER) ja vai ligado
# No IWD1, sem o Heart of Winter vencido: com os dois, o roteiro abre a volta (idtoEET), o ID0000 toma a equipe por recem-chegada e a manda a taverna, onde Hrothgar reabria a
# anotacao 273905 ou, ja conhecido, deixava a cena dele sem fim (26/12, as duas vezes defeito da prova). END_PORTAL: a conversa de antes da luta ja passou
PREPARO = {"id1105": {"IWDEET_IWD1_COMPLETE": 1, "Move_To_HoW": 1, "END_PORTAL": 1}, "id9603": {"IWDEET_HOW_COMPLETE": 1}, "iw6300": {"SH_LeaveSeveredHand": 1}}
LUA = """
uvVoltas = 0
function uvPoe(nome, x) uvA('SetGlobal("' .. nome .. '","GLOBAL",' .. x .. ')') end
function uvVai(area, lugar)  -- so segue quando o roteiro da area disser que a equipe chegou
  if uvLe('UVLUGAR') == lugar then uvLog('chegou em ' .. area) return false end
  uvVoltas = uvVoltas + 1
  if uvVoltas > 6 then uvLog('ERRO nao chegou em ' .. area) return false end
  C:MoveToArea(area)
  uvN, uvQ = uvN - 1, Infinity_GetClockTicks() + 9000
  return true
end
"""
CENA = b'16399 2 0 0 0 "GLOBALSH_LeaveSeveredHand"'  # o bloco do IW6300 que abre o filme e a volta, um instante depois do que mexe no diario


def citadas(bcs):
    """as anotacoes que o roteiro tira (263) ou conclui (235)"""
    return sorted({int(x) for x in re.findall(r"(?<!\d)(?:263|235)OB\r?\n(?:.*\n){5}(\d+) ", bcs.decode("latin1"))})


def lugar(bcs):
    """o numero que o roteiro da area poe em UVLUGAR"""
    return int(re.search(rb'(\d+) 0 0 0 0"GLOBALUVLUGAR"', bcs)[1])


def sem_cena(bcs):
    """o roteiro com o bloco do filme fora do caminho; o do diario fica como esta"""
    return bcs.replace(CENA, CENA.replace(b" 2 ", b" 99 ", 1))


def sem_conserto(bcs):
    """o roteiro como era antes do 1770 (SetQuestDone volta a EraseJournalEntry): na candidata ele ja esta instalado e o controle nao perdia nada. Os tres originais nao tem nenhum 235 (27/12)"""
    return re.sub(rb"(?<!\d)235OB", b"263OB", bcs)


def fases(refs, n, onde):
    salva = E("SaveGame(1)")
    poe = " ".join(f"uvPoe('{k}',{x})" for k, x in PREPARO[n].items())
    fs = [(3000, "uvA('ClearActions(Player1)')")]
    fs += [(700, " ".join(E(f"AddJournalEntry({r},QUEST)") for r in refs[k:k + 20])) for k in range(0, len(refs), 20)]
    fs += [(4000, ""), (5000, salva), (500, "uvLog('antes')")]
    vai = [(500, f"if uvVai('{n.upper()}', {onde}) then return end")]
    fs += [*vai, (1000, poe)] if n == "iw6300" else [(1000, poe), *vai]
    fs += [(9000, ""), (5000, salva), (500, f"uvLog('{n}')")]
    return [(ms, pe.SOLTA + x) for ms, x in [*fs, (3000, "uvLog('fim')"), (15000, "")]]


def julgar(caso, a, z, refs):
    """(sem prova?, [problema]) entre o save de antes e o de depois do fim; refs = as anotacoes do roteiro. Se ele nao mexeu em nenhuma, nao rodou, e nada foi provado"""
    if a is None or z is None:
        return True, ["a partida nao gravou " + ("antes" if a is None else "depois") + " do fim"]
    if falta := [r for r in refs if r not in a["diario"]]:
        return True, [f"{len(falta)} anotacoes nao entraram no diario: {falta[:6]}"]
    if all(z["diario"].get(r) == a["diario"][r] for r in refs):
        return True, ["o fim nao rodou"]
    perdas = d.comparar(a, z)
    if caso == "sem":
        return len(perdas) < len(refs) // 2, [f"controle: {len(perdas)} perdas de {len(refs)}"]
    abertas = [r for r in refs if z["diario"].get(r, (2,))[0] != 2]
    return False, perdas + ([f"{len(abertas)} missoes seguem abertas: {abertas[:6]}"] if abertas else [])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--fins", nargs="+", choices=ROTEIROS, default=list(ROTEIROS))
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    l, over = Leitor(o.copia), o.copia / "override"
    por = {n: citadas(l.ler(n, "bcs")) for n in o.fins}
    if not o.so_comparar:
        sys.path.insert(0, str(Path.home() / "Projetos/univo-core/entregas-eet"))
        import roteiro_consertado
        com = {n: x[0] for n, x in roteiro_consertado.consertar(o.copia, TPH, list(o.fins)).items()}
        cheia, base = o.destino / "cheia", o.destino / "partida"
        for x in (cheia, base):
            shutil.rmtree(x, ignore_errors=True)
        cheia.mkdir(parents=True)
        arquivos = ef.montar(can.BASE, l, 3, random.Random(232))
        for x in can.BASE.iterdir():
            (cheia / x.name).write_bytes(arquivos.get(x.name) or x.read_bytes())
        d.marcar(cheia, base)
        muda = {n: {f"{n}.bcs": (sem_cena(sem_conserto(l.ler(n, "bcs"))), sem_cena(com[n]))} for n in o.fins}
        if "id9603" in muda:
            muda["id9603"]["id9603.are"] = (ga.com_variaveis(l.ler("id9603", "are"), {"GAME_OVER": 1}),) * 2
        for n in o.fins:
            onde = {next((x for x in over.iterdir() if x.name.lower() == q), over / q): b for q, b in muda[n].items()}
            antes = {x: x.read_bytes() for x in onde if x.exists()}
            passos = f"log:UVREF.antes log:UVREF.antes saves:antes,1 {f'log:UVREF.{n} ' * 3}saves:depois,2 log:UVREF.fim tecla:j espera:4 foto:diario"
            try:
                for k, caso in enumerate(("sem", "com")):
                    for x, b in onde.items():
                        x.write_bytes(b[k])
                    nome = f"{n}-{caso}"
                    r = p.rodar(o.copia, o.destino, {nome: fases(por[n], n, lugar(l.ler(n, "bcs")))}, {nome: passos}, base=base, ganchos=GANCHOS, extra=LUA, juntos=1, prazo=400)
                    print(nome, *(x for x in r[nome] if re.match("ERRO|chegou|fim|nao veio", x)))
            finally:
                for x in onde:
                    x.write_bytes(antes[x]) if x in antes else x.unlink(missing_ok=True)
    saida = 0
    for n in o.fins:
        for caso in ("sem", "com"):
            pasta = o.destino / f"{n}-{caso}"
            sa = pe.novo_em(pasta / "antes", None) if (pasta / "antes").is_dir() else None
            sz = pe.novo_em(pasta / "depois", pasta / "antes") if sa and (pasta / "depois").is_dir() else None
            a, z = (d.ler(x) if x else None for x in (sa, sz))
            sem, ruim = julgar(caso, a, z, por[n])
            print(f"{n} {caso} | diario: {d.total(a)['diario'] if a else '?'} -> {d.total(z)['diario'] if z else '?'} |", "SEM PROVA" if sem else "PERDEU" if ruim and caso == "com" else "ok", *ruim[:12], sep="\n  ")
            saida = 2 if sem or saida == 2 else 1 if ruim and caso == "com" else saida
    return saida


if __name__ == "__main__":
    sys.exit(main())
