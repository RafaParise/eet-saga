#!/usr/bin/env python3
"""vale_por_escopo.py - que provas em partida seguem valendo depois de por algo por cima da montagem (so le os jogos; 27/12/2026)

O provar_final.sh so aceita a prova feita em copia IDENTICA. Componente por cima muda a impressao digital e derruba as 81, mesmo mexendo em tres arquivos.
Aqui a prova so segue valendo se passou (saida 0) numa copia de referencia ainda intacta e NADA do que ela abriu (~/.cache/eet-p168/abertos) mudou de la para ca.
  muda ou sai   derruba quem abriu o arquivo
  entra         derruba todas se o nome ja existia nos .bif (passa na frente dele) ou se e M_*.lua (o jogo carrega sozinho); nome novo so e alcancado por arquivo que tambem mudou
  textos        texto que ja existia e mudou derruba todas; texto a mais no fim nao
  fora do override (lang, data, movies...)   a gravacao nao ve: derruba todas
Excecao so escrita, em docs/escopo-motivos.json: {"arquivo, nome com * ou texto:N": {"motivo": "...", "refazer": ["prova"]}}. As de "refazer" tem de ter passado na montagem nova; as outras seguem.
Uso: python3 vale_por_escopo.py JOGO_NOVO --referencia COPIA [--referencia ...] --placar PASTA [--placar ...] [--aplicar DESTINO]
  --aplicar grava em DESTINO o placar para o provar_final.sh e o trocar_final.py (Q=DESTINO); cada prova mantida assim leva um NOME.escopo com o motivo.
Saida 0 = toda prova vale; 1 = ha o que repetir; 2 = falta dado.
"""
import argparse
import fnmatch
import hashlib
import json
import os
import re
import shutil
import struct
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
MOTIVOS = RAIZ / "docs/escopo-motivos.json"
ABERTOS = Path.home() / ".cache/eet-p168/abertos"
LIDOS = ("override", "lang", "data", "movies", "music", "portraits", "sounds", "characters", "scripts", "fonts")  # o resto da pasta e sobra de mod: o jogo nao le
TIPOS = {1: "bmp", 4: "wav", 0x3E8: "bam", 0x3E9: "wed", 0x3EA: "chu", 0x3EB: "tis", 0x3EC: "mos", 0x3ED: "itm", 0x3EE: "spl", 0x3EF: "bcs", 0x3F0: "ids", 0x3F1: "cre", 0x3F2: "are", 0x3F3: "dlg",
         0x3F4: "2da", 0x3F6: "sto", 0x3F7: "wmp", 0x3F8: "eff", 0x3FC: "vvc", 0x3FE: "pro", 0x400: "fnt", 0x402: "gui", 0x403: "sql", 0x404: "pvrz", 0x405: "glsl", 0x408: "menu", 0x409: "lua", 0x40A: "ttf", 0x40B: "png"}


def arquivos(raiz):
    """{caminho em minusculas: (caminho, tamanho, data)} do que o jogo le"""
    out = {}
    for topo in [raiz, *(d for d in sorted(raiz.iterdir()) if d.is_dir() and d.name.lower() in LIDOS)]:
        for d, subs, fs in os.walk(topo):
            if d == str(raiz):
                subs.clear()
            for f in fs:
                p = os.path.join(d, f)
                rel = os.path.relpath(p, raiz)
                if "/" not in rel and not re.search(r"(?i)\.(lua|key|bif|tlk|ini)$", rel):
                    continue
                s = os.stat(p)
                out[rel.lower()] = (p, s.st_size, s.st_mtime_ns)
    return out


def resumo(p):
    with open(p, "rb") as f:
        return hashlib.file_digest(f, "sha256").digest()


def mudancas(antes, agora):
    """{caminho: muda | entra | sai}; so le o conteudo quando tamanho igual e data diferente"""
    a, b = arquivos(antes), arquivos(agora)
    out = {k: "sai" for k in a.keys() - b.keys()} | {k: "entra" for k in b.keys() - a.keys()}
    for k in a.keys() & b.keys():
        if a[k][1] != b[k][1] or (a[k][2] != b[k][2] and resumo(a[k][0]) != resumo(b[k][0])):
            out[k] = "muda"
    return out


def textos(p):
    b = Path(p).read_bytes()
    n, base = struct.unpack_from("<II", b, 10)
    out = []
    for i in range(n):
        som, _, _, o, t = struct.unpack_from("<8sIIII", b, 18 + i * 26 + 2)
        out.append((struct.unpack_from("<H", b, 18 + i * 26)[0], som, b[base + o:base + o + t]))
    return out


def nos_bif(jogo):
    b = (jogo / "chitin.key").read_bytes()
    n, o = struct.unpack_from("<I", b, 12)[0], struct.unpack_from("<I", b, 20)[0]
    return {f"{nome.split(bytes(1))[0].decode('latin-1').lower()}.{TIPOS.get(t, hex(t))}" for nome, t, _ in struct.iter_unpack("<8sHI", b[o:o + n * 14])}


def pesa(antes, agora):
    """[(chave, abre)] do que mudou: abre = nome que derruba so quem o abriu, ou None = derruba todas"""
    out, bif = [], nos_bif(agora)
    for k, o_que in sorted(mudancas(antes, agora).items()):
        nome = k.rsplit("/", 1)[-1]
        if k.endswith("dialog.tlk") or k.endswith("dialogf.tlk"):
            if o_que != "muda":
                out.append((k, None))
                continue
            x, y = textos(arquivos(antes)[k][0]), textos(arquivos(agora)[k][0])
            out += [(f"texto:{i}", None) for i in range(len(x)) if i >= len(y) or x[i] != y[i]]
        elif not k.startswith("override/"):
            out.append((k, None))
        elif o_que != "entra":
            out.append((nome, nome))
        elif nome in bif or re.fullmatch(r"m_.*\.lua", nome):
            out.append((nome, None))
    return list(dict.fromkeys(out))


def abriu(prova, abertos=ABERTOS):
    fs = list((abertos / prova).glob("*.txt"))
    return {x.strip().lower().rsplit("/", 1)[-1] for f in fs for x in f.read_text(errors="replace").splitlines()} - {""} if fs else None


def motivo_de(chave, motivos):
    """o motivo escrito para a chave, ou o de um nome com * que a cobre"""
    return motivos.get(chave) or next((m for k, m in motivos.items() if "*" in k and fnmatch.fnmatchcase(chave, k)), None)


def julgar(prova, peso, motivos, valem_ja, abertos=ABERTOS):
    """(True, por que) segue valendo; (False, por que) repetir"""
    viu = abriu(prova, abertos)
    if not viu:
        return False, "sem gravacao do que ela abre"
    usados = []
    for chave, nome in peso:
        if nome is not None and nome not in viu:
            continue
        m = motivo_de(chave, motivos)
        if not m:
            return False, f"{'abre' if nome else 'todas dependem de'} {chave}, que mudou"
        if prova in m["refazer"]:
            return False, f"{chave} mudou e o motivo manda refazer esta"
        falta = [p for p in m["refazer"] if p not in valem_ja]
        if falta:
            return False, f"{chave} mudou e ainda falta passar na montagem nova: {' '.join(falta)}"
        usados.append(chave)
    return True, "nada do que ela abre mudou" + (f", fora {', '.join(usados[:8])}{' e mais ' + str(len(usados) - 8) if len(usados) > 8 else ''} (docs/escopo-motivos.json)" if usados else "")


def digital(jogo):
    """a mesma conta do provar_final.sh, tirada do proprio arquivo para nunca divergir"""
    linha = next(x for x in (RAIZ / "ferramentas/provar_final.sh").read_text().splitlines() if x.startswith("digital() "))
    return subprocess.run(["bash", "-c", linha + '\ndigital "$1"', "_", str(jogo)], capture_output=True, text=True, check=True).stdout.strip()


def ler(p):
    return p.read_text().strip() if p.is_file() else ""


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("jogo", type=Path)
    p.add_argument("--referencia", type=Path, action="append", required=True)
    p.add_argument("--placar", type=Path, action="append", required=True)
    p.add_argument("--aplicar", type=Path)
    a = p.parse_args(argv)
    if a.aplicar and a.aplicar.resolve() in [q.resolve() for q in a.placar]:
        p.error("DESTINO tem de ser outra pasta: o placar de origem fica como foi escrito")
    motivos = json.loads(MOTIVOS.read_text()) if MOTIVOS.is_file() else {}
    agora, refs = digital(a.jogo), {digital(r): r for r in a.referencia}
    provas = sorted({f.name[:-6] for q in a.placar for f in q.glob("*.saida")})
    if not provas:
        print("nenhuma prova nos placares")
        return 2
    passou = {n: {ler(q / f"{n}.digital"): q for q in a.placar if ler(q / f"{n}.saida") == "0"} for n in provas}
    valem_ja = {n for n in provas if agora in passou[n]}
    peso, ruim = {}, 0
    for d, r in refs.items():
        peso[d] = pesa(r, a.jogo)
        print(f"{r.name} ({d[:8]}) para {a.jogo.name} ({agora[:8]}): {len(peso[d])} mudanca(s) que pesam; sem motivo escrito: {' '.join([k for k, _ in peso[d] if not motivo_de(k, motivos)][:12]) or 'nenhuma'}")
    for n in provas:
        if n in valem_ja:
            q, nota = passou[n][agora], None
        else:
            tent = [(d, *julgar(n, peso[d], motivos, valem_ja)) for d in passou[n] if d in peso]
            bom = next((t for t in tent if t[1]), None)
            if not bom:
                ruim += 1
                print(f"REPETIR {n}: " + (tent[0][2] if tent else "nao passou em nenhuma copia de referencia"))
                continue
            q, nota = passou[n][bom[0]], f"jogada em copia identica a {refs[bom[0]].name} ({bom[0][:8]}); {bom[2]}"
        if a.aplicar:
            a.aplicar.mkdir(parents=True, exist_ok=True)
            for x in ("saida", "txt"):
                if (q / f"{n}.{x}").is_file():
                    shutil.copy2(q / f"{n}.{x}", a.aplicar)
            (a.aplicar / f"{n}.digital").write_text(agora + "\n")
            (a.aplicar / f"{n}.escopo").unlink(missing_ok=True)
            if nota:
                (a.aplicar / f"{n}.escopo").write_text(nota + "\n")
    print(f"{len(provas)} provas: {len(valem_ja)} jogadas nesta montagem, {len(provas) - len(valem_ja) - ruim} valem por escopo, {ruim} a repetir")
    return 1 if ruim else 0


if __name__ == "__main__":
    sys.exit(main())
