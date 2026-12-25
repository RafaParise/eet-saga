#!/usr/bin/env python3
"""ordem_personagens.py - P78 e P87: em que ordem cada mod de personagem entra, de que depende, se instala aqui e o que ele muda do original (24/12/2026).

  python3 ferramentas/ordem_personagens.py --extrair            abre os pacotes de downloads/personagens em ~/.cache/eet-p78/mods (texto CRLF->LF); nao executa nada
  python3 ferramentas/ordem_personagens.py --levantar --jogo COPIA  componentes, idiomas, Before/After do autor e comandos externos -> ~/.cache/eet-p78/mods.json
  python3 ferramentas/ordem_personagens.py --ordem              a ordem calculada
  python3 ferramentas/ordem_personagens.py --provar COPIA [--saida ARQ.jsonl]  instala tudo nessa ordem numa COPIA (recusa pasta sem o arquivo .copia-de-prova)
Antes de rodar mod novo, leia os comandos externos dele (AT_NOW, AT_EXIT...): os destes 127 foram lidos em 24/12/2026.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from instalar_mods import TEXTO_MODS, tirar_barra_final  # noqa: E402
from refazer_eet import normalizar_texto  # noqa: E402

AQUI = Path(__file__).resolve().parent
PACOTES = AQUI.parent / "downloads/personagens"
CACHE = Path.home() / ".cache/eet-p78"
AMBIENTE = {**os.environ, "PATH": f"{AQUI / 'bin-weidu'}:{os.environ['PATH']}"}


# Componentes escolhidos: o personagem, a conversa puxada pelo jogador e o que ele diz aos outros. Ficam de fora, para o Rafael ver, retrato e classe
# alternativos, item reequilibrado e luta mudada (P87). Voz e componente a parte em dois: Adrian 10 (Phaelin) e Drake 5 (sem ele, 30 falas mudas). {arquivo do .tp2 em minusculas: (1a passada, 2a passada = fala com outro mod)}
ESCOLHA = {
    "adrian.tp2": ([0, 10], [20]), "djinnicompanion.tp2": ([0], []), "setup-angelo.tp2": ([0], []), "acbre.tp2": ([0], [2]), "setup-aura_bg1_2_eet.tp2": ([2, 3], []),
    "setup-aurenaseph.tp2": ([0], []), "btl.tp2": ([0], []), "c#brage.tp2": ([0], [10]), "c#brandock.tp2": ([0], [10]), "setup-cassianpc.tp2": ([0], []),
    "dace.tp2": ([0], []), "darian.tp2": ([0], [4]), "setup-drake.tp2": ([0, 5], []), "dvaradime.tp2": ([0, 1], []), "emily.tp2": ([0, 1], []), "setup-evandra.tp2": ([0], [1]),
    "setup-fade.tp2": ([0], []), "fhaugy.tp2": ([0, 1], []), "foundling.tp2": ([0], []), "fyalvara.tp2": ([0, 3], []), "setup-gavin_bg2.tp2": ([0], []),
    "gavin.tp2": ([0, 1, 2, 10], []), "setup-c#greythedog.tp2": ([0], [10]), "setup-helga.tp2": ([0], []), "hubelpot.tp2": ([0], []), "c#husam.tp2": ([0], [10]),
    "inloveundeath.tp2": ([0, 2], []), "indinpc.tp2": ([0], []), "ishlilkamod.tp2": ([500], []), "isra.tp2": ([0], [1, 2]), "isra_bg2.tp2": ([0], [1]),
    "setup-iwdnpc.tp2": ([0], []), "iylos.tp2": ([0, 1], []), "jini.tp2": ([0], []), "juniperandthestoneleech.tp2": ([0, 1], []), "kale.tp2": ([0, 3], []),
    "kelsey.tp2": ([0], [1]), "setup-keto.tp2": ([0], [1]), "kiara-zaiya.tp2": ([0], []), "setup-kimnpc.tp2": ([0], []), "kitanya.tp2": ([0], []), "setup-lena.tp2": ([1], []),
    "mur'neth.tp2": ([0], []), "nephele.tp2": ([0], []), "nikitaredux.tp2": ([0], []), "ophysiabg1.tp2": ([0, 10], []), "petsy.tp2": ([0], [1]), "setup-recorder.tp2": ([0, 1], []),
    "rjali.tp2": ([3, 4], []), "setup-sarahtob.tp2": ([0], []), "sirene_bg2.tp2": ([0], []), "setup-sirene.tp2": ([0], []), "setup-skitianpcs.tp2": ([0, 2, 12], []),
    "setup-solaufeinee.tp2": ([10, 30], []), "tashia.tp2": ([0], []), "thebeaurinlegacy.tp2": ([1000], []), "zakrion_bg1.tp2": ([1000], []), "setup-zakrion_bg2.tp2": ([1000], []),
    "whinhill.tp2": ([0, 2, 3], []), "luxleysoa.tp2": ([0, 1], []), "setup-valenee.tp2": ([10], []), "varshoon.tp2": ([0], []), "walahnanbg2.tp2": ([0, 1], []),
    "groveofchaos.tp2": ([0], []), "setup-yvette.tp2": ([0], []), "athanasiosnpc.tp2": ([0], []), "setup-horace.tp2": ([0], []), "sbs.tp2": ([0, 6], []), "thael.tp2": ([0], []),
    "setup-touched.tp2": ([0], []),
}
# copias repetidas dentro dos pacotes: a que vale e a outra
FORA = {"jini.tp2"}  # decisao do Rafael (24/12/2026): muda a historia do Siege of Dragonspear
REPETIDOS = {"setup-zakrion_bg1.tp2", "setup-chaosknight...fl#add_kit_ee.tp2"}
PROPRIO = {"The Beaurin Legacy [BG2]": "thebeaurinlegacy.tp2", "Zakrion [BG1]": "zakrion_bg1.tp2", "Zakrion for BG2 [BG2]": "setup-zakrion_bg2.tp2"}  # um pacote, tres mods
# o que o autor nao declarou e o instalador ou a historia pedem: {mod: tem de vir depois de}
DEPOIS = {"askaria": ["chaosknight"], "gavin_bg2": ["gavin"], "sirene_bg2": ["sirene"], "isra_bg2": ["isra"], "verrbg2": ["verrsza"], "walahnanbg2": ["walahnan"],
          "zakrion_bg2": ["zakrion_bg1"], "skitianpcs": ["emily", "helga", "kale", "recorder", "vienxay"], "lca_explicit": ["lca"], "kelsey": ["solaufeinee"], "keto": ["kelsey"]}
# defeito de escrita do autor que impede abrir o instalador: {.tp2: [(errado, certo)]}, cada um exatamente uma vez no arquivo
CONSERTOS = {"kitanya.tp2": [("\t\tBUT_ONLY\n\tEND\nEND\n", "\t\tBUT_ONLY\nEND\n")],
             "ehlastra.tp2": [("Ehlastra/Misc//HG_Chan.SPL", "Ehlastra/misc/HG_CHAN.SPL")],
             # o proprio instalador trata o EET (bg2_chapter = 12), mas a trava so deixa passar o BG2:EE puro
             "compassofwomanhood.tp2": [("REQUIRE_PREDICATE GAME_IS ~bg2ee~ @0", "REQUIRE_PREDICATE GAME_IS ~bg2ee eet~ @0")]}
RESPOSTAS = b"1\n" * 300  # alguns instaladores perguntam retrato, classe ou relogio no meio: 1 e sempre a escolha original do autor


def extrair(arquivo):
    destino = CACHE / "mods" / Path(arquivo).stem
    if destino.is_dir():
        return destino
    meio = destino.with_name(destino.name + ".meio")
    subprocess.run(["rm", "-rf", str(meio)], check=True)
    meio.mkdir(parents=True)
    r = subprocess.run(["bsdtar", "--no-same-owner", "--no-same-permissions", "-xf", str(PACOTES / arquivo), "-C", str(meio)], capture_output=True)
    if r.returncode:
        raise RuntimeError(r.stderr.decode("utf-8", "replace")[-300:])
    normalizar_texto(meio, TEXTO_MODS)
    tirar_barra_final(meio)
    meio.rename(destino)
    return destino


def sem_comentario(t):
    return re.sub(r"^\s*//.*$", "", re.sub(r"/\*.*?\*/", "", t, flags=re.S), flags=re.M)


def ini(pasta):
    """Before e After do [Metadata] do Project Infinity, sem as linhas de comentario que alguns autores deixaram no lugar do valor"""
    out = {}
    for f in sorted(pasta.glob("*.ini")):
        t = f.read_bytes().decode("utf-8", "replace")
        if "[metadata]" in t.lower():
            for a, b in re.findall(r"^[ \t]*(before|after)[ \t]*=[ \t]*([^\r\n]*)$", t, re.M | re.I):
                if "#" not in b:
                    out[a.lower()] = [x.strip().lower() for x in b.split(",") if x.strip()]
    return out


def raiz_do_mod(tp2, texto):
    """pasta que vai para a raiz do jogo: a que faz valer o caminho do primeiro .tra (o .tp2 mora dentro da pasta do mod ou ao lado dela)"""
    texto = re.sub(r"%MOD_FOLDER%", lambda m: tp2.parent.name, sem_comentario(texto), flags=re.I)
    tras = re.findall(r'[~"]([^~"]+\.tra)[~"]', re.sub(r"%[^%]*%", "", texto), re.I)
    for d in (tp2.parent.parent, tp2.parent):
        for t in tras[:12]:
            x = d
            for parte in re.split(r"[/\\]", t):
                x = next((f for f in x.iterdir() if f.name.lower() == parte.lower()), None) if parte and x and x.is_dir() else x
            if x and x.is_file():
                return d
    return tp2.parent if tp2.stem.lower().removeprefix("setup-") in {f.name.lower() for f in tp2.parent.iterdir() if f.is_dir()} else tp2.parent.parent


def vitrine(jogo, mods):
    """pasta so de atalhos, com o jogo e a pasta de cada mod: o WeiDU muda para a pasta do jogo e procura os textos a partir dela"""
    v = CACHE / "vitrine"
    subprocess.run(["rm", "-rf", str(v)], check=True)
    v.mkdir(parents=True)
    for d in [jogo, *mods]:
        for f in sorted(d.iterdir()):
            if not (v / f.name).exists() and f.name not in ("weidu_external", "WeiDU.log"):
                (v / f.name).symlink_to(f)
    return v


def componentes(tp2, jogo, lingua):
    r = subprocess.run(["weidu", "--game", str(jogo), "--no-exit-pause", "--list-components-json", str(tp2), str(lingua)],
                       capture_output=True, cwd=jogo, env=AMBIENTE, stdin=subprocess.DEVNULL, timeout=120)
    for linha in r.stdout.decode("utf-8", "replace").splitlines():
        if linha.startswith("[{"):
            return json.loads(linha)
    return (r.stdout + r.stderr).decode("utf-8", "replace")[-400:]


def idiomas(texto):
    return [(m[1] or m[2]) for m in re.finditer(r'\bLANGUAGE\s+(?:~([^~]*)~|"([^"]*)")', sem_comentario(texto))]


def do_mod(nome, v):
    raiz = extrair(v["arquivo"])
    out = []
    for tp2 in sorted(raiz.rglob("*")):
        if tp2.suffix.lower() != ".tp2" or not tp2.is_file():
            continue
        t = tp2.read_bytes().decode("utf-8", "replace")
        ids = idiomas(t)
        ing = next((i for i, n in enumerate(ids) if re.search("english|americ|ingl", n, re.I)), 0)
        pt = next((i for i, n in enumerate(ids) if re.search("portug|brazil|brasil", n, re.I)), None)
        r = raiz_do_mod(tp2, t)
        out.append({"tp2": str(tp2.relative_to(raiz)), "raiz": str(r.relative_to(raiz)), "idiomas": ids, "ingles": ing, "portugues": pt, **ini(tp2.parent)})
    return out


def curto(tp2):
    return Path(tp2).stem.lower().removeprefix("setup-")


def ordenar(mods):
    """[(nome, instalador, passada, componentes)]: BG1, saga, BG2, IWD; dentro disso a lista; os Before e After dos autores mandam, e a fala entre mods vai no fim"""
    nos = {}
    for posicao, (nome, instaladores) in enumerate(mods.items()):
        for t in instaladores:
            n = Path(t["tp2"]).name.lower()
            if n in FORA or n in REPETIDOS or PROPRIO.get(nome, n) != n or curto(n) in nos or re.search(r"/(translations|tra)/", t["tp2"]):
                continue
            jogo = nome.rpartition("[")[2].rstrip("]")
            nos[curto(n)] = {"nome": nome, "t": t, "chave": ({"BG1": 0, "BG1+BG2": 1, "BG2": 2, "IWD": 3}[jogo] + 4 * ("Love Conquers" in nome), posicao)}
    antes = {k: set() for k in nos}
    for k, v in nos.items():
        antes[k] |= {x for x in v["t"].get("after", []) + DEPOIS.get(k, []) if x in nos and x != k}
        for x in v["t"].get("before", []):
            if x in nos and x != k:
                antes[x].add(k)
    fila, feitos = [], set()
    while len(feitos) < len(nos):
        livres = [k for k in nos if k not in feitos and antes[k] <= feitos]
        if not livres:
            raise SystemExit("ordem impossivel entre: " + ", ".join(sorted(set(nos) - feitos)))
        k = min(livres, key=lambda x: nos[x]["chave"])
        feitos.add(k)
        fila.append(k)
    out = []
    for passada in (0, 1):
        for k in fila:
            n, c = Path(nos[k]["t"]["tp2"]).name.lower(), nos[k]["t"]["componentes"]
            comps = ESCOLHA[n][passada] if n in ESCOLHA else [c[0]["number"] if isinstance(c, list) else 0] if not passada else []
            if comps:
                out.append((nos[k]["nome"], nos[k]["t"], passada + 1, comps))
    return out


def no_log(jogo, tp2):
    n = Path(tp2).name.lower()
    texto = (jogo / "WeiDU.log").read_bytes().decode("utf-8", "replace")
    return {int(c) for t, c in re.findall(r"^~([^~]+)~\s+#\d+\s+#(\d+)", texto, re.M) if re.split(r"[/\\]", t)[-1].lower() == n}


def por_no_jogo(raiz, jogo):
    """copia as pastas e .tp2 do mod para a raiz do jogo; pasta que ja existe la e e de outro mod do lote recebe so o que falta; a do jogo nao se toca, e se avisa"""
    choque = []
    for f in sorted(raiz.iterdir()):
        if f.name == ".github" or not f.is_dir() and f.suffix.lower() != ".tp2":
            continue
        destino = jogo / f.name
        if not f.is_dir():
            if not destino.exists():
                subprocess.run(["cp", "-a", "--reflink=auto", str(f), str(destino)], check=True)
            continue
        marca = destino / ".do-p78"
        donos = marca.read_text().splitlines() if marca.is_file() else []
        if destino.exists() and not marca.is_file():
            choque.append(f.name)
            continue
        if str(raiz) not in donos:
            choque += [str(x.relative_to(raiz)) for x in f.rglob("*") if donos and x.is_file() and (jogo / x.relative_to(raiz)).is_file()
                       and (jogo / x.relative_to(raiz)).read_bytes() != x.read_bytes()]
            subprocess.run(["cp", "-a", "--reflink=auto", "--update=none", "-T", str(f), str(destino)], check=True)
            marca.write_text("\n".join([*donos, str(raiz)]) + "\n")
    return choque


def consertar(tp2):
    for errado, certo in CONSERTOS.get(tp2.name.lower(), []):
        t = tp2.read_bytes().decode("latin-1")
        if t.count(errado) == 1:
            tp2.write_bytes(t.replace(errado, certo).encode("latin-1"))


def jogo_aberto(proc=Path("/proc")):
    for f in proc.glob("[0-9]*/comm"):
        try:
            if re.match(r"BaldursGate|gamescope", f.read_text(errors="replace"), re.I):
                return True
        except OSError:
            pass
    return False


def provar(jogo, saida, indice, mods, refazer=False):
    if not (jogo / ".copia-de-prova").is_file():
        raise SystemExit(f"{jogo}: sem o arquivo .copia-de-prova; so instalo em copia minha")
    linhas = list(map(json.loads, saida.read_text().splitlines())) if saida.is_file() else []
    pediu = {(x["mod"], x["tp2"], x["passada"]): set(x["pedidos"]) for x in linhas if not refazer or set(x["pedidos"]) <= set(x["entraram"])}
    for nome, t, passada, comps in ordenar(mods):
        if set(comps) <= pediu.get((nome, t["tp2"], passada), set()):  # escolha que cresceu (a voz do Adrian e do Drake) volta a fila
            continue
        while jogo_aberto():  # a prova em jogo passa na frente
            time.sleep(10)
        livre = int(re.search(r"MemAvailable:\s+(\d+)", Path("/proc/meminfo").read_text())[1]) // 1024
        if livre < 1500:
            raise SystemExit(f"memoria livre {livre} MB, abaixo de 1500: parei antes de {nome}; rode de novo que continua daqui")
        raiz = CACHE / "mods" / Path(indice[nome]["arquivo"]).stem / t["raiz"]
        choque = por_no_jogo(raiz, jogo)
        rel = (CACHE / "mods" / Path(indice[nome]["arquivo"]).stem / t["tp2"]).relative_to(raiz)
        consertar(jogo / rel)
        falta = [c for c in comps if c not in no_log(jogo, str(rel))] or comps  # repor o que ja esta faria o WeiDU desmontar todos os mods de cima
        inicio = time.time()
        try:
            r = subprocess.run(["weidu", str(rel), "--game", ".", "--force-install-list", *map(str, falta), "--language", str(t["ingles"]), "--use-lang", "pt_BR",
                                "--no-exit-pause", "--skip-at-view", "--log", f".p78-{curto(rel)}-{passada}.log"], cwd=jogo, env=AMBIENTE, input=RESPOSTAS, capture_output=True, timeout=1500)
            texto, codigo = (r.stdout + r.stderr).decode("utf-8", "replace"), r.returncode
        except subprocess.TimeoutExpired as e:
            texto, codigo = (e.stdout or b"").decode("utf-8", "replace") + "\nPASSOU DE 25 MIN", -1
        tem = no_log(jogo, str(rel))
        avisos = [x.strip()[:300] for x in texto.splitlines() if re.search(r"ERROR|WARNING|SKIPPING|FAIL|not found|INSTALLED WITH", x)]
        linha = {"mod": nome, "tp2": t["tp2"], "passada": passada, "pedidos": comps, "entraram": sorted(tem & set(comps)), "codigo": codigo, "segundos": round(time.time() - inicio, 1),
                 "choque": choque, "avisos": avisos[:40], "fim": texto[-1200:] if set(comps) - tem else ""}
        with saida.open("a") as f:
            f.write(json.dumps(linha, ensure_ascii=False) + "\n")
        print("ok  " if set(comps) <= tem else "NAO ", nome, curto(rel), comps, linha["segundos"], "s", flush=True)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--extrair", action="store_true")
    p.add_argument("--levantar", action="store_true")
    p.add_argument("--jogo", type=Path, help="copia de prova (o --list-components so le)")
    p.add_argument("--ordem", action="store_true")
    p.add_argument("--provar", type=Path)
    p.add_argument("--refazer", action="store_true", help="com --provar: tenta de novo os que nao entraram (vale a ultima linha de cada um)")
    p.add_argument("--saida", type=Path, default=CACHE / "prova.jsonl")
    a = p.parse_args(argv)
    indice = {k: v for k, v in json.loads((PACOTES / "INDICE.json").read_text()).items() if "arquivo" in v}
    if a.extrair:
        with ThreadPoolExecutor(3) as e:
            for k, r in zip(indice, e.map(lambda v: tentar(extrair, v["arquivo"]), indice.values())):
                if isinstance(r, Exception):
                    print("ERRO", k, r)
        print(sum(1 for x in (CACHE / "mods").iterdir() if not x.name.endswith(".meio")), "pacotes abertos")
    if a.levantar:
        with ThreadPoolExecutor(3) as e:
            mods = dict(zip(indice, e.map(lambda kv: do_mod(*kv), indice.items())))
            todos = [(CACHE / "mods" / Path(indice[k]["arquivo"]).stem, t) for k, v in mods.items() for t in v]
            v = vitrine(a.jogo, dict.fromkeys(m / t["raiz"] for m, t in todos))
            for (m, t), c in zip(todos, e.map(lambda x: componentes((x[0] / x[1]["tp2"]).relative_to(x[0] / x[1]["raiz"]), v, x[1]["ingles"]), todos)):
                t["componentes"] = c
        (CACHE / "mods.json").write_text(json.dumps(mods, indent=1, ensure_ascii=False))
        print(len(mods), "mods,", sum(len(m) for m in mods.values()), "instaladores")
    if a.ordem or a.provar:
        mods = json.loads((CACHE / "mods.json").read_text())
        if a.provar:
            provar(a.provar.resolve(), a.saida, indice, mods, a.refazer)
        else:
            for i, (nome, t, passada, comps) in enumerate(ordenar(mods), 1):
                print(f"{i:3} {nome} | {curto(t['tp2'])} | {comps}" + (" (fala entre mods)" if passada == 2 else ""))
    return 0


def tentar(f, *a):
    try:
        return f(*a)
    except Exception as e:
        return e


if __name__ == "__main__":
    sys.exit(main())
