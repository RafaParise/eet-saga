#!/usr/bin/env python3
"""magias_livro.py - P138 e P276: cada magia que se aprende na saga contra a pagina dela no AD&D 2a edicao (so le o jogo; 26/12/2026).

Livro: adnd2e.fandom.com (transcricao do Player's Handbook, Tome of Magic e compendios), quadro da magia: circulo, escola, tempo de execucao, duracao e salvamento.
Jogo: circulo, escola e tempo saem do ARQUIVO; duracao e salvamento, da descricao (texto contra efeito e do texto_efeito.py).
Origem da diferenca: "original" = o BG2:EE, o BG1:EE ou o IWD:EE comprado ja tinha o mesmo numero; "mod" = nenhum deles tinha. Motivo escrito: docs/magias-livro-motivos.json ("ARQUIVO|campo").
Uso: python3 ferramentas/magias_livro.py JOGO [--baixar] [--md docs/MAGIAS-LIVRO.md] [--json ARQ]     saida 1 = diferenca sem motivo; 2 = falta baixar o livro
"""
import argparse
import collections
import json
import re
import struct
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
PROJETO = Path(__file__).resolve().parents[1]
MOTIVOS = PROJETO / "docs/magias-livro-motivos.json"
PASTA = Path.home() / ".cache/eet-regras/magias"
SITE = "https://adnd2e.fandom.com/"
ORIGINAIS = ("Baldur's Gate II Enhanced Edition", "Icewind Dale Enhanced Edition", "Baldur's Gate Enhanced Edition")
CLASSE = {1: "Wizard", 2: "Priest"}
ESCOLA = {1: "abjuration", 2: "conjuration", 3: "divination", 4: "enchantment", 5: "illusion", 6: "evocation", 7: "necromancy", 8: "alteration"}
# nome no jogo -> nome no livro: titulo trocado, ou a forma inversa que o livro descreve na mesma pagina. Conferidos um a um no titulo do livro (26/12)
OUTRO_NOME = {"Curse": "Bless", "Cause Disease": "Cure Disease", "Resist Fire and Cold": "Resist Fire/Resist Cold", "Cause Moderate Wounds": "Cure Moderate Wounds", "Cause Serious Wounds Iwd": "Cure Serious Wounds",
              "Cause Critical Wounds Iwd": "Cure Critical Wounds", "Unholy Word": "Holy Word", "True Sight": "True Seeing", "Flesh to Stone": "Stone to Flesh", "Slay Living": "Raise Dead",
              "Monster Summoning 1": "Monster Summoning I", "Monster Summoning 2": "Monster Summoning II", "Monster Summoning 3": "Monster Summoning III",
              "Mordenkainens Sword Iwd": "Mordenkainen's Sword", "Cloak of Fear": "Cloak of Bravery", "Emotion: Hopelessness": "Emotion", "Emotion Courage": "Emotion", "Emotion Hope": "Emotion",
              "Emotion Fear": "Emotion", **{x: "Symbol" for x in ("Symbol, Fear", "Symbol, Stun", "Symbol, Death", "Symbol Pain", "Symbol Hopelessness")}}
CAMPOS = ("círculo", "escola", "tempo", "duração", "salvamento")


def norm(s):
    s = re.sub(r"\(.*?\)", " ", s.lower().replace("’", "'"))
    s = re.sub(r"(\d+)\s*(?:'|-?\s*f(?:oo|ee)?t\.?)\s*(?:-|\s)*radius", r" raio\1 ", s)  # o raio faz parte do nome: "Protection from Evil" e a de 10 pes sao duas magias
    return re.sub(r"[^a-z0-9]", "", s)


def api(**q):
    u = SITE + "api.php?" + urllib.parse.urlencode({"format": "json", "formatversion": 2, **q})
    return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=40))


def baixar_titulos(pasta):
    t = {}
    for c in ("Wizard", "Priest"):
        t[c], mais = [], {}
        while True:
            d = api(action="query", list="categorymembers", cmtitle=f"Category:{c} Spells", cmlimit=500, cmnamespace=0, **mais)
            t[c] += [x["title"] for x in d["query"]["categorymembers"]]
            mais = {k: v for k, v in d.get("continue", {}).items() if k != "continue"}
            if not mais:
                break
            time.sleep(0.3)
    (pasta / "titulos.json").write_text(json.dumps(t, ensure_ascii=False), encoding="utf-8")
    return t


def baixar_paginas(pasta, titulos):
    p = pasta / "paginas.json"
    tem = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {}
    falta = [t for t in titulos if t not in tem]
    for i in range(0, len(falta), 40):
        d = api(action="query", prop="revisions", rvprop="content", rvslots="main", titles="|".join(falta[i:i + 40]))
        for x in d["query"]["pages"]:
            tem[x["title"]] = x["revisions"][0]["slots"]["main"]["content"] if "revisions" in x else ""
        time.sleep(0.3)
    p.write_text(json.dumps(tem, ensure_ascii=False), encoding="utf-8")
    return tem


def quadro(pagina):
    """{campo do quadro: texto} da pagina do livro"""
    m = re.search(r"\{\{Infobox Spells(.*?)\n\}\}", pagina, re.S)
    if not m:
        return {}
    limpo = re.sub(r"\{\{(?:br|1/2|half)\}\}", " ", m[1])
    limpo = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", limpo)
    return {k.strip().lower(): re.sub(r"''+|<[^>]+>", " ", v).strip() for k, v in re.findall(r"\|\s*(\w+)\s*=\s*(.*?)(?=\n\s*\||\Z)", limpo, re.S)}


UNIDADE = {"rd": 1, "rds": 1, "round": 1, "rounds": 1, "rodada": 1, "rodadas": 1, "turn": 10, "turns": 10, "turno": 10, "turnos": 10,
           "hr": 60, "hrs": 60, "hour": 60, "hours": 60, "hora": 60, "horas": 60, "day": 1440, "days": 1440, "dia": 1440, "dias": 1440}
_U = "|".join(sorted(UNIDADE, key=len, reverse=True))


def duracao(s):
    """(fixas, por nivel) em rodadas; "instante", "permanente"; None = nao da para comparar por numero"""
    s = s.lower().replace("½", "1/2").replace("lançador", "").strip(" .")
    if re.match(r"inst", s):
        return "instante"
    if re.match(r"perm", s):
        return "permanente"
    if re.search(r"special|especial|até|until|\d\s*d\s*\d|day|dia", s):
        return None
    fixo = porn = 0.0
    achou = False
    for n, u, por in re.findall(rf"(\d+)\s*({_U})\b\.?\s*(?:(?:/|por|per)\s*((?:\d+\s*)?(?:n[ií]ve(?:l|is)|levels?|lvls?)))?", s):
        achou = True
        v = int(n) * UNIDADE[u]
        if por:
            k = re.match(r"\d+", por)
            porn += v / int(k[0] if k else 1)
        else:
            fixo += v
    return (fixo, round(porn, 2)) if achou else None


def salva(s):
    """nenhum | anula | metade | None (especial: so lendo)"""
    s = s.lower().strip(" .")
    if re.match(r"(none|nenhum|não|nao)", s):
        return "nenhum"
    if re.match(r"(neg|anula)", s):
        return "anula"
    if re.match(r"(½|1/2|half|metade)", s):
        return "metade"
    return None


def tempo(s):
    m = re.fullmatch(r"(\d)", s.strip(" ."))
    return int(m[1]) if m else None


def escolas(s):
    s = s.lower().replace("invocation", "evocation").replace("phantasm", "illusion").replace("charm", "enchantment").replace("summoning", "conjuration").replace("transmutation", "alteration")
    return {x for x in ESCOLA.values() if x in s}


def nomes_ids(ids):
    """{arquivo: nome em ingles tirado do simbolo da SPELL.IDS}: a magia de mod so tem o texto em portugues"""
    out = {}
    for num, simb in re.findall(r"^\s*([12]\d{3})\s+(?:WIZARD|CLERIC|UVM_SP\w+|\w+?)_(\w+)\s*$", ids, re.M):
        out.setdefault({"1": "sppr", "2": "spwi"}[num[0]] + num[1:], simb.replace("_", " ").title())
    return out


def linha(texto, *nomes):
    m = re.search(rf"^\s*(?:{'|'.join(nomes)})\s*:\s*(.+?)\s*$", texto.replace("\r", ""), re.M | re.I)
    return m[1] if m else ""


def do_arquivo(b, texto):
    """o que o jogo faz e diz"""
    o, n = struct.unpack_from("<IH", b, 0x64)
    return {"círculo": struct.unpack_from("<I", b, 0x34)[0], "escola": ESCOLA.get(b[0x25]), "tempo": struct.unpack_from("<H", b, o + 0x12)[0] if n else None,
            "duração": duracao(linha(texto, "Duração", "Duration")), "salvamento": salva(linha(texto, "Jogada de Salvamento", "Jogada de Proteção", "Saving Throw"))}


def do_livro(q):
    n = re.match(r"\d", q.get("level", ""))
    return {"círculo": int(n[0]) if n else None, "escola": escolas(q.get("school", "")), "tempo": tempo(q.get("castingtime", "")),
            "duração": duracao(q.get("duration", "")), "salvamento": salva(q.get("save", ""))}


def homonima(livro, jogo, fonte):
    """mesmo titulo, outra magia: circulo diferente e fonte que nao e o livro do jogador nem o Tome of Magic (Spell Shield de 1o circulo)"""
    return livro["círculo"] != jogo["círculo"] and not re.search(r"Player's Handbook|Tome of Magic", fonte)


def igual(campo, livro, jogo):
    """True tambem quando um dos lados nao da numero: ali so lendo a pagina"""
    if livro in (None, set()) or jogo is None:
        return True
    if campo == "escola":
        return jogo in livro
    return livro == jogo


def comparar(jogo, livro):
    return [c for c in CAMPOS if not igual(c, livro[c], jogo[c])]


def dito(v):
    if isinstance(v, set):
        return "/".join(sorted(v))
    if isinstance(v, tuple):
        f, p = v
        return " + ".join(x for x in (f"{f:g} rodadas" if f else "", f"{p:g} por nível" if p else "") if x) or "0"
    return str(v)


def casar(nome, tipo, por_nome):
    """a pagina da MESMA classe; a outra classe so quando a dela nao existe (o jogo da a magia a quem o livro nao da)"""
    k = norm(OUTRO_NOME.get(nome, nome))
    for c in (CLASSE[tipo], CLASSE[3 - tipo]):
        if k in por_nome[c]:
            return por_nome[c][k], c == CLASSE[tipo]
    return None, False


def levantar(jogo, pasta, baixa=False):
    from conferir_magias import ensinadas, levantar as quem, magias
    from eet_ptbr import ler_tlk
    from lojas_itens import Leitor
    from magias_iwd2 import escondidas
    from origem_override import Jogo
    l = Leitor(jogo)
    m = magias(l)
    tem, _ = quem(m, ensinadas(l))
    ids = sorted((tem[1] | tem[2]) - escondidas(l))
    en = ler_tlk(jogo / "lang/en_US/dialog.tlk")
    if baixa or not (pasta / "titulos.json").is_file():
        if not baixa:
            sys.exit("falta o livro: rode com --baixar")
        pasta.mkdir(parents=True, exist_ok=True)
        baixar_titulos(pasta)
    titulos = json.loads((pasta / "titulos.json").read_text(encoding="utf-8"))
    por_nome = {c: {norm(t): t for t in reversed(v)} for c, v in titulos.items()}
    orig = [(Jogo(PROJETO / x), ler_tlk(PROJETO / x / "lang/en_US/dialog.tlk")) for x in ORIGINAIS if (PROJETO / x / "chitin.key").is_file()]
    casos, simbolo = [], nomes_ids(l.ler("spell", "ids").decode("latin-1"))
    for n in ids:
        b = l.ler(n, "spl")
        i = struct.unpack_from("<i", b, 8)[0]
        nome = en[i].strip() if 0 <= i < len(en) else ""
        titulo, mesma = casar(nome, m[n][0], por_nome) if nome else (None, False)
        if not titulo and n in simbolo:
            nome = simbolo[n] if not nome or nome == m[n][2] else nome
            titulo, mesma = casar(simbolo[n], m[n][0], por_nome)
        casos.append(dict(arq=n, nome=m[n][2], ingles=nome, titulo=titulo, mesma=mesma, b=b, texto=l.txt(struct.unpack_from("<i", b, 0x50)[0]) or ""))
    paginas = baixar_paginas(pasta, sorted({c["titulo"] for c in casos if c["titulo"]})) if baixa else json.loads((pasta / "paginas.json").read_text(encoding="utf-8"))
    # o mesmo nome em ingles nos jogos comprados, para dizer de onde vem a diferenca
    comprados = collections.defaultdict(list)
    for j, tl in orig:
        for (r, tipo) in j.recursos:
            if tipo == 0x3EE and re.fullmatch(r"sp(wi[1-9]|pr[1-7])\d\d", r):
                b = j.conteudo(r, tipo)
                if b and len(b) >= 0x72:
                    i, t = struct.unpack_from("<i", b, 8)[0], struct.unpack_from("<i", b, 0x50)[0]
                    if 0 <= i < len(tl):
                        comprados[(norm(tl[i]), struct.unpack_from("<H", b, 0x1C)[0])].append(do_arquivo(b, tl[t] if 0 <= t < len(tl) else ""))
    for c in casos:
        q = quadro(paginas.get(c["titulo"], "")) if c["titulo"] else {}
        c["jogo"], c["livro"] = do_arquivo(c["b"], c["texto"]), do_livro(q) if q else None
        c["fonte"] = q.get("source", "")
        if q and c["mesma"] and homonima(c["livro"], c["jogo"], c["fonte"]):
            c["homonima"], c["livro"], q = c["livro"], None, {}
        c["dif"] = comparar(c["jogo"], c["livro"]) if q else []
        if not c["mesma"]:  # a pagina e da outra classe: circulo, escola e tempo mudam de proposito entre mago e sacerdote
            c["dif"] = [x for x in c["dif"] if x not in ("círculo", "escola", "tempo")]
        ant = comprados.get((norm(c["ingles"]), m[c["arq"]][0]), [])
        c["origem"] = {x: "original" if any(a[x] == c["jogo"][x] for a in ant) else "mod" if ant else "magia de mod" for x in c["dif"]}
        del c["b"]
    return casos


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--baixar", action="store_true")
    ap.add_argument("--pasta", type=Path, default=PASTA)
    ap.add_argument("--md", type=Path)
    ap.add_argument("--json", type=Path)
    a = ap.parse_args(argv)
    casos = levantar(a.jogo, a.pasta, a.baixar)
    motivos = json.loads(MOTIVOS.read_text(encoding="utf-8")) if MOTIVOS.is_file() else {}
    com = [c for c in casos if c["livro"]]
    dif = [(c, x) for c in com for x in c["dif"]]
    sem = [(c, x) for c, x in dif if f"{c['arq'].upper()}|{x}" not in motivos]
    conta = collections.Counter((x, c["origem"][x]) for c, x in dif)
    resumo = (f"{len(casos)} magias que se aprendem; {len(com)} com pagina no livro, {sum('homonima' in c for c in casos)} com o nome de outra magia, {sum(not c['livro'] and 'homonima' not in c for c in casos)} sem; {len(dif)} diferencas em {len({c['arq'] for c, _ in dif})} magias, "
              f"{len(sem)} sem motivo: " + ", ".join(f"{x} {o} {n}" for (x, o), n in sorted(conta.items())))
    print(resumo)
    if a.json:
        a.json.write_text(json.dumps([{**{k: v for k, v in c.items() if k != "homonima"}, "livro": c["livro"] and {k: dito(v) for k, v in c["livro"].items()}, "jogo": {k: dito(v) for k, v in c["jogo"].items()}} for c in casos], ensure_ascii=False, indent=1), encoding="utf-8")
    if a.md:
        t = ["# Magias contra o livro (P138, P276)", "", "Gerado por `ferramentas/magias_livro.py`; não editar à mão.", "", resumo, "",
             "Livro: AD&D 2ª edição, pela transcrição adnd2e.fandom.com. Origem `original` = o jogo comprado já era assim.", "", "| Magia | Arquivo | Campo | Livro | Jogo | Origem | Fonte | Motivo |", "|---|---|---|---|---|---|---|---|"]
        t += [f"| [{c['nome']}]({SITE}wiki/{urllib.parse.quote(c['titulo'].replace(' ', '_'))}) | {c['arq']} | {x} | {dito(c['livro'][x])} | {dito(c['jogo'][x])} | {c['origem'][x]} | {c['fonte']} | {motivos.get(c['arq'].upper() + '|' + x, '')} |" for c, x in sorted(dif, key=lambda z: (CAMPOS.index(z[1]), z[0]["arq"]))]
        t += ["", "## Mesmo nome, outra magia (não comparadas)", "", *(f"- {c['nome']}, {c['arq']}: a do livro é do {c['homonima']['círculo']}º círculo ({c['fonte']}); a do jogo, do {c['jogo']['círculo']}º" for c in casos if c.get("homonima"))]
        t += ["", "## Sem página no livro", "", *(f"- {c['nome']} ({c['ingles'] or 'só em português'}), {c['arq']}" for c in casos if not c["livro"] and not c.get("homonima")), ""]
        a.md.write_text("\n".join(t), encoding="utf-8")
    return int(bool(sem))


if __name__ == "__main__":
    sys.exit(main())
