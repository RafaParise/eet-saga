#!/usr/bin/env python3
"""habilidades_originais.py - P96 do EET: cada poder de classe e kit tem, na saga, os números do jogo original? (só lê; 24/12/2026)

Origem: SÓ os .bif de cada jogo (chitin.key). O override da pasta do BG1 tem 138 mods: não é original.
Compara CONTEÚDO, não nome: no IWD1 o SPCL212 é outro poder, e o mod que o traz troca o nome do arquivo. Som, cor, ícone e texto não contam.
Respostas por poder: igual | visual (só aparência) | tecnico (mesmos números; muda marcador, imunidade por nome ou cura agrupada)
| difere (números) | nivel (mesmo poder, outros níveis) | sumiu. Tabela original que vai até o 50 é comparada até o 50.
Kit que vem de mais de um jogo: basta ser igual a UM deles; a escolha fica escrita ("igual ao BG2").

  habilidades_originais.py JOGO [--jogos PASTA_DOS_ORIGINAIS] [--md ARQ] [--json ARQ] [--motivos ARQ]
Saída: 0 tudo igual ou com motivo escrito; 1 há diferença sem motivo; 2 não deu para ler.
"""
import argparse
import json
import re
import struct
import sys
from collections import defaultdict
from pathlib import Path

EET = Path(__file__).resolve().parents[1]
ORIGINAIS = {"BG1": "Baldur's Gate Enhanced Edition", "BG2": "Baldur's Gate II Enhanced Edition", "IWD1": "Icewind Dale Enhanced Edition"}
# só aparência ou texto: cor, brilho, ícone, som, animação, mensagem
VISUAL = {7, 8, 9, 50, 51, 52, 61, 65, 66, 114, 138, 139, 140, 141, 142, 169, 174, 184, 186, 187, 215, 240, 267, 287, 291, 295, 296, 315, 327, 330, 339, 342}
SUB = {146: "spl", 148: "spl", 326: "spl", 232: "spl", 251: "spl", 171: None, 172: None, 177: "eff", 272: "eff", 248: "eff", 249: "eff", 283: "eff"}
# marcador de estado, filtro contra acúmulo e imunidade/remoção pelo NOME do arquivo: o Fixpack e o SCS trocam a forma, não o número
TECNICO = {171, 172, 206, 282, 318, 321, 324, 328}
CURA = {2, 77, 79, 81, 116, 161, 164, 242}  # tirar medo, confusão, invisibilidade...: o Fixpack juntou nas magias #cure*
FORA = {"RESERVE", "FAKIE", "LATHANDER_X", "GRIZZLY_BEAR"}
CLASSES = {"clabfi01": "FIGHTER", "clabpa01": "PALADIN", "clabrn01": "RANGER", "clabth01": "THIEF", "clabba01": "BARD", "clabdr01": "DRUID",
           "clabpr01": "CLERIC", "clabmo01": "MONK", "clabso01": "SORCERER", "clabma01": "MAGE", "clabsh01": "SHAMAN"}


def texto(b):
    return b.split(b"\0")[0].decode("latin-1").lower()


def linhas(b):
    return [x.split() for x in (b or b"").decode("latin-1").splitlines()[2:] if x.split()]


def poderes(clab):
    """{(GA|AP, recurso): [níveis]} de uma CLAB*.2DA; repetido no mesmo nível conta duas vezes."""
    out = defaultdict(list)
    for x in linhas(clab)[1:]:
        for nivel, c in enumerate(x[1:], 1):
            m = re.match(r"(AP|GA)_(\S+)$", c, re.I)
            if m:
                out[(m[1].upper(), m[2].lower())].append(nivel)
    return {k: sorted(v) for k, v in out.items()}


def kits(kitlist):
    """{NOME: clab} da KITLIST.2DA; ignora linha sem tabela."""
    return {x[1].upper(): x[5].lower() for x in linhas(kitlist)[1:] if len(x) > 5 and x[5] != "*" and x[1].upper() not in FORA}


def efeito(d, p):
    """48 bytes do efeito de SPL -> dicionário"""
    op, alvo, poder, a, b, tempo, res, dur, p1, p2, rec, mx, mn, sv, sb, esp = struct.unpack_from("<HBBiiBBiBB8siiiii", d, p)
    return {"op": op, "alvo": alvo, "p1": a, "p2": b, "tempo": tempo, "resist": res, "dur": dur, "prob": (p2, p1), "rec": texto(rec),
            "dados": (mx, mn), "save": sv, "bonus": sb, "esp": esp}


def efeito_v2(d):
    """EFF V2.0 solto -> o mesmo dicionário"""
    op, alvo, _, a, b = struct.unpack_from("<iiiii", d, 0x10)
    tempo, dur, p1, p2 = struct.unpack_from("<iihh", d, 0x24)
    mx, mn, sv, sb, esp = struct.unpack_from("<iiiii", d, 0x38)
    return {"op": op, "alvo": alvo, "p1": a, "p2": b, "tempo": tempo & 0xFF, "resist": 0, "dur": dur, "prob": (p2, p1), "rec": texto(d[0x30:0x38]),
            "dados": (mx, mn), "save": sv, "bonus": sb, "esp": esp}


def magia(d):
    """{'globais': [efeitos], 'niveis': [(nível mínimo, cabeçalho, [efeitos])]}"""
    ho, hn, eo, _, gn = struct.unpack_from("<IHIHH", d, 0x64)
    niveis = []
    for i in range(hn):
        b = ho + 40 * i
        tipo, alvo, alcance, minimo, vel = d[b], d[b + 0xC], *struct.unpack_from("<HHH", d, b + 0xE)
        n, ini = struct.unpack_from("<HH", d, b + 0x1E)
        niveis.append((minimo, {"tipo": tipo, "alvo": alvo, "alcance": alcance, "vel": vel, "proj": struct.unpack_from("<H", d, b + 0x26)[0]},
                       [efeito(d, eo + 48 * (ini + k)) for k in range(n)]))
    return {"globais": [efeito(d, eo + 48 * k) for k in range(gn)], "niveis": niveis}


class Fonte:
    """ler(nome, ext) -> bytes ou None, com as magias já resolvidas em números."""

    def __init__(self, ler):
        self.ler, self._mem = ler, {}

    def regra(self, e, fundo):
        """O efeito sem o que é aparência; recurso chamado vira o conteúdo dele (o nome do arquivo não é regra)."""
        rec = e["rec"]
        if e["op"] in SUB:
            ext = SUB[e["op"]]
            rec = "*" if ext is None else self.conteudo(rec, ext, fundo + 1) if rec else ""
        return (e["op"], e["alvo"], e["p1"], e["p2"], e["tempo"], e["resist"], e["dur"], e["prob"], rec, e["dados"], e["save"], e["bonus"])

    def lista(self, efs, fundo):
        return tuple(sorted((self.regra(e, fundo) for e in efs if e["op"] not in VISUAL), key=repr))

    def conteudo(self, nome, ext="spl", fundo=0):
        """tupla comparável só com as regras; '?nome' se o arquivo não existe; '...' além de 3 níveis de chamada."""
        if fundo > 3:
            return "..."
        k = (nome, ext, fundo)
        if k not in self._mem:
            self._mem[k] = "?" + nome  # quem chama a si mesmo pára aqui
            d = self.ler(nome, ext)
            if d and ext == "spl" and len(d) >= 0x72:
                m = magia(d)
                self._mem[k] = (self.lista(m["globais"], fundo), tuple((n, tuple(sorted(c.items())), self.lista(f, fundo)) for n, c, f in m["niveis"]))
            elif d and ext == "eff" and len(d) >= 0x4C:
                self._mem[k] = self.lista([efeito_v2(d)], fundo)
        return self._mem[k]


def numeros(fonte, nome, ext="spl", fundo=0):
    """[(cabeçalho, {regras com número})] por forma do poder, com as magias chamadas abertas no lugar; sem marcador nem aparência"""
    d = fonte.ler(nome, ext)
    if not d or fundo > 3:
        return []
    if ext == "eff":
        return [((), frozenset(_so_numeros(fonte, [efeito_v2(d)], fundo)))]
    m = magia(d)
    base = _so_numeros(fonte, m["globais"], fundo)
    return [((n, c["tipo"], c["alvo"], c["alcance"], c["vel"]), frozenset(base | _so_numeros(fonte, f, fundo))) for n, c, f in m["niveis"]] or [((), frozenset(base))]


def _so_numeros(fonte, efs, fundo):
    out = set()
    for e in efs:
        if e["op"] in VISUAL | TECNICO | CURA or e["rec"].startswith(("#cure", "dw#")):
            continue
        ext = SUB.get(e["op"])
        dentro = numeros(fonte, e["rec"], ext, fundo + 1) if ext and e["rec"] else []
        if dentro:
            for _, regras in dentro:  # cada forma da magia chamada, com o prazo e a chance de quem chama
                out |= {(e["dur"] if ext == "eff" else 0, e["prob"]) + r for r in regras}
        else:
            out.add((e["op"], e["p1"], e["p2"], e["dur"], e["prob"], e["dados"], e["save"], e["bonus"]))
    return out


def mesmos_numeros(orig, a, final, b):
    """True se cada forma do original tem os mesmos números; formas a mais no fim são a extensão até o 50"""
    x, y = numeros(orig, a), numeros(final, b)
    return bool(x) and len(y) >= len(x) and all(p == q for p, q in zip(x, y))


def parecidos(a, b):
    """0 a 1: quanto das regras de a existe em b (para achar o poder que mudou de nome)"""
    def folhas(c):
        return {repr(x[:4]) for g in ([c[0]] + [n[2] for n in c[1]]) for x in g} if isinstance(c, tuple) and len(c) == 2 else set()
    x, y = folhas(a), folhas(b)
    return len(x & y) / len(x | y) if x | y else float(a == b)


def comparar_poder(orig, k, niveis, final, tab, teto=40):
    """(resposta, recurso na saga, níveis na saga) de um poder do original contra a tabela final"""
    ca, vistos = orig.conteudo(k[1]), []
    for kf, nf in tab.items():
        if kf[0] != k[0]:
            continue
        cb = final.conteudo(kf[1])
        nf = [n for n in nf if n <= teto]
        if ca == cb:
            if nf == niveis:
                return ("igual" if orig.ler(k[1], "spl") == final.ler(kf[1], "spl") else "visual"), kf[1], nf
            vistos.append((2.0, "nivel", kf[1], nf))
        elif mesmos_numeros(orig, k[1], final, kf[1]) and numeros(orig, k[1])[0][1]:
            if nf == niveis:
                return "tecnico", kf[1], nf
            vistos.append((1.9, "nivel", kf[1], nf))
        else:
            p = parecidos(ca, cb) + (0.5 if kf[1] == k[1] else 0)
            if p >= 0.5:
                vistos.append((p, "difere", kf[1], nf))
    return max(vistos)[1:] if vistos else ("sumiu", "", [])


def medir(origens, final):
    """[{kit, jogo, poder, forma, niveis, resposta, na_saga, niveis_saga}]"""
    fk, out = kits(final.ler("kitlist", "2da")), []
    for jogo, o in origens.items():
        alvo = kits(o.ler("kitlist", "2da"))
        alvo.update({n: c for c, n in CLASSES.items() if o.ler(c, "2da")})
        for kit, clab in sorted(alvo.items()):
            a = o.ler(clab, "2da")
            if not a:
                continue
            f = final.ler(clab if kit in CLASSES.values() else fk.get(kit, ""), "2da")
            tab, teto = poderes(f) if f else {}, len(linhas(a)[0])
            for k, niveis in sorted(poderes(a).items()):
                r, rec, nf = comparar_poder(o, k, niveis, final, tab, teto)
                out.append({"kit": kit, "jogo": jogo, "poder": k[1], "forma": k[0], "niveis": niveis, "resposta": r, "na_saga": rec, "niveis_saga": nf})
    return out


BONS = {"igual", "visual", "tecnico"}


def fechar(medidas, motivos):
    """Kit vindo de vários jogos: cada um deles é um conjunto; o kit está certo se TODOS os poderes de UM jogo batem.
    Senão, valem as diferenças do jogo mais próximo. Devolve {kit: (jogo de referência, [diferenças sem motivo], [com motivo])}"""
    por = defaultdict(lambda: defaultdict(list))
    for m in medidas:
        por[m["kit"]][m["jogo"]].append(m)
    out = {}
    for kit, jogos in por.items():
        ruins = {j: [m for m in ms if m["resposta"] not in BONS] for j, ms in jogos.items()}
        ref = min(ruins, key=lambda j: (len(ruins[j]), ["BG2", "IWD1", "BG1"].index(j)))
        tem = lambda m: motivos.get(f'{m["kit"]}:{m["poder"]}') or motivos.get(m["poder"])
        out[kit] = (ref, [m for m in ruins[ref] if not tem(m)], [(m, tem(m)) for m in ruins[ref] if tem(m)])
    return out


def resumo(fonte, nome):
    """Os números de um poder em uma linha: 'efeito valor/tipo duração'; só a 1ª forma, e quantas formas há"""
    n = numeros(fonte, nome)
    if not n:
        return "-"
    # regra: (..., efeito, valor, tipo, duração, chance, dados, teste, bônus); os 8 últimos campos são do efeito em si
    partes = [f"ef.{r[-8]} {r[-7]}/{r[-6]}" + (f" {r[-3][0]}d{r[-3][1]}" if r[-8] in {12, 17, 18} and any(r[-3]) else "")
              + (f" {r[-5]} s" if r[-5] else "") + (f" (por {r[0]} s)" if len(r) > 8 and r[0] else "") for r in sorted(n[0][1], key=repr)]
    return "; ".join(partes[:3]) + (f" (+{len(partes) - 3})" if len(partes) > 3 else "") + (f" [{len(n)} formas]" if len(n) > 1 else "") if partes else "só estado ou aparência"


def tabela(medidas, kits_, motivos, origens, final, wiki):
    """Markdown: uma linha por poder do jogo de referência de cada kit"""
    out = ["| Kit | Referência | Poder | Níveis | Original | Na saga | Resposta | Motivo | Wiki |", "|---|---|---|---|---|---|---|---|---|"]
    for m in sorted(medidas, key=lambda m: (m["kit"], m["poder"])):
        if m["jogo"] != kits_[m["kit"]][0]:
            continue
        nome = wiki["poder"].get(m["poder"], m["poder"])
        pag = wiki["paginas"].get(nome)
        motivo = "" if m["resposta"] in BONS else motivos.get(f'{m["kit"]}:{m["poder"]}') or motivos.get(m["poder"]) or "**SEM MOTIVO: DEFEITO**"
        nv = m["niveis"]
        out.append("| " + " | ".join([m["kit"], m["jogo"], f'{nome} (`{m["poder"]}`)', f"{nv[0]}" + (f" a {nv[-1]}, {len(nv)}x" if len(nv) > 1 else ""),
                                      resumo(origens[m["jogo"]], m["poder"]), resumo(final, m["na_saga"]) if m["na_saga"] else "-", m["resposta"], motivo,
                                      f"[página]({pag})" if pag else "sem página"]) + " |")
    out += ["", "## As seis canções do IWD1 (bardo sem kit)", "", "| Canção | IWD1 original | Na saga | Resposta | Wiki |", "|---|---|---|---|---|"]
    for i in range(1, 7):
        n = f"#bard{i}"
        nome = wiki["poder"].get(n, n)
        r = "mesmos números" if mesmos_numeros(origens["IWD1"], n, final, n) else motivos.get(n, "**SEM MOTIVO: DEFEITO**")
        out.append(f'| {nome} (`{n}`) | {resumo(origens["IWD1"], n)} | {resumo(final, n)} | {r} | [página]({wiki["paginas"][nome]}) |' if nome in wiki["paginas"]
                   else f"| {nome} | | | {r} | sem página |")
    return "\n".join(out) + "\n"


def abrir(jogo, pasta):
    sys.path.insert(0, str(EET / "ferramentas"))
    from lojas_itens import Leitor  # noqa: PLC0415
    from origem_override import TIPOS, Jogo  # noqa: PLC0415
    final = Leitor(jogo)
    origens = {}
    for n, p in ORIGINAIS.items():
        j = Jogo(pasta / p)
        origens[n] = Fonte(lambda nome, ext, j=j: j.conteudo(nome, TIPOS[ext]))
    return origens, Fonte(lambda nome, ext: final.ler(nome, ext) or None)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--jogos", type=Path, default=EET)
    ap.add_argument("--motivos", type=Path, default=EET / "docs/habilidades-motivos.json")
    ap.add_argument("--json", type=Path)
    ap.add_argument("--md", type=Path)
    a = ap.parse_args(argv)
    try:
        origens, final = abrir(a.jogo, a.jogos)
    except (OSError, ValueError) as e:
        print("não deu para ler:", e)
        return 2
    motivos = json.loads(a.motivos.read_text()) if a.motivos.exists() else {}
    import classes_do_livro as cl  # noqa: PLC0415
    from lojas_itens import Leitor  # noqa: PLC0415
    l = Leitor(a.jogo)
    if cl.instalado(l):  # o que as fichas (componente 2190) trocaram ou cresceram, com a fonte delas
        das_fichas = cl.motivos(l)
        tabs = kits(final.ler("kitlist", "2da")) | {n: c for c, n in CLASSES.items()}
        motivos |= {f"{k}:{m}": porque for k, t in tabs.items() for m, porque in das_fichas.get(t, {}).items() if f"{k}:{m}" not in motivos}
    medidas = medir(origens, final)
    if not medidas:
        print("nenhum poder lido: não sei")
        return 2
    kits_ = fechar(medidas, motivos)
    if a.json:
        a.json.write_text(json.dumps(medidas, ensure_ascii=False, indent=0))
    if a.md:
        a.md.write_text(tabela(medidas, kits_, motivos, origens, final, json.loads((EET / "docs/habilidades-wiki.json").read_text())))
    conta = defaultdict(int)
    for m in medidas:
        conta[m["resposta"]] += 1
    sem = sum(len(x[1]) for x in kits_.values())
    print(f"{len(medidas)} poderes de {len(kits_)} classes e kits:", ", ".join(f"{k} {v}" for k, v in sorted(conta.items())), f"| sem motivo escrito: {sem}")
    for kit, (ref, ruins, com) in sorted(kits_.items()):
        if ruins or com:
            print(f"{kit} (perto do {ref}):", "; ".join(f'{m["forma"]} {m["poder"]} {m["resposta"]} {m["na_saga"]}'.strip() for m in ruins), f"[{len(com)} com motivo]" if com else "")
    return int(sem > 0)


if __name__ == "__main__":
    sys.exit(main())
