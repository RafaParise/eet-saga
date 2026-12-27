#!/usr/bin/env python3
"""itens_certos.py - P138 da EET: o texto do item passa a dizer o número que o arquivo faz. Gera o itens_certos.tph e prova no WeiDU, em miniatura.

O arquivo não muda ("dados originais, sem reequilibrar"): só a descrição. Cada item ganha texto PRÓPRIO, porque vários dividem o mesmo com números diferentes.
Uso: python3 itens_certos.py --gerar [--jogo J]     lê o jogo e escreve itens_certos.json (a triagem inteira) e itens_certos.tph
     python3 itens_certos.py --somar --jogo J        o mesmo num jogo que JÁ tem o 1020: só acrescenta item novo aos casos
     python3 itens_certos.py --provar [--jogo J]    instala, confere item a item, repete e desinstala (só lê o jogo)
Saída 0 = certo; 1 = algo diferente; 2 = uso errado."""
import argparse
import collections
import json
import re
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas")]
import auditar_itens_texto as t  # noqa: E402

JSON, TPH = AQUI / "itens_certos.json", AQUI / "itens_certos.tph"
# item: motivo de o texto ficar como está, conferido no arquivo
DE_PROPOSITO = {
    "SLNG07": "o +2 do texto é o bônus da funda; o arquivo guarda o projétil próprio, 1d4+2, que o texto também diz",
    "WASLING": "o +2 do texto é o bônus da funda; o arquivo guarda o projétil próprio, 1d4+2, que o texto também diz",
   "SW1H19": "a espada fere quem a usa e cura o alvo: dano 0 no golpe e o 1d8+1 no efeito 12 (Itens Restaurados do UB)",
                **dict.fromkeys(("JHOSWD2", "JHOSWD3"), "DECIDIR: o texto promete +1, e +5 só perto do Lago Dinneshere; o arquivo dá +5 sempre, como no IWD1 original. É a frase que tem de mudar, não o número"),
                "GODBOW": "só o diálogo de depuração de Dragonspear a entrega"}
DE_CRIATURA = "arma ou peca de criatura"  # como a triagem escreve o motivo
ANTES = {"Peso": r"Peso:\s*", "Velocidade": r"Fator de Velocidade:\s*", "Acerto": r"(?:PACA0|THAC0|TAC0):\s*(?:b[ôo]nus\s*(?:de\s*)?)?"}


def n8(b):
    return b.split(b"\0")[0].decode("latin-1").upper()


def tesouro(l):
    """{linha do RNDTRES: {todo item que ela pode dar}}, também pela linha que a linha chama. 26/12: sem isto, sete itens que caem de baú passaram por inalcançáveis."""
    if "rndtres" not in {x.lower() for x in l.nomes("2da")}:
        return {}
    linhas = {x[0]: {y.split("*")[0] for y in x[1:]} - {""} for x in map(str.split, l.ler("rndtres", "2da").decode("latin-1").upper().splitlines()[3:]) if x}

    def abre(n, vistas):
        r = set()
        for x in linhas[n]:
            r |= {x} if x not in linhas else abre(x, vistas | {x}) if x not in vistas else set()
        return r
    return {n: abre(n, {n}) for n in linhas}


def somar(velho, casos):
    """O que já estava acertado fica; entra só item novo, e o motivo antigo dele sai."""
    tem = {c["item"] for c in velho["casos"]}
    novos = [c for c in casos if c["item"] not in tem]
    trocado = {(c["item"], t[0]) for c in novos for t in c["trocas"]}
    return {"casos": velho["casos"] + novos, "fora": [f for f in velho["fora"] if (f["item"], f["campo"]) not in trocado]}


def fabricas(l, alvo):
    """{(quem, tipo): {itens do alvo que essa magia ou esse item cria}}: efeitos 111 (arma mágica), 122 e 255 (cria item)"""
    r = collections.defaultdict(set)
    for tipo in ("spl", "itm"):
        for s in l.nomes(tipo):
            d = l.ler(s, tipo) or b""
            if len(d) < 0x72:
                continue
            for e in range(struct.unpack_from("<I", d, 0x6A)[0], len(d) - 0x2F, 0x30):
                if struct.unpack_from("<H", d, e)[0] in (111, 122, 255) and (i := n8(d[e + 0x14:e + 0x1C])) in alvo and (tipo == "spl" or i != s.upper()):
                    r[s.upper(), tipo].add(i)
    return r


def alcance(l, alvo, pasta=None):
    """{item: [de onde o jogador o tira]}: loja, baú, criatura que o larga, tesouro sorteado, fala ou roteiro que o entrega, item ou poder dado que o fabrica.
    27/12: sem o último, as flechas que o Jan aprende a fazer e a arma da estatueta Shakti passaram por inalcançáveis."""
    onde, sorteia, faz, pedidos = collections.defaultdict(set), tesouro(l), fabricas(l, alvo), alvo
    alvo = alvo | {n for n, tipo in faz if tipo == "itm"}
    for tipo, on, oo, tam, nome in (("sto", (0x38, "<I"), (0x34, "<I"), 0x1C, "loja"), ("are", (0x76, "<H"), (0x78, "<I"), 0x14, "bau"), ("cre", (0x2C0, "<I"), (0x2BC, "<I"), 20, "criatura")):
        for s in l.nomes(tipo):
            d = l.ler(s, tipo)
            if tipo == "cre" and d[:8] != b"CRE V1.0":
                continue
            n, o = struct.unpack_from(on[1], d, on[0])[0], struct.unpack_from(oo[1], d, oo[0])[0]
            for k in range(n):
                b = d[o + tam * k:o + tam * (k + 1)]
                if tipo == "cre" and b[16] & 8:  # bit 3: a criatura não o larga
                    continue
                if n8(b[:8]) in alvo:
                    onde[n8(b[:8])].add(f"{nome} {s}")
                for i in sorteia.get(n8(b[:8]), set()) & alvo:
                    onde[i].add(f"tesouro {n8(b[:8])} em {nome} {s}")
    pede = re.compile(r'(?:GiveItemCreate|CreateItem|GiveItem|CreateItemNumGlobal)\("([^"]+)"', re.I)
    poder = re.compile(r'AddSpecialAbility\("([^"]+)"', re.I)
    for p in Path(pasta).rglob("*") if pasta else ():
        if p.suffix.lower() in (".d", ".baf") and p.stem.upper() != "BDDEBUG":
            texto = p.read_text(errors="replace")
            for i in {x.upper() for x in pede.findall(texto)} & alvo:
                onde[i].add(f"entrega {p.stem.upper()}")
            for x in {x.upper() for x in poder.findall(texto)}:
                for i in faz.get((x, "spl"), ()):
                    onde[i].add(f"poder {x} dado por {p.stem.upper()}")
    for (n, tipo), itens in faz.items():
        if tipo == "itm" and n in onde:
            for i in itens:
                onde[i].add(f"feito por {n}")
    return {i: sorted(v) for i, v in onde.items() if i in pedidos}


def linha_nova(linha, campo, certo):
    """A mesma linha com o número certo; None se ela não é a do campo. O jeito de escrever não muda."""
    if campo == "Dano":
        m = re.match(r"(\s*[-–•]?\s*Dano:\s*)\d+\s*d\s*\d+(\s*)([+-]?)(\s*)(\d*)", linha, re.I)
        if not m:
            return None
        n, d, b = certo
        soma = f"{m[2] if m[3] else ''}{'+' if b > 0 else '-'}{m[4] if m[3] else ''}{abs(b)}" if b else ""
        dado = f"{n}d{d}" if n else ""
        resto = linha[m.end():] if m[3] else m[2] + linha[m.end():]
        return m[1] + (dado + soma if dado else soma.strip() or "0") + resto
    if campo in t.ATR:
        novo = re.sub(rf"^(\s*[-–•]?\s*)\d+(\s+(?:de\s+)?{campo}\s*)$", rf"\g<1>{certo}\2", linha)
        if novo == linha:
            novo = re.sub(rf"^(\s*[-–•]?\s*(?:Requer:?\s*)?{campo}:?\s*)\d+(\s*)$", rf"\g<1>{certo}\2", linha)
        return novo if novo != linha else None
    m = re.match(rf"(\s*[-–•]?\s*{ANTES[campo]}[+-]?)\d+", linha, re.I)
    return m[1] + str(certo) + linha[m.end():] if m else None


def acertar(texto, trocas):
    """(texto novo, [(linha velha, linha nova)]): só a PRIMEIRA linha de cada campo, a mesma que a conferência lê."""
    linhas, feitas = texto.replace("\r", "").split("\n"), []
    for campo, certo in trocas:
        for i, x in enumerate(linhas):
            novo = linha_nova(x, campo, certo)
            if novo is not None:
                feitas.append((x, novo))
                linhas[i] = novo
                break
        else:
            raise ValueError(f"{campo}: nenhuma linha")
    return "\n".join(linhas), feitas


def _til(s):
    if "~" in s or "%" in s:
        raise ValueError(f"til ou por cento na linha: {s}")
    return s


def _regex(s):
    return re.sub(r"([\\.*+?\[\]^$])", r"\\\1", _til(s))


def gerar(casos):
    r = ["// itens_certos.tph - P138: a descrição do item diz o número que o arquivo faz. GERADO por itens_certos.py; não editar à mão.",
         "// Depois de todo mod de itens. Só o texto muda, e cada item ganha texto próprio. Linha que não estiver como aqui fica como está, com aviso.", ""]
    for c in casos:
        r += [f"ACTION_IF FILE_EXISTS_IN_GAME ~{c['item'].lower()}.itm~ BEGIN", f"  COPY_EXISTING ~{c['item'].lower()}.itm~ ~override~",
              "    READ_STRREF 0x54 uv_txt", "    SPRINT uv_antes ~%uv_txt%~", "    INNER_PATCH_SAVE uv_txt ~%uv_txt%~ BEGIN"]
        for velha, nova in c["linhas"]:
            r.append(f"      REPLACE_TEXTUALLY CASE_SENSITIVE ~^{_regex(velha)}\\([%WNL%]\\|$\\)~ ~{_til(nova)}\\1~ (0)".replace(" (0)", ""))
        r += ["    END", "    PATCH_IF ~%uv_txt%~ STRING_COMPARE ~%uv_antes%~ BEGIN SAY_EVALUATED 0x54 ~%uv_txt%~ END",
              f"    ELSE BEGIN PATCH_WARN ~itens_certos: {c['item']} sem a linha esperada; ficou como estava~ END", "  BUT_ONLY", "END"]
    return "\n".join(r).replace("[%WNL%]\\|$", "$") + "\n"


def triar(jogo, pasta):
    import triar_itens
    with tempfile.TemporaryDirectory() as d:
        s = Path(d) / "t.json"
        subprocess.run([sys.executable, str(Path(triar_itens.__file__)), str(jogo), str(s)], check=True, capture_output=True)
        bruto = json.loads(s.read_text(encoding="utf-8"))
    return bruto if isinstance(bruto, list) else next(iter(bruto.values()))


def levantar(jogo, pasta):
    from lojas_itens import Leitor
    l, bruto = Leitor(jogo), triar(jogo, pasta)
    campos = collections.defaultdict(set)  # campo que a triagem já absolveu (dano que vem de efeito...) não volta aqui
    presa = {x["item"].upper() for x in bruto if x["motivo"].startswith(DE_CRIATURA)}  # "ninguem le o texto" so vale se nenhum item ou poder do jogador a fabrica
    onde = alcance(l, {x["item"].upper() for x in bruto if x["errado"] == "duvida"} | presa, pasta)
    feita = {i for i in presa if any(o.startswith(("feito por ", "poder ")) for o in onde.get(i, ()))}
    lida = lambda x: x["errado"] == "duvida" or x["item"].upper() in feita and x["motivo"].startswith(DE_CRIATURA)  # noqa: E731
    for x in bruto:
        if lida(x):
            campos[x["item"].upper()].add(x["campo"])
    duvida = set(campos)
    tlk, casos, fora = ler_tlk(jogo / "lang/pt_BR/dialog.tlk"), [], [dict(item=x["item"], campo=x["campo"], motivo=x["motivo"]) for x in bruto if not lida(x)]
    for i in sorted(duvida):
        d = l.ler(i.lower(), "itm")
        motivo = DE_PROPOSITO.get(i) or (None if onde.get(i) else "o jogador não alcança: nenhuma loja, baú, criatura que o largue, fala ou roteiro o entrega")
        arquivo, texto = t.dado(d), tlk[struct.unpack_from("<i", d, 0x54)[0]]
        diz = t.texto(texto)
        trocas = [(c, list(arquivo[c]) if c == "Dano" else arquivo[c]) for c in diz if c in campos[i] and diz[c] != arquivo[c]]
        dupla = [c for c, _ in trocas if sum(linha_nova(x, c, v) is not None for v in [[97, 97, 97] if c == "Dano" else 97] for x in texto.replace("\r", "").split("\n")) > 1]
        if dupla and not motivo:  # arma de perto e de arremesso: uma linha para cada uso, e a conferência lê uma só
            fora += [dict(item=i, campo=c, motivo="o texto tem uma linha para cada uso da arma (na mão e arremessada); ver à mão") for c in dupla]
            trocas = [(c, v) for c, v in trocas if c not in dupla]
            if not trocas:
                continue
        if motivo:
            fora += [dict(item=i, campo=c, motivo=motivo) for c, _ in trocas]
            continue
        _, linhas = acertar(texto, trocas)
        casos.append(dict(item=i, onde=onde[i][:4], trocas=[[c, diz[c], v] for c, v in trocas], linhas=linhas))
    return casos, fora


def ler_tlk(p):
    b = Path(p).read_bytes()
    n, o = struct.unpack_from("<II", b, 10)
    r = []
    for i in range(n):
        a, k = struct.unpack_from("<II", b, 18 + 26 * i + 18)
        r.append(b[o + a:o + a + k].decode("utf-8", "replace"))
    return r


def separar(l, tlk, casos):
    """(a provar, ja certos neste jogo, fora dele): jogo com o 1020 instalado ja diz o numero certo em quase todos"""
    r = [], [], []
    for c in casos:
        d = l.ler(c["item"].lower(), "itm")
        texto = tlk[struct.unpack_from("<i", d, 0x54)[0]].replace("\r", "") if d else ""
        # já bate = o 1020 passou, ou um mod posterior trocou o item inteiro (Z0AX2H01, 27/12)
        bate = d and all(t.texto(texto).get(x) == t.dado(d)[x] for x, _d, _v in c["trocas"])
        r[2 if not d else 0 if not bate and all(v in texto.split("\n") for v, _ in c["linhas"]) else 1].append(c)
    return r


def provar(jogo, casos):
    from lojas_itens import Leitor
    l, erros = Leitor(jogo), []
    tlk = ler_tlk(jogo / "lang/pt_BR/dialog.tlk")
    casos, certos, sem = separar(l, tlk, casos)
    for c in certos:
        d = l.ler(c["item"].lower(), "itm")
        e, a = t.texto(tlk[struct.unpack_from("<i", d, 0x54)[0]]), t.dado(d)
        if ruins := [x for x, _d, _v in c["trocas"] if e.get(x) != a[x]]:
            erros.append(f"{c['item']}: nem a linha velha nem o numero certo em {ruins}")
    print(f"neste jogo: {len(casos)} a provar, {len(certos)} ja com o texto certo, {len(sem)} que ele nao tem {[c['item'] for c in sem]}")
    with tempfile.TemporaryDirectory(prefix="itens-certos-") as tmp:
        m = Path(tmp)
        (m / "override").mkdir()
        for x in ("chitin.key", "data"):
            (m / x).symlink_to((jogo / x).resolve())
        for x in ("dialog.tlk", "lang/pt_BR/dialog.tlk", "lang/pt_BR/dialogf.tlk", "engine.lua", "weidu.conf"):
            (m / x).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(jogo / x, m / x)
        (m / "lang/en_US").mkdir()  # com uma pasta de idioma só, o WeiDU não acha nem ela
        shutil.copyfile(jogo / "dialog.tlk", m / "lang/en_US/dialog.tlk")
        antes = {c["item"].lower(): l.ler(c["item"].lower(), "itm") for c in casos}
        for n, b in antes.items():
            (m / "override" / f"{n}.itm").write_bytes(b)
        (m / "certos").mkdir()
        (m / "certos/itens_certos.tph").write_text(gerar(casos), encoding="utf-8")
        (m / "certos/certos.tp2").write_text("BACKUP ~certos/backup~\nAUTHOR ~univo~\nBEGIN ~itens certos~\nINCLUDE ~certos/itens_certos.tph~\n", encoding="utf-8")

        def weidu(modo):
            r = subprocess.run([str(jogo / "weidu"), "certos/certos.tp2", "--game", ".", "--noautoupdate", "--no-exit-pause", "--skip-at-view", "--use-lang", "pt_BR", "--language", "0", modo, "0"],
                               cwd=m, capture_output=True, text=True, errors="replace", timeout=120, stdin=subprocess.DEVNULL)
            avisos = [x for x in r.stdout.splitlines() if "itens_certos:" in x]
            if ("SUCCESSFULLY REMOVED" if "un" in modo else "SUCCESSFULLY INSTALLED") not in r.stdout:
                avisos.append("FALHOU: " + r.stdout[-1500:])
            return avisos

        def le():
            return {p.stem.lower(): p.read_bytes() for p in (m / "override").iterdir()}, ler_tlk(m / "lang/pt_BR/dialog.tlk")
        velho = le()
        erros += weidu("--force-install")
        novo = le()
        ref = lambda b: struct.unpack_from("<i", b, 0x54)[0]  # noqa: E731
        for c in casos:
            n = c["item"].lower()
            b = novo[0][n]
            quero, _ = acertar(velho[1][ref(antes[n])], [(x, v) for x, _d, v in c["trocas"]])
            if novo[1][ref(b)].replace("\r", "") != quero:
                erros.append(f"{n}: o texto não ficou como devia")
            if b[:0x54] + b[0x58:] != antes[n][:0x54] + antes[n][0x58:]:
                erros.append(f"{n}: mudou mais do que o número do texto")
            d, e = t.dado(b), t.texto(novo[1][ref(b)])
            if ruins := [x for x, _d, _v in c["trocas"] if e.get(x) != d[x]]:
                erros.append(f"{n}: ainda diferem {ruins}")
        if novo[1][:len(velho[1])] != velho[1]:
            erros.append("um texto antigo mudou")
        erros += weidu("--force-install")
        if le()[0].keys() != novo[0].keys():
            erros.append("repetir mudou os arquivos")
        erros += weidu("--force-uninstall")
        if le()[0] != velho[0]:
            erros.append("desinstalar não devolveu os itens")
    print(f"{len(casos)} itens, {sum(len(c['trocas']) for c in casos)} números, {len(erros)} erros", *erros[:12], sep="\n")
    return int(bool(erros))


def main(argv=None):
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument("--gerar", action="store_true")
    ap.add_argument("--somar", action="store_true")
    ap.add_argument("--provar", action="store_true")
    ap.add_argument("--jogo", type=Path, default=Path.home() / "Jogos/_prova-iwd2ui")
    ap.add_argument("--descompilada", type=Path, default=Path.home() / ".cache/eet-faixa-c/desc")
    a = ap.parse_args(argv)
    if not (a.gerar or a.somar or a.provar):
        ap.error("diga --gerar, --somar ou --provar")
    if a.gerar or a.somar:
        if not a.descompilada.is_dir():
            ap.error(f"falta a pasta descompilada {a.descompilada}: sem ela, item entregue por fala pareceria inalcançável")
        casos, fora = levantar(a.jogo, a.descompilada)
        if a.somar:
            velho = json.loads(JSON.read_text(encoding="utf-8"))
            tudo = somar(velho, casos)
            print("novos:", [c["item"] for c in tudo["casos"][len(velho["casos"]):]])
            casos, fora = tudo["casos"], tudo["fora"]
        JSON.write_text(json.dumps({"casos": casos, "fora": fora}, ensure_ascii=False, indent=1), encoding="utf-8")
        TPH.write_text(gerar(casos), encoding="utf-8")
        print(f"{len(casos)} itens com texto a acertar; {len(fora)} números que ficam, com motivo: {dict(collections.Counter(x['motivo'][:60] for x in fora))}")
    return provar(a.jogo, json.loads(JSON.read_text(encoding="utf-8"))["casos"]) if a.provar else 0


if __name__ == "__main__":
    sys.exit(main())
