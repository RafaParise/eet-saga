#!/usr/bin/env python3
"""triar_itens.py - P138 da EET: em cada numero que difere entre o texto e o arquivo do item, quem esta errado? (so le)

  triar_itens.py JOGO SAIDA.json      SAIDA fora do git: leva nome de item e trecho de texto do jogo comprado
Juiz: o item original (IWD EE, BG2 EE, BG EE, Dragonspear, IWD2) e o ingles dele. Original e ingles discordam = duvida, ninguem escolhe.
Campos: item, strref, nome, campo, valor_eet, valor_original, jogo_original, valor_ingles, valor_texto, errado (arquivo | texto | nenhum | duvida), motivo, corrigir
"""
import collections
import json
import re
import struct
import sys
from pathlib import Path

PROJETO = Path.home() / "Projetos-locais/Enhanced Edition Trilogy (EET)"
for _p in (PROJETO / "ferramentas", Path(__file__).resolve().parent):
    sys.path.insert(0, str(_p))
import auditar_itens_texto as t  # noqa: E402
import auditar_progressao as a  # noqa: E402

BG1 = Path("/run/media/USUARIO/KODAK-DADOS/_dados-do-portatil/Jogos do PC/Enhanced Edition Trilogy (EET)/Baldur's Gate Versão Original/Baldur's Gate Enhanced Edition")
ORIGINAIS = [("IWD1", PROJETO / "Icewind Dale Enhanced Edition"), ("BG2", PROJETO / "Baldur's Gate II Enhanced Edition"),
             ("BG1", BG1), ("SoD", Path.home() / "Jogos/EET/bgee")]
INGLES = {"Weight": "Peso", "Strength": "Força", "Intelligence": "Inteligência", "Dexterity": "Destreza", "Wisdom": "Sabedoria",
          "Constitution": "Constituição", "Charisma": "Carisma", "Speed Factor": "Fator de Velocidade"}
LINHA = {"Velocidade": r"Fator de Velocidade", "Acerto": r"(?:PACA0|THAC0|TAC0)", "Peso": r"Peso", "Dano": r"Dano"}


class Tlk:
    def __init__(self, p):
        self.b = p.read_bytes()
        self.n, self.o = struct.unpack_from("<II", self.b, 10)

    def __call__(self, i):
        if not 0 <= i < self.n:
            return ""
        p, n = struct.unpack_from("<II", self.b, 18 + 26 * i + 18)
        return self.b[self.o + p:self.o + p + n].decode("utf8", "replace")


def norma(s):
    return re.sub(r"\W+", " ", (s or "").lower()).strip()


def ptiza(s):
    for k, v in INGLES.items():
        s = re.sub(rf"\b{k}\b", v, s)
    return re.sub(r"(?m)^(\s*[-–]?\s*)Damage:", r"\1Dano:", s)


def valores(texto):
    """{campo: valor} como o auditor le, mas atributo so conta como exigencia, depois de 'Requer'"""
    d = t.texto(texto)
    m = re.search(r"(?im)^\s*(?:Requer|Requires)\b", texto)
    req = t.texto(texto[m.start():]) if m else {}
    return {k: v for k, v in d.items() if k not in t.ATR} | {k: v for k, v in req.items() if k in t.ATR}


def danos(texto):
    return [(int(x[1]), int(x[2]), int((x[3] or "+") + (x[4] or "0")))
            for x in re.finditer(r"(\d+)\s*d\s*(\d+)\s*(?:([+-])\s*(\d+))?", "\n".join(s for s in texto.splitlines() if re.match(r"\W*Dano", s)))]


def dano_de_efeito(b):
    """dados de cada efeito 12 (dano) dos golpes do item"""
    oh, nh, oe = struct.unpack_from("<IHI", b, 0x64)
    out = []
    for h in range(nh):
        n, i = struct.unpack_from("<HH", b, oh + 56 * h + 0x1E)
        for e in range(oe + 48 * i, min(oe + 48 * (i + n), len(b) - 47), 48):
            if struct.unpack_from("<H", b, e)[0] == 12:
                q, l = struct.unpack_from("<II", b, e + 0x1C)
                out.append((q, l, struct.unpack_from("<i", b, e + 4)[0]))
    return out


def leitura_enganosa(campo, e, d, texto, b):
    """motivo de a diferenca ser so do leitor, ou None"""
    if campo in t.ATR:
        return None if valores(texto).get(campo) == e else "o texto fala de um efeito, nao de exigencia para usar"
    linhas = [s.strip() for s in texto.splitlines() if re.match(rf"\W*{LINHA[campo]}", s.strip(), re.I)]
    if campo == "Acerto":
        if d < 0 and e == -d and any(re.search(r":\s*-\s*\d", s) for s in linhas):
            return "penalidade: o leitor perde o sinal de menos; os dois dizem o mesmo"
        if d == 0 and linhas and all(re.search(r"\b(?:contra|vs)\b", s) for s in linhas):
            return "bonus condicional, dado por efeito e nao pelo golpe"
    if campo == "Dano":
        if tuple(d) in danos(texto):
            return "o texto traz mais de um dano; o do golpe confere"
        if tuple(e) in dano_de_efeito(b):
            return "o dano escrito vem de um efeito do item, e confere"
    return None


def julga(e, d, orig, ing, solto, jogo=None, outros=()):
    """(quem errou, motivo). e = texto, d = arquivo na EET, orig = arquivo original (None = sem original), ing = ingles,
    outros = itens que caem, usam o MESMO texto e tem outro valor no arquivo: corrigir o texto por este erraria neles"""
    if jogo == "IWD2" and orig is not None and d != orig:
        return "duvida", "o valor mudou na passagem do IWD2 (3a edicao) para a 2a: pode ser de proposito"
    if orig is not None and d != orig:
        if ing in (None, orig) and e == orig and jogo != "IWD1":
            return "duvida", "algum mod mudou o arquivo de um item do BG: ver se foi de proposito antes de voltar ao original"
        if ing in (None, orig) and e == orig:
            return "arquivo", "o arquivo mudou; original" + ("" if ing is None else ", ingles") + " e texto concordam"
        if ing == orig:
            return "duvida", "arquivo e texto diferem do original"
        return "duvida", "o arquivo mudou, e original e texto nao concordam"
    if ing is not None and ing == d and e != ing and solto:
        if outros:
            return "duvida", f"o texto e dividido com {', '.join(outros[:4])}, que tem outro valor: corrigir por este erraria neles"
        return "texto", "ingles e arquivo concordam; so o portugues difere"
    if not solto:
        return "nenhum", "arma ou peca de criatura: nao cai, ninguem le o texto"
    if orig is not None:
        return "duvida", "o arquivo original e o texto dele ja discordam no jogo comprado"
    return "duvida", "item de mod: o texto do autor e o arquivo dele discordam" if ing == e else "item de mod, sem ingles que diga este numero"


def corrige(texto, campo, novo):
    """(linha errada, linha certa) ou None quando a linha nao e uma so"""
    if campo == "Dano":
        alvo, troca = r"^(\W*Dano:\s*)\d+\s*d\s*\d+(?:\s*[+-]\s*\d+)?", f"{novo[0]}d{novo[1]}" + (f"{novo[2]:+d}" if novo[2] else "")
    elif campo in t.ATR:
        alvo, troca = rf"^(\s*)\d+(?=\s+(?:de\s+)?{campo}\s*$)|^(\W*{campo}:?\s*)\d+(?=\s*$)", str(novo)
    else:
        alvo, troca = rf"^(\W*{LINHA[campo]}:\s*[+-]?)\d+", str(novo)
    achadas = [s for s in texto.replace("\r", "").split("\n") if re.search(alvo, s, re.I)]
    if len(achadas) != 1:
        return None
    s = achadas[0].strip()
    return [s, re.sub(alvo, lambda m: next(g for g in m.groups() if g is not None) + troca, s, count=1, flags=re.I)]


def frases_dos_mods(jogo):
    """{texto pt normalizado: ingles} dos .tra que os mods trazem"""
    out = {}
    for pt in (p for g in ("*/lang/*", "*/tra/*", "*/language/*") for p in jogo.glob(g) if p.name.lower() in ("pt_br", "portuguese_br", "brazilian")):
        en = next((q for q in pt.parent.iterdir() if q.name.lower() in ("en_us", "english")), None)
        if not en:
            continue
        ingles = {str(p.relative_to(en)).lower(): p for p in en.rglob("*.tra")}
        for p in pt.rglob("*.tra"):
            o = ingles.get(str(p.relative_to(pt)).lower())
            if o:
                x, y = ({int(m[1]): m[3] for m in re.finditer(r"@(\d+)\s*=\s*([~\"])(.*?)\2", f.read_text(encoding="utf-8", errors="replace"), re.S)} for f in (p, o))
                out.update({norma(v): y[k] for k, v in x.items() if k in y and len(v) > 60})
    return out


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 2:
        print(__doc__)
        return 2
    jogo, saida = Path(argv[0]), Path(argv[1]).resolve()
    if any((q / ".git").exists() for q in saida.parents):
        print("RECUSADO: a saida leva texto do jogo comprado e nao pode ficar num repositorio")
        return 2
    x = a.Auditoria(jogo)
    origs = []
    for n, p in ORIGINAIS:
        if not (p / "chitin.key").is_file():
            print(f"falta o original {n}: {p}")
            return 2
        k = a.K(p)
        if not (p / "override").is_dir():
            k.ov = {}
        origs.append((n, k, Tlk(p / "lang/en_US/dialog.tlk"), Tlk(p / "lang/pt_BR/dialog.tlk")))
    import telas_iwd2
    telas_iwd2.TIPOS.setdefault("ITM", a.ITM)
    iwd2, frases, mods = telas_iwd2.Jogo(), frases_dos_mods(jogo), collections.defaultdict(set)
    for p in jogo.rglob("*.[iI][tT][mM]"):
        r = p.relative_to(jogo).parts
        if r[0] != "override" and "backup" not in r:
            mods[p.stem.upper()].add(r[1] if r[0] == "weidu_external" else r[0])
    donos = collections.defaultdict(dict)
    for n in {n for n, k in x.k.r if k == a.ITM} | {n[:-4] for n in x.k.ov if n.endswith(".ITM")}:
        b = x.k.pega(n, a.ITM)
        if len(b) >= 0x72 and struct.unpack_from("<I", b, 0x18)[0] & 4:
            donos[struct.unpack_from("<i", b, 0x54)[0]][n] = t.dado(b)
    out = []
    for n, i, nome, campo, e, d in t.tudo(x):
        b, pt = x.k.pega(n, a.ITM), x.texto(i)
        solto = bool(struct.unpack_from("<I", b, 0x18)[0] & 4)
        orig = ing = jo = None
        for q, k, en, op in origs:
            try:
                c = k.pega(n, a.ITM)
            except (KeyError, StopIteration):
                continue
            s1, s2 = struct.unpack_from("<i", c, 0x54)[0], struct.unpack_from("<i", c, 0xC)[0]
            if norma(op(s1))[:80] == norma(pt)[:80] or norma(re.sub(r"\s*\+\d+", "", op(s2))) == norma(re.sub(r"\s*\+\d+", "", nome)) != "":
                jo, orig = q, t.dado(c).get(campo)
                ing = valores(ptiza(en(s1))).get(campo)
                break
        proprio = frases.get(norma(pt))
        if proprio is not None and valores(ptiza(proprio)).get(campo) is not None:
            ing = valores(ptiza(proprio))[campo]
        w = iwd2.ler("0" + n[1:], "ITM") if jo is None and re.match(r"Z\d", n) else None
        if w:
            jo, orig = "IWD2", t.dado(w).get(campo)
        m = leitura_enganosa(campo, e, d, pt, b)
        quem, motivo = ("nenhum", m) if m else julga(e, d, orig, ing, solto, jo, sorted(o for o, v in donos[i].items() if o != n and v.get(campo, d) != d))
        de = sorted(mods.get(n, []))
        if quem == "arquivo":
            corr = {"arquivo": orig}
            motivo += f" (o mod traz este item: {', '.join(de)})" if de else ""
        else:
            corr = {"texto": corrige(pt, campo, d)} if quem == "texto" else None
        out.append(dict(item=n, strref=i, nome=nome[:60], campo=campo, valor_eet=d, valor_original=orig, jogo_original=jo, valor_ingles=ing,
                        valor_texto=e, cai=solto, errado=quem, motivo=motivo, corrigir=corr))
    saida.parent.mkdir(parents=True, exist_ok=True)
    saida.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(out), "numeros em", len({o["item"] for o in out}), "itens")
    for (q, m), k in sorted(collections.Counter((o["errado"], re.sub(r" \(o mod.*", "", o["motivo"])) for o in out).items()):
        print(f"{k:4} {q}: {m}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
