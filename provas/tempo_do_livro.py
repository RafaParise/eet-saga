#!/usr/bin/env python3
"""tempo_do_livro.py - P138 e P276 da EET: o tempo de execucao da magia passa a ser o do livro (AD&D 2a edicao). Gera o tempo_do_livro.tph e prova no WeiDU, em miniatura.

Muda o numero em TODAS as habilidades da magia e a linha "Tempo de Lancamento" do texto; o pergaminho aponta para o texto novo; a copia que o inimigo usa (mesmo nome,
mesma classe, mesmo tempo velho) muda junto. Poder inato fica como esta. A lista e o numero do livro vem de magias_livro.py (EET).
Uso: python3 tempo_do_livro.py --gerar [--jogo J]     le o jogo e escreve tempo_do_livro.json e tempo_do_livro.tph (~20 s)
     python3 tempo_do_livro.py --provar [--jogo J]    instala numa miniatura, confere uma a uma, repete e desinstala (so le o jogo)
     python3 tempo_do_livro.py --conferir --jogo J    o jogo ja instalado esta com os tempos do livro?
Saida 0 = certo; 1 = algo diferente; 2 = uso errado."""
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
EET = Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"
sys.path[:0] = [str(AQUI), str(EET)]
from itens_certos import _regex, _til, ler_tlk  # noqa: E402

JSON, TPH = AQUI / "tempo_do_livro.json", AQUI / "tempo_do_livro.tph"
CAMPO = "Tempo de Lançamento"


def tempos(b):
    o, n = struct.unpack_from("<IH", b, 0x64)
    return [struct.unpack_from("<H", b, o + 0x28 * k + 0x12)[0] for k in range(n)]


def copias(nomes, tempo, muda, aprende):
    """{arquivo: (velho, novo)} das copias de mago ou sacerdote que acompanham. A referencia e a magia que se aprende da MESMA classe; so sem ela, a da outra"""
    ref = collections.defaultdict(dict)
    for a in aprende:
        ref[nomes[a][0]].setdefault(nomes[a][1], []).append(a)
    out = {}
    for a, (nome, tipo) in nomes.items():
        if a in aprende or tipo not in (1, 2) or nome not in ref:
            continue
        for p in ref[nome].get(tipo) or ref[nome].get(3 - tipo) or ():
            if p in muda and tempo[a] == muda[p][0]:
                out[a] = muda[p]
    return out


def linha_certa(texto, velho, novo):
    for x in texto.replace("\r", "").split("\n"):
        if m := re.fullmatch(rf"(\s*{CAMPO}:\s*){velho}(\s*)", x):
            return [x, f"{m[1]}{novo}{m[2]}"]
    return None


def gerar(casos):
    r = ["// tempo_do_livro.tph - P138 e P276: o tempo de execucao da magia e o do livro. GERADO por tempo_do_livro.py; nao editar a mao.",
         "// Depois de todo mod de magias. So troca o numero que estiver como aqui; outro numero fica, com aviso. Rodar duas vezes da no mesmo.", ""]
    for c in casos:
        r += [f"ACTION_IF FILE_EXISTS_IN_GAME ~{c['arq']}.spl~ BEGIN", "  OUTER_SET uv_velho = 0 - 1", "  OUTER_SET uv_novo = 0 - 1", f"  COPY_EXISTING ~{c['arq']}.spl~ ~override~",
              "    READ_LONG 0x64 uv_o", "    READ_SHORT 0x68 uv_n", "    uv_feitas = 0", "    uv_certas = 0", "    FOR (uv_i = 0; uv_i < uv_n; ++uv_i) BEGIN",
              "      READ_SHORT (uv_o + 0x28 * uv_i + 0x12) uv_t",
              f"      PATCH_IF uv_t = {c['velho']} BEGIN WRITE_SHORT (uv_o + 0x28 * uv_i + 0x12) {c['novo']} uv_feitas += 1 END",
              f"      ELSE BEGIN PATCH_IF uv_t = {c['novo']} BEGIN uv_certas += 1 END END", "    END",
              f"    PATCH_IF uv_feitas + uv_certas < uv_n BEGIN PATCH_WARN ~tempo_do_livro: {c['arq']} com outro tempo; ficou como estava~ END"]
        if c["linha"]:
            velha, nova = c["linha"]
            r += ["    PATCH_IF uv_feitas > 0 BEGIN", "      READ_LONG 0x50 uv_velho", "      READ_STRREF 0x50 uv_txt", "      SPRINT uv_antes ~%uv_txt%~",
                  "      INNER_PATCH_SAVE uv_txt ~%uv_txt%~ BEGIN", f"        REPLACE_TEXTUALLY CASE_SENSITIVE ~^{_regex(velha)}\\($\\)~ ~{_til(nova)}\\1~", "      END",
                  "      PATCH_IF ~%uv_txt%~ STRING_COMPARE ~%uv_antes%~ BEGIN", "        SAY_EVALUATED 0x50 ~%uv_txt%~", "        READ_LONG 0x50 uv_novo", "      END",
                  f"      ELSE BEGIN PATCH_WARN ~tempo_do_livro: {c['arq']} sem a linha esperada no texto~ END", "    END"]
        r += ["  BUT_ONLY"]
        if c["itens"]:
            r += ["  ACTION_IF uv_novo > 0 BEGIN"]
            for i in c["itens"]:
                r += [f"    ACTION_IF FILE_EXISTS_IN_GAME ~{i}.itm~ BEGIN", f"      COPY_EXISTING ~{i}.itm~ ~override~", "        READ_LONG 0x54 uv_r",
                      "        PATCH_IF uv_r = uv_velho BEGIN WRITE_LONG 0x54 uv_novo END", "      BUT_ONLY", "    END"]
            r += ["  END"]
        r += ["END"]
    return "\n".join(r) + "\n"


def levantar(jogo):
    import magias_livro as livro
    from lojas_itens import Leitor
    l = Leitor(jogo)
    lista = livro.levantar(jogo, livro.PASTA)
    muda = {c["arq"]: (c["jogo"]["tempo"], c["livro"]["tempo"]) for c in lista if "tempo" in c["dif"]}
    nomes, tempo, bruto = {}, {}, {}
    for n in l.nomes("spl"):
        b = l.ler(n, "spl")
        if b[:4] != b"SPL " or len(b) < 0x72:
            continue
        nome = (l.txt(struct.unpack_from("<i", b, 8)[0]) or "").strip().lower()
        t = set(tempos(b))
        if nome:
            nomes[n], tempo[n], bruto[n] = (nome, struct.unpack_from("<H", b, 0x1C)[0]), t.pop() if len(t) == 1 else None, b
    todas = {**muda, **copias(nomes, tempo, muda, {c["arq"] for c in lista} & set(nomes))}
    ref = {a: struct.unpack_from("<i", bruto[a], 0x50)[0] for a in todas}
    itens = pergaminhos(l, {a: ref[a] for a in muda})
    return [dict(arq=a, nome=nomes[a][0], velho=v, novo=n, linha=linha_certa(l.txt(ref[a]) or "", v, n), itens=sorted(itens.get(a, [])), copia=a not in muda) for a, (v, n) in sorted(todas.items())]


def pergaminhos(l, ref):
    """{magia: [itens que a lancam ou ensinam e mostram o MESMO texto dela]}; ref = {magia: numero do texto}"""
    itens, textos = collections.defaultdict(list), set(ref.values())
    for n in l.nomes("itm"):
        b = l.ler(n, "itm")
        if len(b) < 0x72 or struct.unpack_from("<i", b, 0x54)[0] not in textos:
            continue
        o, k, fx = struct.unpack_from("<IHI", b, 0x64)
        lanca = set()
        for h in range(k):
            q, i = struct.unpack_from("<HH", b, o + 0x38 * h + 0x1E)
            for e in range(fx + 0x30 * i, fx + 0x30 * (i + q), 0x30):
                if struct.unpack_from("<H", b, e)[0] in (146, 147, 148):
                    lanca.add(b[e + 0x14:e + 0x1C].split(b"\0")[0].decode("latin-1").lower())
        if certo := [a for a in sorted(lanca) if ref.get(a) == struct.unpack_from("<i", b, 0x54)[0]]:
            itens[certo[0]].append(n)
    return itens


def conferir(ler, texto, casos):
    """os erros do jogo instalado: tempo de cada habilidade, linha do texto e pergaminho"""
    erros = []
    for c in casos:
        b = ler(c["arq"], "spl")
        if set(tempos(b)) != {c["novo"]}:
            erros.append(f"{c['arq']}: tempo {sorted(set(tempos(b)))}, devia ser {c['novo']}")
        r = struct.unpack_from("<i", b, 0x50)[0]
        if c["linha"] and c["linha"][1] not in texto(r).replace("\r", "").split("\n"):
            erros.append(f"{c['arq']}: o texto nao diz {c['novo']}")
        erros += [f"{i}: o pergaminho nao tem o texto da {c['arq']}" for i in c["itens"] if struct.unpack_from("<i", ler(i, "itm"), 0x54)[0] != r]
    return erros


def miniatura(jogo, tph, arqs, julgar, marca):
    """instala o .tph num jogo de brinquedo com os arquivos de verdade: julgar(velho, novo) da os erros; depois repete e desinstala. Cada lado = ({nome.ext: bytes}, [textos])"""
    from lojas_itens import Leitor
    l, erros = Leitor(jogo), []
    with tempfile.TemporaryDirectory(prefix="mini-eet-", dir=Path.home() / ".cache") as tmp:
        m = Path(tmp)
        (m / "override").mkdir()
        for x in ("chitin.key", "data"):
            (m / x).symlink_to((jogo / x).resolve())
        for x in ("dialog.tlk", "lang/pt_BR/dialog.tlk", "lang/pt_BR/dialogf.tlk", "engine.lua", "weidu.conf"):
            (m / x).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(jogo / x, m / x)
        (m / "lang/en_US").mkdir()  # com uma pasta de idioma so, o WeiDU nao acha nem ela
        shutil.copyfile(jogo / "dialog.tlk", m / "lang/en_US/dialog.tlk")
        for n, e in arqs:
            (m / "override" / f"{n}.{e}").write_bytes(l.ler(n, e))
        (m / "mini").mkdir()
        (m / "mini/parte.tph").write_text(tph, encoding="utf-8")
        (m / "mini/mini.tp2").write_text("BACKUP ~mini/backup~\nAUTHOR ~univo~\nBEGIN ~parte~\nINCLUDE ~mini/parte.tph~\n", encoding="utf-8")

        def weidu(modo):
            r = subprocess.run([str(jogo / "weidu"), "mini/mini.tp2", "--game", ".", "--noautoupdate", "--no-exit-pause", "--skip-at-view", "--use-lang", "pt_BR", "--language", "0", modo, "0"],
                               cwd=m, capture_output=True, text=True, errors="replace", timeout=120, stdin=subprocess.DEVNULL)
            avisos = [x for x in r.stdout.splitlines() if marca in x]
            if ("SUCCESSFULLY REMOVED" if "un" in modo else "SUCCESSFULLY INSTALLED") not in r.stdout:
                avisos.append("FALHOU: " + r.stdout[-1500:])
            return avisos

        def le():
            return {p.name.lower(): p.read_bytes() for p in (m / "override").iterdir()}, ler_tlk(m / "lang/pt_BR/dialog.tlk")
        velho = le()
        erros += weidu("--force-install")
        novo = le()
        erros += julgar(velho, novo)
        if novo[1][:len(velho[1])] != velho[1]:
            erros.append("um texto antigo mudou")
        erros += weidu("--force-install")
        de_novo = le()
        erros += julgar(velho, de_novo)
        if de_novo[0].keys() != novo[0].keys():
            erros.append("repetir mudou os arquivos")
        erros += weidu("--force-uninstall")
        if le()[0] != velho[0]:
            erros.append("desinstalar nao devolveu os arquivos")
    return erros


def arquivos(casos):
    return [(c["arq"], "spl") for c in casos] + [(i, "itm") for c in casos for i in c["itens"]]


def so_a_linha(velho, novo, arq, linha):
    """o texto novo e o velho com uma linha trocada, e nada mais"""
    r0, r1 = (struct.unpack_from("<i", x[0][arq + ".spl"], 0x50)[0] for x in (velho, novo))
    a, b = velho[1][r0].replace("\r", "").split("\n"), novo[1][r1].replace("\r", "").split("\n")
    return len(a) == len(b) and [(x, y) for x, y in zip(a, b) if x != y] == [tuple(linha)]


def provar(jogo, casos):
    def julgar(velho, novo):
        erros = conferir(lambda n, e: novo[0][f"{n}.{e}"], lambda r: novo[1][r], casos)
        for c in casos:  # nada alem do tempo e do texto mudou
            a, d = bytearray(velho[0][c["arq"] + ".spl"]), bytearray(novo[0][c["arq"] + ".spl"])
            o, n = struct.unpack_from("<IH", a, 0x64)
            for b in (a, d):
                b[0x50:0x54] = bytes(4)
                for k in range(n):
                    b[o + 0x28 * k + 0x12:o + 0x28 * k + 0x14] = bytes(2)
            if a != d:
                erros.append(f"{c['arq']}: mudou mais do que o tempo")
            if c["linha"] and not so_a_linha(velho, novo, c["arq"], c["linha"]):
                erros.append(f"{c['arq']}: mudou mais do que a linha do tempo")
        return erros
    erros = miniatura(jogo, gerar(casos), arquivos(casos), julgar, "tempo_do_livro:")
    print(f"{len(casos)} magias ({sum(c['copia'] for c in casos)} copias de inimigo), {sum(len(c['itens']) for c in casos)} pergaminhos, {len(erros)} erros", *erros[:12], sep="\n")
    return int(bool(erros))


def main(argv=None):
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    for x in ("gerar", "provar", "conferir"):
        ap.add_argument(f"--{x}", action="store_true")
    ap.add_argument("--jogo", type=Path, default=Path.home() / "Jogos/_prova-p50cand")
    a = ap.parse_args(argv)
    if not (a.gerar or a.provar or a.conferir):
        ap.error("diga --gerar, --provar ou --conferir")
    if a.gerar:
        casos = levantar(a.jogo)
        if not casos:
            ap.error("nenhuma magia a mudar: o jogo ja tem o componente? os arquivos ficaram como estavam")
        JSON.write_text(json.dumps(casos, ensure_ascii=False, indent=1), encoding="utf-8")
        TPH.write_text(gerar(casos), encoding="utf-8")
        for c in casos:
            print(f"{c['arq']:9} {c['nome']}: {c['velho']} -> {c['novo']}{' (copia)' if c['copia'] else ''}{'' if c['linha'] else ' sem texto'} {' '.join(c['itens'])}")
    casos = json.loads(JSON.read_text(encoding="utf-8"))
    if a.conferir:
        from lojas_itens import Leitor
        l = Leitor(a.jogo)
        erros = conferir(l.ler, lambda r: l.txt(r) or "", casos)
        print(f"{len(casos)} magias, {len(erros)} erros", *erros[:20], sep="\n")
        return int(bool(erros))
    return provar(a.jogo, casos) if a.provar else 0


if __name__ == "__main__":
    sys.exit(main())
