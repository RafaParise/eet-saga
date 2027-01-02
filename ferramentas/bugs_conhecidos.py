#!/usr/bin/env python3
"""bugs_conhecidos.py - P174 a P178: o que a internet sabe de defeito e de versao nova de cada mod instalado, contra o que temos.

  python3 ferramentas/bugs_conhecidos.py colher            le no GitHub (gh, so leitura) versao, mudancas e relatos de cada mod; guarda em ~/.cache/eet-bugs (~1 min)
  python3 ferramentas/bugs_conhecidos.py versoes JOGO      tabela: versao instalada x publicada (Markdown)
  python3 ferramentas/bugs_conhecidos.py relatos [MOD] [--desde AAAA-MM-DD]     relatos ainda por triar
  python3 ferramentas/bugs_conhecidos.py conferir JOGO     cada relato de docs/bugs-conhecidos.json, medido no jogo: 0 = todos com conserto posto ou motivo; 1 = defeito presente ou relato aberto (~10 s)
Nada do Rafael vai nas consultas: so o nome do repositorio.
"""
import argparse
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

CACHE = Path.home() / ".cache/eet-bugs"
ENTREGAS = Path.home() / "Projetos/univo-core/entregas-eet"
LISTA = Path(__file__).resolve().parent.parent / "docs/bugs-conhecidos.json"
# pasta do mod no WeiDU.log: repositorio publico (None = nao tem ou e nosso)
REPOS = {
    "eefixpack": "Gibberlings3/EE_Fixpack", "eet": "Gibberlings3/EET", "eet_end": "Gibberlings3/EET", "bgeeclassicmovies": "Sampsca/BGEE-Classic-Movies",
    "c#endlessbg1": "Gibberlings3/EndlessBG1", "ub": "Pocket-Plane-Group/UnfinishedBusiness", "arestorationp": "Spellhold-Studios/Almaterias-Restoration-Project",
    "bggo": "Spellhold-Studios/Baldurs-Gate-Graphical-Overhaul", "iwd1_eet": "The-Gate-Project/IWD1_EET", "iwd2_eet": "The-Gate-Project/IWD2_EET",
    "leui-bg1ee": "r-e-d/LeUI-BG1EE", "rupert": "Spellhold-Studios/Rupert_the_Dye_Merchant", "msfm": "Renegade0/msfm", "hammers": "Sampsca/ThrownHammers",
    "iwdification": "Gibberlings3/iwdification", "cdtweaks": "Gibberlings3/Tweaks-Anthology", "stratagems": "Gibberlings3/SwordCoastStratagems",
    "hiddengameplayoptions": "Argent77/A7-HiddenGameplayOptions", "lightingpack": "Argent77/A7-LightingPackEE", "iwd_eet_end": "The-Gate-Project/IWD_EET_End",
    "nostalgiapack": "Spellhold-Studios/Nostalgia-Pack", "bp-bgt-worldmap": "Spellhold-Studios/BP-BGT-Worldmap", "iwd_eet-party-banter": "The-Gate-Project/iwd_eet-party-banter",
    "banterpack": "Pocket-Plane-Group/Banter_Pack", "a7-banteraccelerator": "Argent77/A7-BanterAccelerator",
    "dw_lanthorn": None, "iwd_eet_integration": "subtledoctor/IWD_EET_Integration", "ppe": "smeagolheart/Portraits-Portraits-Everywhere", "subrace": None,
}
NOSSOS = {"univo_eet", "univo_continuidade", "univo_aparencia", "iwd2_ui", "itens_iwd", "vozes_iwd", "vozes_iwd2", "vozes_desperados", "univo_item", "univo_subracas"}


def gh(caminho):
    p = subprocess.run(["gh", "api", "--paginate", "-H", "Accept: application/vnd.github+json", caminho], capture_output=True, text=True, timeout=90)
    if p.returncode:
        return None
    # --paginate cola listas: ][ entre paginas
    return json.loads(re.sub(r"\]\s*\[", ",", p.stdout)) if p.stdout.strip() else None


def instalados(jogo):
    out = {}
    for x in (Path(jogo) / "WeiDU.log").read_bytes().decode("utf-8", "replace").splitlines():
        if m := re.match(r"~([^~/\\]+)[^~]*~ #\d+ #(\d+) // (.*)", x):
            v = re.search(r":\s*([^:]*)$", m[3])
            out.setdefault(m[1].lower(), [v[1].strip() if v else "?", []])[1].append(int(m[2]))
    return out


def um(repo):
    info = gh(f"repos/{repo}") or {}
    rel = gh(f"repos/{repo}/releases?per_page=20") or []
    tags = gh(f"repos/{repo}/tags?per_page=20") or []
    cs = gh(f"repos/{repo}/issues?state=all&per_page=100") or []
    cm = json.loads(subprocess.run(["gh", "api", f"repos/{repo}/commits?per_page=60"], capture_output=True, text=True, timeout=90).stdout or "[]")
    return {
        "repo": info.get("full_name", repo), "existe": bool(info), "empurrado": info.get("pushed_at"),
        "versoes": [{"tag": r["tag_name"], "data": r["published_at"], "pre": r["prerelease"], "texto": (r["body"] or "")[:6000], "url": r["html_url"]} for r in rel],
        "tags": [t["name"] for t in tags],
        "relatos": [{"n": i["number"], "titulo": i["title"], "estado": i["state"], "criado": i["created_at"][:10], "mudou": i["updated_at"][:10], "pr": "pull_request" in i,
                     "etiquetas": [e["name"] for e in i["labels"]], "texto": (i["body"] or "")[:4000], "url": i["html_url"], "falas": i["comments"]} for i in cs],
        "mudancas": [{"data": c["commit"]["committer"]["date"][:10], "texto": c["commit"]["message"].splitlines()[0][:200], "sha": c["sha"][:8]} for c in cm if isinstance(c, dict)],
    }


def colher():
    CACHE.mkdir(parents=True, exist_ok=True)
    repos = sorted({r for r in REPOS.values() if r})
    with ThreadPoolExecutor(8) as fila:
        for r, d in zip(repos, fila.map(um, repos)):
            (CACHE / (r.replace("/", "__") + ".json")).write_text(json.dumps(d, ensure_ascii=False, indent=1))
            print(f"{r}: {'ok' if d['existe'] else 'NAO ACHADO'}, {len(d['versoes'])} versoes, {len(d['relatos'])} relatos")


def dados(repo):
    p = CACHE / (repo.replace("/", "__") + ".json")
    return json.loads(p.read_text()) if p.is_file() else None


def versoes(jogo):
    print("| mod | instalada | publicada | data | ultima mudanca no repositorio | relatos abertos |\n|---|---|---|---|---|---|")
    falta = 0
    for m, (v, _) in instalados(jogo).items():
        if m in NOSSOS:
            continue
        r = REPOS.get(m)
        d = dados(r) if r else None
        if not d:
            falta += 1
            print(f"| {m} | {v} | sem repositorio | | | |")
            continue
        u = next((x for x in d["versoes"] if not x["pre"]), None) or next(iter(d["versoes"]), None)
        print(f"| {m} | {v} | {u['tag'] if u else (d['tags'] or ['sem versao'])[0]} | {u['data'][:10] if u else ''} | {(d['empurrado'] or '')[:10]} | {sum(i['estado'] == 'open' and not i['pr'] for i in d['relatos'])} |")
    return falta


def julgar(b, textos, tem, bateria, comando):
    """"" = resolvido; senao, o que falta. bateria = nomes que o provar_final.sh roda"""
    if b["estado"] == "aberto":
        return "ABERTO, ainda nao medido ou sem conserto"
    if b["estado"] == "motivo":
        return "" if b.get("nota") else "sem motivo escrito"
    p = b["prova"]
    if "bcs" in p:
        t = textos.get(p["bcs"])
        return "roteiro nao achado" if t is None else "" if all(re.search(x, t) for x in p["tem"]) else "o conserto nao esta no roteiro"
    if "arquivo" in p:
        return "" if p["arquivo"] in tem else f"falta {p['arquivo']}"
    if "bateria" in p:  # medido por outra conferencia da mesma auditoria: aqui so se garante que ela existe
        return "" if p["bateria"] in bateria else f"a prova {p['bateria']} nao esta na auditoria"
    return "" if comando(p["comando"]) == 0 else f"{p['comando']} acusou"


def conferir(jogo):
    sys.path.insert(0, str(ENTREGAS))
    import fixpack_vale
    lista = json.loads(LISTA.read_text())
    textos = fixpack_vale.desmontar(jogo, [b["prova"]["bcs"] for b in lista if "bcs" in b.get("prova", {})])
    tem = {p.name.lower() for p in (Path(jogo) / "override").iterdir()}
    bateria = set(re.findall(r"\br ([\w-]+) python3|\brj ([\w-]+) ", (Path(__file__).parent / "provar_final.sh").read_text()))
    comando = lambda c: subprocess.run([sys.executable, str(ENTREGAS / c), str(jogo)], cwd=ENTREGAS, capture_output=True, timeout=120).returncode  # noqa: E731
    ruim = [(b, x) for b in lista if (x := julgar(b, textos, tem, {n for q in bateria for n in q if n}, comando))]
    for b, x in ruim:
        print(f"{b['id']}: {x}: {b['o_que']} ({b['fonte']})")
    print(f"{len(lista)} relatos: {len(lista) - len(ruim)} resolvidos, {len(ruim)} por resolver")
    return int(bool(ruim))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("acao", choices=("colher", "versoes", "relatos", "conferir"))
    p.add_argument("alvo", nargs="?")
    p.add_argument("--desde", default="2000-01-01")
    a = p.parse_args(argv)
    if a.acao == "conferir":
        return conferir(a.alvo)
    if a.acao == "colher":
        colher()
    elif a.acao == "versoes":
        versoes(a.alvo)
    else:
        for m, r in REPOS.items():
            d = dados(r) if r and (not a.alvo or a.alvo == m) and m != "eet_end" else None
            for i in d["relatos"] if d else []:
                if not i["pr"] and i["mudou"] >= a.desde:
                    print(f"{m} #{i['n']} {i['estado']} {i['criado']} {i['titulo']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
