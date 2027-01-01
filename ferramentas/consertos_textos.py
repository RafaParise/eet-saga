#!/usr/bin/env python3
"""consertos_textos.py - P154: o texto de TODO feitico que alguem le na tela diz a duracao, o salvamento e o ajuste que o arquivo faz (so le o jogo; 31/12/2026).

A conta e do nucleo (univo-core/entregas-eet/texto_efeito.py --todos). Aqui se decide cada linha: o arquivo manda e o texto muda (arquivo que muda a luta so com o sim do Rafael), ou fica, com o motivo escrito em MOTIVOS.
O texto certo sai do efeito do proprio arquivo: troca-se a linha do cabecalho ou junta-se a frase do salvamento; onde isso nao basta, entra a descricao montada pelo poderes_textos.py.
Uso: python3 ferramentas/consertos_textos.py JOGO            diz o que falta; saida 1 = ha linha sem decisao ou por corrigir
     python3 ferramentas/consertos_textos.py JOGO --luta     so o dano, o bonus, o estado e o texto trocado: o que ainda nao tem conserto nem motivo; saida 1 = ha linha solta
     python3 ferramentas/consertos_textos.py JOGO --gerar    (JOGO sem o conserto) escreve docs/textos-de-todos.json e mods/univo_eet/lib/consertos_textos.tph
"""
import collections
import json
import re
import struct
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
NUCLEO = Path.home() / "Projetos/univo-core/entregas-eet"
CASOS = RAIZ / "docs/textos-de-todos.json"
TPH = RAIZ / "mods/univo_eet/lib/consertos_textos.tph"
TRIAGEM = RAIZ / "docs/luta-texto-propostas.json"
DECIDE = RAIZ / "docs/textos-de-todos-decisoes.json"
sys.path[:0] = [str(Path(__file__).resolve().parent), str(NUCLEO)]
import poderes_textos as pt  # noqa: E402
import texto_efeito as t  # noqa: E402

NOME = {"contra magia": "Feitiço", "contra sopro": "Sopro", "contra morte": "Morte", "contra varinha": "Varinha", "contra petrificação": "Petrificação"}

DO_2830 = {"idwi019": "uvnevo1", "iwpr517": "iwpr517b"}  # feitico: o arquivo que so existe com o 2830


def tempo(s):
    """o prazo como a linha Duracao escreve"""
    if s == float("inf"):
        return "Permanente"
    if s < 3:
        return "Instantânea"
    for u, n in ((t.DIA, "dia"), (t.HORA, "hora"), (t.TURNO, "turno"), (t.RODADA, "rodada")):
        if s >= u and s % u == 0:
            return f"{s // u:.0f} {n}{'s' if s > u else ''}"
    return f"{s:.0f} segundos" if s < 600 else f"cerca de {s / t.HORA:.0f} horas" if s < 2 * t.DIA else f"cerca de {s / t.DIA:.0f} dias"


def prazo(por_nivel):
    """{nivel: segundos} -> a linha Duracao"""
    v = sorted(por_nivel.items())
    if len({s for _, s in v}) == 1:
        return tempo(v[0][1])
    if any(s == float("inf") for _, s in v):
        return "Especial"
    topo = v[-1][1]
    v = [x for x in v if x[1] < topo] + [next(x for x in v if x[1] == topo)]  # dai em diante fica no maximo
    teto = f" (máximo de {tempo(topo)})" if v[-1][0] < max(por_nivel) else ""
    (a, x), (b, y) = v[0], v[-1]
    for u, n in ((t.TURNO, "turno"), (t.RODADA, "rodada")) if len({s for _, s in v}) > 3 else ():
        for passo in (1, 2, 3, 4, 5, 6):
            k = (y - x) / u / (b // passo - a // passo or 1)
            base = x / u - k * (a // passo)
            if k > 0 and base >= 0 and k == int(k) and base == int(base) and all(s == u * (base + k * (nv // passo)) for nv, s in v):
                por = f"{k:.0f} {n}{'s' if k > 1 else ''}/" + ("nível" if passo == 1 else f"{passo} níveis")
                return (f"{base:.0f} {n}{'s' if base > 1 else ''} + {por}" if base else por) + teto
    degraus = [(nv, s) for i, (nv, s) in enumerate(v) if not i or s != v[i - 1][1]]
    if len(degraus) < 5:
        return "; ".join(tempo(s) if not i else f"{tempo(s)} a partir do nível {nv}" for i, (nv, s) in enumerate(degraus))
    return "Especial"


def prazos(l, ids, n):
    """{nivel: o que o arquivo faz}, nos niveis em que o feitico se lanca, com a regra do texto_efeito"""
    d = l.ler(n, "spl")
    nv = struct.unpack_from("<I", d, 0x34)[0]
    out, (o, q) = {}, struct.unpack_from("<IH", d, 0x64)
    formas = [struct.unpack_from("<H", d, o + 40 * h + 0x10)[0] for h in range(q)]
    cedo = max(1, 2 * nv - 1) if struct.unpack_from("<H", d, 0x1C)[0] in (1, 2) else 1
    cedo = max(cedo, *(x - 1 for x in formas[1:2]), 1)  # como no texto_efeito: a primeira forma vale para todo nivel abaixo da segunda
    for x in range(min(cedo, 20), 21):
        v = t.tempos(t.efeitos(l, n, x))
        chao = t.no_chao(t.projetil_de(l, ids, d, x), x, True)
        m = max([*(s for s in v if s != float("inf")), chao], default=0)
        out[x] = float("inf") if float("inf") in v and not m else m
    return out


def teste(l, n):
    """(linha Jogada de Salvamento, frase) do que o arquivo faz; (Nenhuma, "") sem teste"""
    fx = [e for e in t.efeitos(l, n, 20) if e["op"] not in t.f.ENFEITE and e["op"] != "arma"]
    com = [e for e in fx if e["sv"]]
    if not com:
        return "Nenhuma", ""
    m = t.g.medir(l.ler, "saga", n, 20)
    golpe = [e for e in fx if e["op"] == 12 and e["p2"] & 0xFFFF == 0]
    meia = m["metade"] or any(e["sv"] for e in golpe) and any(not e["sv"] for e in golpe)
    tipos = sorted({b for e in com for b in t.g.RESISTE["saga"] if e["sv"] & b})
    grupos = collections.OrderedDict()
    for e in com:
        for b in tipos:
            if e["sv"] & b:
                grupos.setdefault(NOME[t.g.RESISTE["saga"][b]], set()).add(e["sb"])
    frases = []
    for k, sb in grupos.items():
        aj = "".join(f", com {'bônus' if x > 0 else 'penalidade'} de {abs(x)}" for x in sorted(sb) if x and abs(x) < 20)
        frases.append(f"salvamento contra {k}{aj + ',' if aj else ''}")
    todo = all(e["sv"] for e in fx if e["alvo"] != 1)
    so_dano = meia and all(e["op"] == 12 for e in com)
    fim = "reduz o dano à metade" if so_dano else "evita o efeito" if todo and not meia else "evita parte do efeito"
    frase = "Uma jogada de " + " ou de ".join(frases) + f" {fim}."
    if len(grupos) == 1 and len(next(iter(grupos.values()))) == 1 and (so_dano or todo and not meia):
        k, sb = next((k, next(iter(v))) for k, v in grupos.items())
        return f"{k}{f' com {sb:+d}' if sb and abs(sb) < 20 else ''} {'reduz à metade' if so_dano else 'anula'}", frase
    return "Especial", frase


ROTULO = {"duração": "Duração", "teste": "Jogada de Salvamento", "ajuste do teste": "Jogada de Salvamento"}


def linha(texto, rotulo):
    m = re.search(rf"^[ \t]*{rotulo}[ \t]*:.*$", texto, re.M)
    return m[0].rstrip() if m else None


def remendo(l, ids, n, campos, texto):
    """[(de, para)], frase a juntar"""
    troca, junta = [], ""
    if "duração" in campos:
        troca.append((linha(texto, "Duração"), "Duração: " + prazo(prazos(l, ids, n))))
    if {"teste", "ajuste do teste"} & set(campos):
        novo, frase = teste(l, n)
        if (de := linha(texto, "Jogada de Salvamento")):
            troca.append((de, "Jogada de Salvamento: " + novo))
        nega = re.search(r"Não há [Jj]ogada de [Ss]alvamento[^.\n]*\.", texto)
        if nega and frase:
            troca.append((nega[0], frase))
        elif not de or novo == "Especial" and frase:
            junta = frase
    return [x for x in troca if x[0] and x[0] != x[1]], junta


def de_outro(nome, texto):
    """a descricao comeca com o nome de outro feitico: nao ha linha que salve, entra a montada do arquivo"""
    a = t.raso(texto.strip().split("\n")[0])
    return len(a) < 50 and "(" not in a and not set(re.findall(r"\w{4,}", a)) & set(re.findall(r"\w{4,}", t.raso(nome)))


def intervalo(texto):
    """a frase de quanto em quanto tempo a criatura usa o poder; no texto ja consertado ela esta no fim"""
    return next(x.strip() for x in reversed(texto.strip().splitlines()) if x.startswith("Esta criatura pode usar este poder"))


def chamada(l, x):
    """a criatura que esta linha de efeito invoca: 67 direto, ou 177 com um .eff de 67"""
    op, r = struct.unpack_from("<H", x)[0], x[20:28].split(b"\0")[0].decode("latin1")
    if op == 177 and len(e := l.ler(r, "eff")) > 0x38 and struct.unpack_from("<I", e, 0x10)[0] == 67:
        return e[0x30:0x38].split(b"\0")[0].decode("latin1").lower()
    return r.lower() if op == 67 else None


def quantas(l, b):
    """{quantas criaturas de mesmo nome podem vir de uma vez}, acima de uma. Cada linha repetida e uma a mais (01/01/2027); linhas com filtro diferente (alinhamento, lado de quem lanca) se excluem"""
    nome = lambda r: l.txt(struct.unpack_from("<i", c, 8)[0]) if len(c := l.ler(r, "cre")) > 12 else r  # noqa: E731
    out, (o, q), e0 = set(), struct.unpack_from("<IH", b, 0x64), struct.unpack_from("<I", b, 0x6A)[0]
    for h in range(q):
        k, i = struct.unpack_from("<HH", b, o + 40 * h + 0x1E)
        v = [(nome(r), x[4:12] if x[0] == 177 else b"", x[19], x[18]) for j in range(i, i + k) if (r := chamada(l, x := b[e0 + 48 * j:e0 + 48 * j + 48]))]
        for p in sorted({z[2] for z in v}):  # a conta so muda onde uma faixa de chance comeca
            out |= set(collections.Counter(z[:2] for z in v if z[2] <= p <= z[3]).values())
    return out - {1}


NUM = r"(\d+|" + "|".join(sorted((k for k, x in t.PALAVRA.items() if k not in ("metade", "dobro", "dobra", "dobrado", "triplo")), key=len, reverse=True)) + ")"
TEMPO = r"(?!rodada|turno|hora|dia|segundo|ponto|vez|nive|dv|dado|metro|de )"


def diz_quantas(texto):
    """os numeros de criaturas que as frases de invocar dizem: "4 Aranhas", "1d4 ratos", "de dois a cinco animais", "um servo a mais" """
    out = set()
    n = lambda x: int(x) if x.isdigit() else t.PALAVRA[x]  # noqa: E731
    for f in re.split(r"[.\n]", t.raso(texto)):
        if re.search(r"invo[cq]|convoc|conjur|cham[ae]|\bcria |anim|surg|aparec|servo|compel|vem ", f):
            out |= {n(x) for x in re.findall(rf"\b{NUM} {TEMPO}[a-z]", f)}
            out |= {k for a, b in re.findall(r"(\d+)d(\d+) [a-z]", f) for k in range(int(a), int(a) * int(b) + 1)}
            out |= {k for a, b in re.findall(rf"\bde {NUM} a {NUM} [a-z]", f) for k in range(n(a), n(b) + 1)}
            out |= {2} if "servo a mais" in f or "vem mais um" in f else set()
    return out


def aplicar(texto, troca, junta):
    for de, para in troca:
        if de not in texto:
            raise ValueError(f"sem o trecho: {de}")
        texto = texto.replace(de, para)
    return texto.rstrip() + "\n\n" + junta if junta else texto


def pronto(montado, troca, junta, no_jogo):
    """o texto montado com a troca; se um componente de cima ja refez o arquivo (o 2820 no iwin968) e o trecho sumiu do montado, vale o do jogo, que tem de trazer o que a troca pos"""
    try:
        return aplicar(montado, troca, junta)
    except ValueError:
        if all(para in no_jogo for _, para in troca) and junta in no_jogo:
            return no_jogo
        raise


def decidir(jogo):
    """({feitico: {nome, campos, troca, junta, texto inteiro}}, [casos com motivo], [o que ficou sem saida])"""
    fora = collections.Counter()
    linhas, total = t.levantar(jogo, None, fora)
    base = [c for c in json.loads(t.MOTIVOS.read_text("utf-8")) if c.get("em") != "2800"]  # "em": quem conserta somos nos
    dec = json.loads(DECIDE.read_text("utf-8")) if DECIDE.exists() else {"motivo": {}, "troca": {}}
    l = t.f.carregar(jogo)[0]
    ids = t.f.projeteis(l)
    porf, casos = collections.defaultdict(dict), []
    for k, c in t.com_destino(linhas, base):
        for n in k[4] if not c else ():
            pq = dec["motivo"].get(n + "|" + k[0]) or dec["motivo"].get(n)
            if pq:
                casos.append({"campo": k[0], "nome": k[1], "feiticos": [n], "texto": k[2], "arquivo": k[3], "destino": "motivo", "por": pq})
            else:
                porf[n][k[0]] = (k[1], k[2], k[3])
    de_cima = {n for n, sinal in DO_2830.items() if l.ler(sinal, "spl")}  # com o 2830 por cima, arquivo e texto destes sao dele: quem confere e o feiticos_originais.py e o furia_animal.py
    porf = {n: cs for n, cs in porf.items() if n not in de_cima}
    J, N, out, ruim = None, None, {}, []
    for n, cs in sorted(porf.items()):
        texto = t.g.descricao(l, n)
        x = dec["troca"].get(n)
        troca, junta = ([tuple(y) for y in x.get("troca", [])], x.get("junta", "")) if x else ([], "")
        auto = remendo(l, ids, n, [c for c in cs if not x or not any(linha(de, ROTULO.get(c, "-")) for de, _ in troca)] if not x or not x.get("so") else [], texto)
        troca, junta = troca + auto[0], junta or auto[1]
        inteiro = None
        try:
            novo = aplicar(texto, troca, junta)
            resta = {k: v for k, v in (t.comparar(l, ids, n, novo) or {}).items() if k in t.DE_TODOS}
        except ValueError as e:
            resta = {"troca": str(e)}
        nome = next(iter(cs.values()))[0]
        if not x and (resta or not n.startswith("uv") and de_outro(nome, texto)) or n in dec.get("inteiro", {}):
            if J is None:
                J, N = pt.ler(jogo), json.loads(pt.NOMES.read_text("utf-8"))
            try:
                montado = pt.descrever(J, n, N)
                d = y if (y := dec.get("inteiro", {}).get(n)) and y != 1 else {}
                montado = aplicar(montado, d.get("troca", []), d.get("junta", ""))
                sobra = {k: v for k, v in (t.comparar(l, ids, n, montado) or {}).items() if k in t.DE_TODOS}
                if not sobra or resta:
                    inteiro, troca, junta, resta = montado, [], "", sobra
            except KeyError as e:
                if resta:
                    resta["montar"] = str(e)
        resta = {k: v for k, v in resta.items() if n + "|" + k not in dec["motivo"]}
        if resta:
            ruim.append((n, next(iter(cs.values()))[0], cs, resta))
        out[n] = dict(nome=next(iter(cs.values()))[0], campos={k: v[1:] for k, v in cs.items()}, troca=troca, junta=junta, inteiro=inteiro, antes=texto)
    prontos = {n: x for n, x in dec.get("escrito", {}).items() if n not in de_cima}
    for n, y in dec.get("montado", {}).items():
        J, N = (J, N) if J else (pt.ler(jogo), json.loads(pt.NOMES.read_text("utf-8")))
        y = {"intervalo": 1} if y == "intervalo" else {} if y == 1 else y
        y = {**y, "junta": intervalo(t.g.descricao(l, n))} if y.get("intervalo") else y
        prontos[n] = pronto(pt.descrever(J, n, N), [tuple(z) for z in y.get("troca", [])], y.get("junta", ""), t.g.descricao(l, n))
    for n, novo in prontos.items():  # o texto feito a mao, ou o montado, vale no lugar de tudo, e passa tambem pela conta de dano, bonus e estado
        antes, nome = t.g.descricao(l, n), l.txt(struct.unpack_from("<i", l.ler(n, "spl"), 8)[0])
        ruim = [x for x in ruim if x[0] != n]
        motivos = {c["campo"] for c in base if c["destino"] == "motivo" and n in c["feiticos"]}
        resta = {k: v for k, v in (t.comparar(l, ids, n, novo) or {}).items() if k in t.DE_TODOS + t.LUTA and k not in motivos and n + "|" + k not in dec["motivo"]}
        if resta:
            ruim.append((n, nome, {}, resta))
        out.pop(n, None)
        if antes.strip() != novo.strip():
            out[n] = dict(nome=nome, campos={"escrito": (" ".join(antes.split()), "ver o arquivo: progressão por nível")}, troca=[], junta="", inteiro=novo, antes=antes)
    for n in l.nomes("spl"):  # todo texto com invocacao, apareca em tela ou nao
        b = l.ler(n, "spl")
        if len(b) > 0x72 and (vem := quantas(l, b)) and len(antes := t.g.descricao(l, n)) > 20 and n + "|quantidade" not in dec["motivo"]:
            x = out.get(n)
            agora = antes if not x else x["inteiro"] or aplicar(antes, x["troca"], x["junta"])
            if (falta := vem - diz_quantas(agora)):
                ruim.append((n, l.txt(struct.unpack_from("<i", b, 8)[0]), {}, {"quantidade": ("não diz", f"vêm {sorted(falta)}")}))
    return out, casos, ruim, total, fora


def luta(jogo):
    """[(campo, feitico, nome, texto, arquivo)] das linhas de luta sem destino. Vale o texto que o jogo tem; se o conserto ainda nao entrou, o que ele vai por"""
    dec, novo = json.loads(DECIDE.read_text("utf-8")), {}
    for x in re.finditer(r"COPY_EXISTING ~([^~]+)\.spl~ ~override~\n.*?\n    TEXT_SPRINT uv_novo ~(.*?)~\n", TPH.read_text("utf-8"), re.S):
        novo[x[1]] = x[2]
    casos = json.loads(t.MOTIVOS.read_text("utf-8")) + [c for c in json.loads(TRIAGEM.read_text("utf-8")) if c["grupo"] == "motivo"]
    l, out = t.f.carregar(jogo)[0], []
    ids = t.f.projeteis(l)
    for (campo, nome, diz, faz, ns, _), _c in [x for x in t.com_destino(t.levantar(jogo, None, collections.Counter(), t.LUTA)[0], casos) if not x[1]]:
        for n in ns:
            tx = novo.get(n, "%uv_antes%")
            if n in dec["motivo"] or n + "|" + campo in dec["motivo"] or tx != "%uv_antes%" and campo not in (t.comparar(l, ids, n, tx) or {}):
                continue
            out.append((campo, n, nome, diz, faz))
    return out


CABECA = """// consertos_textos.tph - P154 (telemetria, 31/12/2026): a duracao, o salvamento e o ajuste que o texto de cada feitico diz sao os que o arquivo faz. GERADO por consertos_textos.py --gerar; nao editar a mao
// So o texto muda, e cada feitico ganha um numero proprio: muitos dividiam a descricao da magia-mae, que esta certa. Nenhum efeito e tocado (criterio nosso: arquivo que muda a luta so com o sim do Rafael).
// O motivo do que fica esta em docs/textos-de-todos.json. Confere: consertos_textos.py JOGO sai 0. Rodar duas vezes da no mesmo.
DEFINE_PATCH_FUNCTION uv_texto_troca STR_VAR txt = ~~ de = ~~ para = ~~ RET txt BEGIN
  uv_dentro = 0 - 1  // o trecho novo que contem o velho nao entra duas vezes
  uv_feito = 0 - 1
  INNER_PATCH ~%para%~ BEGIN uv_dentro = INDEX_BUFFER (CASE_SENSITIVE EXACT_MATCH ~%de%~) END
  INNER_PATCH ~%txt%~ BEGIN uv_feito = INDEX_BUFFER (CASE_SENSITIVE EXACT_MATCH ~%para%~) END
  PATCH_IF uv_dentro < 0 || uv_feito < 0 BEGIN
    INNER_PATCH_SAVE txt ~%txt%~ BEGIN
      REPLACE_TEXTUALLY CASE_SENSITIVE EXACT_MATCH ~%de%~ ~%para%~
    END
  END
END
DEFINE_PATCH_FUNCTION uv_texto_junta STR_VAR txt = ~~ mais = ~~ RET txt BEGIN
  uv_tem = 0 - 1
  INNER_PATCH ~%txt%~ BEGIN uv_tem = INDEX_BUFFER (CASE_SENSITIVE EXACT_MATCH ~%mais%~) END
  PATCH_IF uv_tem < 0 BEGIN
    INNER_PATCH_SAVE txt ~%txt%~ BEGIN REPLACE_TEXTUALLY ~[ %TAB%%WNL%%LNL%%MNL%]+$~ ~~ END
    SPRINT txt ~%txt%%LNL%%LNL%%mais%~
  END
END

"""


def tph(out):
    """o remendo: troca de trecho e frase a mais, ou a descricao inteira montada do arquivo"""
    b = [CABECA]
    for n, x in sorted(out.items()):
        b.append(f"ACTION_IF FILE_EXISTS_IN_GAME ~{n}.spl~ BEGIN  // {x['nome']}: {', '.join(x['campos'])}\n  COPY_EXISTING ~{n}.spl~ ~override~\n    READ_STRREF 0x50 uv_antes")
        if x["inteiro"]:
            b.append(f"    TEXT_SPRINT uv_novo ~{x['inteiro']}~")
        else:
            b.append("    TEXT_SPRINT uv_novo ~%uv_antes%~")
            b += [f"    LPF uv_texto_troca STR_VAR txt = EVAL ~%uv_novo%~ de = ~{de}~ para = ~{para}~ RET uv_novo = txt END" for de, para in x["troca"]]
            b += [f"    LPF uv_texto_junta STR_VAR txt = EVAL ~%uv_novo%~ mais = ~{x['junta']}~ RET uv_novo = txt END"] if x["junta"] else []
        b.append("    PATCH_IF NOT (~%uv_novo%~ STRING_EQUAL ~%uv_antes%~) BEGIN SAY_EVALUATED 0x50 ~%uv_novo%~ END\n  BUT_ONLY\nEND")
    return "\n".join(b) + "\n"


def main(argv):
    jogo, gera = Path(argv[0]), "--gerar" in argv
    if "--luta" in argv:
        soltas = luta(jogo)
        print(*(" | ".join(x) for x in soltas), f"{len(soltas)} linha(s) de luta sem destino", sep="\n")
        return bool(soltas)
    out, casos, ruim, total, fora = decidir(jogo)
    for n, nome, cs, resta in ruim:
        print(f"SEM SAIDA {n} {nome}: {resta}")
    if gera and not ruim:
        for n, x in out.items():
            casos += [{"campo": k, "nome": x["nome"], "feiticos": [n], "texto": a, "arquivo": b, "destino": "texto",
                       "por": "O arquivo manda; a descrição inteira passa a ser a montada do arquivo." if x["inteiro"] else "O arquivo manda; o texto passa a dizer o que ele faz.",
                       **({} if x["inteiro"] else {"troca": x["troca"], "junta": x["junta"]})} for k, (a, b) in x["campos"].items()]
        CASOS.write_text(json.dumps(sorted(casos, key=lambda c: (c["feiticos"], c["campo"])), ensure_ascii=False, indent=1) + "\n", "utf-8")
        TPH.write_text(tph(out), "utf-8")
    print(f"{total} textos que alguem le ({', '.join(f'{k}: {v}' for k, v in fora.items())}); {len(out)} a corrigir, {len({n for c in casos if c['destino'] == 'motivo' for n in c['feiticos']})} com motivo, {len(ruim)} sem saida")
    if not gera:
        for n, x in out.items():
            print(n, x["nome"], "; ".join(f"{k}: {a} / {b}" for k, (a, b) in x["campos"].items()))
    return bool(ruim) or not gera and bool(out)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
