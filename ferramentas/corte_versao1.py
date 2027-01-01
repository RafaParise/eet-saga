#!/usr/bin/env python3
"""corte_versao1.py - o corte da versao 1 do EET (P409, escolha A do Rafael em 01/01/2027, fala e4ac9b03: "nao perca nada feito").

corte_versao1.py --ramos            grava em docs/corte-versao-1.json o commit de cada ramo de hoje (soma, nunca tira)
corte_versao1.py --gravar           escreve docs/CORTE-VERSAO-1.md
corte_versao1.py --conferir [COPIA] 0 = todo pedido nao pronto separado, ramo citado existe e esta junto, nenhum commit do corte se perdeu,
                                    todo ramo esta no pacote dos dois discos; com COPIA, tambem: todo componente citado esta instalado nela

A separacao mora em docs/corte-versao-1.json. Pedido que fica pronto pode continuar la. Este programa so le a copia do jogo e os ramos.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DADOS = RAIZ / "docs" / "corte-versao-1.json"
SAIDA = RAIZ / "docs" / "CORTE-VERSAO-1.md"
LISTA = RAIZ / "memoria" / "PEDIDOS.json"
JUNTA = "junta-final"
GRUPOS = {
    "fica": "Feito e instalado: entra na versão 1",
    "junta": "Feito num ramo: entra na versão 1 com a junção final",
    "regra": "Regra sem fim: entra como está, o resto vira atualização",
    "luth": "O mago Luth e as viagens: entram se passarem nas provas",
    "ele": "Espera só o Rafael",
    "depois": "Inteiro para depois da versão 1",
    "trabalho": "Organização do trabalho, não é coisa do jogo",
}
MODS = {"continuidade", "subracas", "modelos", "item", "aparencia", "bolsa", "municao", "iwd2_ui"}
LIBS = {"gestos", "biografia"}
SEM_LUGAR = {"conferencia", "montagem", "vidente"}  # o vidente entra por ultimo e so se passar: fechar o Luth e trabalho da serie dele


def git(*a):
    return subprocess.run(["git", "-C", str(RAIZ), *a], capture_output=True, text=True)


def instalados(texto):
    """do WeiDU.log: numeros do univo_eet e nomes dos outros mods nossos"""
    nums, mods = set(), set()
    for mod, n in re.findall(r"^~([^/~]+)/[^~]*~ #\d+ #(\d+)", texto, re.M):
        mod = mod.lower()
        if mod == "univo_eet":
            nums.add(n)
        else:
            mods.add(mod.removeprefix("univo_"))
    return nums, mods


def sem_grupo(pedidos, itens):
    """pedido nao pronto sem lugar no corte, e lugar mal escrito"""
    f = [f"{i['id']}: nao pronto e fora do corte" for i in itens if i["estado"] not in ("pronto", "fora") and i["id"] not in pedidos]
    conhecidos = {i["id"] for i in itens}
    for k, v in pedidos.items():
        if k not in conhecidos:
            f.append(f"{k}: nao existe na lista")
        if v["grupo"] not in GRUPOS:
            f.append(f"{k}: grupo desconhecido {v['grupo']}")
        if v["grupo"] == "regra" and not (v.get("v1") and v.get("depois")):
            f.append(f"{k}: regra sem fim pede o criterio da 1 e o que ficou para depois")
        if v["grupo"] in ("fica", "junta", "regra") and not v.get("onde"):
            f.append(f"{k}: falta dizer onde esta feito")
        if v["grupo"] == "junta" and not v.get("ramo"):
            f.append(f"{k}: falta o ramo")
        f += [f"{k}: lugar desconhecido {o}" for o in v.get("onde", []) if not o.isdigit() and o not in MODS | LIBS | SEM_LUGAR]
    return f


def fora_da_copia(pedidos, nums, mods, libs):
    f = []
    for k, v in pedidos.items():
        for o in v.get("onde", []):
            if o in SEM_LUGAR or (o.isdigit() and o in nums) or o in mods or o in libs:
                continue
            f.append(f"{k}: {o} nao esta na copia")
    return f


def ramos():
    return dict(x.split(" ", 1) for x in git("for-each-ref", "--format=%(refname:short) %(objectname)", "refs/heads").stdout.splitlines())


def perdidos(antes, hoje, contem):
    """commit guardado no corte que nenhum ramo de hoje alcanca"""
    return [f"ramo {n}: o commit {c[:9]} sumiu" for n, c in antes.items() if hoje.get(n) != c and not contem(c)]


def fora_do_pacote(hoje, cabecas):
    return [n for n, c in hoje.items() if f"{c} refs/heads/{n}" not in cabecas]


def conferir(copia=None):
    d = json.loads(DADOS.read_text(encoding="utf-8"))
    pedidos, itens, hoje = d["pedidos"], json.loads(LISTA.read_text(encoding="utf-8"))["itens"], ramos()
    f = sem_grupo(pedidos, itens)
    if not d.get("ramos"):
        f.append("o corte nao guardou os ramos: --ramos")
    f += perdidos(d.get("ramos", {}), hoje, lambda c: bool(git("branch", "--contains", c, "--format=%(refname:short)").stdout.strip()))
    for r in sorted({v["ramo"] for v in pedidos.values() if v.get("ramo")}):
        if r not in d.get("ramos", {}):
            f.append(f"ramo {r} nao existe")
        elif all(git("merge-base", "--is-ancestor", d["ramos"][r], alvo).returncode for alvo in ("main", JUNTA)):
            f.append(f"ramo {r} nao esta na main nem no {JUNTA}")
    import guardar_pedidos as g
    for disco in (g.COPIA, g.FORA):
        pacote = disco / "eet.bundle"
        if not pacote.is_file():
            f.append(f"sem pacote do historico em {disco}")
        elif s := fora_do_pacote(hoje, git("bundle", "list-heads", str(pacote)).stdout.splitlines()):
            f.append(f"{len(s)} ramo(s) fora do pacote de {disco}: {' '.join(s[:5])}")
    if copia:
        nums, mods = instalados((copia / "WeiDU.log").read_text(encoding="utf-8", errors="replace"))
        import crash_eet  # as bibliotecas nao moram na copia: quem as carrega e o lancador
        libs = {Path(x).stem for x in crash_eet.com_convidados(copia).get("LD_PRELOAD", "").split()}
        f += fora_da_copia(pedidos, nums, mods, libs)
    return f


def soltos(hoje):
    """ramo com trabalho que nem a main nem a juncao tem: continua guardado"""
    r = {n: git("rev-list", "--count", n, "^main", f"^{JUNTA}").stdout.strip() for n in hoje}
    return {n: c for n, c in r.items() if c not in ("", "0")}


def escrever(d, itens, sobram):
    nome = {i["id"]: " ".join(i["pedido"].split()) for i in itens}
    estado = {i["id"]: i["estado"] for i in itens}
    def curto(k):
        t = nome[k].split(" | ")[0]
        return t if len(t) <= 150 else t[:150].rsplit(" ", 1)[0] + "..."
    p = d["pedidos"]
    t = ["# Corte da versão 1 (P409)", "", "Gerado por `ferramentas/corte_versao1.py --gravar`. Não editar: a separação mora em `docs/corte-versao-1.json`.", "",
         "Escolha do Rafael em 01/01/2027 (opção A): a lista fecha, o que está feito entra, o que não tem fim entra como está e o resto vira atualização. "
         "Nada se apaga. Pedido novo vai para a versão 2; na 1 só entra conserto de defeito.", "", "| Grupo | Pedidos |", "|---|---|"]
    t += [f"| {n} | {sum(v['grupo'] == g for v in p.values())} |" for g, n in GRUPOS.items()]
    t += ["", "## O que fica para depois", ""]
    vistos = {}
    for k, v in p.items():
        if v.get("depois"):
            vistos.setdefault(v["depois"], []).append(k)
    t += [f"- **{', '.join(ks)}:** {txt}." for txt, ks in vistos.items()]
    for g, n in GRUPOS.items():
        t += ["", f"## {n}", ""]
        for k, v in p.items():
            if v["grupo"] != g:
                continue
            onde = [o for o in v.get("onde", []) if o not in SEM_LUGAR]
            x = f"- **{k}** {curto(k)}"
            x += f" | onde: {', '.join(onde)}" if onde else ""
            x += f" | ramo: {v['ramo']}" if v.get("ramo") else ""
            x += f" | versão 1: {v['v1']}" if v.get("v1") else ""
            x += " | PRONTO" if estado[k] == "pronto" else ""
            t.append(x)
    t += ["", "## Guardado", "", f"{len(d.get('ramos', {}))} ramos com o commit anotado no dia do corte, no PC e no SSD a cada commit (`eet.bundle`). "
          "Com trabalho que a versão 1 não leva:", ""]
    t += [f"- `{n}`: {c} commit(s)" for n, c in sorted(sobram.items())] or ["- nenhum"]
    return "\n".join(t) + "\n"


def main():
    op = sys.argv[1] if len(sys.argv) > 1 else ""
    d = json.loads(DADOS.read_text(encoding="utf-8"))
    if op == "--ramos":
        d["ramos"] = ramos() | d.get("ramos", {})
        DADOS.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(len(d["ramos"]), "ramos anotados")
        return 0
    if op == "--gravar":
        SAIDA.write_text(escrever(d, json.loads(LISTA.read_text(encoding="utf-8"))["itens"], soltos(ramos())), encoding="utf-8")
        print(SAIDA)
        return 0
    if op == "--conferir":
        f = conferir(Path(sys.argv[2]).expanduser() if len(sys.argv) > 2 else None)
        print(*(f or [f"corte certo: {len(d['pedidos'])} pedidos separados, {len(d['ramos'])} ramos guardados nos dois discos"]), sep="\n")
        return bool(f)
    sys.exit(__doc__)


if __name__ == "__main__":
    sys.exit(main())
