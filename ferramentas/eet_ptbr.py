#!/usr/bin/env python3
"""eet_ptbr.py - monta a traducao pt_BR do EET v15 (que nao tem pt-BR) e a acrescenta ao instalador extraido.

Por que existe (20/12/2026, Claude, 11a sessao): Pedido 5 do Rafael ("TUDO em portugues do Brasil"). A traducao da
comunidade (DarthNihilus530, forum G3, 14/12/2025) ficou fora do ar (Drive: arquivo pede login, pasta 404). A nota aos
tradutores do EET diz que ~90% do texto ja existe nos dialog.tlk do BG:EE/SoD/BG2:EE, com o numero da string anotado
no comentario acima de cada entrada. Entao:
  - o que sai do TLK pt_BR do jogo, sai por script (regras abaixo, por tipo de comentario);
  - o resto (capitulos reescritos em 1a pessoa, titulos, FATESP...) vem de um .tra MANUAL, escrito a mao;
  - setup.tra fica em ingles (a nota manda: so letras ASCII no WeiDU); readme e movies: o EET cai no en_US sozinho.
O TEXTO do TLK e do jogo comprado: a saida vai para ~/Jogos/EET/_instaladores (fora de git, Duet e IA externa).
O .tra manual fica em `traducao/` do projeto (nao vai ao Duet: a lista do Duet e CLAUDE.md, docs/, ferramentas/, memoria/*.md).

Regras automaticas do chapters.tra (comentario `//@N ...` acima da entrada):
  "no changes"                 -> texto da string N (+ o som [XXX] da entrada inglesa, se houver)
  "@a+@b+@c removed newlines"  -> strings juntas com espaco, sem quebras de linha
  "removed CHAPTER X"          -> string N sem o titulo "CAPITULO ..." do inicio
  "Chapter X -> Chapter Y"     -> string N com a 1a linha trocada pelo titulo da entrada manual (@num no .tra manual) ou,
                                  sem ela, por "Capitulo Y" traduzido (titulo_pt)
  outros                       -> exigem a entrada no .tra manual (o script lista as que faltam e sai 2)
Secao BG1 e BG:SoD usam o TLK do BG:EE; BG2:SoA e BG2:ToB, o do BG2:EE.

Uso:
  python3 ferramentas/eet_ptbr.py mostrar --tlk ARQ N [N...]       imprime strings do TLK (conferir)
  python3 ferramentas/eet_ptbr.py montar  [--aplicar]                monta lang/pt_BR (simulacao por padrao: lista o que falta)
  python3 ferramentas/eet_ptbr.py acrescentar EET_DIR [--aplicar]    poe lang/pt_BR e o bloco LANGUAGE no EET.tp2 (idempotente)
  python3 ferramentas/eet_ptbr.py desfazer EET_DIR                   tira o bloco e a pasta pt_BR
Saida 0 = ok; 2 = falta traducao ou arquivo.
"""
import argparse
import re
import shutil
import struct
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
PROJETO = AQUI.parent
BASE = Path.home() / "Jogos" / "EET"
EN_US = BASE / "_instaladores" / "eet" / "EET" / "lang" / "en_US"
TLK_BG1 = BASE / "bgee" / "lang" / "pt_BR" / "dialog.tlk"
TLK_BG2 = PROJETO / "Baldur's Gate II Enhanced Edition" / "lang" / "pt_BR" / "dialog.tlk"
MANUAL = PROJETO / "traducao" / "eet_pt_BR_manual.tra"
SAIDA = BASE / "_instaladores" / "eet-pt_BR"
ARQUIVOS = ["2da.tra", "chapters.tra", "compatibility.tra", "dialog.tra", "prompts.tra"]
MAPA = "map_mods_trans.tra"  # formato proprio: @BG0400 = "Alto###Chionthar" (o EET le por FILE_CONTAINS_EVALUATED)
MANUAL_MAPA = PROJETO / "traducao" / "eet_pt_BR_mapa.tra"
COPIAR_EN = ["setup.tra"]
MARCA = "// pt_BR acrescentado por ferramentas/eet_ptbr.py (projeto EET do Rafael)"
BLOCO = MARCA + """
LANGUAGE ~Portugues do Brasil (Brazilian Portuguese)~
  ~pt_BR~
  ~EET/lang/pt_BR/prompts.tra~
  ~EET/lang/pt_BR/setup.tra~
  ~EET/lang/pt_BR/chapters.tra~
  ~EET/lang/pt_BR/dialog.tra~
  ~EET/lang/pt_BR/2da.tra~
  ~EET/lang/pt_BR/compatibility.tra~
"""

NUMEROS = ["", "Um", "Dois", "Três", "Quatro", "Cinco", "Seis", "Sete", "Oito", "Nove", "Dez", "Onze", "Doze", "Treze",
           "Catorze", "Quinze", "Dezesseis", "Dezessete", "Dezoito", "Dezenove", "Vinte", "Vinte e Um", "Vinte e Dois"]
EN_NUMEROS = ["", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten", "Eleven", "Twelve",
              "Thirteen", "Fourteen", "Fifteen", "Sixteen", "Seventeen", "Eighteen", "Nineteen", "Twenty", "Twenty One",
              "Twenty Two"]
RE_MAPA = re.compile(r'^@(\w+)\s*=\s*"([^"]*)"', re.M)


def titulo_extenso(en):
    """'Chapter Thirteen' -> 'Capítulo Treze'; 'CHAPTER TWENTY ONE' -> 'CAPÍTULO VINTE E UM'; senao None."""
    m = re.fullmatch(r"(Chapter|CHAPTER) ([A-Za-z ]+)", en.strip())
    if not m:
        return None
    nomes = [n.lower() for n in EN_NUMEROS]
    if m.group(2).lower() not in nomes:
        return None
    pt = "Capítulo " + NUMEROS[nomes.index(m.group(2).lower())]
    return pt.upper() if m.group(1) == "CHAPTER" else pt


def ler_tlk(caminho):
    """Lista de strings (UTF-8) de um dialog.tlk V1 das versoes EE."""
    dados = Path(caminho).read_bytes()
    if dados[:8] != b"TLK V1  ":
        raise ValueError(f"{caminho}: nao e TLK V1")
    _lingua, total, inicio = struct.unpack_from("<HII", dados, 8)
    textos = []
    for i in range(total):
        _flags, _som, _vol, _tom, desloc, tam = struct.unpack_from("<H8sIIII", dados, 18 + 26 * i)
        textos.append(dados[inicio + desloc:inicio + desloc + tam].decode("utf-8", errors="replace"))
    return textos


RE_ENTRADA = re.compile(r"@(-?\d+)\s*=\s*~(.*?)~([ \t]*\[[^\]\n]*\])?", re.S)


def ler_tra(texto):
    """[(num, texto, som, comentario, secao)] na ordem do arquivo. Comentario = ultima linha // antes da entrada."""
    entradas = []
    pos = 0
    secao = ""
    for m in RE_ENTRADA.finditer(texto):
        antes = texto[pos:m.start()]
        pos = m.end()
        comentario = ""
        for linha in antes.splitlines():
            linha = linha.strip()
            s = re.match(r"/////\s+(BG1|BG:SoD|BG2:SoA|BG2:ToB|textscreens[\w ]*|Common)\s", linha)
            if s:
                secao = s.group(1).strip()
            elif linha.startswith("//") and not linha.startswith("/////"):
                comentario = linha[2:].strip()
        entradas.append((int(m.group(1)), m.group(2), (m.group(3) or "").strip(), comentario, secao))
    return entradas


def titulo_pt(en):
    """'Chapter 13: Part 2' -> 'Capítulo 13: Parte 2'."""
    return en.replace("Chapter", "Capítulo").replace("Part", "Parte")


def sem_titulo(texto):
    """Tira a 1a linha (o titulo 'CAPÍTULO DOIS') e as linhas vazias depois dela."""
    linhas = texto.split("\n")
    return "\n".join(linhas[1:]).lstrip("\n")


def automatico(num, en, comentario, secao, tlk1, tlk2, manual):
    """Texto pt_BR da entrada do chapters.tra, ou None se precisa do .tra manual."""
    tlk = tlk2 if secao.startswith("BG2") else tlk1
    if titulo_extenso(en):
        return titulo_extenso(en)
    refs = [int(x) for x in re.findall(r"@(\d+)", comentario)]
    if not refs:
        return None
    if comentario.endswith("no changes") and len(refs) == 1 and secao in ("BG1", "BG:SoD", "BG2:SoA", "BG2:ToB"):
        return tlk[refs[0]]
    if comentario.endswith("removed newlines"):
        return " ".join(" ".join(tlk[r].split()) for r in refs)
    if "removed CHAPTER" in comentario:
        return sem_titulo(tlk[refs[0]])
    m = re.search(r"-> (Chapter .+)$", comentario)
    if m and secao.startswith("BG2"):
        return titulo_pt(m.group(1)) + "\n\n" + sem_titulo(tlk[refs[0]]).lstrip()
    return None


def escrever_tra(entradas_pt):
    """[(num, texto, som)] -> texto .tra. Texto com ~ vira %...% nao: o EET nao usa ~ dentro; recusa se houver."""
    saida = []
    for num, texto, som in entradas_pt:
        if "~" in texto:
            raise ValueError(f"@{num}: texto com ~")
        saida.append(f"@{num} = ~{texto}~" + (f" {som}" if som else ""))
    return "\n".join(saida) + "\n"


def montar(en_dir, tlk1_arq, tlk2_arq, manual_arq, mapa_arq=MANUAL_MAPA):
    """{arquivo: texto_pt} e lista do que falta."""
    manual = {n: (t, s) for n, t, s, _c, _sec in ler_tra(Path(manual_arq).read_text(encoding="utf-8"))} if Path(manual_arq).exists() else {}
    tlk1 = ler_tlk(tlk1_arq)
    tlk2 = ler_tlk(tlk2_arq)
    resultado, faltam = {}, []
    for nome in ARQUIVOS:
        en = ler_tra(Path(en_dir, nome).read_text(encoding="utf-8"))
        pt = []
        for num, texto, som, comentario, secao in en:
            if num in manual:
                t, s = manual[num]
                pt.append((num, t, s or som))
                continue
            t = automatico(num, texto, comentario, secao, tlk1, tlk2, manual) if nome == "chapters.tra" else None
            if t is None:
                faltam.append(f"{nome} @{num} ({comentario or 'sem nota'}): {texto[:60]!r}")
            else:
                pt.append((num, t, som))
        resultado[nome] = escrever_tra(pt)
    resultado[MAPA], faltam_mapa = montar_mapa(Path(en_dir, MAPA), mapa_arq)
    return resultado, faltam + faltam_mapa


def montar_mapa(en_arq, manual_arq):
    """Mesmas chaves do ingles, na mesma ordem, com o texto do manual. Espaco vira ### (o EET exige)."""
    en = RE_MAPA.findall(Path(en_arq).read_text(encoding="utf-8"))
    manual = dict(RE_MAPA.findall(Path(manual_arq).read_text(encoding="utf-8"))) if Path(manual_arq).exists() else {}
    linhas, faltam = [], []
    for chave, texto in en:
        if chave not in manual:
            faltam.append(f"{MAPA} @{chave}: {texto!r}")
            continue
        linhas.append(f'@{chave} = "{manual[chave].replace(" ", "###")}"')
    return "\n".join(linhas) + "\n", faltam


def cmd_montar(args):
    resultado, faltam = montar(args.en, args.tlk1, args.tlk2, args.manual, args.mapa)
    for f in faltam:
        print("FALTA", f)
    print(f"{sum(len(ler_tra(t)) + len(RE_MAPA.findall(t)) for t in resultado.values())} entrada(s) prontas; {len(faltam)} faltando")
    if faltam:
        return 2
    if not args.aplicar:
        print(f"simulacao: --aplicar grava em {args.saida}")
        return 0
    saida = Path(args.saida)
    saida.mkdir(parents=True, exist_ok=True)
    for nome, texto in resultado.items():
        (saida / nome).write_text(texto, encoding="utf-8")
    for nome in COPIAR_EN:
        shutil.copy2(Path(args.en, nome), saida / nome)
    print(f"gravado em {saida}")
    return 0


def acrescentar(eet_dir, origem, aplicar=True):
    """Poe lang/pt_BR e o bloco LANGUAGE (no fim da lista, indice = numero de LANGUAGE antes). Devolve o indice."""
    eet_dir = Path(eet_dir)
    tp2 = eet_dir / "EET.tp2"
    texto = tp2.read_text(encoding="utf-8")
    blocos = re.findall(r"^LANGUAGE ", texto, re.M)
    if MARCA in texto:
        return len(blocos) - 1
    indice = len(blocos)
    for nome in ARQUIVOS + [MAPA] + COPIAR_EN:
        if not Path(origem, nome).exists():
            raise FileNotFoundError(Path(origem, nome))
    if aplicar:
        ultimo = list(re.finditer(r"^LANGUAGE .*?(?=^\S)", texto, re.M | re.S))[-1]
        texto = texto[:ultimo.end()] + BLOCO + "\n" + texto[ultimo.end():]
        destino = eet_dir / "lang" / "pt_BR"
        destino.mkdir(parents=True, exist_ok=True)
        for nome in ARQUIVOS + [MAPA] + COPIAR_EN:
            shutil.copy2(Path(origem, nome), destino / nome)
        tp2.write_text(texto, encoding="utf-8")
    return indice


def desfazer(eet_dir):
    eet_dir = Path(eet_dir)
    tp2 = eet_dir / "EET.tp2"
    texto = tp2.read_text(encoding="utf-8")
    if MARCA in texto:
        tp2.write_text(texto.replace(BLOCO + "\n", "").replace(BLOCO, ""), encoding="utf-8")
    shutil.rmtree(eet_dir / "lang" / "pt_BR", ignore_errors=True)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("mostrar")
    m.add_argument("--tlk", default=str(TLK_BG1))
    m.add_argument("num", type=int, nargs="+")
    mo = sub.add_parser("montar")
    mo.add_argument("--aplicar", action="store_true")
    mo.add_argument("--en", default=str(EN_US))
    mo.add_argument("--tlk1", default=str(TLK_BG1))
    mo.add_argument("--tlk2", default=str(TLK_BG2))
    mo.add_argument("--manual", default=str(MANUAL))
    mo.add_argument("--saida", default=str(SAIDA))
    mo.add_argument("--mapa", default=str(MANUAL_MAPA))
    a = sub.add_parser("acrescentar")
    a.add_argument("eet_dir")
    a.add_argument("--origem", default=str(SAIDA))
    a.add_argument("--aplicar", action="store_true")
    d = sub.add_parser("desfazer")
    d.add_argument("eet_dir")
    args = p.parse_args(argv)
    if args.cmd == "mostrar":
        tlk = ler_tlk(args.tlk)
        for n in args.num:
            print(f"--- @{n}\n{tlk[n]}")
        return 0
    if args.cmd == "montar":
        return cmd_montar(args)
    if args.cmd == "acrescentar":
        try:
            i = acrescentar(args.eet_dir, args.origem, args.aplicar)
        except FileNotFoundError as e:
            print("falta:", e)
            return 2
        print(("acrescentado" if args.aplicar else "simulacao") + f": pt_BR = --language {i}")
        return 0
    desfazer(args.eet_dir)
    print("desfeito")
    return 0


if __name__ == "__main__":
    sys.exit(main())
