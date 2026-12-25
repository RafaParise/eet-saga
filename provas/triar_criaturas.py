#!/usr/bin/env python3
"""triar_criaturas.py - P96/P138 da EET: cada criatura que o iwd1_eet trouxe, comparada com o Icewind Dale EE original, e QUEM mudou cada numero (so le)

  triar_criaturas.py JOGO SAIDA.json      SAIDA fora do git (leva nome de personagem do jogo comprado)
Linha do tempo de cada CRE: original -> depois do iwd1_eet -> depois de cada componente do WeiDU instalado a seguir -> hoje.
O iwd1_eet escreve a mao, em lib/_creatures.tph, vida, CA, TAC0, ataques, salvaguardas e experiencia (base x percent%): "regra" diz se o numero veio dali.
O estado antes de cada componente e a copia que o proprio WeiDU guardou para desinstalar. Nao propoe desfazer nada.
"""
import collections
import json
import re
import struct
import sys
from pathlib import Path

PROJETO = Path.home() / "Projetos-locais/Enhanced Edition Trilogy (EET)"
sys.path.insert(0, str(PROJETO / "ferramentas"))
import auditar_progressao as a  # noqa: E402

CRE, SPL = 0x3F1, 0x3EE
CAMPOS = {"experiencia": (0x14, "<i"), "vida": (0x26, "<H"), "CA": (0x48, "<h"), "CA natural": (0x46, "<h"), "TAC0": (0x52, "<b"), "ataques": (0x53, "<B"),
          "niveis": (0x234, "<3B"), "classe": (0x273, "<B"), "salvaguardas": (0x54, "<5B"), "CA por tipo de golpe": (0x4A, "<4h"),
          "resistencias": (0x59, "<11b"), "atributos": (0x238, "<7B")}


def res(b):
    return b.split(b"\0")[0].decode("latin1").strip().upper()


def item(r, do_iwd):
    """o nome do item no IWD EE: o iwd1_eet pos ID na frente dos que tinham homonimo no BG (RING95 virou IDRING95)"""
    if r.startswith("ID") and r not in do_iwd:
        achado = next((x for x in sorted(do_iwd) if x[:6] == r[2:] or x.replace("E", "") == r[2:].replace("E", "")), None)
        return achado or r
    return r


def ficha(b, nome_magia=str, nome_item=str):
    """{campo: valor comparavel} de um CRE V1.0"""
    d = {}
    for c, (o, f) in CAMPOS.items():
        v = struct.unpack_from(f, b, o)
        d[c] = v[0] if len(v) == 1 else list(v)
    # 0x239 = Forca excepcional; 0x23A e Inteligencia
    slots, itens, n = struct.unpack_from("<3I", b, 0x2B8)
    todos = [nome_item(res(b[itens + 20 * i:itens + 20 * i + 8])) for i in range(n)]
    na_mao = [struct.unpack_from("<h", b, slots + 0x12 + 2 * i)[0] for i in range(4)]
    d["armas"] = [todos[i] for i in na_mao if 0 <= i < n]
    d["outros itens"] = sorted(x for i, x in enumerate(todos) if i not in na_mao)
    o, n = struct.unpack_from("<II", b, 0x2A0)
    d["magias conhecidas"] = sorted(nome_magia(res(b[o + 12 * i:o + 12 * i + 8])) for i in range(n))
    o, n = struct.unpack_from("<II", b, 0x2B0)
    d["magias preparadas"] = sorted(nome_magia(res(b[o + 12 * i:o + 12 * i + 8])) for i in range(n))
    return d


def etapas(jogo, nome, componentes):
    """[(rotulo de quem mexe, conteudo ANTES dele)], na ordem da instalacao"""
    return [(q, p[nome]) for q, p in componentes if nome in p]


def componentes(jogo):
    """[(mod #n nome, {CRE: arquivo guardado antes dele})] na ordem do WeiDU.log;
    so os instalados DEPOIS do iwd1_eet: antes dele o mesmo nome e de outra criatura, a do BG"""
    out, pastas, vale = [], {}, False
    for m in re.finditer(r"(?m)^~([^~]+)~ #\d+ #(\d+) // (.*)$", (jogo / "WeiDU.log").read_text(encoding="utf-8", errors="replace")):
        tp2 = m[1].lower()
        if not vale:
            vale = tp2.startswith("iwd1_eet/")
            continue
        if tp2 not in pastas:
            f = next((p for p in jogo.glob("*/*.[tT][pP]2") if str(p.relative_to(jogo)).lower() == tp2), None)
            b = re.search(r"(?im)^\s*BACKUP\s+~([^~]+)~", f.read_text(encoding="latin1")) if f else None
            pastas[tp2] = jogo / b[1] if b else None
        d = pastas[tp2] and pastas[tp2] / m[2]
        guardados = {p.stem.upper(): p for p in d.iterdir() if p.suffix.lower() == ".cre"} if d and d.is_dir() else {}
        if guardados:
            out.append((f"{tp2.split('/')[0]} #{m[2]} {m[3].strip()}", guardados))
    return out


def arredonda(xp):
    """ROUND_XP do mod"""
    if xp <= 0:
        return xp
    p = 5 if xp < 500 else 10 if xp < 1000 else 50 if xp < 5000 else 100
    return max(xp // p * p, 6)


def escritos(tph):
    """{CRE: {endereco: valor}} que o bloco IWD1 CREATURES escreve"""
    t = tph[tph.index("//BLOCK IWD1 CREATURES"):]
    pct, out, agora = int(re.search(r"percent\s*=\s*(\d+)", t)[1]), {}, []
    for l in t.splitlines():
        if m := re.match(r"\s*(?:COPY_EXISTING\s+)?~([^~/%]+)\.cre~\s+~override~", l, re.I):
            agora = (agora if not l.lstrip().upper().startswith("COPY_EXISTING") else []) + [m[1].upper()]
        elif m := re.match(r"\s*SET xp_val\s*=\s*(\d+)\s*\*\s*percent\s*/\s*100", l):
            for n in agora:
                out.setdefault(n, {})[0x14] = arredonda(int(m[1]) * pct // 100)
        elif m := re.match(r"\s*WRITE_(?:SHORT|BYTE|LONG)\s+0x([0-9a-f]+)\s+(\d+)\s*$", l, re.I):
            for n in agora:
                out.setdefault(n, {})[int(m[1], 16)] = int(m[2])
    return out


def renomeados(tph):
    """{arquivo do mod: nome no jogo} dos que ele copiou com outro nome, por ja haver um homonimo no BG"""
    p = re.findall(r"(?im)^\s*(?:COPY\s+)?~iwd1_eet/creatures/([^~/]+)\.cre~\s+~override/([^~/]+)\.cre~", tph)
    return {a.upper(): b.upper() for a, b in p if a.upper() != b.upper()}


def historia(estados):
    """estados = [(quem produziu, ficha)], o primeiro e o original. {campo: {original, hoje, passos: [[quem, de, para]]}} dos que mudaram alguma vez"""
    out = {}
    for c in estados[0][1]:
        passos = [[q, x[c], y[c]] for (_, x), (q, y) in zip(estados, estados[1:]) if x[c] != y[c]]
        if passos:
            out[c] = {"original": estados[0][1][c], "hoje": estados[-1][1][c], "passos": passos}
    return out


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 2:
        print(__doc__)
        return 2
    jogo, saida = Path(argv[0]), Path(argv[1]).resolve()
    if any((q / ".git").exists() for q in saida.parents):
        print("RECUSADO: a saida leva dado do jogo comprado e nao pode ficar num repositorio")
        return 2
    import triar_itens
    raiz = PROJETO / "Icewind Dale Enhanced Edition"
    k = a.K(raiz)
    k.ov = {}
    ptk, x = triar_itens.Tlk(raiz / "lang/pt_BR/dialog.tlk"), a.Auditoria(jogo)

    def nomeador(ler, texto):
        memo = {}

        def f(r):
            if r not in memo:
                try:
                    memo[r] = triar_itens.norma(texto(struct.unpack_from("<i", ler(r, SPL), 8)[0])) or r
                except (KeyError, StopIteration, struct.error):
                    memo[r] = r
            return memo[r]
        return f
    no_iwd, na_eet = nomeador(k.ler, ptk), nomeador(x.k.pega, lambda i: x.texto(i) or "")
    do_iwd, memo = {q for q, t in k.r if t == a.ITM}, {}

    def ni(r):
        if r not in memo:
            memo[r] = item(r, do_iwd)
        return memo[r]
    comp, out, fora = componentes(jogo), {}, []
    tph = (jogo / "iwd1_eet/lib/_creatures.tph").read_text(encoding="utf-8", errors="replace")
    mao, novo = escritos(tph), renomeados(tph)
    for p in sorted((jogo / "iwd1_eet/creatures").iterdir()):
        n = p.stem.upper()
        if p.suffix.lower() != ".cre":
            continue
        if (n, CRE) not in k.r:
            fora.append(n)
            continue
        m = novo.get(n, n)
        ets = etapas(jogo, m, comp)
        hoje = ficha(x.k.pega(m, CRE), na_eet, ni)
        depois = [ficha(f.read_bytes(), na_eet, ni) for _, f in ets] + [hoje]
        h = historia([("original", ficha(k.ler(n, CRE), no_iwd)), ("iwd1_eet", depois[0])] + [(q, d) for (q, _), d in zip(ets, depois[1:])])
        cru = ets[0][1].read_bytes() if ets else x.k.pega(m, CRE)   # o CRE logo depois do iwd1_eet
        for c, (o, f) in CAMPOS.items():
            if c in h and h[c]["passos"][0][0] == "iwd1_eet":
                ends = range(o, o + struct.calcsize(f)) if f[-1] in "bB" else range(o, o + struct.calcsize(f), 2)
                e = [q for q in ends if q in mao.get(m, {})]
                bate = e and all(mao[m][q] == (cru[q] if f[-1] in "bB" else int.from_bytes(cru[q:q + (4 if q == 0x14 else 2)], "little")) for q in e)
                h[c]["regra"] = "escrito a mao no _creatures.tph" if bate else "veio no arquivo do mod"
        out[m] = {"original": n, "nome": (x.texto(struct.unpack_from("<i", x.k.pega(m, CRE), 8)[0]) or "")[:60], "campos": h}
    saida.parent.mkdir(parents=True, exist_ok=True)
    saida.write_text(json.dumps({"criaturas": out, "sem_original": fora}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(out), "criaturas com original;", len(fora), "sem:", *fora)
    print(f"{'campo':22}{'difere hoje':>12}{'iwd1_eet':>10}{'SCS':>6}{'outros':>8}   (quem mexeu; uma criatura pode contar em mais de um)")
    for c in [*CAMPOS, "armas", "outros itens", "magias conhecidas", "magias preparadas"]:
        hs = [v["campos"][c] for v in out.values() if c in v["campos"]]
        quem = collections.Counter(t for h in hs for t in {"iwd1_eet" if s[0].startswith("iwd1_eet") else "SCS" if s[0].startswith("stratagems") else "outros" for s in h["passos"]})
        print(f"{c:22}{sum(h['original'] != h['hoje'] for h in hs):12}{quem['iwd1_eet']:10}{quem['SCS']:6}{quem['outros']:8}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
