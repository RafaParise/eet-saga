#!/usr/bin/env python3
"""vozes_desperados.py - monta o mod vozes_desperados: os seis protagonistas do Desperados (Steam) como vozes de jogador (P426, P427). So SOMA.

  python3 ferramentas/vozes_desperados.py                      so mostra o que montaria
  python3 ferramentas/vozes_desperados.py --aplicar            guarda os sons em ~/Jogos/_vozes-desperados/sons e monta em ~/Jogos/EET/_instaladores/vozes-desperados
  python3 ferramentas/vozes_desperados.py --conferir PASTA_DO_JOGO   sons, CHARSND, falas e nomes estao la? (so le)
Entrada: ~/Jogos/_vozes-desperados/falas.json {coluna: {"nome", "falas": {linha da CHARSND: [som, ingles, portugues]}}} (texto e som comprados: nunca
a git, Duet ou IA externa). Som "00e01v02" = expressions/dvi_xpt00e01v02.wav; "m12_d04_s02" = conversa da fase 12, texto oficial do texts.res.
Com os sons guardados o Desperados nao faz mais falta (P428). Na lista: "AoN: John Cooper". Quem instala e o instalar_mods.py (passo vozes-desperados).
Saida 0 = ok; 1 = falta algo.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from vozes_iwd2 import LETRA
from vozes_jogador import IDIOMAS, leitor_tlk, ler_tabela

DADOS = Path.home() / "Jogos/_vozes-desperados"
SAIDA = Path.home() / "Jogos/EET/_instaladores/vozes-desperados"
JOGO = Path.home() / ".local/share/Steam/steamapps/common/Desperados Wanted Dead or Alive/localisation/english/data"
MOD, AVULSO = "vozes_desperados", "DWV"
GANHO = "-8dB"  # medido em 02/01/2027 (EBU R128): mediana -12 no Desperados contra -19 a -25 nas vozes do jogo; igual para todas, a diferenca entre falas fica
# o motor sorteia por faixa seguida e para na primeira linha vazia
FAIXAS = (range(9, 14), range(26, 32), range(32, 35), range(35, 39), range(79, 83), range(89, 91))
OBRIGATORIAS = (1, 6, 7, 8, 9, 18, 19, 20, 26, 32, 35, 53, 65)


def planejar(dados):
    """[(coluna, nome, [(linha, recurso, som, ingles, portugues)])]; recusa tabela com fala repetida, sem texto ou com buraco na faixa"""
    plano, avulso, erros, usados = [], 0, [], set()
    for col, v in json.loads((dados / "falas.json").read_text(encoding="utf-8")).items():
        falas, cheias = [], {int(l) for l in v["falas"]}
        if len(col) != 7:
            erros.append(f"{col}: a coluna tem de ter 7 letras (a oitava e a da fala)")
        for linha, (som, en, pt) in sorted(v["falas"].items(), key=lambda x: int(x[0])):
            linha = int(linha)
            if linha in LETRA:
                rec = col + LETRA[linha].upper()
            else:
                avulso += 1
                rec = f"{AVULSO}{avulso:04d}"
            if som in usados or not en.strip() or not pt.strip() or "~" in en + pt:
                erros.append(f"{col} linha {linha}: som repetido ou fala sem texto")
            usados.add(som)
            falas.append((linha, rec, som, en, pt))
        erros += [f"{col}: falta a linha {l}" for l in OBRIGATORIAS if l not in cheias]
        for f in FAIXAS:
            buraco = next((l for l in f if l not in cheias), None)
            if buraco and any(l > buraco for l in cheias if l in f):
                erros.append(f"{col}: linha {buraco} vazia no meio da faixa, o motor para ali")
        plano.append((col, v["nome"], falas))
    if erros:
        raise SystemExit("\n".join(erros))
    return plano


def origem(som, jogo):
    if som[0] == "m":
        return next((jogo / f"interface/dialogs/level_{som[1:3]}").glob(f"*_{som}_sound.wav"))
    return jogo / f"sounds/expressions/dvi_xpt{som}.wav"


def guardar(plano, dados, jogo):
    """copia os sons usados para DADOS/sons; o que ja esta la fica"""
    (dados / "sons").mkdir(exist_ok=True)
    for _, _, falas in plano:
        for _, _, som, _, _ in falas:
            if not (dados / "sons" / f"{som}.wav").is_file():
                shutil.copyfile(origem(som, jogo), dados / "sons" / f"{som}.wav")


def tra(plano, lingua):
    pt, n = lingua == "pt_BR", 1000
    linhas = ["@1 = ~Vozes dos protagonistas do Desperados~" if pt else "@1 = ~Desperados player voices~"]
    linhas += [f"@{100 + i} = ~AoN: {p[1]}~" for i, p in enumerate(plano)]
    for _, _, falas in plano:
        for _, rec, _, en, br in falas:
            linhas.append(f"@{n} = ~~~~~{br if pt else en}~~~~~ [{rec}]")
            n += 1
    return "\n".join(linhas) + "\n"


def tp2(plano):
    s = [f"// {MOD} - gerado por ferramentas/vozes_desperados.py; nao editar. So acrescenta sons, colunas e falas.",
         f"BACKUP ~{MOD}/backup~", "AUTHOR ~Rafael e Univo~", "VERSION ~v1~", ""]
    s += [f"LANGUAGE ~{nome}~ ~{l.lower()}~ ~{MOD}/tra/{l.lower()}/setup.tra~" for nome, l in IDIOMAS]
    s += ["", f"BEGIN @1 DESIGNATED 0 LABEL ~{MOD}-todas~", "REQUIRE_PREDICATE GAME_IS ~eet~ ~EET~",
          f"COPY ~{MOD}/sons~ ~lang/en_US/sounds~", f"COPY ~{MOD}/avulsos~ ~override~", ""]
    n = 1000
    for col, _, falas in plano:
        numero = {f[0]: n + i for i, f in enumerate(falas)}
        n += len(falas)
        s += [f"OUTER_SET r{a} = RESOLVE_STR_REF(@{a})" for a in numero.values()]
        valores = " ".join(f"%r{numero[l]}%" if l in numero else "-1" for l in range(1, 100))
        s += [f"APPEND_COL ~charsnd.2da~ ~$ $ {col} {valores}~", ""]
    s += [f"OUTER_SET nome{i} = RESOLVE_STR_REF(@{100 + i})" for i in range(len(plano))]
    lista = "%WNL%".join(f"filenames_stringrefs['{p[0]}'] = {{%nome{i}%, 2}}" for i, p in enumerate(plano))
    s += ["COPY_EXISTING ~bgee.lua~ ~override~ // o nome de cada voz na lista",
          "  COUNT_REGEXP_INSTANCES ~^filenames_stringrefs *= *{}~ achou",
          "  PATCH_IF achou != 1 BEGIN PATCH_FAIL ~bgee.lua sem filenames_stringrefs~ END",
          f"  REPLACE_TEXTUALLY ~^filenames_stringrefs *= *{{}}~ ~filenames_stringrefs={{}}%WNL%{lista}~", ""]
    return "\n".join(s)


def converter(par):
    """ADPCM do Desperados -> Ogg Vorbis com nome .wav, como as outras vozes do jogo"""
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-threads", "1", "-i", str(par[0]), "-af", f"volume={GANHO}", "-ac", "1", "-ar", "22050", "-c:a", "libvorbis", "-q:a", "5",
                    "-fflags", "+bitexact", "-flags:a", "+bitexact", "-f", "ogg", str(par[1])], stdin=subprocess.DEVNULL, check=True)


def pasta_de(rec):
    return "avulsos" if rec.startswith(AVULSO) else "sons"


def montar(plano, dados, saida, conv=converter):
    mod, tmp = saida / MOD, saida / (MOD + ".tmp")
    shutil.rmtree(tmp, ignore_errors=True)
    for d in ("sons", "avulsos"):
        (tmp / d).mkdir(parents=True)
    with ThreadPoolExecutor(3) as e:
        list(e.map(conv, [(dados / "sons" / f"{som}.wav", tmp / pasta_de(rec) / f"{rec.lower()}.wav") for _, _, fs in plano for _, rec, som, _, _ in fs]))
    for _, l in IDIOMAS:
        (tmp / "tra" / l.lower()).mkdir(parents=True)
        (tmp / "tra" / l.lower() / "setup.tra").write_text(tra(plano, l), encoding="utf-8")
    (tmp / f"{MOD}.tp2").write_text(tp2(plano), encoding="utf-8")
    shutil.rmtree(mod, ignore_errors=True)
    tmp.rename(mod)
    return mod


def conferir(plano, jogo, mod, lingua="pt_BR"):
    """Lista do que falta ou difere no jogo."""
    erros, acha = [], lambda d: {f.name.lower(): f for f in d.iterdir()}
    onde = {"sons": acha(jogo / "lang/en_US/sounds"), "avulsos": acha(jogo / "override")}
    tabela = ler_tabela(onde["avulsos"]["charsnd.2da"].read_text("latin1"))
    aqui = leitor_tlk(jogo / f"lang/{lingua}/dialog.tlk")
    lua = onde["avulsos"]["bgee.lua"].read_text("utf-8", "replace")
    for col, nome, falas in plano:
        m = re.findall(rf"^filenames_stringrefs\['{col}'\] = \{{(\d+), 2\}}", lua, re.M)
        if len(m) != 1 or aqui(int(m[0]))[1] != f"AoN: {nome}":
            erros.append(f"{col}: sem nome na lista de vozes")
        if col not in tabela:
            erros.append(f"CHARSND sem a coluna {col}")
            continue
        quer = {f[0]: f for f in falas}
        for linha, ref in tabela[col].items():
            if linha not in quer:
                if ref >= 0:
                    erros.append(f"{col} linha {linha}: fala {ref} que nao e nossa")
                continue
            _, rec, _, en, br = quer[linha]
            if ref < 0 or (aqui(ref)[0].upper(), aqui(ref)[1]) != (rec, br if lingua == "pt_BR" else en):
                erros.append(f"{col} linha {linha}: fala {ref} e {aqui(ref) if ref >= 0 else 'vazia'}")
        for _, rec, *_ in falas:
            p = pasta_de(rec)
            la = onde[p].get(rec.lower() + ".wav")
            if la is None or la.read_bytes() != (mod / p / f"{rec.lower()}.wav").read_bytes():
                erros.append(f"som {rec} falta ou difere")
    return erros


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dados", type=Path, default=DADOS)
    ap.add_argument("--saida", type=Path, default=SAIDA)
    ap.add_argument("--desperados", type=Path, default=JOGO)
    modo = ap.add_mutually_exclusive_group()
    modo.add_argument("--aplicar", action="store_true")
    modo.add_argument("--conferir", type=Path, metavar="JOGO")
    a = ap.parse_args(argv)
    plano = planejar(a.dados)
    print(f"{len(plano)} vozes, {sum(len(p[2]) for p in plano)} falas: " + ", ".join(f"AoN: {p[1]} {len(p[2])}" for p in plano))
    if a.conferir:
        erros = conferir(plano, a.conferir, a.saida / MOD)
        print("\n".join(erros[:20] + [f"{len(erros)} erro(s)"]) if erros else "ok: sons, colunas, falas e nomes conferem")
        return 1 if erros else 0
    if a.aplicar:
        guardar(plano, a.dados, a.desperados)
        print(f"montado em {montar(plano, a.dados, a.saida)}")
    else:
        print("(--aplicar monta)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
