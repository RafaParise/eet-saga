#!/usr/bin/env python3
"""provar_racas_consertadas.py - P304: as seis sub-racas do racas_sem_dominada.tph, criadas pela tela numa COPIA, chegam ao jogo com o que ganharam?

Instala o .tph com o WeiDU numa pasta a parte, poe os arquivos na copia (trancada; saem no fim), cria cada personagem escolhendo a sub-raca (motor do provar_subraca.py da EET)
e compara o resumo da criacao com o save: o atributo sobe 1, o poder e o passo entram, o drow fica com 80% da experiencia e o gnomo com 20 de resistencia. O fantasma e guerreiro de proposito: o que vem depois do 318 dele so chega a ladrao.
Uso: python3 provar_racas_consertadas.py COPIA DESTINO [--so-comparar] [--so NOME]    (~5 min as seis, 1 min cada)    Saida 0 = as seis certas
"""
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, os.environ.get("EET_FERRAMENTAS") or str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))

ARQUIVOS = ("uvs_leve.spl", "sr_hlgho.spl", "uvs_mlua.spl", "uvs_mbos.spl", "sr_drow.spl", "sr_svirf.spl", "srsvshd.spl", "srsvshd.eff", "splprot.2da", "m_zzsubr.lua")
FALAS = "lang/pt_BR/dialog.tlk"
GUERREIRO, LADRAO, ELFO, MEIO_ELFO, HALFLING, GNOMO = 2, 4, 2, 3, 5, 6
CASOS = (("pes-leves", HALFLING, LADRAO, 16, "UVS_LEVE", set()), ("fantasma", HALFLING, GUERREIRO, 8, "SR_HLGHO", set()),
         ("meio-elfo-da-lua", MEIO_ELFO, GUERREIRO, 18, "UVS_MLUA", {"UVDLUZ"}), ("meio-elfo-do-bosque", MEIO_ELFO, GUERREIRO, 19, "UVS_MBOS", {"UVPASSO"}),
         ("drow", ELFO, GUERREIRO, 3, "SR_DROW", {"SRFFIRE", "UVDLUZ", "UVDESC"}), ("gnomo-das-profundezas", GNOMO, GUERREIRO, 9, "SR_SVIRF", {"SRSVMIM", "SRSVINV", "SRSVBLR"}))
SOBE = {"pes-leves": ("Carisma", 6), "fantasma": ("Sabedoria", 3)}  # lugar na lista de atributos de comparar_personagem.ler_cre


def instalar(copia, pasta, voltas=1):
    """[{arquivo relativo: bytes}] por volta, so o que mudou ou nasceu. Entre uma e outra o registro e apagado: a segunda roda por cima da primeira, em vez de desfaze-la"""
    t, copia = Path(pasta), Path(copia)
    reais = {p.name.lower(): p for p in (copia / "override").iterdir()}
    for d in ("override", "lang/pt_BR", "m"):
        (t / d).mkdir(parents=True)
    (t / "chitin.key").write_bytes(b"KEY V1  " + struct.pack("<IIII", 0, 0, 24, 24))
    shutil.copyfile(copia / FALAS, t / FALAS)
    (t / "lang/en_US").symlink_to("pt_BR")
    antes = {f"override/{n}": reais[n].read_bytes() for n in ARQUIVOS} | {FALAS: (t / FALAS).read_bytes()}
    for n in ARQUIVOS:
        shutil.copyfile(reais[n], t / f"override/{n}")
    shutil.copyfile(Path(__file__).with_name("racas_sem_dominada.tph"), t / "m/a.tph")
    (t / "m.tp2").write_text("BACKUP ~m/backup~\nAUTHOR ~u~\nBEGIN ~a~\nINCLUDE ~m/a.tph~\n")
    saida = []
    for _ in range(voltas):
        (t / "WeiDU.log").write_text("")
        r = subprocess.run(["weidu", "m.tp2", "--force-install", "0", "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"], cwd=t, capture_output=True,
                           text=True, errors="replace", stdin=subprocess.DEVNULL, timeout=90)
        if r.returncode or "ERROR" in r.stdout:
            raise RuntimeError(r.stdout[-2500:])
        agora = {f"override/{p.name.lower()}": p.read_bytes() for p in (t / "override").iterdir()} | {FALAS: (t / FALAS).read_bytes()}
        saida.append({n: b for n, b in agora.items() if antes.get(n) != b})
    return saida


def falas(tlk, *numeros):
    """[texto] de cada numero"""
    base, = struct.unpack_from("<I", tlk, 14)
    onde = [struct.unpack_from("<II", tlk, 18 + 26 * n + 18) for n in numeros]
    return [tlk[base + o:base + o + k].decode("utf-8", "replace") for o, k in onde]


def julgar(nome, criado, ficha):
    """[o que falta]. criado: o resumo da tela; ficha: o que ler_cre leu do save"""
    if nome in SOBE:
        atributo, i = SOBE[nome]
        m = re.search(rf"{atributo}\D{{0,12}}(\d+)", criado)
        if not m:
            return [f"o resumo da criacao nao mostra {atributo}"]
        return [] if ficha["atributos"][i] == int(m[1]) + 1 else [f"{atributo} {m[1]} na criacao e {ficha['atributos'][i]} no jogo, esperava 1 a mais"]
    if nome == "drow":
        xp = [e[1] for e in ficha["efeitos"] if e[0] == 104]
        return [] if xp == [80] else [f"experiencia {xp}, esperava 80"]
    if nome == "gnomo-das-profundezas":  # criado no nivel 1: so os 20 do comeco, e nenhuma parcela por nivel
        fixo, passa = ([e[1] for e in ficha[k] if e[0] == 166] for k in ("efeitos", "passageiros"))
        return [] if fixo == [20] and not passa else [f"resistencia a magia {fixo} e por nivel {passa}, esperava 20 e nada"]
    return []


def main():
    import comparar_personagem as c
    import prova_rapida as rapida
    import provar_equipe as q
    import provar_subraca as ps
    casos = tuple(c for c in CASOS if "--so" not in sys.argv or c[0] == sys.argv[sys.argv.index("--so") + 1])
    if not casos:
        sys.exit("--so: " + ", ".join(c[0] for c in CASOS))
    ps.CASOS = casos
    args = [x for x in sys.argv[1:] if x not in ("--so", casos[0][0])]
    copia, destino = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
    if "--so-comparar" in sys.argv:
        ruim = ps.main(args)
    else:
        with tempfile.TemporaryDirectory(prefix="racas-", dir=Path.home() / ".cache") as t:
            magias = instalar(copia, t + "/j")[0]
        with rapida.tranca(copia):
            try:
                rapida.por(copia, {copia / n: b for n, b in magias.items()})
                ruim = ps.main(args)
            finally:
                rapida.devolver(copia)
    for nome, *_ in casos:
        gams, log = q.lidos(destino / nome), destino / nome / "jogo.log"
        if not gams:
            continue
        ficha = c.ler_cre(q.protagonista(max(gams, key=lambda g: struct.unpack_from("<I", g, 8)[0])))
        criado = re.search(r"CRIADO \d+ <<(.*?)>>", log.read_text(errors="replace"), re.S)
        falta = julgar(nome, criado[1] if criado else "", ficha)
        ruim = ruim or int(bool(falta))
        print(f"{nome}: " + ("; ".join(falta) or "o ganho novo esta na ficha"))
    return ruim


if __name__ == "__main__":
    sys.exit(main())
