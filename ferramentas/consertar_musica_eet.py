#!/usr/bin/env python3
"""consertar_musica_eet.py - devolve a musica do BG1/SoD a um EET instalado em disco que diferencia maiuscula.

Dois defeitos achados em 19/12/2026 (Claude, 7a sessao), no EET v15 instalado pelo WeiDU 251 em ~/Jogos/EET/eet (btrfs):
  1. O EET renomeia musicas do BG1 para nomes em MAIUSCULA (BC1->BC3, BF1->BF3, THEME->BGTHEME, tabela
     table_2DA_songlist em EET/lib/bg2_2DA.tph). O motor 2.7.3.0 de Linux pede o nome em minuscula
     ("install:/music/bf3.mus"): num disco que diferencia maiuscula o arquivo nao aparece.
  2. Uma tentativa de instalacao que falhou antes criou as pastas de musica VAZIAS; a tentativa boa ve a pasta
     "ja existente" e pula a copia dos .acm (EET.tp2, secao "ACM / MUS", copy_acm = 0). Resultado: 57 pastas vazias.

O conserto faz o que o EET.tp2 faria, so dentro de eet/music:
  A. renomeia para minuscula o que esta em maiuscula na raiz de music/ (pasta e .mus), se o nome em minuscula nao existe;
  B. enche cada pasta VAZIA (ou ausente) com os .acm da pasta de mesmo nome do BG:EE (bgee/music), trocando o
     prefixo pelo nome novo da tabela (bf1a1.acm -> bf3a1.acm), tudo em minuscula. Pasta com arquivo (a do BG2) nao se toca.

Uso:
  python3 ferramentas/consertar_musica_eet.py               simulacao: lista o que faria (nada muda)
  python3 ferramentas/consertar_musica_eet.py --aplicar     faz, com foto (reflink) de music/ e registro para desfazer
  python3 ferramentas/consertar_musica_eet.py --desfazer    apaga o que copiou e desfaz as renomeacoes (pelo registro)
  --eet DIR    pasta do EET (padrao ~/Jogos/EET-ptBR/eet)     --bgee DIR   pasta do BG:EE (padrao: o eet/bgee_dir.txt)
Idempotente: rodar de novo depois do --aplicar nao acha nada a fazer. Saida 0 = ok; 2 = conflito ou pasta errada.
"""
import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

# Copia de EET/lib/bg2_2DA.tph (EET v15.0), table_2DA_songlist.
SONGLIST = {"BC1": "BC3", "BC2": "BC4", "BD1": "BD4", "BD2": "BD5", "BF1": "BF3", "BF2": "BF4",
            "BP1": "BP3", "BP2": "BP4", "TAV1": "TAV5", "TAV2": "TAV6", "TAV3": "TAV7", "TAV4": "TAV8",
            "THEME": "BGTHEME"}
REGISTRO = ".conserto-musica.json"


def destino_de(nome):
    """Nome (sem extensao) que o EET da a uma musica do BG:EE, ja em minuscula."""
    return SONGLIST.get(nome.upper(), nome).lower()


def planejar(eet, bgee):
    """Devolve (renomear, copiar, conflitos). renomear = [(de, para)], copiar = [(origem, destino)]."""
    musica = eet / "music"
    origem = bgee / "music"
    renomear, copiar, conflitos = [], [], []
    nomes = set(os.listdir(musica))
    for nome in sorted(nomes):
        baixo = nome.lower()
        if nome != baixo:
            if baixo in nomes:
                conflitos.append(f"{nome} e {baixo} existem os dois em music/")
            else:
                renomear.append((musica / nome, musica / baixo))
    # como music/ fica DEPOIS das renomeacoes
    depois ={p.name for _, p in renomear} | {n for n in nomes if n == n.lower()}
    for pasta in sorted(p for p in origem.iterdir() if p.is_dir()):
        dest = destino_de(pasta.name)
        alvo = musica / dest
        if dest in depois:
            atual = alvo if alvo.exists() else next(de for de, para in renomear if para == alvo)
            if atual.is_dir() and any(atual.iterdir()):
                continue  # pasta com musica (a do BG2 ou ja consertada): nao se toca
        for arq in sorted(pasta.iterdir()):
            if not arq.is_file():
                continue
            nome = arq.name.lower()
            if nome.startswith(pasta.name.lower()):
                nome = dest + nome[len(pasta.name):]
            copiar.append((arq, alvo / nome))
    return renomear, copiar, conflitos


def copiar_arquivo(de, para):
    para.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(["cp", "--reflink=auto", "--preserve=timestamps", str(de), str(para)],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise OSError(r.stderr.strip())


def foto(musica, raiz_fotos):
    """Copia de music/ por reflink (quase sem espaco no btrfs) antes de mexer."""
    raiz_fotos.mkdir(parents=True, exist_ok=True)
    alvo = raiz_fotos / time.strftime("music-%Y%m%d-%H%M%S")
    r = subprocess.run(["cp", "-a", "--reflink=auto", str(musica), str(alvo)], capture_output=True, text=True)
    if r.returncode != 0:
        raise OSError(r.stderr.strip())
    return alvo


def aplicar(eet, bgee, renomear, copiar, fotos):
    musica = eet / "music"
    feito = {"quando": time.strftime("%Y-%m-%d %H:%M:%S"), "bgee": str(bgee), "foto": None,
             "renomeados": [], "copiados": [], "pastas_criadas": []}
    if fotos is not None:
        feito["foto"] = str(foto(musica, fotos))
    reg = musica / REGISTRO
    try:
        for de, para in renomear:
            de.rename(para)
            feito["renomeados"].append([de.name, para.name])
        for de, para in copiar:
            if not para.parent.exists():
                feito["pastas_criadas"].append(para.parent.name)
            if para.exists():
                continue
            copiar_arquivo(de, para)
            feito["copiados"].append(str(para.relative_to(musica)))
    finally:
        antigo = json.loads(reg.read_text()) if reg.exists() else []
        antigo.append(feito)
        reg.write_text(json.dumps(antigo, indent=1, ensure_ascii=False))
    return feito


def desfazer(eet):
    musica = eet / "music"
    reg = musica / REGISTRO
    if not reg.exists():
        print("nada a desfazer (sem registro)")
        return 0
    lotes = json.loads(reg.read_text())
    for feito in reversed(lotes):
        for rel in reversed(feito["copiados"]):
            (musica / rel).unlink(missing_ok=True)
        for nome in feito["pastas_criadas"]:
            p = musica / nome
            if p.is_dir() and not any(p.iterdir()):
                p.rmdir()
        for de, para in reversed(feito["renomeados"]):
            if (musica / para).exists() and not (musica / de).exists():
                (musica / para).rename(musica / de)
        print(f"desfeito o lote de {feito['quando']}: {len(feito['copiados'])} copiados apagados, "
              f"{len(feito['renomeados'])} nomes devolvidos" + (f"; foto mantida em {feito['foto']}" if feito["foto"] else ""))
    reg.unlink()
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--eet", type=Path, default=Path.home() / "Jogos/EET-ptBR/eet")
    ap.add_argument("--bgee", type=Path)
    ap.add_argument("--fotos", type=Path, help="onde guardar a foto de music/ (padrao: EET/_fotos ao lado da pasta)")
    ap.add_argument("--sem-foto", action="store_true", help="nao tirar a foto (os testes usam)")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--aplicar", action="store_true")
    g.add_argument("--desfazer", action="store_true")
    a = ap.parse_args(argv)

    eet = a.eet.expanduser()
    if not (eet / "music").is_dir() or not (eet / "chitin.key").is_file():
        print(f"pasta do EET errada (sem music/ ou chitin.key): {eet}")
        return 2
    if a.desfazer:
        return desfazer(eet)
    bgee = a.bgee
    if bgee is None:
        txt = eet / "bgee_dir.txt"
        if not txt.is_file():
            print("sem --bgee e sem eet/bgee_dir.txt")
            return 2
        bgee = Path(txt.read_text().strip())
    if not (bgee / "music").is_dir():
        print(f"pasta do BG:EE sem music/: {bgee}")
        return 2

    renomear, copiar, conflitos = planejar(eet, bgee)
    for c in conflitos:
        print("CONFLITO", c)
    pastas = sorted({p.parent.name for _, p in copiar})
    print(f"renomear para minuscula: {len(renomear)}  " + " ".join(f"{d.name}->{p.name}" for d, p in renomear[:8])
          + (" ..." if len(renomear) > 8 else ""))
    print(f"copiar: {len(copiar)} arquivo(s) para {len(pastas)} pasta(s): " + " ".join(pastas[:12])
          + (" ..." if len(pastas) > 12 else ""))
    if conflitos:
        print("nada feito: resolva os conflitos antes")
        return 2
    if not renomear and not copiar:
        print("nada a fazer: musica ja conferida")
        return 0
    if not a.aplicar:
        print("SIMULACAO: nada mudou. Para fazer: --aplicar")
        return 0
    fotos = None if a.sem_foto else (a.fotos or eet.parent / "_fotos")
    feito = aplicar(eet, bgee, renomear, copiar, fotos)
    print(f"feito: {len(feito['renomeados'])} renomeados, {len(feito['copiados'])} copiados"
          + (f"; foto em {feito['foto']}" if feito["foto"] else "") + f"; registro em music/{REGISTRO}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
