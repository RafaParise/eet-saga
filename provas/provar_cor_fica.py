#!/usr/bin/env python3
"""provar_cor_fica.py - P98, P110 e P145, numa COPIA: a cor escolhida na janela de aparencia continua depois de morrer e ressuscitar?

A janela pinta com a magia UVK + parte + cor, que grava o efeito 7 no modo 1 (permanente ATE A MORTE). O conserto e o modo 9 (permanente depois da morte), nos dois efeitos de magia() do gerar_aparencias.py.
Uma partida, tres pessoas iguais:
  0  pintada como o jogo faz hoje (modo 1)                              controle: tem de PERDER a cor
  1  pintada no modo 9, duas vezes, com cores diferentes                a segunda substitui a primeira e fica depois de morrer
  2  pintada como hoje e por cima no modo 9 (save antigo repintado)     idem, sem sobrar a tinta velha
Paradas: pintada, carregada, viva (morreu e ressuscitou), repintada no modo 9 depois de tudo.
As magias de prova (UVX...) entram no override e saem no fim. Saida 0 = conserto certo e controle reprovado; 1 = defeito; 2 = sem prova.
Uso: python3 provar_cor_fica.py COPIA DESTINO --base SAVE --equipe SAVE [--so-comparar]
"""
import argparse
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
import folga  # noqa: E402
import gerar_aparencias as g  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_surtos as s  # noqa: E402
import provar_volta as v  # noqa: E402
from provar_formas_morrer import FOTO, MORTO, SALVA  # noqa: E402
from provar_reforma import eval_  # noqa: E402

PARTES = {"H": 6, "S": 3, "P": 2, "N": 1}
UMA, OUTRA, TERCEIRA = {"H": 200, "S": 12, "P": 40, "N": 86}, {"H": 30, "S": 100, "P": 66, "N": 47}, {"H": 3, "S": 15, "P": 58, "N": 21}
PARADAS = ("pintada", "carregada", "morta", "viva", "repintada")


def modo9(spl):
    """a mesma magia, com todo efeito no modo 9: e o conserto proposto (a EET ja o aplicou no gerador em 25/12; a copia de prova ainda tem as UVK no modo 1, que servem de controle)"""
    b = bytearray(spl)
    o = struct.unpack_from("<I", b, 0x6A)[0]
    for i in range(o, len(b), 48):
        assert b[i + 12] in (1, 9), f"modo {b[i + 12]} na magia de cor"
        b[i + 12] = 9
    return bytes(b)


def arquivos():
    return {f"UVX{letra}{cor:02X}.SPL": modo9(g.magia(PARTES[letra], cor)) for cores in (UMA, OUTRA, TERCEIRA) for letra, cor in cores.items()}


def pinta(i, cores, prefixo):
    return [(150, eval_(f'ActionOverride("{v.MARCA}{i}",ApplySpellRES("{prefixo}{letra}{cor:02X}",Myself))')) for letra, cor in cores.items()]


def fases(onde):
    x, y = onde
    nomes = [f"{v.MARCA}{i}" for i in range(3)]

    def parada(nome):
        return [(5000, SALVA), (FOTO, f"uvLog('fez {nome}')")]
    out = [(800, "uvLog('comeca')")] + [(120, eval_(f'ActionOverride("{n}",JumpToPoint([{x + 72 * i - 60}.{y + (i % 2) * 44}]))')) for i, n in enumerate(nomes)] + [(300, eval_(f"MoveViewPoint([{x + 84}.{y}],INSTANT)"))]
    out += pinta(0, OUTRA, "UVK") + pinta(1, UMA, "UVX") + pinta(2, UMA, "UVK") + [(1500, "uvLog('primeira')")] + pinta(1, OUTRA, "UVX") + pinta(2, OUTRA, "UVX") + parada("pintada")
    out += [(800, eval_('SetGlobal("UVSUJO","GLOBAL",1)')), (13000, "loadScreen:LoadGame('000000001-(Abdel)-Gravação-Rápida')")] + parada("carregada")
    out += [(300, eval_(f'ActionOverride("{n}",Kill(Myself))')) for n in nomes] + [(6000, "uvLog('mortos')")] + parada("morta")
    out += [(4500, eval_(f'ActionOverride(Player1,ReallyForceSpellRES("SPPR712","{n}"))')) for n in nomes] + [(8000, "uvLog('ressuscitou')")] + parada("viva")
    return out + pinta(1, TERCEIRA, "UVX") + pinta(2, TERCEIRA, "UVX") + parada("repintada") + [(500, "uvLog('acabou')")]


def passos():
    return " ".join(f"log:UVREF.fez.{n} espera:2 saves:{n},0 foto:{n}" for n in PARADAS) + " log:UVREF.acabou"


def esperado(cores):
    return {PARTES[letra]: [cor] for letra, cor in cores.items()}


def julgar(lidos):
    """lidos: {parada: ([tintas das tres], [morta? das tres], sujo?)}. Devolve (defeitos, sem prova)"""
    ruim, sem = [], []
    if lidos["carregada"][2]:
        sem.append("a recarga nao aconteceu")
    for i in range(3):
        for parada in ("pintada", "carregada"):
            if lidos[parada][0][i] != esperado(OUTRA):
                (sem if i == 0 else ruim).append(f"pessoa {i}, {parada}: {lidos[parada][0][i]}, esperado {esperado(OUTRA)}")
        if not lidos["morta"][1][i]:
            sem.append(f"pessoa {i} nao morreu")
        if lidos["viva"][1][i]:
            sem.append(f"pessoa {i} nao ressuscitou")
    if lidos["viva"][0][0] == esperado(OUTRA):
        sem.append("o controle (modo 1) guardou a cor: a prova nao distingue nada")
    for i in (1, 2):
        for parada, cores in (("viva", OUTRA), ("repintada", TERCEIRA)):
            if lidos[parada][0][i] != esperado(cores):
                ruim.append(f"pessoa {i}, {parada}: {lidos[parada][0][i]}, esperado {esperado(cores)}")
    return ruim, sem


def ler(pasta):
    ult = v.ultimo(pasta)
    if not ult:
        return None
    gam = v.gam_de(ult).read_bytes()
    fs = {v.c.txt(f[0x280:0x2A0]): f for _, f in v.criados(gam)}
    eles = [fs[f"{v.MARCA}{i}"] for i in range(3)]
    return [s.tintas(f) for f in eles], [bool(struct.unpack_from("<I", f, 0x20)[0] & MORTO) for f in eles], b"UVSUJO" in gam


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, required=True)
    ap.add_argument("--equipe", type=Path, required=True)
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    if not o.so_comparar:
        if not o.copia.name.startswith("_prova"):
            sys.exit("so roda numa copia chamada _prova-*: mexe no override")
        reg, base = next(z for z in v.criados(v.gam_de(o.equipe).read_bytes()) if z[1][0x273] == 2)
        gam = v.gam_de(o.base).read_bytes()
        onde = struct.unpack_from("<HH", gam, struct.unpack_from("<I", gam, 0x20)[0] + 0x20)
        b = o.destino / "base"
        shutil.rmtree(b, ignore_errors=True)
        shutil.copytree(o.base, b)
        alvo = v.gam_de(b)
        alvo.write_bytes(v.montar(alvo.read_bytes(), [(reg, s.ficha(base))] * 3))
        novos = {o.copia / "override" / n: x for n, x in arquivos().items()}
        assert not (ja := [a.name for a in novos if a.exists()]), f"ja existe no jogo: {ja}"
        try:
            for a, x in novos.items():
                a.write_bytes(x)
            folga.rodar(p, o.copia, o.destino, {"cor": fases(onde)}, {"cor": passos()}, base={"cor": b})
        finally:
            for a in novos:
                a.unlink(missing_ok=True)
    lidos = {x: ler(o.destino / "cor" / x) for x in PARADAS}
    if falta := [x for x, z in lidos.items() if not z]:
        print("SEM PROVA: sem save de", ", ".join(falta))
        return 2
    for x, (t, morta, _) in lidos.items():
        print(f"{x}: " + " | ".join(f"{i}{' (morta)' if m else ''} {z}" for i, (z, m) in enumerate(zip(t, morta))))
    ruim, sem = julgar(lidos)
    print(*(f"DEFEITO: {r}" for r in ruim), *(f"SEM PROVA: {r}" for r in sem), f"{len(ruim)} defeito(s) no conserto", sep="\n")
    return 1 if ruim else 2 if sem else 0


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
