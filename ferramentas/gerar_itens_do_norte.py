#!/usr/bin/env python3
"""gerar_itens_do_norte.py - P289: da lista aprovada (itens_do_norte.py) sai o componente 1970, mods/univo_eet/lib/itens_do_norte.tph

O que se vende e uma COPIA (uvj001...), e so ela leva a frase: no original, a equipe leria "saiu do Norte em 1323" com a peca na mao em 1281.
O motor nao tem gatilho "a loja ainda tem o item". Por isso, uma variavel por item, UVJ001...:
  0 nao veio | 11 a 14 a venda no BG1, SoD, BG2, ToB | 98 veio na volta ou foi comprado, falta tirar das lojas | 99 resolvido
Na volta, uma criatura invisivel (uvnorte) anota o que veio, da equipe e dos convidados, e so entao fecha a conta: UVNORTE1 = 1 (1a viagem), UVNORTE2 = 1 (2a). 5 = contando.
Na area de cada loja, a cada 6 s, outra criatura (uvnortc) nasce ao lado do Player1, marca 98 no que a equipe ou um convidado comprou, poe em UVNORC o numero da area e some;
so depois disso o que falta por nesta loja entra (AddStoreItem). O nao comprado passa assim ao jogo seguinte.
Medido em partida (01/01/2027, provar_itens_do_norte.py): no roteiro dessas criaturas so a PRIMEIRA acao de um bloco do meio acontece. Por isso elas so marcam o 98, e quem tira (RemoveStoreItem) e poe o 99
e o roteiro de cada area que vende o item, com Continue(), na entrada: a prateleira nunca se abre com um 98 nela.
Medido em partida (sondar_gatilhos.py, 27/12/2026): o roteiro de AREA nao enxerga [FAMILIAR], so quem tem corpo na area; e Nearest([FAMILIAR]) nunca acha ninguem: o mais proximo e [FAMILIAR].
Medido em partida (29/12/2026, sondar_estoque.py do univo-core): no AddStoreItem o estoque e a quantidade DIVIDIDA pelas cargas do 1o poder (1 de um item de 3 cargas da 0), e abrir a loja
tira quem tem estoque 0 (sumiam 9 no Ribald e 20 em Saradush). Por isso a quantidade vai multiplicada pelas cargas; o ultimo numero nao muda nada nesses itens.
Uso: python3 ferramentas/gerar_itens_do_norte.py JOGO|LISTA.json [--conferir]     LISTA: a saida de itens_do_norte.py --json (o JOGO leva 20 s); --conferir: nao grava; saida 1 se o componente nao e o que a lista manda
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from itens_do_norte import LOJAS, SAGA, levantar  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

MOD = Path(__file__).resolve().parent.parent / "mods/univo_eet"
TPH, TRA = MOD / "lib/itens_do_norte.tph", MOD / "tra/pt_br/setup.tra"
ESTADO = dict(zip(SAGA, (11, 12, 13, 14)))
AREA = {"taerum": "bg3301", "ulgoth": "bg1001", "highhedg": "bg3202", "bdwaizah": "bd3000", "bdkazzre": "bd0121", "ribald": "ar0702", "trmer04": "ar2001", "shthstor": "ar0322",
        "ohnhuegr": "oh6460", "ohnimim": "oh6460", "sarbar01": "ar5003", "hgkar01": "ar6400"}
VOLTA = {1: ("bg1001", "IWD1"), 2: ("ar0406", "IWD2")}
PREFIXO = "uvj"  # uvn102 a uvn620 ja sao 114 magias nossas (achado do univo-core); o save guarda este nome: nao trocar depois de entrar na versao do Rafael
FRASE1 = 1547  # a 1a frase no setup.tra
PERTO = ["[FAMILIAR]", *(f"{q}Nearest([FAMILIAR])" for q in ("Second", "Third", "Fourth", "Fifth", "Sixth", "Seventh", "Eighth", "Ninth", "Tenth"))]  # dois convidados e ate seis familiares sao oito aliados; com seis lugares, o mais longe ficava de fora e o unico dele ia a venda de novo (Duet, 30/12)


def grupo(tipo):
    return "joia" if tipo in ("amuleto", "anel", "botas", "cinto", "luvas", "manto") else "arma" if tipo == "arma" else "armadura"


def lojas(venda):
    """{item: {jogo: loja}}: a aprovada no jogo dele e, nos seguintes, uma do mesmo tipo de mercadoria, em rodizio"""
    vez, r = {}, {}
    for x in venda:
        g, onde = grupo(x["tipo"]), {}
        for j in SAGA[SAGA.index(x.get("sem_nivel", x["vende"])) + 1:]:  # a vez conta desde o jogo da lista de 27/12: quem o nivel da magia adiou nao troca a loja dos outros
            v = LOJAS[j][g]
            onde[j] = v[vez.get((j, g), 0) % len(v)]
            vez[j, g] = vez.get((j, g), 0) + 1
        r[x["arquivo"]] = {x["vende"]: x["loja"], **{j: s for j, s in onde.items() if SAGA.index(j) > SAGA.index(x["vende"])}}
    return r


def numeros(venda, antes):
    """{item: uvjNNN}: quem ja tinha numero fica com ele (o save do Rafael guarda o nome da copia)"""
    r = {o: c for c, o in re.findall(rf"(?m)^  ~({PREFIXO}\d{{3}}) (\S+) \d+~", antes)}
    livre = max([int(c[3:]) for c in r.values()], default=0)
    for x in sorted(venda, key=lambda x: x["arquivo"]):
        if x["arquivo"] not in r:
            livre += 1
            r[x["arquivo"]] = f"{PREFIXO}{livre:03d}"
    return r


def bloco(quando, faz, segue=True):
    return "IF\n" + "".join(f"  {q}\n" for q in quando) + "THEN\n  RESPONSE #100\n" + "".join(f"    {f}\n" for f in faz) + ("    Continue()\n" if segue else "") + "END\n\n"


def g(nome, valor, qual="Global"):
    return f'{qual}("{nome}","GLOBAL",{valor})'


def gemeos(itens):
    """{item do Norte: (outros itens do mesmo unico, no resto da saga; {(loja, gemeo)} que o controle de unicos tira)}, dos roteiros dele (componentes 300 e 830); achado do univo-core"""
    por = {}
    for f in ("unicos", "unicos2", "bestas_unicas"):
        for t in (MOD / f"lib/{f}.baf").read_text(encoding="utf-8").split("\nEND"):
            m = re.search(r"IF // (.*)", t)
            if m:
                quem, tira = por.setdefault(m[1].strip(), (set(), set()))
                quem |= set(re.findall(r'PartyHasItem\("([^"]+)"', t))
                tira |= set(re.findall(r'RemoveStoreItem\("([^"]+)","([^"]+)"', t))
    return {i: (sorted(q - itens), sorted(x for x in tira if x[1] in q - itens)) for q, tira in por.values() for i in q & itens if q - itens}


def roteiros(out):
    """{nome: BAF} da criatura que conta (uvnorte) e de cada area de loja ou de volta, e {item: copia}"""
    venda = [x for x in out if x["loja"]]
    antes = TPH.read_text(encoding="utf-8") if TPH.exists() else ""
    n, onde = numeros(venda, antes), lojas(venda)
    iguais = {x["arquivo"]: [y["arquivo"] for y in out if y["igual_a"] == x["arquivo"] and not y["encomenda"]] for x in venda}
    gem = gemeos(set(iguais))
    def com_eles(ks):  # a equipe (e a bolsa, se o motor olhar) ou um convidado, que tem alianca de familiar
        tem = [f'PartyHasItem("{i}")' for i in ks] + [f'HasItem("{i}",{q})' for i in ks for q in PERTO]
        return [f"OR({len(tem)})", *("  " + t for t in tem)]
    conta, compra, areas = "", "", {}
    for v, (area, jogo) in VOLTA.items():
        areas[area] = bloco([g(f"UVVOLTOU{v}", 1), g(f"UVNORTE{v}", 0)], [g(f"UVNORTE{v}", 5, "SetGlobal"), 'CreateCreatureObject("uvnorte",Player1,0,0,0)'])
        for x in venda:
            if jogo not in x["jogos"]:
                continue
            c, k = n[x["arquivo"]].upper(), iguais[x["arquivo"]]
            conta += bloco([g(f"UVNORTE{v}", 5), "!" + g(c, 99), "!" + g(c, 98), *com_eles(k)], [g(c, 98, "SetGlobal")], False)
        conta += bloco([g(f"UVNORTE{v}", 5)], [g(f"UVNORTE{v}", 1, "SetGlobal"), "DestroySelf()"], False)
    for x in venda:
        c = n[x["arquivo"]]
        abre = [g(f"UVNORTE{v}", 1) for v, (_, jogo) in VOLTA.items() if jogo in x["jogos"]]
        # comprado num jogo, sai tambem da prateleira dos outros: a EET deixa voltar, e a copia do jogo anterior seguia la (Duet, 30/12)
        some = [f'RemoveStoreItem("{q}","{c}",1)' for q in onde[x["arquivo"]].values()]
        for j, s in onde[x["arquivo"]].items():
            e = ESTADO[j]
            outros, tira = gem.get(x["arquivo"], ((), ()))
            venda_aberta = [g(c.upper(), 10, "GlobalGT"), g(c.upper(), 98, "GlobalLT")]
            if j == x["vende"]:  # uma vez por item, seja qual for a loja em que ele esta
                compra += bloco([*venda_aberta, *com_eles([c])], [g(c.upper(), 98, "SetGlobal")], False)
            t = bloco([g(c.upper(), 98)], [g(c.upper(), 99, "SetGlobal"), *some, *(f'RemoveStoreItem("{q}","{i}",1)' for q, i in tira)])
            for i in outros:  # a equipe ja tem o mesmo unico com outro codigo
                t += bloco([*venda_aberta, g(f"uv_ja_{i}", 1)], [g(c.upper(), 99, "SetGlobal"), *some])
            t += bloco([g("UVNORC", list(AREA.values()).index(AREA[s]) + 1), g(c.upper(), e, "GlobalLT"), *([f"OR({len(abre)})"] if len(abre) > 1 else []), *abre, *(g(f"uv_ja_{i}", 0) for i in outros)],
                       [g(c.upper(), e, "SetGlobal"), f'AddStoreItem("{s}","{c}",{QUANTOS.get(x["arquivo"], 1) * x["cargas"]},1)'])
            areas[AREA[s]] = areas.get(AREA[s], "") + t
    for a in dict.fromkeys(AREA.values()):
        k = list(AREA.values()).index(a) + 1
        compra += bloco([f'AreaCheck("{a.upper()}")'], [g("UVNORC", k, "SetGlobal"), "DestroySelf()"], False)
        areas[a] = areas.get(a, "") + bloco(["OR(2)", *("  " + g(f"UVNORTE{v}", 1) for v in VOLTA), '!GlobalTimerNotExpired("UVNORT","GLOBAL")'],
                                            ['SetGlobalTimer("UVNORT","GLOBAL",6)', 'CreateCreatureObject("uvnortc",Player1,0,0,0)'])
    return {"uvnorte": conta, "uvnortc": compra + bloco(["True()"], ["DestroySelf()"], False), **areas}, n


QUANTOS = {}
CONTAM = ("uvnorte", "uvnortc")  # as criaturas sem corpo: a da volta e a da compra


def componente(out):
    venda = sorted((x for x in out if x["loja"]), key=lambda x: x["arquivo"])
    frases = sorted({x["frase"] for x in venda})
    baf, n = roteiros(out)
    t = """// itens_do_norte.tph - P289 (Rafael, 27/12/2026: "eu aprovo todos eles"): o que so existe nos dois Icewind Dale e nao veio na volta aparece a venda no resto da saga
// GERADO por ferramentas/gerar_itens_do_norte.py, de onde se le o porque de cada parte. Nao editar a mao. Lista aprovada: docs/ITENS-DO-NORTE.md
// O original nao muda em nada; a copia (uvjNNN) leva a frase no fim da descricao. Rodar duas vezes da no mesmo.
"""
    for nome, texto in baf.items():
        t += f"<<<<<<<< .../uvn-{nome}.baf\n{texto}>>>>>>>>\n"
    t += "ACTION_FOR_EACH uv_l IN\n" + "".join(f"  ~{n[x['arquivo']]} {x['arquivo']} {FRASE1 + frases.index(x['frase'])}~\n" for x in sorted(venda, key=lambda x: n[x["arquivo"]]))
    t += """BEGIN
  OUTER_PATCH_SAVE uv_c ~%uv_l%~ BEGIN REPLACE_TEXTUALLY EVALUATE_REGEXP ~ .*~ ~~ END
  OUTER_PATCH_SAVE uv_o ~%uv_l%~ BEGIN REPLACE_TEXTUALLY EVALUATE_REGEXP ~^[^ ]* \\([^ ]*\\) .*~ ~\\1~ END
  OUTER_PATCH_SAVE uv_f ~%uv_l%~ BEGIN REPLACE_TEXTUALLY EVALUATE_REGEXP ~.* ~ ~~ END
  ACTION_IF NOT FILE_EXISTS_IN_GAME ~%uv_o%.itm~ BEGIN FAIL ~falta o item %uv_o%, da lista aprovada do P289~ END
  COPY_EXISTING ~%uv_o%.itm~ ~override/%uv_c%.itm~
    READ_SLONG 0x54 uv_s
    PATCH_IF uv_s >= 0 BEGIN READ_STRREF 0x54 uv_t END ELSE BEGIN SPRINT uv_t ~~ END
    PATCH_IF STRING_LENGTH ~%uv_t%~ = 0 BEGIN READ_STRREF 0x50 uv_t END
    PATCH_IF STRING_LENGTH ~%uv_t%~ = 0 BEGIN PATCH_FAIL ~%uv_o%: sem descricao~ END
    SPRINT uv_frase (AT uv_f)
    SAY_EVALUATED 0x54 ~%uv_t%%LNL%%LNL%%uv_frase%~
    // efeito que cita o proprio item passa a citar a copia; o 318 e o 324 so quando nao ha magia com esse nome
    READ_LONG 0x64 uv_ho  READ_SHORT 0x68 uv_hn  READ_LONG 0x6a uv_eo  READ_SHORT 0x70 uv_en
    FOR (uv_i = 0; uv_i < uv_hn; ++uv_i) BEGIN READ_SHORT (uv_ho + 0x38 * uv_i + 0x1e) uv_x  uv_en += uv_x END
    FOR (uv_i = 0; uv_i < uv_en; ++uv_i) BEGIN
      READ_SHORT (uv_eo + 0x30 * uv_i) uv_op
      READ_ASCII (uv_eo + 0x30 * uv_i + 0x14) uv_r (8) NULL
      PATCH_IF ~%uv_r%~ STRING_EQUAL_CASE ~%uv_o%~ AND (uv_op = 111 OR uv_op = 112 OR uv_op = 122 OR uv_op = 123 OR uv_op = 143 OR ((uv_op = 318 OR uv_op = 324) AND NOT FILE_EXISTS_IN_GAME ~%uv_o%.spl~)) BEGIN
        WRITE_ASCIIE (uv_eo + 0x30 * uv_i + 0x14) ~%uv_c%~ #8
      END
    END
END
// as tabelas que conhecem o item pelo codigo: o que nao se soma (ITEMEXCL), o nome dos poderes (TOOLTIP) e o item que fala (ITEMDIAL); achado do univo-core
ACTION_FOR_EACH uv_tab IN itemexcl tooltip itemdial BEGIN
  COPY_EXISTING ~%uv_tab%.2da~ ~override~
    PATCH_FOR_EACH uv_l IN @@ITENS@@ BEGIN
      INNER_PATCH_SAVE uv_c ~%uv_l%~ BEGIN REPLACE_TEXTUALLY EVALUATE_REGEXP ~ .*~ ~~ END
      INNER_PATCH_SAVE uv_o ~%uv_l%~ BEGIN REPLACE_TEXTUALLY EVALUATE_REGEXP ~^[^ ]* ~ ~~ END
      COUNT_REGEXP_INSTANCES ~^%uv_c%[ %TAB%]~ uv_ja
      PATCH_IF uv_ja = 0 BEGIN REPLACE_TEXTUALLY EVALUATE_REGEXP ~^%uv_o%\\([ %TAB%].*\\)$~ ~%uv_o%\\1%WNL%%uv_c%\\1~ END
    END
  BUT_ONLY
END
"""
    for q in CONTAM:
        t += f"COPY_EXISTING ~cutspy.cre~ ~override/{q}.cre~\n  WRITE_ASCII 0x248 ~{q}~ #8\n  WRITE_ASCII 0x280 ~{q}~ #32\nACTION_IF NOT FILE_EXISTS_IN_GAME ~{q}.bcs~ BEGIN EXTEND_TOP ~{q}.bcs~ ~.../uvn-{q}.baf~ END\n"
    t = t.replace("@@ITENS@@", " ".join(f"~{n[x['arquivo']]} {x['arquivo']}~" for x in venda))
    for nome in baf:
        if nome not in CONTAM:
            t += f"ACTION_IF NOT FILE_EXISTS_IN_GAME ~{nome}.bcs~ BEGIN FAIL ~falta o roteiro {nome}~ END\nACTION_IF NOT FILE_CONTAINS_EVALUATED (~{nome}.bcs~ ~UV\\(NORTE\\|J[0-9]\\)~) BEGIN EXTEND_TOP ~{nome}.bcs~ ~.../uvn-{nome}.baf~ END\n"
    return t, "".join(f"@{FRASE1 + i} = ~{f}~\n" for i, f in enumerate(frases))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--conferir", action="store_true")
    a = ap.parse_args(argv)
    out = json.loads(a.jogo.read_text(encoding="utf-8")) if a.jogo.suffix == ".json" else levantar(Leitor(a.jogo))[0]
    out = [x for x in out if not re.match(rf"{PREFIXO}\d{{3}}$", x["arquivo"])]
    tph, frases = componente(out)
    tra = TRA.read_text(encoding="utf-8")
    if a.conferir:
        ruim = (not TPH.exists() or TPH.read_text(encoding="utf-8") != tph) + (frases not in tra)
        print("igual a lista" if not ruim else "DIFERE da lista aprovada: gerar de novo")
        return int(bool(ruim))
    TPH.write_text(tph, encoding="utf-8")
    tra = re.sub(r"(?m)^@15[4-9]\d = ~Saiu do .*~\n", "", tra).rstrip("\n") + "\n"
    if "@1546 " not in tra:
        tra += "@1546 = ~O que ficou no Vale do Vento Gelado aparece à venda no resto da saga, em lojas certas e com a história de como saiu do Norte~\n"
    TRA.write_text(tra + frases, encoding="utf-8")
    print(f"{sum(bool(x['loja']) for x in out)} itens, {frases.count('@')} frases, {len(tph) // 1024} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
