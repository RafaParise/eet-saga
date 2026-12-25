#!/usr/bin/env python3
"""vozes_iwd2.py - monta o mod vozes_iwd2: as vozes de jogador do Icewind Dale 2 para o EET (P10, 24/12/2026). So SOMA.

  python3 ferramentas/vozes_iwd2.py                      so mostra o que montaria
  python3 ferramentas/vozes_iwd2.py --aplicar            monta em ~/Jogos/EET/_instaladores/vozes-iwd2/vozes_iwd2
  python3 ferramentas/vozes_iwd2.py --conferir PASTA_DO_JOGO   sons, CHARSND, falas e nomes estao la? (so le)
12 vozes novas (41 falas cada) e as falas que as 30 vozes do IWD1 ja instaladas (mod vozes_iwd) tem a mais no IWD2: estas so
entram em linha VAZIA da coluna. Quem instala e desfaz e o instalar_mods.py (passo vozes-iwd2).
Entradas em ~/Jogos/_vozes-iwd2 (texto e som comprados: nunca a git, Duet ou IA externa): pares.json (comparar_vozes.py),
legendas.json (transcrever_vozes.py, ingles) e pt.json (a traducao; aceita {"chave": "pt"}).
O motor sorteia por faixa seguida e para na primeira linha vazia; as linhas 83 a 92 tocam em qualquer jogo (lido no executavel 2.7.3).
Sem lugar no motor: som 42 (segundo critico) e 43 (queda). Saida 0 = ok; 1 = falta algo.
"""
import argparse
import json
import re
import shutil
import struct
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from vozes_jogador import IDIOMAS, NOVOS, leitor_tlk, ler_tabela

RAIZ = Path(__file__).resolve().parent.parent
SONS = RAIZ / "Icewind Dale 2/Sounds"
DADOS = Path.home() / "Jogos/_vozes-iwd2"
SAIDA = Path.home() / "Jogos/EET/_instaladores/vozes-iwd2"
MOD = "vozes_iwd2"
# (numeros do som no IWD2, linhas da CHARSND), na mesma ordem: um grupo = uma ocasiao
GRUPOS = [((1, 2), (1, 83)), ((3, 4, 5, 6, 7), (9, 10, 11, 12, 13)), ((8, 9), (6, 84)), ((10, 11), (7, 85)), ((12, 13), (8, 86)),
          ((14, 15), (20, 87)), ((16, 17, 18, 19, 20, 21, 22), (26, 27, 28, 29, 30, 31, 88)),
          ((23, 24, 25, 26, 27, 28, 29), (32, 33, 34, 79, 80, 81, 82)), ((30, 31, 32, 33), (35, 36, 37, 38)),
          ((34, 35, 36), (18, 89, 90)), ((37, 38), (19, 91)), ((39, 40), (53, 92)), ((41,), (65,))]
# a letra do arquivo por linha, igual a das vozes do IWD1; as outras linhas usam som avulso no override
LETRA = {6: "b", 7: "c", 8: "d", 9: "a", 10: "8", 11: "9", 18: "l", 19: "m", 20: "e", 26: "f", 27: "g", 28: "h", 29: "0", 32: "i", 33: "j",
         34: "k", 35: "x", 36: "y", 37: "_", 38: "#", 53: "w", 65: "z", 79: "s", 80: "t", 81: "u", 82: "v"}
NOVAS = {"Female_Barbarian_1": ("I2FBARB", "Bárbara", "Barbarian (female)"), "Female_Bard_1": ("I2FBARD", "Barda", "Bard (female)"),
         "Female_Drow_1": ("I2FDROW", "Drow, mulher", "Drow (female)"), "Female_Halforc_1": ("I2FHORC", "Meio-orc, mulher", "Half-orc (female)"),
         "Female_Monk_1": ("I2FMONK", "Monja", "Monk (female)"), "Female_Sorcerer_1": ("I2FSORC", "Feiticeira", "Sorceress"),
         "Male_Barbarian_1": ("I2MBARB", "Bárbaro", "Barbarian (male)"), "Male_Bard_1": ("I2MBARD", "Bardo", "Bard (male)"),
         "Male_Drow_1": ("I2MDROW", "Drow, homem", "Drow (male)"), "Male_Halforc_1": ("I2MHORC", "Meio-orc, homem", "Half-orc (male)"),
         "Male_Monk_1": ("I2MMONK", "Monge", "Monk (male)"), "Male_Sorcerer_1": ("I2MSORC", "Feiticeiro", "Sorcerer")}


def planejar(sons, pares):
    """[(coluna, nova?, [(linha, som, arquivo, chave da legenda)])]; som avulso = I2V0001 em diante, na ordem das pastas"""
    plano, avulso = [], 0
    for pasta in sorted(p for p in sons.iterdir() if p.is_dir()):
        por = {int(f.stem[-2:]): f for f in pasta.iterdir() if f.suffix.lower() == ".wav"}
        nova = pasta.name in NOVAS
        if nova:
            col, feitos = NOVAS[pasta.name][0], {}
        else:
            dela = pares[pasta.name]
            nome = next(iter(dela["iguais"])).lower()
            col, feitos = NOVOS.get(nome, nome).upper(), {int(a[-2:]): b[-1].lower() for a, b in dela["pares"].items()}
        ocupadas = set() if nova else set(LETRA) - {65}  # o IWD1 nao tem fala de acerto critico
        falas = []
        for numeros, linhas in GRUPOS:
            livres = [l for l in linhas if l not in ocupadas]
            novos = [n for n in numeros if n not in feitos and n in por]
            for n in novos[len(livres):]:  # o IWD2 trocou a ocasiao de um som do IWD1 e a faixa encheu: gemido de morte nao vira fala de arranhao
                print(f"fora: {pasta.name} som {n}, sem linha vazia na ocasiao dele")
            for n, linha in zip(novos, livres):
                if nova and linha in LETRA:
                    som = col + LETRA[linha].upper()
                else:
                    avulso += 1
                    som = f"I2V{avulso:04d}"
                falas.append((linha, som, por[n], f"{pasta.name}__{n:02d}"))
        plano.append((col, nova, sorted(falas, key=lambda x: x[0])))
    return plano


def textos(plano, dados):
    """{lingua: {chave: texto}}; recusa se faltar fala"""
    en = json.loads((dados / "legendas.json").read_text(encoding="utf-8"))
    pt = json.loads((dados / "pt.json").read_text(encoding="utf-8")) if (dados / "pt.json").is_file() else {}
    chaves = [f[3] for _, _, falas in plano for f in falas]
    for nome, d in (("legendas.json", en), ("pt.json", pt)):
        faltam = [c for c in chaves if not d.get(c, "").strip()]
        if faltam:
            raise SystemExit(f"{nome}: faltam {len(faltam)} falas ({', '.join(faltam[:5])})")
    return {"en_US": en, "pt_BR": pt}


def tra(plano, falas_de, lingua):
    linhas = ["@1 = ~Vozes de jogador do Icewind Dale 2~" if lingua == "pt_BR" else "@1 = ~Icewind Dale II player voices~"]
    linhas += [f"@{100 + i} = ~IWD2: {n[1 if lingua == 'pt_BR' else 2]}~" for i, n in enumerate(NOVAS.values())]
    n = 1000
    for _, _, falas in plano:
        for _, som, _, chave in falas:
            linhas.append(f"@{n} = ~~~~~{falas_de[lingua][chave]}~~~~~ [{som}]")
            n += 1
    return "\n".join(linhas) + "\n"


def tp2(plano):
    s = ["// vozes_iwd2 - gerado por ferramentas/vozes_iwd2.py; nao editar. So acrescenta sons, colunas e falas.",
         f"BACKUP ~{MOD}/backup~", "AUTHOR ~Rafael e Univo~", "VERSION ~v1~", ""]
    s += [f"LANGUAGE ~{nome}~ ~{l.lower()}~ ~{MOD}/tra/{l.lower()}/setup.tra~" for nome, l in IDIOMAS]
    s += ["", "BEGIN @1 DESIGNATED 0 LABEL ~vozes_iwd2-todas~", "REQUIRE_PREDICATE GAME_IS ~eet~ ~EET~",
          "REQUIRE_PREDICATE MOD_IS_INSTALLED ~vozes_iwd.tp2~ 0 ~vozes_iwd~",
          f"COPY ~{MOD}/sons~ ~lang/en_US/sounds~", f"COPY ~{MOD}/avulsos~ ~override~", ""]
    n, emendas = 1000, []
    for col, nova, falas in plano:
        numero = {f[0]: n + i for i, f in enumerate(falas)}
        n += len(falas)
        s += [f"OUTER_SET r{a} = RESOLVE_STR_REF(@{a})" for a in numero.values()]
        if nova:
            valores = " ".join(f"%r{numero[l]}%" if l in numero else "-1" for l in range(1, 100))
            s += [f"APPEND_COL ~charsnd.2da~ ~$ $ {col} {valores}~", ""]
        else:
            emendas += [f"  SET_2DA_ENTRY_LATER ~falas~ $lin(~{l}~) $col(~{col}~) ~%r{a}%~" for l, a in numero.items()]
    if emendas:
        s += ["COPY_EXISTING ~charsnd.2da~ ~override~ // as falas a mais, so em linha vazia", "  COUNT_2DA_COLS cols",
              "  COUNT_2DA_ROWS cols linhas", "  FOR (c = 0; c < cols - 1; ++c) BEGIN // o cabecalho tem uma coluna a menos",
              "    READ_2DA_ENTRY 0 c (cols - 1) nome", "    SET $col(~%nome%~) = c + 1", "  END",
              "  FOR (l = 0; l < linhas; ++l) BEGIN", "    READ_2DA_ENTRY l 0 cols nome", "    SET $lin(~%nome%~) = l", "  END"]
        s += emendas + ["  SET_2DA_ENTRIES_NOW ~falas~ cols", ""]
    s += [f"OUTER_SET nome{i} = RESOLVE_STR_REF(@{100 + i})" for i in range(len(NOVAS))]
    lista = "%WNL%".join(f"filenames_stringrefs['{v[0]}'] = {{%nome{i}%, 2}}" for i, v in enumerate(NOVAS.values()))
    s += ["COPY_EXISTING ~bgee.lua~ ~override~ // o nome de cada voz na lista",
          "  COUNT_REGEXP_INSTANCES ~^filenames_stringrefs *= *{}~ achou",
          "  PATCH_IF achou != 1 BEGIN PATCH_FAIL ~bgee.lua sem filenames_stringrefs~ END",
          f"  REPLACE_TEXTUALLY ~^filenames_stringrefs *= *{{}}~ ~filenames_stringrefs={{}}%WNL%{lista}~", ""]
    return "\n".join(s)


def converter(par):
    """ACM do IWD2 (atras de 28 bytes de cabecalho WAVC) -> Ogg Vorbis com nome .wav, como o IWD EE faz.
    O decodificador reclama do fim de alguns arquivos e perde ate 20 ms: vale a conta de amostras do cabecalho, nao o codigo de saida."""
    de, para = par
    d = de.read_bytes()
    if d[:4] != b"WAVC" or struct.unpack_from("<HHH", d, 20) != (1, 16, 22050):
        raise SystemExit(f"{de}: nao e WAVC mono de 22050 Hz")
    quer = struct.unpack_from("<I", d, 8)[0]
    pcm = subprocess.run(["ffmpeg", "-v", "quiet", "-threads", "1", "-f", "acm", "-i", "pipe:0", "-f", "s16le", "-"], input=d[28:], capture_output=True).stdout
    if len(pcm) < quer - 4410:  # 0,1 s
        raise SystemExit(f"{de}: so {len(pcm)} de {quer} bytes de som")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-threads", "1", "-f", "s16le", "-ar", "22050", "-ac", "1", "-i", "pipe:0", "-c:a", "libvorbis", "-q:a", "5", "-f", "ogg", str(para)],
                   input=pcm.ljust(quer, b"\0")[:quer], check=True)


def montar(plano, falas_de, saida, conv=converter):
    mod, tmp = saida / MOD, saida / (MOD + ".tmp")
    shutil.rmtree(tmp, ignore_errors=True)
    for d in ("sons", "avulsos"):
        (tmp / d).mkdir(parents=True)
    pares = [(arq, tmp / ("avulsos" if som.startswith("I2V") else "sons") / f"{som.lower()}.wav") for _, _, falas in plano for _, som, arq, _ in falas]
    with ThreadPoolExecutor(4) as e:
        list(e.map(conv, pares))
    for _, l in IDIOMAS:
        (tmp / "tra" / l.lower()).mkdir(parents=True)
        (tmp / "tra" / l.lower() / "setup.tra").write_text(tra(plano, falas_de, l), encoding="utf-8")
    (tmp / f"{MOD}.tp2").write_text(tp2(plano), encoding="utf-8")
    shutil.rmtree(mod, ignore_errors=True)
    tmp.rename(mod)
    return mod


def conferir(plano, falas_de, jogo, mod, lingua="pt_BR"):
    """Lista do que falta ou difere no jogo."""
    erros = []
    acha = lambda d: {f.name.lower(): f for f in d.iterdir()}
    sons, over = acha(jogo / "lang/en_US/sounds"), acha(jogo / "override")
    tabela = ler_tabela(over["charsnd.2da"].read_text("latin1"))
    aqui = leitor_tlk(jogo / f"lang/{lingua}/dialog.tlk")
    for col, nova, falas in plano:
        if col not in tabela:
            erros.append(f"CHARSND sem a coluna {col}")
            continue
        for linha, som, _, chave in falas:
            avulso = som.startswith("I2V")
            la = (over if avulso else sons).get(som.lower() + ".wav")
            if la is None or la.read_bytes() != (mod / ("avulsos" if avulso else "sons") / f"{som.lower()}.wav").read_bytes():
                erros.append(f"som {som} falta ou difere")
            ref = tabela[col].get(linha, -1)
            if ref < 0 or (aqui(ref)[0].upper(), aqui(ref)[1]) != (som, falas_de[lingua][chave]):
                erros.append(f"{col} linha {linha}: fala {ref} e {aqui(ref) if ref >= 0 else 'vazia'}")
        cheias = {l for l, r in tabela[col].items() if r >= 0}
        for faixa in (range(9, 14), range(26, 32), range(32, 35), range(35, 39), range(79, 83), range(89, 91)):
            buraco = next((l for l in faixa if l not in cheias), None)
            if buraco and any(l > buraco for l in cheias if l in faixa):
                erros.append(f"{col}: linha {buraco} vazia no meio da faixa, o motor para ali")
    lua = over["bgee.lua"].read_text("utf-8", "replace")
    for col, pt, en in NOVAS.values():
        m = re.findall(rf"^filenames_stringrefs\['{col}'\] = \{{(\d+), 2\}}", lua, re.M)
        if len(m) != 1 or aqui(int(m[0]))[1] != f"IWD2: {pt if lingua == 'pt_BR' else en}":
            erros.append(f"{col}: sem nome na lista de vozes")
    return erros


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sons", type=Path, default=SONS)
    ap.add_argument("--dados", type=Path, default=DADOS)
    ap.add_argument("--saida", type=Path, default=SAIDA)
    modo = ap.add_mutually_exclusive_group()
    modo.add_argument("--aplicar", action="store_true")
    modo.add_argument("--conferir", type=Path, metavar="JOGO")
    a = ap.parse_args(argv)
    plano = planejar(a.sons, json.loads((a.dados / "pares.json").read_text(encoding="utf-8")))
    novas = [p for p in plano if p[1]]
    print(f"{len(novas)} vozes novas com {sum(len(p[2]) for p in novas)} falas; {len(plano) - len(novas)} vozes do IWD1 ganham {sum(len(p[2]) for p in plano if not p[1])} falas")
    if a.conferir:
        erros = conferir(plano, textos(plano, a.dados), a.conferir, a.saida / MOD)
        print("\n".join(erros[:20] + [f"{len(erros)} erro(s)"]) if erros else "ok: sons, colunas, falas e nomes conferem")
        return 1 if erros else 0
    if a.aplicar:
        print(f"montado em {montar(plano, textos(plano, a.dados), a.saida)}")
    else:
        print("simulacao: " + ", ".join(f"{p[0]} {len(p[2])}" for p in plano) + "\n(--aplicar monta)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
