#!/usr/bin/env python3
"""gerar_itens_iwd2.py - P19 e P174 da EET, componente 2590: a historia dos itens do Icewind Dale 2 em portugues de gente (parise-linux, 30/12/2026)

O texto NAO mora no git (e do jogo comprado): vem de um trocas.json, [[numero, texto de antes, texto novo], ...], fora dele. Aqui so o programa.
Casa pela HISTORIA, nao pelo numero: as copias vendidas na saga ("Saiu do Norte em 13xx...") levam a mesma historia com outro numero, e esse numero muda a cada montagem.
De cada texto do jogo que comeca por uma historia da lista troca-se a historia e, no bloco de ESTATISTICAS, so as linhas corrigidas; o resto (numeros que outro componente mudou, a frase do Norte) fica letra por letra.
Gerar sempre sobre a copia que vai receber, na hora de instalar.
Uso: python3 gerar_itens_iwd2.py COPIA --saida PASTA [--trocas ARQ]     escreve itens_iwd2.tph e itens_iwd2.tra (a copia nao muda)
     python3 gerar_itens_iwd2.py COPIA --instalado [--trocas ARQ]       depois de instalar: sobrou historia velha? todas as novas estao la?
     python3 gerar_itens_iwd2.py COPIA --provar [--trocas ARQ]          instala, compara o jogo inteiro texto por texto, repete e desinstala numa miniatura (a copia nao muda)
--salvamentos (com qualquer um dos tres; DESLIGADO por padrao): "Fortitude", "Vontade" e "Reflexos", que este motor nao tem, viram o salvamento que o ARQUIVO do item usa
Saida 0 = certo; 1 = a conferencia reprovou; 2 = falta dado, ou nada a trocar
"""
import argparse
import difflib
import json
import re
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

TROCAS = Path.home() / "Projetos-locais/textos-iwd2/trocas.json"
CORRETOR = Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/traducao/correcoes_tlk.json"
BLOCO = re.compile(r"\n\s*(?=ESTAT[ÍI]STICAS|Dano:|PACA0:|Classe de Armadura:|Peso:)")
IDIOMA = ("lang/pt_BR/dialog.tlk", "lang/pt_BR/dialogf.tlk")


def ler_tlk(p):
    b = Path(p).read_bytes()
    n, o = struct.unpack_from("<II", b, 10)
    e = [struct.unpack_from("<II", b, 18 + 26 * i + 18) for i in range(n)]
    return [b[o + a:o + a + c].decode("utf-8", "replace") for a, c in e]


def partir(x):
    """(historia, o resto a partir da quebra que abre o bloco)"""
    m = BLOCO.search(x)
    return (x[:m.start()].strip(), x[m.start():]) if m else (x.strip(), "")


def linhas_trocadas(a, d):
    """{linha de antes: linha nova} de um bloco para o outro; linha a mais vai junto da anterior. Compara sem os espacos das pontas"""
    a, d = limpas(a), limpas(d)
    out = {}
    for op, i, j, k, m in difflib.SequenceMatcher(None, a, d, autojunk=False).get_opcodes():
        if op == "replace" and j - i == m - k:
            out.update(zip(a[i:j], d[k:m]))
        elif op == "insert" and k:
            out[a[i - 1]] = "\n".join([out.get(a[i - 1], a[i - 1]), *d[k:m]])
        elif op != "equal":
            raise ValueError(f"o bloco perdeu linha: {a[i:j]} -> {d[k:m]}")
    return out


def limpas(x):
    return [y.strip() for y in x.strip().split("\n")]


def regras(trocas):
    """{historia velha: (historia nova, [(linhas do bloco velho, {linha: linha})])}; ValueError se a regra nao devolve a propria lista"""
    r = {}
    for n, a, d in trocas:
        (ha, ba), (hd, bd) = partir(a), partir(d)
        if "~" in d or not ha or not hd:
            raise ValueError(f"{n}: til ou historia vazia")
        nova, blocos = r.setdefault(ha, (hd, []))
        if nova != hd:
            raise ValueError(f"{n}: a mesma historia com duas traducoes")
        blocos.append((limpas(ba), linhas_trocadas(ba, bd)))
    for n, a, d in trocas:
        if limpas(trocar(a, r)) != limpas(d):
            raise ValueError(f"{n}: a regra nao devolve o texto da lista")
    return r


def do_bloco(resto, blocos):
    """as trocas de linha do bloco mais parecido: dois itens com a mesma historia tem numeros diferentes, e a correcao de um nao vale para o outro"""
    x = limpas(resto)
    perto = lambda b: difflib.SequenceMatcher(None, b[0], x, autojunk=False).ratio()  # noqa: E731
    nota = max(map(perto, blocos))
    melhores = [b[1] for b in blocos if perto(b) == nota]
    return melhores[0] if all(m == melhores[0] for m in melhores) else {}


def trocar(x, r):
    """o texto novo, ou None se nao e desta lista"""
    h, resto = partir(x)
    if h not in r:
        return None
    nova, blocos = r[h]
    linhas = do_bloco(resto, blocos)

    def linha(y):
        s = y.strip()
        if s not in linhas:
            return y
        recuo = y[:len(y) - len(y.lstrip())]
        return "\n".join(recuo + z for z in linhas[s].split("\n")) + y[len(y.rstrip()):]
    return nova + "\n".join(map(linha, resto.split("\n")))


SALVA = {1: "Feitiço", 2: "Sopro", 4: "Morte", 8: "Vara", 16: "Petrificação/Transmutação"}  # a marca do efeito no arquivo; nomes como o jogo ja escreve
BONUS = {33: "Morte", 34: "Vara", 35: "Petrificação/Transmutação", 36: "Sopro", 37: "Feitiço"}
LINHA = re.compile(r"(Jogada de Salvamento) de (?:Fortitude|Vontade|Reflexos)\b")
RUPTURA = re.compile(r"(Ruptura: )(?:\d+% de chance\.? )?todo morto-vivo ou extraplanar atingido precisa passar numa (.*?) ou é destruído")
DE_QUE = [(re.compile(p, re.I), op) for p, op in ((r"peçonha|envenen", 25), (r"ferimento", 272), (r"atordoa", 45), (r"vampírica", 12), (r"ruptura", 13), (r"dreno", 216), (r"ensurdec", 80), (r"cegar", 74),
          (r"lento", 40), (r"medo", 24), (r"encantar", 5), (r"dissipa", 58), (r"dano de fogo", 12))]
LINHA_BONUS = ((re.compile(r"Bônus de Jogada de Salvamento: \+(\d+) em (?:Fortitude|Reflexos|Vontade)"), "Bônus de Jogada de Salvamento: +{} contra {}"),
               (re.compile(r"Força de Vontade: \+(\d+) de bônus"), "Bônus de Jogada de Salvamento: +{} contra {}"),
               (re.compile(r'-(\d+) Punição para a habilidade "Fortitude" quando a habilidade é utilizada\.'), "- Jogada de Salvamento contra {1}: -{0}"))


def efeitos(b, passo):
    """[(opcode, valor, salvamento, magia chamada, chance)] de um .itm (passo 0x38) ou .spl (0x28)"""
    ao, an, eo = struct.unpack_from("<IHI", b, 0x64)
    faixas = [struct.unpack_from("<HH", b, 0x6e)[::-1]] if passo == 0x38 else []
    faixas += [struct.unpack_from("<HH", b, ao + passo * i + 0x1e) for i in range(an)]
    return [(*struct.unpack_from("<H2xi", b, o), struct.unpack_from("<I", b, o + 0x24)[0], b[o + 0x14:o + 0x1c].split(b"\0")[0].decode("latin1").lower(), b[o + 0x12] - b[o + 0x13])
            for n, k in faixas for o in range(eo + 48 * k, eo + 48 * (k + n), 48)]


def medir(jogo):
    """{texto: [efeitos de cada item que o mostra]}; a magia que o golpe chama entra junto"""
    ov = {f.name.lower(): f for f in (Path(jogo) / "override").iterdir()}
    out = {}
    for n, f in ov.items():
        b = f.read_bytes() if n.endswith(".itm") else b""
        if b[:8] == b"ITM V1  ":
            e = efeitos(b, 0x38)
            for m, c in {(x[3] + ".spl", x[4]) for x in e if x[0] in (146, 148, 326) and x[3] + ".spl" in ov}:  # a chance de verdade e a de chamar a magia
                e = e + [(*x[:4], c) for x in efeitos(ov[m].read_bytes(), 0x28)]
            out.setdefault(struct.unpack_from("<I", b, 0x54)[0], []).append(e)
    return out


def lados(linha, itens):
    """os salvamentos que estes itens usam no efeito de que a linha fala"""
    ops = {op for p, op in DE_QUE if p.search(linha)}
    return {x[2] for e in itens for x in e if x[0] in ops and x[2]}


def chance_certa(linha, itens):
    """Atordoamento e Ruptura dizem a chance que o arquivo da (decisao da EET, 30/12/2026); duas chances no mesmo item: fica a que esta escrita"""
    if not (m := re.search(r"(Atordoamento|Ruptura): (?:(\d+)% de chance)?", linha)):
        return linha
    op = {"Atordoamento": 45, "Ruptura": 13}[m[1]]
    c = {x[4] for e in itens for x in e if x[0] == op and len(x) > 4}
    n = c.pop() if len(c) == 1 else int(m[2] or 100)
    if m[2] and int(m[2]) != n:
        linha = linha.replace(f"{m[2]}% de chance", f"{n}% de chance", 1)
    return RUPTURA.sub(rf"\g<1>{n}% de chance de o morto-vivo ou extraplanar atingido precisar passar numa \2 ou ser destruído", linha) if n < 100 else linha


def salvamentos(textos, medida):
    """({numero: texto com o salvamento do arquivo}, [linhas sem resposta]). Texto que item nenhum mostra segue o que TODOS os itens com a mesma linha dizem; sem acordo, fica como esta"""
    iguais, plano, sem = {}, {}, []
    alvo = [i for i, x in enumerate(textos) if BLOCO.search(x) and (LINHA.search(x) or any(p.search(x) for p, _ in LINHA_BONUS))]
    for i in alvo:
        for y in textos[i].split("\n") if i in medida else ():
            if LINHA.search(y):
                iguais.setdefault(y.strip(), set()).update(lados(y, medida[i]))
    for i in alvo:
        linhas = textos[i].split("\n")
        for k, y in enumerate(linhas):
            if LINHA.search(y):
                s = lados(y, medida[i]) if i in medida else iguais.get(y.strip(), set())
                if len(s) == 1 and min(s) in SALVA:
                    linhas[k] = LINHA.sub(rf"\1 contra {SALVA[min(s)]}", y)
                else:
                    sem.append((i, y.strip()))
                linhas[k] = chance_certa(linhas[k], medida.get(i, ()))
            for p, forma in LINHA_BONUS:
                if m := p.search(y):
                    nomes = [{BONUS[op] for op, v, *_ in e if op in BONUS and abs(v) == int(m[1])} for e in medida.get(i, ())]
                    if nomes and nomes[0] and all(x == nomes[0] for x in nomes):
                        lista = [x for x in BONUS.values() if x in nomes[0]]
                        linhas[k] = y[:m.start()] + forma.format(m[1], " e ".join([", ".join(lista[:-1]), lista[-1]] if lista[1:] else lista)) + y[m.end():]
                    else:
                        sem.append((i, y.strip()))
        if (novo := "\n".join(linhas)) != textos[i]:
            plano[i] = novo
    return plano, sem


def planejar(textos, r, medida=None):
    """{numero: texto novo}; com a medida do jogo, os salvamentos entram por cima das historias"""
    p = {i: n for i, x in enumerate(textos) if (n := trocar(x, r)) is not None and n != x}
    return p if medida is None else p | salvamentos([p.get(i, x) for i, x in enumerate(textos)], medida)[0]


def escrever(pasta, plano):
    pasta.mkdir(parents=True, exist_ok=True)
    (pasta / "itens_iwd2.tra").write_text("".join(f"@{i} = ~{x}~\n" for i, x in sorted(plano.items())), encoding="utf-8", newline="\n")
    (pasta / "itens_iwd2.tph").write_text("// GERADO por gerar_itens_iwd2.py sobre esta copia; nao editar, nao levar ao git (texto do jogo)\n" + "".join(f"STRING_SET {i} @{i}\n" for i in sorted(plano)), encoding="utf-8", newline="\n")


def ausentes(textos, r):
    """historias da lista que o jogo nao tem, nem velhas nem novas: outro componente mexeu nelas, e a troca passaria calada"""
    tem = {partir(x)[0] for x in textos}
    return [h for h, (nova, _) in r.items() if h not in tem and nova not in tem]


def trocas_da_eet(arq=CORRETOR):
    """[(errado, certo)] do corretor da EET, que corre depois deste componente; [] sem o arquivo"""
    return [(a, b) for a, b, _ in json.loads(arq.read_text(encoding="utf-8"))["trocas"]] if arq.is_file() else []


def corrigida(h, pares):
    for a, b in pares:
        h = h.replace(a, b)
    return h


def conferir_instalado(textos, r, medida=None, pares=()):
    """[defeitos]; pares = as trocas do corretor: historia nova que ele so acertou ("Dreadmaster" > "Mestre do Terror", zero de 01/01/2027) esta no jogo"""
    por_salvar = salvamentos(textos, medida)[0] if medida is not None else {}
    velhas = [i for i, x in enumerate(textos) if trocar(x, r) not in (None, x)]
    tem = {partir(x)[0] for x in textos}
    faltam = [n for n, _ in r.values() if n not in tem and corrigida(n, pares) not in tem]
    return ([f"{len(velhas)} textos ainda com a historia velha: {velhas[:10]}"] if velhas else []) + ([f"{len(faltam)} historias novas que nao estao no jogo"] if faltam else []) + ([f"{len(por_salvar)} textos com salvamento que o motor nao tem: {sorted(por_salvar)[:10]}"] if por_salvar else [])


def provar(jogo, m, r, medida=None):
    """[defeitos] da instalacao de verdade numa miniatura do jogo"""
    antes = [ler_tlk(jogo / x) for x in IDIOMA]
    plano = planejar(antes[0], r, medida)
    (m / "override").mkdir(parents=True)
    for x in ("chitin.key", "data"):
        (m / x).symlink_to((jogo / x).resolve())
    for x in ("dialog.tlk", *IDIOMA, "engine.lua", "weidu.conf"):
        (m / x).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(jogo / x, m / x)
    (m / "lang/en_US").mkdir()
    shutil.copyfile(jogo / "dialog.tlk", m / "lang/en_US/dialog.tlk")
    escrever(m / "itens/itens_iwd2", plano)
    (m / "itens/itens.tp2").write_text("BACKUP ~itens/backup~\nAUTHOR ~univo~\nBEGIN ~itens do iwd2~\nLOAD_TRA ~itens/itens_iwd2/itens_iwd2.tra~\nINCLUDE ~itens/itens_iwd2/itens_iwd2.tph~\n", encoding="utf-8")

    def weidu(modo):
        x = subprocess.run([str(jogo / "weidu"), "itens/itens.tp2", "--game", ".", "--noautoupdate", "--no-exit-pause", "--skip-at-view", "--use-lang", "pt_BR", "--language", "0", modo, "0"],
                           cwd=m, capture_output=True, text=True, errors="replace", timeout=600, stdin=subprocess.DEVNULL)
        if ("SUCCESSFULLY REMOVED" if "un" in modo else "SUCCESSFULLY INSTALLED") not in x.stdout:  # ele devolve 0 ate em FATAL ERROR
            raise RuntimeError(x.stdout[-1500:])
    ruim = []
    for vez in ("instalar", "instalar de novo"):
        weidu("--force-install")
        for k, x in enumerate(IDIOMA):
            d = ler_tlk(m / x)
            quer = [plano.get(i, y) for i, y in enumerate(antes[k])]
            dif = [i for i, y in enumerate(quer) if i >= len(d) or d[i] != y]
            if dif or len(d) != len(quer):
                ruim.append(f"{vez}, {x}: {len(dif)} textos fora do esperado {dif[:8]}")
        ruim += conferir_instalado(ler_tlk(m / IDIOMA[0]), r, medida)
    weidu("--force-uninstall")
    ruim += [f"desinstalar nao devolveu {x}" for k, x in enumerate(IDIOMA) if ler_tlk(m / x)[:len(antes[k])] != antes[k]]
    if list((m / "override").iterdir()):
        ruim.append("arquivo novo no override")
    return ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--trocas", type=Path, default=TROCAS)
    ap.add_argument("--salvamentos", action="store_true")
    q = ap.add_mutually_exclusive_group(required=True)
    q.add_argument("--saida", type=Path)
    q.add_argument("--instalado", action="store_true")
    q.add_argument("--provar", action="store_true")
    o = ap.parse_args(argv)
    if not o.trocas.is_file() or not (o.jogo / IDIOMA[0]).is_file():
        print("falta o trocas.json ou o dialog.tlk em portugues", file=sys.stderr)
        return 2
    r = regras(json.loads(o.trocas.read_text(encoding="utf-8")))
    t, tf = (ler_tlk(o.jogo / x) for x in IDIOMA)
    medida = medir(o.jogo) if o.salvamentos else None
    if o.instalado:
        pares = trocas_da_eet()
        ruim = conferir_instalado(t, r, medida, pares) + conferir_instalado(tf, r, medida, pares)
        print(*(ruim or [f"CERTO: {len(r)} historias novas no jogo, nenhuma velha"]), sep="\n")
        return int(bool(ruim))
    plano = planejar(t, r, medida)
    if not plano:
        print("nada a trocar: ja instalado, ou nao e uma copia com os itens do Icewind Dale 2", file=sys.stderr)
        return 2
    if planejar(tf, r, medida) != plano:
        print("o dialogf.tlk pede outra lista: a copia tem fala feminina num destes textos", file=sys.stderr)
        return 1
    if fora := ausentes(t, r):
        print(f"{len(fora)} historias da lista nao estao no jogo, a primeira: {fora[0][:80]!r}", file=sys.stderr)
        return 1
    for i, y in salvamentos([plano.get(i, x) for i, x in enumerate(t)], medida)[1] if medida is not None else ():
        print(f"SEM RESPOSTA {i}: {y}")
    if o.provar:
        with tempfile.TemporaryDirectory(dir=Path.home() / ".cache") as d:
            ruim = provar(o.jogo, Path(d) / "mini", r, medida)
        print(*(ruim or [f"CERTO: {len(plano)} textos trocados, os outros {len(t) - len(plano)} iguais, repetir nao muda, desinstalar devolve"]), sep="\n")
        return int(bool(ruim))
    escrever(o.saida, plano)
    print(f"{len(plano)} textos, {len(r)} historias, em {o.saida}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
