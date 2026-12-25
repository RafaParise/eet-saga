#!/usr/bin/env python3
"""itens_iwd.py - monta o mod itens_iwd: devolve ao EET os itens que o Icewind Dale EE entrega e a conversao iwd1_eet perdeu (P48, 23/12/2026).

  python3 ferramentas/itens_iwd.py                      so mostra o que montaria
  python3 ferramentas/itens_iwd.py --aplicar            monta em ~/Jogos/EET/_instaladores/itens-iwd/itens_iwd
  python3 ferramentas/itens_iwd.py --conferir JOGO      o que o mod devolve esta la? (so le)
  --iwd PASTA (o Icewind Dale EE comprado)   --saida PASTA
Instala-se pelo WeiDU depois do iwd1_eet. Os arquivos sao de jogo comprado: nunca a git, Duet ou IA externa.

Nenhum item e inventado: arquivo, linha de sorteio, bau e dono sao os do original; medida em docs/MODS-IWD-E-NPC.md. So acrescenta, com duas
excecoes que tambem vem do original: a besta comum de 8 criaturas e 1 bau volta a ser a linha de sorteio dela (3 chances em 4 de ser a comum),
e o Quinn do BG1 recupera a ficha que o iwdfixpack trocou pela do Quinn de Kuldahar (59 PV em vez de 7).
Se um arquivo de item ja existir no jogo, fica o do jogo. Saida 0 = ok; 1 = falta algo.
"""
import argparse
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor, res  # noqa: E402
from vozes_jogador import IDIOMAS, IWD, leitor_tlk  # noqa: E402

SAIDA = Path.home() / "Jogos/EET/_instaladores/itens-iwd"
MOD = "itens_iwd"
ITENS = ("ubswd1a ushld2b u1ham2a umstr2a umstr2b uspot2a uspot2b uhalb3a uhalb3b u2hax2a u2hax3a ulbow4a ulbow4b uhalb5a udart5a "
         "hqarow hqbolt hqhxbow hqlxbow").split()
EXTRAS = [("#eff_m08", "wav"), ("#eff_m16", "wav"), ("ibolt08", "bam")]
# linha que o EET ja tem -> o item que sumiu dela
SOMAR = [("DE6TRES", "zzz6bc"), ("LD1TRES", "uhalb5a"), ("RNGP1", "hqbolt"), ("RNGP2", "hqbolt"), ("RNGP4", "udart5a"),
         ("AROW_P1", "hqarow"), ("AROW_P2", "hqarow")]
# linha que o EET nao tem -> a do original
LINHAS = {"EC1TRES": "rndtre14", "TG4TRES": "rndtre47", "TG5TRES": "rndtre48", "DE5TRES": "rndtre11", "UD6TRES": "rndtre58",
          "EXTRES3": "rndtre77", "RNDTRE87": "rndtre87", "RNDTRE88": "rndtre88", "RNDTRE89": "rndtre89"}
TROCA = {"plat02": "zplat02z"}  # no EET, plat02 e a Armadura de Fallorain, do BG
BAUS = [("id3503", 2151, 434, "EC1TRES"), ("id3602", 1472, 1684, "TG4TRES"), ("id4001", 553, 873, "TG5TRES"), ("id9717", 1751, 522, "RNDTRE89")]
# (criatura, item, cargas, lugar)
DONOS = [("kelly", "UD6TRES", (0, 0, 0), "INV"), ("alpheus", "EXTRES3", (0, 0, 0), "WEAPON1"), ("highsumm", "bdsumst", (1, 15, 0), "INV")]
CAMPEAO = ("id4005", 3341, 2524, "yuchamp", "cdyucham", "DE5TRES")
BESTAS = [("xbow01", "RNDTRE87", ["presfig", "sawarbw"]), ("xbow04", "RNDTRE88", ["drowvan", "saclerbw", "saeguard", "sarguard", "sarpries", "whitcomb"])]
BAU_BESTA = ("id9109", 476, 207, "xbow04", "RNDTRE88")
# (posicao, tamanho, valor do BG, valor errado)
QUINN = [(0x14, 4, 15, 600), (0x24, 2, 7, 59), (0x26, 2, 7, 59), (0x46, 2, 10, 1), (0x48, 2, 10, 7), (0x52, 1, 20, 14), (0x54, 1, 16, 8),
         (0x55, 1, 17, 11), (0x56, 1, 18, 10), (0x57, 1, 20, 12), (0x58, 1, 19, 11)]


def textos_do_item(d):
    """[(posicao no .itm, strref)] que mudam de numero de um jogo para o outro."""
    v = [(o, struct.unpack_from("<i", d, o)[0]) for o in (0x08, 0x0C, 0x50, 0x54)]
    fx, = struct.unpack_from("<I", d, 0x6A)
    for p in range(fx, len(d) - 47, 48):
        op, = struct.unpack_from("<H", d, p)
        if op in (139, 319):  # texto na tela; nome do grupo que nao pode usar
            o = p + (4 if op == 139 else 44)
            v.append((o, struct.unpack_from("<i", d, o)[0]))
    return [(o, r) for o, r in v if r > 0]


def linha_original(l, nome):
    """Itens da linha, na ordem e com as repeticoes (que sao a chance de cada um)."""
    for t in l.ler("rndtres", "2da").decode("latin-1").splitlines()[3:]:
        p = t.lower().split()
        if p and p[0] == nome:
            return [TROCA.get(x, x) for x in p[1:] if x != "*"]
    raise SystemExit(f"o original nao tem a linha {nome}")


def planejar(l):
    itens = {i: l.ler(i, "itm") for i in ITENS}
    ruins = [i for i, d in itens.items() if d[:4] != b"ITM "]
    extras = {(n, e): l.ler(n, e) for n, e in EXTRAS}
    ruins += [n for (n, _e), d in extras.items() if not d]
    if ruins:
        raise SystemExit(f"o IWD nao tem: {', '.join(ruins)}")
    return {"itens": itens, "extras": extras, "linhas": {novo: linha_original(l, velho) for novo, velho in LINHAS.items()}}


def numerar(plano):
    """{strref do IWD: numero no .tra}"""
    refs = sorted({r for d in plano["itens"].values() for _o, r in textos_do_item(d)})
    return {r: 100 + i for i, r in enumerate(refs)}


def tra(plano, iwd, lingua):
    m = leitor_tlk(iwd / f"lang/{lingua}/dialog.tlk")
    arq_f = iwd / f"lang/{lingua}/dialogf.tlk"
    f = leitor_tlk(arq_f) if arq_f.is_file() else m
    v = ["@1 = ~Itens que a conversao do Icewind Dale perdeu~" if lingua == "pt_BR" else "@1 = ~Items lost in the Icewind Dale conversion~"]
    for ref, n in numerar(plano).items():
        a, b = (x(ref)[1].replace(" de de ", " de ") for x in (m, f))  # erro de digitacao do original
        v.append(f"@{n} = ~~~~~{a}~~~~~" + (f" ~~~~~{b}~~~~~" if b != a else ""))
    return "\n".join(v) + "\n"


# ADD_AREA_ITEM conta os baus a partir de 1 (visto em 23/12: com 0 o item cai no bau vizinho)
FUNCOES = r"""
DEFINE_PATCH_FUNCTION uv_bau INT_VAR x = 0 y = 0 STR_VAR item = ~~ velho = ~~ BEGIN // velho vazio = acrescenta; senao, troca
  READ_LONG 0x70 uv_o READ_SHORT 0x74 uv_n READ_LONG 0x78 uv_i
  SET uv_achou = 0 SET uv_qual = 0
  FOR (uv_k = 0; uv_k < uv_n; ++uv_k) BEGIN
    READ_SHORT (uv_o + 192 * uv_k + 0x20) uv_x READ_SHORT (uv_o + 192 * uv_k + 0x22) uv_y
    PATCH_IF uv_x = x AND uv_y = y BEGIN SET uv_achou += 1 SET uv_qual = uv_k END
  END
  PATCH_IF uv_achou != 1 BEGIN PATCH_FAIL ~%SOURCE_FILE%: %uv_achou% baus em %x%,%y%~ END
  PATCH_IF ~%velho%~ STRING_EQUAL ~~ BEGIN
    LPF ADD_AREA_ITEM INT_VAR container_to_add_to = uv_qual + 1 STR_VAR item_to_add = EVAL ~%item%~ END
  END ELSE BEGIN
    READ_LONG (uv_o + 192 * uv_qual + 0x40) uv_1 READ_LONG (uv_o + 192 * uv_qual + 0x44) uv_q
    LPF uv_trocar INT_VAR de = uv_i + 20 * uv_1 n = uv_q STR_VAR item = EVAL ~%item%~ velho = EVAL ~%velho%~ END
  END
END
DEFINE_PATCH_FUNCTION uv_trocar INT_VAR de = 0 n = 0 STR_VAR item = ~~ velho = ~~ BEGIN
  SET uv_t = 0
  FOR (uv_j = 0; uv_j < n; ++uv_j) BEGIN
    READ_ASCII (de + 20 * uv_j) uv_r (8) NULL
    PATCH_IF ~%uv_r%~ STRING_EQUAL_CASE ~%velho%~ BEGIN WRITE_ASCIIE (de + 20 * uv_j) ~%item%~ (8) SET uv_t += 1 END
  END
  PATCH_IF uv_t != 1 BEGIN PATCH_FAIL ~%SOURCE_FILE%: %uv_t% vez(es) %velho%~ END
END
"""


def tp2(plano):
    num, s = numerar(plano), []
    s += [f"// {MOD} - gerado por ferramentas/itens_iwd.py; nao editar.", f"BACKUP ~{MOD}/backup~", "AUTHOR ~Rafael e Univo~", "VERSION ~v1~", ""]
    s += [f"LANGUAGE ~{nome}~ ~{l.lower()}~ ~{MOD}/tra/{l.lower()}/setup.tra~" for nome, l in IDIOMAS]
    s += ["", "BEGIN @1 DESIGNATED 0 LABEL ~itens_iwd-perdidos~", "REQUIRE_PREDICATE GAME_IS ~eet~ ~EET~",
          "REQUIRE_PREDICATE FILE_EXISTS_IN_GAME ~id9717.are~ ~IWD1_EET~", FUNCOES]
    for n, e in plano["extras"]:
        s.append(f"ACTION_IF NOT FILE_EXISTS_IN_GAME ~{n}.{e}~ BEGIN COPY ~{MOD}/arquivos/{n}.{e}~ ~override~ END")
    for i, d in plano["itens"].items():
        s.append(f"ACTION_IF NOT FILE_EXISTS_IN_GAME ~{i}.itm~ BEGIN COPY ~{MOD}/arquivos/{i}.itm~ ~override~")
        s += [f"  SAY {o:#x} @{num[r]}" for o, r in textos_do_item(d)]
        s.append("END")
    usados = sorted({x for v in plano["linhas"].values() for x in v} | {i for _l, i in SOMAR} | {"bdsumst"})
    s.append(f"ACTION_FOR_EACH uv_i IN {' '.join(usados)} BEGIN\n  ACTION_IF NOT FILE_EXISTS_IN_GAME ~%uv_i%.itm~ BEGIN FAIL ~falta %uv_i%.itm~ END\nEND")
    s += ["", "COPY_EXISTING ~rndtres.2da~ ~override~"]
    for l, i in SOMAR:
        s += [f"  COUNT_REGEXP_INSTANCES ~^{l}[ %TAB%][^*%WNL%]*\\*~ uv_n",
              f"  PATCH_IF uv_n != 1 BEGIN PATCH_FAIL ~rndtres: linha {l} sem lugar~ END",
              f"  REPLACE_TEXTUALLY ~^\\({l}[ %TAB%][^*%WNL%]*\\)\\*~ ~\\1{i} ~"]
    for l in plano["linhas"]:
        s += [f"  COUNT_REGEXP_INSTANCES ~^{l}[ %TAB%]~ uv_n", f"  PATCH_IF uv_n != 0 BEGIN PATCH_FAIL ~rndtres ja tem {l}~ END"]
    s += [f"APPEND ~rndtres.2da~ ~{l} {' '.join(v + ['*'] * (40 - len(v)))}~" for l, v in plano["linhas"].items()] + [""]
    for a, x, y, item in BAUS:
        s.append(f"COPY_EXISTING ~{a}.are~ ~override~ LPF uv_bau INT_VAR x = {x} y = {y} STR_VAR item = ~{item}~ END")
    a, x, y, velho, novo = BAU_BESTA
    s.append(f"COPY_EXISTING ~{a}.are~ ~override~ LPF uv_bau INT_VAR x = {x} y = {y} STR_VAR item = ~{novo}~ velho = ~{velho}~ END")
    for c, item, q, lugar in DONOS:
        s.append(f"COPY_EXISTING ~{c}.cre~ ~override~ ADD_CRE_ITEM ~{item}~ #{q[0]} #{q[1]} #{q[2]} ~NONE~ ~{lugar}~")
    a, x, y, velho, novo, item = CAMPEAO
    s += [f"COPY_EXISTING ~{velho}.cre~ ~override/{novo}.cre~ ADD_CRE_ITEM ~{item}~ #0 #0 #0 ~NONE~ ~INV~", f"COPY_EXISTING ~{a}.are~ ~override~",
          "  READ_LONG 0x54 uv_o READ_SHORT 0x58 uv_n SET uv_t = 0", "  FOR (uv_k = 0; uv_k < uv_n; ++uv_k) BEGIN", "    SET uv_p = uv_o + 272 * uv_k",
          "    READ_SHORT (uv_p + 0x20) uv_x READ_SHORT (uv_p + 0x22) uv_y READ_ASCII (uv_p + 0x80) uv_c (8) NULL",
          f"    PATCH_IF uv_x = {x} AND uv_y = {y} AND ~%uv_c%~ STRING_EQUAL_CASE ~{velho}~ BEGIN WRITE_ASCIIE (uv_p + 0x80) ~{novo}~ (8) SET uv_t += 1 END",
          "  END", f"  PATCH_IF uv_t != 1 BEGIN PATCH_FAIL ~{a}: %uv_t% campeoes em {x},{y}~ END"]
    for velho, novo, cres in BESTAS:
        s += [f"COPY_EXISTING ~{c}.cre~ ~override~ READ_LONG 0x2bc uv_o READ_LONG 0x2c0 uv_q "
              f"LPF uv_trocar INT_VAR de = uv_o n = uv_q STR_VAR item = ~{novo}~ velho = ~{velho}~ END" for c in cres]
    s += ["", "COPY_EXISTING ~quinn.cre~ ~override~ // so se ainda estiver com a ficha do outro Quinn", "  READ_SHORT 0x26 uv_pv", "  PATCH_IF uv_pv = 59 BEGIN"]
    s += [f"    WRITE_{ {1: 'BYTE', 2: 'SHORT', 4: 'LONG'}[t] } {o:#x} {certo}" for o, t, certo, _e in QUINN] + ["  END", "BUT_ONLY", ""]
    return "\n".join(s)


def montar(plano, iwd, saida):
    mod, tmp = saida / MOD, saida / (MOD + ".tmp")
    shutil.rmtree(tmp, ignore_errors=True)
    (tmp / "arquivos").mkdir(parents=True)
    for i, d in plano["itens"].items():
        (tmp / "arquivos" / f"{i}.itm").write_bytes(d)
    for (n, e), d in plano["extras"].items():
        (tmp / "arquivos" / f"{n}.{e}").write_bytes(d)
    for _, l in IDIOMAS:
        (tmp / "tra" / l.lower()).mkdir(parents=True)
        (tmp / "tra" / l.lower() / "setup.tra").write_text(tra(plano, iwd, l), encoding="utf-8")
    (tmp / f"{MOD}.tp2").write_text(tp2(plano), encoding="utf-8")
    shutil.rmtree(mod, ignore_errors=True)
    tmp.rename(mod)
    return mod


def bau(d, x, y):
    """Itens do bau que fica em (x, y)."""
    o, n = struct.unpack_from("<IH", d, 0x70)
    oi, = struct.unpack_from("<I", d, 0x78)
    for p in range(o, o + 192 * n, 192):
        if struct.unpack_from("<HH", d, p + 0x20) == (x, y):
            um, q = struct.unpack_from("<II", d, p + 0x40)
            return [res(d[oi + 20 * k:oi + 20 * k + 8]) for k in range(um, um + q)]
    return []


def itens_da_cre(d):
    o, n = struct.unpack_from("<II", d, 0x2BC)
    return [res(d[o + 20 * k:o + 20 * k + 8]) for k in range(n)]


def conferir(plano, iwd, j):
    """Lista do que falta no jogo lido por `j` (um Leitor)."""
    erros, la = [], leitor_tlk(iwd / "lang/pt_BR/dialog.tlk")
    tem = {e: set(j.nomes(e)) for e in ("itm", "wav", "bam", "cre")}
    erros += [f"falta {n}.{e}" for n, e in plano["extras"] if n not in tem[e]]
    for i, d in plano["itens"].items():
        if i not in tem["itm"]:
            erros.append(f"falta {i}.itm")
            continue
        dj = j.ler(i, "itm")
        for o, r in textos_do_item(d):
            quer = la(r)[1].replace(" de de ", " de ").strip()
            achado = j.txt(struct.unpack_from("<i", dj, o)[0]) if o + 4 <= len(dj) else ""
            if achado != quer:
                erros.append(f"{i}: texto em {o:#x} e '{achado[:30]}', devia ser '{quer[:30]}'")
    linhas = {p[0].upper(): [x for x in p[1:] if x != "*"] for p in (t.split() for t in j.ler("rndtres", "2da").decode("latin-1").splitlines()[3:]) if p}
    erros += [f"linha {l} sem {i}" for l, i in SOMAR if i not in [x.lower() for x in linhas.get(l, [])]]
    erros += [f"linha {l} difere: {linhas.get(l)}" for l, v in plano["linhas"].items() if [x.lower() for x in linhas.get(l, [])] != v]
    erros += [f"{a}: bau {x},{y} sem {i}" for a, x, y, i in [*BAUS, (*BAU_BESTA[:3], BAU_BESTA[4])] if i.lower() not in bau(j.ler(a, "are"), x, y)]
    donos = [(c, i) for c, i, _q, _l in DONOS] + [(CAMPEAO[4], CAMPEAO[5])] + [(c, novo) for _v, novo, cs in BESTAS for c in cs]
    erros += [f"{c} sem {i}" for c, i in donos if c not in tem["cre"] or i.lower() not in itens_da_cre(j.ler(c, "cre"))]
    if CAMPEAO[4].encode() not in j.ler(CAMPEAO[0], "are").lower():
        erros.append(f"{CAMPEAO[0]} sem {CAMPEAO[4]}")
    if struct.unpack_from("<H", j.ler("quinn", "cre"), 0x26)[0] == 59:
        erros.append("quinn com 59 PV")
    return erros


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--iwd", type=Path, default=IWD)
    ap.add_argument("--saida", type=Path, default=SAIDA)
    modo = ap.add_mutually_exclusive_group()
    modo.add_argument("--aplicar", action="store_true")
    modo.add_argument("--conferir", type=Path, metavar="JOGO")
    a = ap.parse_args(argv)
    l = Leitor(a.iwd)
    plano = planejar(l)
    if a.conferir:
        erros = conferir(plano, a.iwd, Leitor(a.conferir))
        print("\n".join(erros[:30] + [f"{len(erros)} erro(s)"]) if erros else "ok: itens, textos, sorteios, baus e donos conferem")
        return 1 if erros else 0
    print(f"{len(plano['itens'])} itens, {len(plano['linhas'])} linhas de sorteio novas, {len(SOMAR)} completadas, "
          f"{len(BAUS) + 1} baus, {len(DONOS) + 1 + sum(len(c) for _v, _n, c in BESTAS)} criaturas, o Quinn")
    if a.aplicar:
        print(f"montado em {montar(plano, a.iwd, a.saida)}")
        return 0
    for i, d in plano["itens"].items():
        print(f"  {i:8} {l.txt(struct.unpack_from('<i', d, 12)[0])}")
    for n, v in plano["linhas"].items():
        print(f"  {n:8} {' '.join(v)}")
    print("(--aplicar monta)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
