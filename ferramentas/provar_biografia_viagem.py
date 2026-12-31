#!/usr/bin/env python3
"""provar_biografia_viagem.py - P384, em partida, numa COPIA: a biografia de cada um atravessa mudar de area, salvar, carregar e as passagens entre os jogos?

Os da equipe criada levam textos marcados ('BIOGRAFIA n'), e antes de CADA save a lista "Arquivo de personagem" abre, que e o que trocava os textos. As passagens sao as provas que ja
existem, com essas duas coisas a mais: nada na viagem e simulado aqui.
  area    tres partidas em cadeia: Candlekeep > Taverna do Braco Amigo e salva | carrega, volta e salva | carrega, o segundo sai da equipe e volta, e salva     ~3 min
  bg2     provar_passagem.py: fim do BG1 > Dragonspear > masmorra do BG2 > AR0700, cinco saves     ~6 min
  iwd1    provar_viagem.py: ida e volta ao Icewind Dale; tres saves     ~3 min
  iwd2    o mesmo com o Icewind Dale 2, a partir de Athkatla
  trono   provar_trono.py: a cena do fim do BG2 > Trono de Bhaal, com tres criados e dois recrutaveis; dois saves     ~2 min
  fossos  provar_fossos.py: fim do Black Pits (uma copia da gravacao dele) > Fortaleza da Vela, pela resposta do Najim; dois saves     ~2 min (na foto a equipe sai quase apagada: na gravacao ela esta invisivel, SPPR516)
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_biografia_viagem.py COPIA DESTINO CASO [--sem] [--so-comparar] [--base SAVE_DO_EET]
--sem = sem a biblioteca (biografia.so): tem de reprovar, senao a prova nao enxerga o defeito. Saida 0 = todos certos em todos os saves; 1 = alguem com texto errado; 2 = sem prova
"""
import argparse
import os
import shutil
import struct
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import biografia  # noqa: E402
import biografias_do_save as b  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_biografia as pb  # noqa: E402
import provar_fossos as fo  # noqa: E402
import provar_passagem as pas  # noqa: E402
import provar_risco as r  # noqa: E402
import provar_trono as tr  # noqa: E402
import provar_viagem as vi  # noqa: E402
import provar_volta as v  # noqa: E402

LUGAR0 = 0xF0000D
SALVA = pas.r.eval_("SaveGame(1)")
BASE = Path.home() / ".cache/eet-prova-volta/base"  # o mesmo do provar_final.sh
MARCA, LISTA = pb.MARCA[1] + " ", pb.LISTA[1] + " "
VAI = "if not uvC then uvC = C or CLUAConsole:new() end game:SelectAll() uvC:MoveToArea('%s')"
FIM = [(6000, SALVA), (500, "uvLog('salvo')"), (500, "uvLog('fim')")]
MODULOS = {"bg2": pas, "iwd1": vi, "iwd2": vi, "trono": tr, "fossos": fo}
PARADAS = {"bg2": [n for n, _ in pas.PARADAS], "iwd1": vi.PARADAS, "iwd2": vi.PARADAS, "trono": [n for n, _ in tr.PARADAS], "fossos": [n for n, _ in fo.PARADAS]}
CADEIA = {  # nome: (area em que o save tem de estar, fases)
    "vai": ("BG2300", [(1500, "uvLog('comeca')"), (500, MARCA), (12000, VAI % "BG2300"), (1500, LISTA), *FIM]),
    "volta": ("BG2600", [(1500, "uvLog('comeca')"), (1500, LISTA), (12000, VAI % "BG2600"), *FIM]),
    "saiu": ("BG2600", [(1500, "uvLog('comeca')"), (5000, " ".join(pb.E(f"ActionOverride(Player2,{x})") for x in ("LeaveParty()", "Wait(3)", "JoinParty()"))), (1500, LISTA), *FIM]),
}


def com_marca(fases):
    """as fases de uma prova que ja existe, com o texto marcado no comeco e a lista aberta antes de cada save; o numero de fases nao muda (os passos contam por ele)"""
    n = sum(SALVA in x for _, x in fases)
    if not n:
        raise ValueError("a prova nao salva: nada a comparar")
    # a marca vai depois do que faz a fase repetir (`return end`): repetir marcaria por cima do que a prova quer ver
    return [(ms, (MARCA if i == 0 else "") + x.replace(SALVA, LISTA + SALVA)) for i, (ms, x) in enumerate(fases)]


def com_lugar0(base, para):
    """o save de partida com o protagonista no numero do lugar 0, como o de quem escreveu a biografia na criacao: e o lugar que a lista atropela"""
    shutil.rmtree(para, ignore_errors=True)
    shutil.copytree(base, para)
    gam = v.gam_de(para)
    g = bytearray(gam.read_bytes())
    o, n = struct.unpack_from("<II", g, 0x20)
    eu = next(k for k in range(o, o + 0x160 * n, 0x160) if struct.unpack_from("<H", g, k + 2)[0] == 0)
    struct.pack_into("<i", g, struct.unpack_from("<I", g, eu + 4)[0] + b.BIO, LUGAR0)
    gam.write_bytes(g)
    return para


def esperado(base):
    """{nome: texto} de quem usa um dos seis numeros por lugar no save de partida"""
    gente = {n: x - LUGAR0 for n, x in b.equipe(v.gam_de(base).read_bytes()) if 0 <= x - LUGAR0 < 6}
    return {n: f"BIOGRAFIA {i}" for n, i in gente.items()}


def julgar(quer, gente):
    """[erro]"""
    tem = {n: t for n, _, t in gente}
    return [f"{n}: devia ter {t!r} e tem {(tem.get(n, 'NAO ESTA NA EQUIPE') or '')[:60]!r}" for n, t in quer.items() if tem.get(n) != t]


def abertas(log):
    return log.count("lista aberta true nil")


def partida(copia, pasta, save, funcao, roteiro, extras=()):
    """a do provar_volta.py, com as fichas exportadas dele no perfil: sem ficha nenhuma a lista abre vazia e nada seria trocado"""
    shutil.rmtree(pasta, ignore_errors=True)
    shutil.copytree(save, pasta / "perfil/save/000000007-Prova")
    shutil.copytree(pb.FICHAS, pasta / "perfil/characters")
    return v.f.main([str(copia), str(pasta), *roteiro, "--perfil", str(pasta / "perfil"), "--console", funcao, *extras])


def cadeia(copia, destino, base):
    shutil.rmtree(destino, ignore_errors=True)
    shutil.copytree(base, destino / "base")
    gam = v.gam_de(destino / "base")  # os seis dele no save da EET, como a provar_passagem.py monta
    gam.write_bytes(v.montar(gam.read_bytes(), v.criados(v.gam_de(r.equipe_padrao()).read_bytes()), marca=False))
    base = destino / "base"
    for nome, (_, fases) in CADEIA.items():
        ls = p.rodar(copia, destino, {nome: fases}, {nome: "log:UVREF.salvo saves:fim,1 log:UVREF.fim"}, base=base, perfil=[pb.FICHAS])[nome]
        (destino / nome / "linhas.txt").write_text("\n".join(ls))
        base = v.ultimo(destino / nome / "fim")
        if not base:
            return


def viagem(copia, destino, caso, base):
    modulo = MODULOS[caso]
    velhas, modulo.fases = modulo.fases, lambda *a: com_marca(velhas(*a))
    v.partida = partida
    modulo.main([str(copia), str(destino), "--save" if caso == "fossos" else "--base", str(base), "--equipe", str(r.equipe_padrao())] + ["--segunda"] * (caso == "iwd2"))


def de_onde(caso):
    """o save de partida de cada caso"""
    return fo.achar_save() if caso == "fossos" else BASE


def lugares(destino, caso):
    """[(parada, pasta dos saves dela)]"""
    if caso == "area":
        return [(n, destino / n / "fim") for n in CADEIA]
    return [(n, destino / "partida" / n) for n in PARADAS[caso]]


def comparar(destino, caso):
    quer, fim, vistos = esperado(destino / "base"), 0, 0
    if len(quer) < 4:
        print(f"SEM PROVA: so {len(quer)} da equipe usam os numeros por lugar")
        return 2
    paradas = lugares(destino, caso)
    for nome, onde in paradas:
        s = v.ultimo(onde) if onde.is_dir() else None
        if not s:
            print(f"SEM PROVA: a partida nao chegou a {nome}")
            return 2
        area = pas.ler(s)["area"]
        if caso == "area" and area != CADEIA[nome][0]:
            print(f"SEM PROVA: {nome} salvou em {area}, esperava {CADEIA[nome][0]}")
            return 2
        ruins = julgar(quer, b.ler(s))
        vistos += len(quer)
        print(f"{nome} ({area}): {f'certo, {len(quer)} com a sua' if not ruins else 'ERRADO'}", *ruins, sep="\n   ")
        fim = fim or int(bool(ruins))
    logs = [destino / n / "jogo.log" for n in CADEIA] if caso == "area" else [destino / "partida/jogo.log"]
    if (n := sum(abertas(x.read_text(errors="replace")) for x in logs)) < len(paradas):
        print(f"SEM PROVA: a lista abriu {n} vez(es) para {len(paradas)} saves")
        return 2
    return fim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("caso", choices=("area", *MODULOS))
    ap.add_argument("--base", type=Path, help="save de partida; o padrao e o da prova de cada caso")
    ap.add_argument("--sem", action="store_true")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    destino = a.destino.resolve()
    if not a.so_comparar:
        os.environ.pop("UVABRIU_SO", None)
        if not a.sem:
            os.environ["UVABRIU_SO"] = str(biografia.compilar())
        with tempfile.TemporaryDirectory(prefix="uvbio-", dir=Path.home() / ".cache") as t:
            base = com_lugar0(a.base or de_onde(a.caso), Path(t) / "base")
            cadeia(a.copia, destino, base) if a.caso == "area" else viagem(a.copia, destino, a.caso, base)
        print("--- biografias")
    return comparar(destino, a.caso)


if __name__ == "__main__":
    sys.exit(main())
