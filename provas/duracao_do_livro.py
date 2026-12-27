#!/usr/bin/env python3
"""duracao_do_livro.py - P138 e P276 da EET: a duracao das magias de protecao e utilidade passa a ser a do livro (AD&D 2a edicao). Gera o duracao_do_livro.tph e prova no WeiDU, em miniatura.

So entram as que ficam MAIS LONGAS em todo nivel em que se lancam (REGRAS). Muda o prazo de cada efeito, cria a habilidade de cada nivel que faltava ate o 40 (o livro nao tem teto),
a linha "Duracao" do texto e o pergaminho. A copia de mago ou sacerdote com a mesma duracao velha muda junto; poder inato fica como esta.
No motor: rodada 6 s, turno 60 s, hora 300 s (e assim que o arquivo do jogo ja conta as "2 horas" da Infravisao).
Fora, com motivo: Imunidade a Feiticos (10 vezes mais longa, no inimigo tambem: decide o Rafael); Visao Verdadeira (a do sacerdote encurta em nivel baixo); Protecao Contra Mortos (a duracao mora no projetil).
Uso: python3 duracao_do_livro.py --gerar [--jogo J]     le o jogo e escreve duracao_do_livro.json e duracao_do_livro.tph
     python3 duracao_do_livro.py --provar [--jogo J]    instala numa miniatura, confere uma a uma, repete e desinstala (so le o jogo)
     python3 duracao_do_livro.py --conferir --jogo J    o jogo ja instalado esta com as duracoes do livro?
Saida 0 = certo; 1 = algo diferente; 2 = uso errado."""
import argparse
import json
import re
import struct
import sys
from pathlib import Path
from typing import NamedTuple

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from itens_certos import _regex, _til  # noqa: E402
from tempo_do_livro import arquivos, miniatura, pergaminhos, so_a_linha  # noqa: E402

JSON, TPH = AQUI / "duracao_do_livro.json", AQUI / "duracao_do_livro.tph"
ATE = 40
PRAZO = (0, 3, 4)  # tempos do efeito que contam segundos (acaba em, depois de, depois de e fica)


class Regra(NamedTuple):
    """segundos: velha = vb + vp por nivel; nova = nb + np por nivel; ini = primeiro nivel em que se lanca"""
    vb: int
    vp: int
    nb: int
    np: int
    ini: int
    texto: str

    def velha(self, n):
        return self.vb + self.vp * max(n, self.ini)

    def nova(self, n):
        return self.nb + self.np * max(n, self.ini)


REGRAS = {
    "sppr403": Regra(60, 6, 0, 60, 7, "1 turno/nível"),
    "spwi109": Regra(18, 0, 18, 6, 1, "3 rodadas + 1 rodada/nível"),
    "spwi111": Regra(600, 0, 600, 300, 1, "2 horas + 1 hora/nível"),
    "spwi212": Regra(18, 6, 0, 18, 3, "3 rodadas/nível"),
    "spwi214": Regra(0, 60, 0, 300, 3, "1 hora/nível"),
    "spwi310": Regra(1200, 0, 0, 300, 5, "1 hora/nível"),
    "spwi405": Regra(18, 6, 24, 6, 7, "4 rodadas + 1 rodada/nível"),
    "spwi416": Regra(60, 18, 0, 120, 7, "2 turnos/nível"),
    "spwi916": Regra(300, 0, 0, 60, 18, "1 turno/nível"),
}


def habilidades(b):
    """[(nivel, [posicao de cada efeito])]"""
    o, n, f = struct.unpack_from("<IHI", b, 0x64)
    r = []
    for k in range(n):
        p = o + 0x28 * k
        q, i = struct.unpack_from("<HH", b, p + 0x1E)
        r.append((struct.unpack_from("<H", b, p + 0x10)[0], [f + 0x30 * (i + e) for e in range(q)]))
    return r


def prazo(b, p):
    return struct.unpack_from("<i", b, p + 0xE)[0] if b[p + 0xC] in PRAZO else 0


def perfil(b):
    """[(nivel, duracao do efeito mais longo)]"""
    return [(n, max((prazo(b, p) for p in fx), default=0)) for n, fx in habilidades(b)]


def degraus(regra, ultimo):
    return [1, *range(regra.ini + 1, ultimo + 1)]


def segue(b, regra):
    """a magia dura o que a regra velha diz, em todos os niveis, sem buraco na escada?"""
    p = perfil(b)
    return bool(p) and [n for n, _ in p] == degraus(regra, max(p[-1][0], regra.ini)) and all(d == regra.velha(n) for n, d in p)


def efeito_novo(d, velha, nova):
    """aviso a 3 s do fim continua a 3 s; o que acabava 6 s antes por engano acaba junto; o resto (som, brilho) fica"""
    if d == velha - 3:
        return nova - 3
    return nova if d in (velha, velha - 6) else d


def linha_nova(texto, novo):
    for x in texto.replace("\r", "").split("\n"):
        if re.fullmatch(r"Duração:.*", x):
            return [x, f"Duração: {novo}"]
    return None


FUNCAO = """// duracao_do_livro.tph - P138 e P276: a duracao das magias de protecao e utilidade e a do livro. GERADO por duracao_do_livro.py; nao editar a mao.
// Depois de todo mod de magias. Magia com outra duracao fica como esta, com aviso. Rodar duas vezes da no mesmo.
// estado: 0 = desconhecida, nao tocou; 1 = trocou; 2 = ja estava certa
DEFINE_PATCH_FUNCTION uv_duracao INT_VAR vb = 0 vp = 0 nb = 0 np = 0 ini = 1 ate = 40 RET estado BEGIN
  READ_LONG 0x64 o
  READ_SHORT 0x68 n
  READ_LONG 0x6a f
  velhas = 0
  novas = 0
  total = 0
  ultimo = 0
  FOR (h = 0; h < n; ++h) BEGIN
    READ_SHORT (o + 0x28 * h + 0x10) nivel
    READ_SHORT (o + 0x28 * h + 0x1e) q
    READ_SHORT (o + 0x28 * h + 0x20) i
    total += q
    conta = nivel < ini ? ini : nivel
    maior = 0
    FOR (e = i; e < i + q; ++e) BEGIN
      READ_BYTE (f + 0x30 * e + 0xc) t
      READ_LONG (f + 0x30 * e + 0xe) d
      PATCH_IF (t = 0 || t = 3 || t = 4) && d > maior BEGIN maior = d END
    END
    PATCH_IF nivel = (h = 0 ? 1 : ini + h) BEGIN
      PATCH_IF maior = vb + vp * conta BEGIN velhas += 1 END
      PATCH_IF maior = nb + np * conta BEGIN novas += 1 END
    END
    ultimo = conta
  END
  estado = 0
  PATCH_IF n > 0 && novas = n && ultimo >= ate BEGIN estado = 2 END
  PATCH_IF n > 0 && velhas = n && estado = 0 && f = o + 0x28 * n && f + 0x30 * total = BUFFER_LENGTH BEGIN
    estado = 1
    // a habilidade de cada nivel que falta: copia da ultima, com os efeitos no fim do arquivo
    modelo = o + 0x28 * (n - 1)
    READ_SHORT (modelo + 0x1e) q
    READ_SHORT (modelo + 0x20) i
    faltam = ate > ultimo ? ate - ultimo : 0
    PATCH_IF faltam > 0 BEGIN
      INSERT_BYTES f (0x28 * faltam)
      f += 0x28 * faltam
      WRITE_LONG 0x6a f
      INSERT_BYTES (f + 0x30 * total) (0x30 * q * faltam)
      FOR (k = 0; k < faltam; ++k) BEGIN
        p = o + 0x28 * (n + k)
        FOR (b = 0; b < 0x28; b += 4) BEGIN
          READ_LONG (modelo + b) v
          WRITE_LONG (p + b) v
        END
        WRITE_SHORT (p + 0x10) (ultimo + 1 + k)
        WRITE_SHORT (p + 0x20) (total + q * k)
        FOR (b = 0; b < 0x30 * q; b += 4) BEGIN
          READ_LONG (f + 0x30 * i + b) v
          WRITE_LONG (f + 0x30 * (total + q * k) + b) v
        END
      END
      WRITE_SHORT 0x68 (n + faltam)
    END
    // o prazo de cada efeito; as copias ainda tem o do ultimo nivel antigo
    FOR (h = 0; h < n + faltam; ++h) BEGIN
      READ_SHORT (o + 0x28 * h + 0x10) nivel
      READ_SHORT (o + 0x28 * h + 0x1e) q
      READ_SHORT (o + 0x28 * h + 0x20) i
      conta = nivel < ini ? ini : nivel
      nova = nb + np * conta
      conta = conta > ultimo ? ultimo : conta
      velha = vb + vp * conta
      FOR (e = i; e < i + q; ++e) BEGIN
        READ_BYTE (f + 0x30 * e + 0xc) t
        READ_LONG (f + 0x30 * e + 0xe) d
        PATCH_IF t = 0 || t = 3 || t = 4 BEGIN
          PATCH_IF d = velha || d = velha - 6 BEGIN WRITE_LONG (f + 0x30 * e + 0xe) nova END
          ELSE BEGIN PATCH_IF d = velha - 3 BEGIN WRITE_LONG (f + 0x30 * e + 0xe) (nova - 3) END END
        END
      END
    END
  END
END
"""


def gerar(casos):
    r = [FUNCAO]
    for c in casos:
        r += [f"ACTION_IF FILE_EXISTS_IN_GAME ~{c['arq']}.spl~ BEGIN", "  OUTER_SET uv_velho = 0 - 1", "  OUTER_SET uv_novo = 0 - 1", f"  COPY_EXISTING ~{c['arq']}.spl~ ~override~",
              f"    LPF uv_duracao INT_VAR vb = {c['vb']} vp = {c['vp']} nb = {c['nb']} np = {c['np']} ini = {c['ini']} ate = {ATE} RET uv_estado = estado END",
              f"    PATCH_IF uv_estado = 0 BEGIN PATCH_WARN ~duracao_do_livro: {c['arq']} com outra duração; ficou como estava~ END"]
        if c["linha"]:
            velha, nova = c["linha"]
            r += ["    PATCH_IF uv_estado = 1 BEGIN", "      READ_LONG 0x50 uv_velho", "      READ_STRREF 0x50 uv_txt", "      SPRINT uv_antes ~%uv_txt%~",
                  "      INNER_PATCH_SAVE uv_txt ~%uv_txt%~ BEGIN", f"        REPLACE_TEXTUALLY CASE_SENSITIVE ~^{_regex(velha)}\\($\\)~ ~{_til(nova)}\\1~", "      END",
                  "      PATCH_IF ~%uv_txt%~ STRING_COMPARE ~%uv_antes%~ BEGIN", "        SAY_EVALUATED 0x50 ~%uv_txt%~", "        READ_LONG 0x50 uv_novo", "      END",
                  f"      ELSE BEGIN PATCH_WARN ~duracao_do_livro: {c['arq']} sem a linha esperada no texto~ END", "    END"]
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
    from lojas_itens import Leitor
    l = Leitor(jogo)
    nome = lambda b: (l.txt(struct.unpack_from("<i", b, 8)[0]) or "").strip()  # noqa: E731
    base = {a: l.ler(a, "spl") for a in REGRAS}
    if fora := [a for a, r in REGRAS.items() if not segue(base[a], r)]:
        raise SystemExit(f"nao seguem a duracao velha (ja tem o componente, ou um mod mudou): {' '.join(fora)}")
    dono = {nome(b).lower(): a for a, b in base.items()}
    achadas = {a: (a, b) for a, b in base.items()}
    for n in l.nomes("spl"):
        if n in base:
            continue
        b = l.ler(n, "spl")
        if b[:4] != b"SPL " or len(b) < 0x72 or struct.unpack_from("<H", b, 0x1C)[0] not in (1, 2):
            continue
        a = dono.get(nome(b).lower())
        if a and segue(b, REGRAS[a]):
            achadas[n] = (a, b)
    ref = {n: struct.unpack_from("<i", b, 0x50)[0] for n, (_, b) in achadas.items()}
    itens = pergaminhos(l, {a: ref[a] for a in REGRAS})
    return [dict(arq=n, nome=nome(b), copia=n != a, linha=linha_nova(l.txt(ref[n]) or "", REGRAS[a].texto), itens=sorted(itens.get(n, [])), **REGRAS[a]._asdict())
            for n, (a, b) in sorted(achadas.items())]


def regra(c):
    return Regra(*(c[x] for x in Regra._fields))


def conferir(ler, texto, casos):
    """os erros do jogo instalado: duracao em cada nivel ate o 40, linha do texto e pergaminho"""
    erros = []
    for c in casos:
        b, r = ler(c["arq"], "spl"), regra(c)
        if (tem := perfil(b)) != (quer := [(n, r.nova(n)) for n in degraus(r, ATE)]):
            erros.append(f"{c['arq']}: duracoes erradas {[x for x in tem if x not in quer][:4]}, {len(tem)} niveis de {len(quer)}")
        t = struct.unpack_from("<i", b, 0x50)[0]
        if c["linha"] and c["linha"][1] not in texto(t).replace("\r", "").split("\n"):
            erros.append(f"{c['arq']}: o texto nao diz {c['texto']}")
        erros += [f"{i}: o pergaminho nao tem o texto da {c['arq']}" for i in c["itens"] if struct.unpack_from("<i", ler(i, "itm"), 0x54)[0] != t]
    return erros


def so_a_duracao(a, d, r):
    """cada habilidade nova e a velha do mesmo nivel (ou a ultima) com o prazo trocado, e nada mais? Refeito aqui em Python, sem usar o .tph"""
    ha, hd = habilidades(a), habilidades(d)
    oa, od = (struct.unpack_from("<I", x, 0x64)[0] for x in (a, d))
    ca, cd = bytearray(a[:0x72]), bytearray(d[:0x72])
    for x in (ca, cd):
        x[0x50:0x54] = bytes(4)
        x[0x68:0x6E] = bytes(6)  # quantas habilidades e onde comecam os efeitos
    if ca != cd or len(d) != od + 0x28 * len(hd) + 0x30 * sum(len(fx) for _, fx in hd):
        return False
    usados = [p for _, fx in hd for p in fx]
    if len(set(usados)) != len(usados):
        return False
    for k, (n, fx) in enumerate(hd):
        j = min(k, len(ha) - 1)
        x, y = bytearray(a[oa + 0x28 * j:oa + 0x28 * (j + 1)]), bytearray(d[od + 0x28 * k:od + 0x28 * (k + 1)])
        for z in (x, y):
            z[0x10:0x12] = z[0x20:0x22] = bytes(2)
        if x != y or len(fx) != len(ha[j][1]):
            return False
        for p, q in zip(ha[j][1], fx):
            e = bytearray(a[p:p + 0x30])
            if e[0xC] in PRAZO:
                struct.pack_into("<i", e, 0xE, efeito_novo(prazo(a, p), r.velha(ha[j][0]), r.nova(n)))
            if e != d[q:q + 0x30]:
                return False
    return True


def provar(jogo, casos):
    def julgar(velho, novo):
        erros = conferir(lambda n, e: novo[0][f"{n}.{e}"], lambda r: novo[1][r], casos)
        for c in casos:
            if not so_a_duracao(velho[0][c["arq"] + ".spl"], novo[0][c["arq"] + ".spl"], regra(c)):
                erros.append(f"{c['arq']}: mudou mais do que a duracao")
            if c["linha"] and not so_a_linha(velho, novo, c["arq"], c["linha"]):
                erros.append(f"{c['arq']}: mudou mais do que a linha da duracao")
        return erros
    erros = miniatura(jogo, gerar(casos), arquivos(casos), julgar, "duracao_do_livro:")
    print(f"{len(casos)} magias ({sum(c['copia'] for c in casos)} copias), {sum(len(c['itens']) for c in casos)} pergaminhos, {len(erros)} erros", *erros[:12], sep="\n")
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
        JSON.write_text(json.dumps(casos, ensure_ascii=False, indent=1), encoding="utf-8")
        TPH.write_text(gerar(casos), encoding="utf-8")
        for c in casos:
            print(f"{c['arq']:9} {c['nome']}: {c['linha']}{' (copia)' if c['copia'] else ''} {' '.join(c['itens'])}")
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
