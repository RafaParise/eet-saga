#!/usr/bin/env python3
"""vozes_jogador.py - monta o mod vozes_iwd: as 30 vozes de jogador do Icewind Dale 1 para o EET (23/12/2026). So SOMA vozes.

  python3 ferramentas/vozes_jogador.py                      so mostra o que montaria
  python3 ferramentas/vozes_jogador.py --aplicar            monta em ~/Jogos/EET/_instaladores/vozes-iwd/vozes_iwd
  python3 ferramentas/vozes_jogador.py --conferir PASTA_DO_JOGO   os sons, a CHARSND e as falas estao la? (so le)
  --iwd PASTA (o Icewind Dale EE comprado)   --saida PASTA
Quem instala e quem desfaz e o instalar_mods.py (passo vozes-iwd). Os sons sao de jogo comprado: nunca a git, Duet ou IA externa.

As female1-3 e male1-3 do IWD tem o nome das do BG2, mas sao outras gravacoes: entram como iwfeml1-3 e iwmale1-3.
O motor le a fala na coluna da CHARSND.2DA e o som na propria fala do dialog.tlk; por isso cada fala leva o nome do som.
Saida 0 = ok; 1 = falta algo.
"""
import argparse
import re
import shutil
import struct
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
IWD = AQUI.parent / "Icewind Dale Enhanced Edition"
SAIDA = Path.home() / "Jogos/EET/_instaladores/vozes-iwd"
MOD = "vozes_iwd"
NOVOS = {f"{de}{n}": f"{para}{n}" for de, para in (("female", "iwfeml"), ("male", "iwmale")) for n in (1, 2, 3)}
RE_CONJUNTO = re.compile(r"(?:fe)?male[1-9]|[mf](?:fight|mage|thief)[1-9]", re.I)
TIPO_2DA = 0x3F4
IDIOMAS = [("English", "en_US"), ("Portugues do Brasil", "pt_BR")]


def ler_do_bif(jogo, nome, tipo=TIPO_2DA):
    """Um recurso do jogo, direto do chitin.key e do .bif sem compressao."""
    k = (jogo / "chitin.key").read_bytes()
    _, nr, obif, ores = struct.unpack_from("<IIII", k, 8)
    for i in range(nr):
        n, t, loc = struct.unpack_from("<8sHI", k, ores + 14 * i)
        if t == tipo and n.rstrip(b"\0").decode("latin1").upper() == nome.upper():
            break
    else:
        raise SystemExit(f"{jogo}: {nome} nao esta no chitin.key")
    _, onome, tam, _ = struct.unpack_from("<IIHH", k, obif + 12 * (loc >> 20))
    arq = k[onome:onome + tam].rstrip(b"\0").decode("latin1").replace("\\", "/").lower()
    bif = next((p for p in jogo.rglob("*") if p.suffix.lower() == ".bif" and p.as_posix().lower().endswith("/" + arq)), None)
    if bif is None:
        raise SystemExit(f"{jogo}: falta {arq}")
    d = bif.read_bytes()
    if d[:8] != b"BIFFV1  ":
        raise SystemExit(f"{bif}: nao e BIFF V1")
    nf, _, of = struct.unpack_from("<III", d, 8)
    for i in range(nf):
        l, o, s = struct.unpack_from("<III", d, of + 16 * i)
        if l & 0x3FFF == loc & 0x3FFF:
            return d[o:o + s]
    raise SystemExit(f"{bif}: sem {nome}")


def ler_tabela(texto):
    """{COLUNA: {linha: strref}} de uma CHARSND.2DA."""
    linhas = [l.split() for l in texto.splitlines() if l.strip()][2:]
    return {c.upper(): {int(l[0]): int(l[i + 1]) for l in linhas[1:]} for i, c in enumerate(linhas[0])}


def leitor_tlk(arq):
    """f(strref) -> (som, texto)"""
    d = arq.read_bytes()
    total, base = struct.unpack_from("<II", d, 10)

    def ler(i):
        if not 0 <= i < total:
            raise SystemExit(f"{arq}: fala {i} fora do arquivo")
        som, _, _, o, q = struct.unpack_from("<8sIIII", d, 18 + 26 * i + 2)
        return som.split(b"\0")[0].decode("latin1"), d[base + o:base + o + q].decode("utf-8")
    return ler


def sem_nota(texto):
    """O IWD deixou na legenda a nota para o ator: "[Irritated, Impatient]Vamos ficar..." Sai a nota; fala que e so nota fica."""
    return re.sub(r"\[[^\]]*\]\s*", "", texto).strip() or texto


def conjuntos(sons):
    """{conjunto: {letra: arquivo}} dos conjuntos de jogador do IWD (os bdtp* ja estao no EET)."""
    r = {}
    for f in sorted(sons.iterdir()):
        if f.suffix.lower() == ".wav" and RE_CONJUNTO.fullmatch(f.stem[:-1]):
            r.setdefault(f.stem[:-1].lower(), {})[f.stem[-1].lower()] = f
    return r


def planejar(iwd):
    """[(conjunto do IWD, nome novo, {letra: arquivo}, {linha: (strref, letra)})]"""
    tabela = ler_tabela(ler_do_bif(iwd, "CHARSND").decode("latin1"))
    ingles = leitor_tlk(iwd / "lang/en_US/dialog.tlk")
    plano = []
    for nome, sons in conjuntos(iwd / "lang/en_US/sounds").items():
        if nome.upper() not in tabela:
            raise SystemExit(f"{nome}: sem coluna na CHARSND do IWD")
        falas = {}
        for linha, ref in tabela[nome.upper()].items():
            if ref < 0:
                continue
            letra = ingles(ref)[0][-1:].lower()
            if letra not in sons:
                raise SystemExit(f"{nome}, linha {linha}: a fala {ref} pede o som '{letra}', que nao existe")
            falas[linha] = (ref, letra)
        plano.append((nome, NOVOS.get(nome, nome), sons, falas))
    return plano


def nomes_no_menu(iwd):
    """{CONJUNTO: strref} do nome que o IWD mostra na lista de vozes ("Lutadora 1"); o tipo do BGEE.LUA e 0x409."""
    lua = ler_do_bif(iwd, "BGEE", 0x409).decode("utf-8", "replace")
    return {m[1]: int(m[2]) for m in re.finditer(r"^filenames_stringrefs\['(\w+)'\] = \{(\d+)", lua, re.M)}


def tra(plano, iwd, lingua):
    normal = leitor_tlk(iwd / f"lang/{lingua}/dialog.tlk")
    arq_f = iwd / f"lang/{lingua}/dialogf.tlk"
    fem = leitor_tlk(arq_f) if arq_f.is_file() else normal
    linhas, n = ["@1 = ~Vozes de jogador do Icewind Dale~" if lingua == "pt_BR" else "@1 = ~Icewind Dale player voices~"], 1000
    for _, novo, _, falas in plano:
        for _, (ref, letra) in sorted(falas.items()):
            som = f"[{(novo + letra).upper()}]"
            m, f = sem_nota(normal(ref)[1]), sem_nota(fem(ref)[1])
            linhas.append(f"@{n} = ~~~~~{m}~~~~~ {som}" + (f" ~~~~~{f}~~~~~ {som}" if f != m else ""))
            n += 1
    nomes = nomes_no_menu(iwd)
    linhas += [f"@{100 + i} = ~IWD: {normal(nomes[nome.upper()])[1]}~" for i, (nome, *_) in enumerate(plano)]
    return "\n".join(linhas) + "\n"


def tp2(plano):
    saida = ["// vozes_iwd - gerado por ferramentas/vozes_jogador.py; nao editar. So acrescenta sons, colunas e falas.",
             f"BACKUP ~{MOD}/backup~", "AUTHOR ~Rafael e Univo~", "VERSION ~v1~", ""]
    saida += [f"LANGUAGE ~{nome}~ ~{l.lower()}~ ~{MOD}/tra/{l.lower()}/setup.tra~" for nome, l in IDIOMAS]
    saida += ["", "BEGIN @1 DESIGNATED 0 LABEL ~vozes_iwd-todas~", "REQUIRE_PREDICATE GAME_IS ~eet~ ~EET~",
              f"COPY ~{MOD}/sons~ ~lang/en_US/sounds~", ""]
    n = 1000
    for _, novo, _, falas in plano:
        numero = {linha: n + i for i, linha in enumerate(sorted(falas))}
        n += len(falas)
        saida += [f"OUTER_SET r{linha} = RESOLVE_STR_REF(@{a})" for linha, a in numero.items()]
        valores = " ".join(f"%r{l}%" if l in numero else "-1" for l in range(1, 100))
        saida += [f"APPEND_COL ~charsnd.2da~ ~$ $ {novo.upper()} {valores}~", ""]
    saida += [f"OUTER_SET nome{i} = RESOLVE_STR_REF(@{100 + i})" for i in range(len(plano))]
    lista = "%WNL%".join(f"filenames_stringrefs['{p[1].upper()}'] = {{%nome{i}%, 2}}" for i, p in enumerate(plano))
    saida += ["COPY_EXISTING ~bgee.lua~ ~override~ // o nome de cada voz na lista",
              "  COUNT_REGEXP_INSTANCES ~^filenames_stringrefs *= *{}~ achou",
              "  PATCH_IF achou != 1 BEGIN PATCH_FAIL ~bgee.lua sem filenames_stringrefs~ END",
              f"  REPLACE_TEXTUALLY ~^filenames_stringrefs *= *{{}}~ ~filenames_stringrefs={{}}%WNL%{lista}~", ""]
    return "\n".join(saida)


def montar(plano, iwd, saida):
    mod, tmp = saida / MOD, saida / (MOD + ".tmp")
    shutil.rmtree(tmp, ignore_errors=True)
    (tmp / "sons").mkdir(parents=True)
    for _, novo, sons, _ in plano:
        for letra, f in sons.items():
            shutil.copyfile(f, tmp / "sons" / f"{novo}{letra}.wav")
    for _, l in IDIOMAS:
        (tmp / "tra" / l.lower()).mkdir(parents=True)
        (tmp / "tra" / l.lower() / "setup.tra").write_text(tra(plano, iwd, l), encoding="utf-8")
    (tmp / f"{MOD}.tp2").write_text(tp2(plano), encoding="utf-8")
    shutil.rmtree(mod, ignore_errors=True)
    tmp.rename(mod)
    return mod


def conferir(plano, iwd, jogo, lingua="pt_BR"):
    """Lista do que falta no jogo: som igual ao do IWD, coluna certa e fala com o texto e o som certos."""
    erros = []
    sons = {f.name.lower(): f for f in (jogo / "lang/en_US/sounds").iterdir()}
    tabela = ler_tabela(next(f for f in (jogo / "override").iterdir() if f.name.lower() == "charsnd.2da").read_text("latin1"))
    aqui, la = leitor_tlk(jogo / f"lang/{lingua}/dialog.tlk"), leitor_tlk(iwd / f"lang/{lingua}/dialog.tlk")
    original = leitor_tlk(iwd / "lang/en_US/dialog.tlk")
    for _, novo, arqs, falas in plano:
        for letra, f in arqs.items():
            no_jogo = sons.get(f"{novo}{letra}.wav")
            if no_jogo is None or no_jogo.read_bytes() != f.read_bytes():
                erros.append(f"som {novo}{letra}.wav falta ou difere")
        col = tabela.get(novo.upper())
        if col is None:
            erros.append(f"CHARSND sem a coluna {novo.upper()}")
            continue
        for linha, ref in col.items():
            quer = falas.get(linha)
            if quer is None and ref >= 0 and aqui(ref)[0].upper().startswith("I2V"):
                continue  # fala a mais do IWD2 em linha vazia (vozes_iwd2.py confere)
            if (ref >= 0) != (quer is not None):
                erros.append(f"{novo} linha {linha}: valor {ref}")
            # fala que o IWD oficial deixou em ingles pode ter sido traduzida aqui: o som tem de ser o mesmo, o texto nao
            elif quer and aqui(ref)[0].lower() == novo + quer[1] and la(quer[0])[1] == original(quer[0])[1] and aqui(ref)[1]:
                continue
            elif quer and (aqui(ref)[0].lower(), aqui(ref)[1]) != (novo + quer[1], sem_nota(la(quer[0])[1])):
                erros.append(f"{novo} linha {linha}: fala {ref} e {aqui(ref)}")
    lua = next(f for f in (jogo / "override").iterdir() if f.name.lower() == "bgee.lua").read_text("utf-8", "replace")
    nomes = nomes_no_menu(iwd)
    for nome, novo, *_ in plano:
        m = re.findall(rf"^filenames_stringrefs\['{novo.upper()}'\] = \{{(\d+), 2\}}", lua, re.M)
        if len(m) != 1 or aqui(int(m[0]))[1] != f"IWD: {la(nomes[nome.upper()])[1]}":
            erros.append(f"{novo}: sem nome na lista de vozes")
    return erros


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--iwd", type=Path, default=IWD)
    ap.add_argument("--saida", type=Path, default=SAIDA)
    modo = ap.add_mutually_exclusive_group()
    modo.add_argument("--aplicar", action="store_true")
    modo.add_argument("--conferir", type=Path, metavar="JOGO")
    a = ap.parse_args(argv)
    plano = planejar(a.iwd)
    print(f"{len(plano)} conjuntos, {sum(len(p[2]) for p in plano)} sons, {sum(len(p[3]) for p in plano)} falas")
    if a.conferir:
        erros = conferir(plano, a.iwd, a.conferir)
        print("\n".join(erros[:20] + [f"{len(erros)} erro(s)"]) if erros else "ok: sons, colunas e falas conferem")
        return 1 if erros else 0
    if a.aplicar:
        print(f"montado em {montar(plano, a.iwd, a.saida)}")
    else:
        print("simulacao: " + ", ".join(p[1] for p in plano) + "\n(--aplicar monta)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
