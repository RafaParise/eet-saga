#!/usr/bin/env python3
"""fixpack_vale.py - os consertos de roteiro do EE Fixpack chegaram ao jogo montado? (P174; univo-core, 26/12/2026). So leitura.

Estar no WeiDU.log nao prova: outro mod pode ter trocado o arquivo depois, e o lado do BG1 entrou por outra copia, com versao mais velha do pacote.
Para cada troca de texto que o pacote faz num roteiro (COPY_EXISTING de .bcs + REPLACE_TEXTUALLY), desmonta o roteiro FINAL e ve o que ha nele:
  certo   o texto novo esta la, e em nenhum lugar sobrou o velho
  VELHO   o texto que o pacote troca continua la: o conserto falta ou foi desfeito
  sumiu   nem o velho nem o novo: outro mod reescreveu o bloco (ler)
  sem     o roteiro nao existe na saga
  vazio   o roteiro existe e nao tem nenhuma linha
  lido    parece VELHO e nao e: o motivo esta em LIDOS
Uso: python3 fixpack_vale.py JOGO [--lado bg2ee bgee] [--md ARQ] [--baf PASTA]      Saida 0 = nenhum VELHO; 1 = ha; 2 = nao mediu nada
"""
import argparse
import collections
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

# lidos um a um em 26/12/2026: o texto velho aparece, e o conserto esta la com outra redacao ou nao cabe na saga
LIDOS = {"renfeld": "a mesma condicao, em outra ordem, e o dissipar entrou", "baldur": "os blocos da Hexxat sao os novos do pacote; os da loja do Taerum sao nossos (tiram 1, so o item unico)",
         "baldur25": "idem, Hexxat", "bd5100aw": "a distancia de 20 esta la; IsValid e IfValid sao o mesmo gatilho", "kagain": "da o machado; outra troca entrou no meio",
         "sharteel": "da a besta; outra troca entrou no meio", "bdimoenc": "na saga 46150 e o texto certo (bebe a pocao)", "hexxat": "os tres blocos achados sao os que o pacote poe", "hexxa25": "idem",
         "ilwngbuf": "o fim da cena foi para depois da espera, como o pacote manda", "ilgemeff": "Icewind Dale: solta o controle uns 3 s antes, sem travar"}
TXT = r"(?:~([^~]*)~|\"([^\"]*)\")"


def trocas(tph):
    """[(comentario, [roteiros], velho, novo)] de um .tph; o que tem variavel no nome do arquivo ou no texto fica de fora"""
    tph = re.sub(r"/\*.*?\*/", " ", tph.replace("\r", ""), flags=re.S)
    tph = re.sub(r"(?m)^(\s*)//(\s*)~[^\n]*~override~[^\n]*$", r"\1", tph)  # arquivo tirado da lista com //
    tph = re.sub(r"\[(?: |%\w+%)+\][+*]", " ", tph)  # [ %TAB%%LNL%...]+ e so espaco em branco
    out, coment = [], ""
    pedacos = re.split(r"(?m)^(?=\s*(?:COPY_EXISTING|COPY|ACTION_IF|ACTION_FOR_EACH|INCLUDE|EXTEND_\w+|APPEND|COMPILE|LAF|OUTER_\w+)\b)", tph)
    for p in pedacos:
        cab = re.match(r"\s*COPY_EXISTING\b((?:\s*(?:-?\+?)\s*(?:~[^~]*~|\"[^\"]*\")\s*(?:~override[^~]*~|\"override[^\"]*\")\s*(?://[^\n]*\n)?)+)", p)
        if cab:
            arqs = [a or b for a, b in re.findall(TXT, cab[1])]
            bcs = [a[:-4].lower() for a in arqs if a.lower().endswith(".bcs") and "%" not in a]
            nota = re.search(r"//\s*([^\n]+)", cab[0])
            for m in re.finditer(r"REPLACE_TEXTUALLY\s+(?:CASE_\w+\s+|EXACT_MATCH\s+|EVALUATE_REGEXP\s+)?" + TXT + r"\s*" + TXT, p) if bcs else ():
                velho, novo = m[1] if m[1] is not None else m[2], m[3] if m[3] is not None else m[4]
                if "%" not in velho + novo:
                    out.append((nota[1].strip() if nota else coment, bcs, velho, novo))
        c = re.findall(r"(?m)^\s*//\s*([^\n]+)", p)
        coment = c[-1].strip() if c else ("" if cab else coment)
    return out


def regex(velho):
    """da expressao do WeiDU (\\( \\) \\| sao os especiais) para a do Python; espaco em branco casa com qualquer quantidade"""
    out, i = "", 0
    while i < len(velho):
        c = velho[i]
        if c == "\\" and i + 1 < len(velho):
            d = velho[i + 1]
            out += d if d in "(|)" else f"\\{d}"
            i += 2
            continue
        if c.isspace():
            while i < len(velho) and velho[i].isspace():
                i += 1
            out += r"\s+"
            continue
        out += "\\" + c if c in "(){}|" else c
        i += 1
    return re.compile((r"(?<!\w)" if re.match(r"(?:\\?\(|\()*\w", velho) else "") + out, re.I)  # ReallyForceSpell nao e ForceSpell


def limpo(t):
    return re.sub(r"\s+", "", re.sub(r"//[^\n]*", "", t)).lower()


def verdito(baf, velho, novo):
    """compara sem espacos nem maiusculas. O velho so conta se, naquele lugar, o texto nao for ja o novo"""
    baf = re.sub(r"//[^\n]*", "", baf)
    if not baf.strip():
        return "vazio"  # sem nada dentro, "o velho nao esta la" nao e conserto
    try:
        r = regex(re.sub(r"//[^\n]*", "", velho))
    except re.error:
        return "nao sei ler"
    velhos = novos = 0
    curto, onde = [], [0]  # o texto sem espacos, e a posicao nele de cada letra do original
    for c in baf:
        if not c.isspace():
            curto.append(c.lower())
        onde.append(len(curto))
    curto = "".join(curto)
    for m in r.finditer(baf):
        n = limpo(re.sub(r"\\(\d)", lambda g: (m[0] if g[1] == "0" else (m[int(g[1])] or "")) if int(g[1]) <= r.groups else "", novo))
        achado, p = limpo(m[0]), onde[m.start()]
        if achado and any(curto.startswith(n, p - z.start()) for z in re.finditer(f"(?={re.escape(achado)})", n) if p >= z.start()):
            novos += 1  # o velho esta aqui como parte do novo
        else:
            velhos += 1
    if velhos:
        return "VELHO"
    if not limpo(re.sub(r"\\\d", "", novo)):
        return "certo"  # o conserto so tirava um pedaco, e o pedaco nao esta la
    fixo = max(re.split(r"\\\d", re.sub(r"//[^\n]*", "", novo)), key=lambda s: len(limpo(s)))
    return "certo" if novos or (limpo(fixo) and limpo(fixo) in curto) or not limpo(novo) else "sumiu"


def da_saga(nome, lado):
    return "bg" + nome[2:] if lado == "bgee" and re.match(r"ar\d{4}", nome) else nome


def texto_da_saga(t, lado):
    """na saga as areas do BG1 comecam por bg, e os capitulos do BG2 vem depois dos do BG1 e do Dragonspear: 1 a 10 viram 13 a 22"""
    if lado == "bgee":
        return re.sub(r"(?i)\bar(\d{4})\b", r"bg\1", t)
    return re.sub(r'(?i)(Global(?:GT|LT)?\("chapter","GLOBAL",)(\d+)', lambda m: f"{m[1]}{int(m[2]) + 12}", t)


def desmontar(jogo, nomes, ext="bcs"):
    """{nome: texto} do WeiDU. Numa pasta temporaria com so o que ele precisa ler (BIFs por atalho, .ids e os arquivos pedidos): com o override inteiro cada chamada levava 80 s, assim 3 (26/12/2026)"""
    jogo, nomes = Path(jogo).resolve(), sorted({n.lower() for n in nomes})
    with tempfile.TemporaryDirectory(dir=Path.home() / ".cache") as t:
        t = Path(t)
        for p in ("override", "lang/en_US", "out"):
            (t / p).mkdir(parents=True)
        shutil.copy(jogo / "chitin.key", t)
        shutil.copy(next(p for p in (jogo / "lang/pt_BR/dialog.tlk", jogo / "lang/en_US/dialog.tlk") if p.is_file()), t / "lang/en_US")
        (t / "data").symlink_to(jogo / "data")
        quer = set(nomes)
        for p in (jogo / "override").iterdir():
            e = p.suffix.lower()
            if e == ".ids" or e == f".{ext}" and p.stem.lower() in quer:
                shutil.copy(p, t / "override")
        for i in range(0, len(nomes), 400):
            subprocess.run(["weidu", "--game", str(t), "--no-exit-pause", "--noautoupdate", "--skip-at-view", "--use-lang", "en_US", "--log", "w.log", "--out", "out",
                            *[f"{n}.{ext}" for n in nomes[i:i + 400]]], cwd=t, capture_output=True, stdin=subprocess.DEVNULL, timeout=110)
        sai = ".baf" if ext == "bcs" else ".d"
        return {p.stem.lower(): p.read_text(encoding="utf-8", errors="replace") for p in (t / "out").iterdir() if p.suffix.lower() == sai}


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("jogo", type=Path)
    a.add_argument("--lado", nargs="*", default=["bg2ee", "bgee"], choices=("bg2ee", "bgee", "iwdee"))
    a.add_argument("--md", type=Path)
    a.add_argument("--baf", type=Path, help="guarda aqui os roteiros desmontados, para ler")
    a.add_argument("--ler", type=Path, help="julga os roteiros ja desmontados daqui, sem chamar o WeiDU")
    a = a.parse_args(argv)
    base = a.jogo / "eefixpack/files/tph"
    ts = []
    for lado in a.lado:
        raiz = (base / f"{lado}.tph").read_text(encoding="utf-8", errors="replace")
        fontes = [raiz] + [p.read_text(encoding="utf-8", errors="replace") for n in dict.fromkeys(re.findall(r"INCLUDE\s+~eefixpack/files/tph/([\w/\-]+\.tph)~", raiz)) if (p := base / n).is_file()]
        ts += [(c, da_saga(b, lado), texto_da_saga(v, lado), texto_da_saga(n, lado)) for f in fontes for c, bs, v, n in trocas(f) for b in bs]
    ts = list(dict.fromkeys(ts))
    bafs = {p.stem: p.read_text(encoding="utf-8") for p in a.ler.glob("*.baf")} if a.ler else desmontar(a.jogo, {b for _, b, _, _ in ts})
    if a.baf:
        a.baf.mkdir(parents=True, exist_ok=True)
        for n, t in bafs.items():
            (a.baf / f"{n}.baf").write_text(t, encoding="utf-8")
    r = [(verdito(bafs[b], v, n) if b in bafs else "sem", b, c, v) for c, b, v, n in ts]
    r = [("lido" if v == "VELHO" and b in LIDOS else v, b, c, x) for v, b, c, x in r]
    conta = collections.Counter(x[0] for x in r)
    for v, b, c, velho in r:
        if v != "certo":
            print(f"{v:6} {b}: {c[:110]} | {re.sub(chr(10), ' ', velho)[:90]}")
    print(f"{len(r)} trocas em {len(bafs)} roteiros: {dict(conta)}")
    if a.md:
        a.md.write_text("\n".join(["| Resultado | Roteiro | Conserto |", "|---|---|---|"] + [f"| {v} | {b} | {c} |" for v, b, c, _ in sorted(r)]) + "\n", encoding="utf-8")
    return 2 if not conta or set(conta) == {"sem"} else 1 if conta["VELHO"] else 0


if __name__ == "__main__":
    sys.exit(main())
