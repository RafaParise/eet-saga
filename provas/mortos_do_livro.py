#!/usr/bin/env python3
"""mortos_do_livro.py - P138 e P276 da EET: a Protecao Contra Mortos (sppr521) dura 1 turno por nivel, como no livro (AD&D 2a edicao, Tome of Magic, p. 97). Gera o mortos_do_livro.tph e prova no WeiDU, em miniatura.

No jogo a duracao nao esta na magia: o projetil UWARD pulsa 10 vezes, uma a cada 100 tiques (6,7 s), em qualquer nivel. O componente cria um projetil para cada nivel, do 9 (o primeiro em que
se lanca) ao 25, com 10 pulsos por nivel, e na magia uma habilidade por nivel que aponta para o dele. O contador do projetil e um byte: 250 pulsos (nivel 25) e o teto, e o texto diz isso.
Area, efeito e tempo de execucao nao mudam. A iwpr516 (um sacerdote inimigo do Icewind Dale 1) usa o UWARD antigo e fica como esta.
Uso: python3 mortos_do_livro.py --gerar [--jogo J]     le o jogo e escreve mortos_do_livro.json e mortos_do_livro.tph
     python3 mortos_do_livro.py --provar [--jogo J]    instala numa miniatura, confere, repete e desinstala (so le o jogo)
     python3 mortos_do_livro.py --conferir --jogo J    o jogo ja instalado esta como o livro?
Saida 0 = certo; 1 = algo diferente; 2 = uso errado."""
import argparse
import json
import re
import struct
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from itens_certos import _regex, _til  # noqa: E402
from tempo_do_livro import miniatura, pergaminhos, so_a_linha  # noqa: E402

JSON, TPH = AQUI / "mortos_do_livro.json", AQUI / "mortos_do_livro.tph"
MAGIA, PROJETIL = "sppr521", "uward"
INI, TETO, POR_NIVEL = 9, 25, 10
TEXTO = f"1 turno/nível (até o nível {TETO})"


def degraus():
    """[(nivel gravado na habilidade, nivel que conta)]: abaixo do 9 (pergaminho, item) vale o 9"""
    return [(1, INI), *((n, n) for n in range(INI + 1, TETO + 1))]


def arq(n):
    return f"uvward{n:02}"


def numeros(ids):
    """{simbolo em minuscula: numero} de um IDS"""
    return {x[1].lower(): int(x[0], 0) for x in (y.split() for y in ids.splitlines()) if len(x) > 1 and re.fullmatch(r"0x[0-9a-fA-F]+|\d+", x[0])}


def sem_desenho(b):
    """o projetil sem o que so se ve ou se ouve (os campos que o desenhos_do_iwd.py da EET troca); pulsos, raio, espera e o resto da area ficam"""
    b = bytearray(b)
    if len(b) >= 0x300:
        struct.pack_into("<H", b, 0x200, struct.unpack_from("<H", b, 0x200)[0] & ~0x430)
        for i, f in ((0x208, 0x210), (0x212, 0x216), (0x217, 0x224)):
            b[i:f] = bytes(f - i)
    return bytes(b)


def linha_nova(texto):
    """a linha da duracao, velha e nova"""
    for x in texto.replace("\r", "").split("\n"):
        if re.fullmatch(r"Duração: 1 turno\s*", x):
            return [x, f"Duração: {TEXTO}"]
    return None


def habilidades(b):
    """[(nivel, numero do projetil no projectl.ids, [bytes de cada efeito])]; no arquivo o numero e gravado com mais 1"""
    o, n, f = struct.unpack_from("<IHI", b, 0x64)
    r = []
    for p in range(o, o + 0x28 * n, 0x28):
        q, i = struct.unpack_from("<HH", b, p + 0x1E)
        r.append((struct.unpack_from("<H", b, p + 0x10)[0], struct.unpack_from("<H", b, p + 0x26)[0] - 1, [b[f + 0x30 * (i + e):f + 0x30 * (i + e + 1)] for e in range(q)]))
    return r


def gerar(caso):
    velha, nova = caso["linha"]
    niveis = [c for _, c in degraus()]
    r = [f"""// mortos_do_livro.tph - P138 e P276: a Protecao Contra Mortos dura 1 turno por nivel, como no livro, ate o nivel {TETO}. GERADO por mortos_do_livro.py; nao editar a mao.
// Depois de todo mod de magias e do tempo_do_livro.tph. Magia ou projetil diferente do esperado fica como esta, com aviso. Rodar duas vezes da no mesmo.
ACTION_IF FILE_EXISTS_IN_GAME ~{MAGIA}.spl~ && FILE_EXISTS_IN_GAME ~{PROJETIL}.pro~ BEGIN
  OUTER_SET uv_ward = IDS_OF_SYMBOL (~projectl~ ~{PROJETIL}~) + 1
  OUTER_SET uv_estado = 0
  OUTER_SET uv_novo = 0 - 1
  OUTER_SET uv_velho = 0 - 1
  // estado: 0 = desconhecida, nao toca; 1 = a do jogo; 2 = ja esta certa
  COPY_EXISTING - ~{PROJETIL}.pro~ ~override~
    PATCH_IF BUFFER_LENGTH = 0x300 && SHORT_AT 0x8 = 3 && SHORT_AT 0x210 = 100 && BYTE_AT 0x216 = {POR_NIVEL} BEGIN SET uv_estado = 1 END
  COPY_EXISTING - ~{MAGIA}.spl~ ~override~
    READ_LONG 0x64 o
    READ_SHORT 0x68 n
    READ_LONG 0x6a f
    PATCH_IF uv_estado = 1 && !(n = 1 && f = o + 0x28 && SHORT_AT (o + 0x10) = 1 && SHORT_AT (o + 0x20) = 0 && SHORT_AT (o + 0x26) = uv_ward && BUFFER_LENGTH = f + 0x30 * SHORT_AT (o + 0x1e)) BEGIN
      SET uv_estado = 0
    END
    PATCH_IF n = {len(niveis)} && FILE_EXISTS_IN_GAME ~{arq(TETO)}.pro~ BEGIN SET uv_estado = 2 END
  ACTION_IF uv_estado = 0 BEGIN WARN ~mortos_do_livro: {MAGIA} ou {PROJETIL} diferente do esperado; ficou como estava~ END
  ACTION_IF uv_estado = 1 BEGIN
    MKDIR ~univo_eet/gerado~"""]
    for n in niveis:
        r += [f"    COPY_EXISTING ~{PROJETIL}.pro~ ~univo_eet/gerado/{arq(n)}.pro~", f"      WRITE_BYTE 0x216 {POR_NIVEL * n}", f"    ADD_PROJECTILE ~univo_eet/gerado/{arq(n)}.pro~"]
    r += [f"""    COPY_EXISTING ~{MAGIA}.spl~ ~override~
      READ_LONG 0x64 o
      READ_LONG 0x6a f
      READ_SHORT (o + 0x1e) q
      SET faltam = {len(niveis) - 1}
      INSERT_BYTES f (0x28 * faltam)
      f += 0x28 * faltam
      WRITE_LONG 0x6a f
      WRITE_SHORT 0x68 (1 + faltam)
      INSERT_BYTES (f + 0x30 * q) (0x30 * q * faltam)
      FOR (k = 1; k <= faltam; ++k) BEGIN
        FOR (b = 0; b < 0x28; b += 4) BEGIN
          READ_LONG (o + b) v
          WRITE_LONG (o + 0x28 * k + b) v
        END
        WRITE_SHORT (o + 0x28 * k + 0x10) ({INI} + k)
        WRITE_SHORT (o + 0x28 * k + 0x20) (q * k)
        FOR (b = 0; b < 0x30 * q; b += 4) BEGIN
          READ_LONG (f + b) v
          WRITE_LONG (f + 0x30 * q * k + b) v
        END
      END"""]
    r += [f"      WRITE_SHORT (o + 0x28 * {k} + 0x26) {arq(n)}" for k, n in enumerate(niveis)]
    r += ["      READ_LONG 0x50 uv_velho", "      READ_STRREF 0x50 uv_txt", "      SPRINT uv_antes ~%uv_txt%~",
          "      INNER_PATCH_SAVE uv_txt ~%uv_txt%~ BEGIN", f"        REPLACE_TEXTUALLY CASE_SENSITIVE ~^{_regex(velha)}\\($\\)~ ~{_til(nova)}\\1~", "      END",
          "      PATCH_IF ~%uv_txt%~ STRING_COMPARE ~%uv_antes%~ BEGIN", "        SAY_EVALUATED 0x50 ~%uv_txt%~", "        READ_LONG 0x50 uv_novo", "      END",
          f"      ELSE BEGIN PATCH_WARN ~mortos_do_livro: {MAGIA} sem a linha esperada no texto~ END", "    BUT_ONLY", "    ACTION_IF uv_novo > 0 BEGIN"]
    for i in caso["itens"]:
        r += [f"      ACTION_IF FILE_EXISTS_IN_GAME ~{i}.itm~ BEGIN", f"        COPY_EXISTING ~{i}.itm~ ~override~", "          READ_LONG 0x54 uv_r",
              "          PATCH_IF uv_r = uv_velho BEGIN WRITE_LONG 0x54 uv_novo END", "        BUT_ONLY", "      END"]
    return "\n".join([*r, "    END", "  END", "END"]) + "\n"


def levantar(jogo):
    from lojas_itens import Leitor
    l = Leitor(jogo)
    b = l.ler(MAGIA, "spl")
    t = struct.unpack_from("<i", b, 0x50)[0]
    linha = linha_nova(l.txt(t) or "")
    if len(habilidades(b)) != 1 or not linha:
        raise SystemExit(f"a {MAGIA} nao e a do jogo (ja tem o componente, ou um mod mudou)")
    return dict(linha=linha, itens=sorted(pergaminhos(l, {MAGIA: t}).get(MAGIA, [])))


def conferir(ler, texto, caso):
    """os erros do jogo instalado: um projetil por nivel, com os pulsos do livro; os mesmos efeitos em todos; texto e pergaminho"""
    b, erros = ler(MAGIA, "spl"), []
    hs, num = habilidades(b), numeros(ler("projectl", "ids").decode("latin-1"))
    if [n for n, *_ in hs] != [n for n, _ in degraus()]:
        return [f"{MAGIA}: niveis errados {[n for n, *_ in hs]}"]
    velho, nome = ler(PROJETIL, "pro"), {v: k for k, v in num.items()}
    for (_, pro, fx), (_, conta) in zip(hs, degraus()):
        quer = bytearray(velho)
        quer[0x216] = POR_NIVEL * conta
        # outro projetil so vale se for o do nivel com outro desenho (30/12/2026: na leva 16 o desenho do Icewind Dale entrou em copias uvprNNN)
        if pro != num.get(arq(conta)) and (pro not in nome or sem_desenho(ler(nome[pro], "pro") or b"") != sem_desenho(quer)):
            erros.append(f"nivel {conta}: projetil {pro}, devia ser {num.get(arq(conta))}")
            continue
        if ler(arq(conta), "pro") != quer:
            erros.append(f"{arq(conta)}: nao e o {PROJETIL} com {POR_NIVEL * conta} pulsos")
        if fx != hs[0][2]:
            erros.append(f"nivel {conta}: efeitos diferentes dos do primeiro")
    t = struct.unpack_from("<i", b, 0x50)[0]
    if caso["linha"][1] not in texto(t).replace("\r", "").split("\n"):
        erros.append(f"{MAGIA}: o texto nao diz {TEXTO}")
    return erros + [f"{i}: o pergaminho nao tem o texto novo" for i in caso["itens"] if struct.unpack_from("<i", ler(i, "itm"), 0x54)[0] != t]


def so_isso(a, d):
    """tirando nivel, projetil, texto e contagens, cada habilidade e a do jogo, com os mesmos efeitos, e o arquivo nao tem sobra?"""
    n, q = struct.unpack_from("<H", d, 0x68)[0], struct.unpack_from("<H", a, 0x72 + 0x1E)[0]
    ca, cd = bytearray(a[:0x72]), bytearray(d[:0x72])
    for x in (ca, cd):
        x[0x50:0x54] = bytes(4)
        x[0x68:0x6E] = bytes(6)
    lados = [bytearray(a[0x72:0x9A]), *(bytearray(d[0x72 + 0x28 * k:0x9A + 0x28 * k]) for k in range(n))]
    if [struct.unpack_from("<H", x, 0x20)[0] for x in lados[1:]] != [q * k for k in range(n)]:
        return False
    for x in lados:
        x[0x10:0x12] = x[0x20:0x22] = x[0x26:0x28] = bytes(2)
    return ca == cd and all(x == lados[0] for x in lados) and len(d) == 0x72 + (0x28 + 0x30 * q) * n and d[0x72 + 0x28 * n:] == a[0x9A:] * n


def provar(jogo, caso):
    def julgar(velho, novo):
        def ler(n, e):
            return novo[0][f"{n}.{e}"]
        erros = conferir(ler, lambda r: novo[1][r], caso)
        a, d = (numeros(x[0]["projectl.ids"].decode("latin-1")) for x in (velho, novo))
        if {k: v for k, v in d.items() if k in a} != a or len(d) != len(a) + len(degraus()) or len(set(d.values())) < len(set(a.values())) + len(degraus()):
            erros.append("a lista de projeteis mudou mais do que devia")
        if not so_isso(velho[0][MAGIA + ".spl"], ler(MAGIA, "spl")) or ler(PROJETIL, "pro") != velho[0][PROJETIL + ".pro"]:
            erros.append("mudou mais do que devia")
        if not so_a_linha(velho, novo, MAGIA, caso["linha"]):
            erros.append("mudou mais do que a linha da duracao")
        return erros
    arqs = [(MAGIA, "spl"), (PROJETIL, "pro"), ("projectl", "ids"), ("missile", "ids"), *((i, "itm") for i in caso["itens"])]
    erros = miniatura(jogo, gerar(caso), arqs, julgar, "mortos_do_livro:")
    print(f"1 magia, {len(degraus())} projeteis, {len(caso['itens'])} pergaminhos, {len(erros)} erros", *erros[:12], sep="\n")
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
        caso = levantar(a.jogo)
        JSON.write_text(json.dumps(caso, ensure_ascii=False, indent=1), encoding="utf-8")
        TPH.write_text(gerar(caso), encoding="utf-8")
        print(MAGIA, caso)
    caso = json.loads(JSON.read_text(encoding="utf-8"))
    if a.conferir:
        from lojas_itens import Leitor
        l = Leitor(a.jogo)
        erros = conferir(lambda n, e: l.ler(n, e) or b"", lambda r: l.txt(r) or "", caso)
        print(f"{MAGIA}: {len(erros)} erros", *erros[:20], sep="\n")
        return int(bool(erros))
    return provar(a.jogo, caso) if a.provar else 0


if __name__ == "__main__":
    sys.exit(main())
