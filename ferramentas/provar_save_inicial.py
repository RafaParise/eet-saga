#!/usr/bin/env python3
"""provar_save_inicial.py - P171: os saves que o jogo grava SOZINHO ao comecar uma campanha abrem do jeito certo?

Para cada campanha do menu: jogo novo ate o fim da abertura; guarda os saves que apareceram sozinhos; grava um de referencia pelo console.
Depois carrega, um por um, cada save que apareceu sozinho, espera o mesmo tanto, grava e compara com o de referencia: area, capitulo, equipe, itens, ouro e variaveis.
Reprova tambem o save gravado antes de a campanha armar o capitulo (CHAPTER = -1, fora o Black Pits, que nao tem capitulo): e o do meio da abertura.
So abre o jogo (foto_jogo.py, perfil de mentira): nada muda na pasta dele. No maximo 3 partidas ao mesmo tempo no PC, contando as das outras sessoes.

Uso: python3 ferramentas/provar_save_inicial.py JOGO DESTINO [CAMPANHA...] [--so-comparar] [--juntos N]     (~20 min as oito)
Saida 0 = todo save do comeco abre igual ao jogo novo; 1 = algum nao abre; 2 = alguma partida nao chegou ao fim.
"""
import argparse
import concurrent.futures
import fcntl
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import foto_jogo as f  # noqa: E402

GRAVA = "C:Eval('SaveGame(1)')"
ABERTURA = "tecla:Escape espera:5 tecla:Escape espera:5 tecla:Escape espera:14"
# ^ quantos Escapes sobram muda em cada save, e o que sobra abre as Opcoes, onde o console nao existe (25/12): por isso o grava:6, que tenta ate o save nascer
FALA = "tecla:1 espera:0.4 tecla:Return espera:0.4 " * 10
# ^ SoA, os dois Icewind Dale e o Black Pits 2 abrem numa conversa, e com ela aberta o jogo recusa gravar (25/12): responde sempre a primeira, ate ela acabar
FIM = f"grava:1 {FALA}grava:2 {FALA}grava:4 foto:fim saves:{{}},1"
# Black Pits 1: o bpplot.bcs SORTEIA a arma do comeco entre respostas de mesmo peso (lido em 25/12/2026); a municao vem com o arco e a funda
SORTEADAS, MUNICAO = {"BLUN01", "DAGG01", "SW1H07", "SPER01", "STAF01", "BOW05", "SLNG01"}, {"AROW01", "BULL01"}
# relogios e contadores de tempo: mudam de uma partida para outra sem defeito nenhum
TEMPO = re.compile(r"TIME|^A7-INTERVALSAVE|^UV_INTERVALO$|^RND|RANDOM|^UVPERT$", re.I)  # UVPERT: temporizador de tempo real

PRAZO = 1500  # quadros: variavel que vale "agora" mais ate isto e prazo correndo (UVUNICOS, TETHTORIL), nao estado da historia


def txt(b):
    return b.split(b"\0")[0].decode("latin-1")


def estado(g):
    """o que se compara num BALDUR.gam"""
    po, pn = struct.unpack_from("<II", g, 0x20)
    vo, vn = struct.unpack_from("<II", g, 0x38)
    agora = struct.unpack_from("<I", g, 8)[0] * 15  # SetGlobalTimer guarda o instante em que vence, em quadros (15 por segundo)
    var = {txt(g[vo + 84 * i:vo + 84 * i + 32]).upper(): struct.unpack_from("<i", g, vo + 84 * i + 0x28)[0] for i in range(vn)}
    gente = {}
    for i in range(pn):
        b = po + 0x160 * i
        co, ct = struct.unpack_from("<II", g, b + 4)
        cre = g[co:co + ct]
        io, n = struct.unpack_from("<II", cre, 0x2BC) if ct else (0, 0)
        gente[txt(g[b + 0xC0:b + 0xE0]) or txt(cre[0x280:0x2A0])] = sorted(txt(cre[io + 20 * k:io + 20 * k + 8]).upper() for k in range(n))
    area = txt(g[po + 0x18:po + 0x20]).upper() if pn else ""
    if area == "OH9310":
        gente = {k: sorted("ARMA SORTEADA" if x in SORTEADAS else x for x in v if x not in MUNICAO) for k, v in gente.items()}
    return {"area": area, "capitulo": var.get("CHAPTER"), "ouro": struct.unpack_from("<I", g, 0x18)[0],
            "gente": gente, "variaveis": {k: v for k, v in var.items() if v and k != "CHAPTER" and not TEMPO.search(k) and not agora <= v <= agora + PRAZO}}


def diferencas(novo, veio):
    out = [f"{k}: {novo[k]} -> {veio[k]}" for k in ("area", "capitulo", "ouro", "gente") if novo[k] != veio[k]]
    a, b = novo["variaveis"], veio["variaveis"]
    return out + [f"{k}: {a.get(k, 0)} -> {b.get(k, 0)}" for k in sorted(a.keys() | b.keys()) if a.get(k, 0) != b.get(k, 0)]


def gam(pasta):
    return next((x for x in Path(pasta).iterdir() if x.name.lower() == "baldur.gam"), None) if Path(pasta).is_dir() else None


def rapido(pasta):
    """o save de referencia (vaga 1) dentro de uma pasta de saves"""
    return next((g for d in sorted(Path(pasta).glob("000000001-*")) if (g := gam(d))), None)


def sozinhos(pasta):
    return [d for d in sorted(Path(pasta).glob("0*")) if not d.name.startswith("000000001-") and gam(d)]


def abrir(jogo, destino, passos, perfil=None):
    """uma partida, quando houver vaga: no maximo 3 no PC"""
    tranca = Path.home() / ".cache/eet-trancas/vaga"
    tranca.parent.mkdir(parents=True, exist_ok=True)
    cmd = [sys.executable, f.__file__, str(jogo), str(destino), "--console", GRAVA, *(["--perfil", str(perfil)] if perfil else []), *passos.split()]
    with open(tranca, "w") as t:  # um de cada vez olha e entra; solta quando o jogo ja aparece na conta
        fcntl.flock(t, fcntl.LOCK_EX)
        while int(subprocess.run(["pgrep", "-xc", "BaldursGateII"], capture_output=True, text=True).stdout or 0) >= 3:
            time.sleep(4)
        p = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(6)
    p.wait(timeout=600)
    time.sleep(15)  # deixa a vaga para a fila das outras sessoes (combinado em 25/12)


def campanha(jogo, destino, nome):
    pasta = destino / nome
    shutil.rmtree(pasta, ignore_errors=True)
    menu = f"{f.MENU} {f.campanha(nome)}"
    abrir(jogo, pasta / "novo", f"{menu} {f.CRIAR} heroi:4 {f.APARENCIA} {f.JOGAR} {ABERTURA} saves:comeco,0 {FIM.format('save')}")
    for d in sozinhos(pasta / "novo/comeco"):
        with tempfile.TemporaryDirectory(prefix="uvsave-", dir=Path.home() / ".cache") as t:
            shutil.copytree(d, Path(t) / ("bpsave" if nome.startswith("bp") else "save") / d.name)
            abrir(jogo, pasta / d.name[:9], f"{menu} clique:390,315 espera:4 clique:START_SP/LOAD_GAME_BUTTON espera:4 foto:lista clique:LOAD/LOAD_BUTTON espera:12 "
                                            f"{ABERTURA} {FIM.format('save')}", t)


def julgar(pasta):
    """(saida, [linhas]) de uma campanha"""
    ref = rapido(pasta / "novo/save")
    if not ref:
        return 2, ["a partida nova nao chegou ao fim"]
    novo, saida, linhas = estado(ref.read_bytes()), 0, []
    achados = sozinhos(pasta / "novo/comeco")
    for d in achados:
        nasceu = estado(gam(d).read_bytes())
        veio = rapido(pasta / d.name[:9] / "save")
        # o Black Pits nao tem capitulo: la o -1 vale ate o fim e so a comparacao decide
        ruim = [f"gravado antes da abertura (CHAPTER {nasceu['capitulo']})"] if nasceu["capitulo"] in (None, -1) and novo["capitulo"] not in (None, -1) else []
        if not veio:
            saida, ruim = 2, ruim + ["carregado, nao chegou ao fim"]
        else:
            ruim += diferencas(novo, estado(veio.read_bytes()))
        saida = max(saida, int(bool(ruim)))
        linhas += [f"{d.name}: {'DIFERENTE' if ruim else 'igual ao jogo novo'}", *(f"    {x}" for x in ruim)]
    return saida, linhas or [f"nenhum save sozinho no comeco ({novo['area']}, capitulo {novo['capitulo']})"]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("campanhas", nargs="*", metavar="CAMPANHA", help=" ".join(f.ALTURA))
    ap.add_argument("--so-comparar", action="store_true")
    ap.add_argument("--juntos", type=int, default=2)
    a = ap.parse_args(argv)
    nomes = a.campanhas or list(f.ALTURA)
    if set(nomes) - set(f.ALTURA):
        ap.error("campanhas: " + " ".join(f.ALTURA))
    if not a.so_comparar:
        with concurrent.futures.ThreadPoolExecutor(a.juntos) as fila:
            list(fila.map(lambda n: campanha(a.jogo, a.destino, n), nomes))
    pior = 0
    for n in nomes:
        s, linhas = julgar(a.destino / n)
        pior = max(pior, s)
        print(f"{n}: {('ok', 'FALHOU', 'NAO ACABOU')[s]}", *(f"  {x}" for x in linhas), sep="\n")
    return pior


if __name__ == "__main__":
    sys.exit(main())
