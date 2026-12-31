#!/usr/bin/env python3
"""corpos_restantes.py - P377, depois do 2650: a mesma criatura com o mesmo desenho dentro do proprio Baldur's Gate e nos casos do Icewind Dale sem gemeo "_IWD"

  corpos_restantes.py COPIA --gerar      escreve mods/univo_eet/lib/corpos_restantes.tph, docs/CORPOS-RESTANTES.md e os motivos das fichas que ficam (COPIA sem este componente; com ou sem o 2650)
  corpos_restantes.py COPIA --conferir   sai 0 se toda ficha da lista esta com o corpo certo, com o passo e o porte de antes (so le; ~10 s)
O que troca: docs/corpos-restantes.json, [nome na tela, corpo de hoje, desenho certo]. O que fica, com o porque: docs/mesma-aparencia-motivos.json.
Regra da EET (30/12/2026), a mesma do 2650: muda a aparencia, nao o passo. Se o passo, o circulo ou o espaco dos dois corpos diferem, a ficha ganha um corpo de numero proprio: o ini do certo com as medidas do velho (ou o passo que a partida mediu: PASSO_MEDIDO).
Arma: so troca quem continua com a arma a vista. Vale o que o desenho tem (mesmo_corpo.nao_desenha) ou o que uma ficha do Baldur's Gate ja leva com aquele corpo.
"""
import argparse
import json
import re
import struct
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mesma_aparencia as ma  # noqa: E402
import mesmo_corpo as mc  # noqa: E402

RAIZ = mc.RAIZ
LISTA, TPH, DOC = RAIZ / "docs/corpos-restantes.json", RAIZ / "mods/univo_eet/lib/corpos_restantes.tph", RAIZ / "docs/CORPOS-RESTANTES.md"
# passo no ini do corpo novo quando copiar o do velho muda o passo na partida (medido em 31/12/2026, provar_corpos_restantes.py --so pares; corpo de numero proprio obedece: 3 da 3,5; 5 da 5,7; 7 da 7,9; o nativo nem sempre: 0x7702 com 4 da 5,7 e 0xe050 com 4 da 6,8)
PASSO_MEDIDO = {("OROG_CHIEFTAIN", "HALF_OGRE"): "7", ("GHAST", "SHADOW"): "5", ("GHAST", "LICH_BLACK"): "5", ("OGRE", "GIANT_FIRE"): "9", ("TROLL_BLUE", "TROLL"): "7"}
DO_2650 = {f"{g}_IWD": n for g, n in mc.NOVOS.items()}


def medidas(i):
    return tuple(i[m] for m in mc.MEDIDAS)


def numero_livre(gemeo, usados, tipo=""):
    """o primeiro numero livre depois do gemeo, no mesmo bloco de 256: o tipo do corpo depende do bloco.
    No monster_old o motor nao le o desenho do ini: o bloco da a familia e o ultimo digito da o bicho; so o penultimo e livre (partida de 31/12/2026: 0x7002 e 0x7F74 com o ini do meio-ogro viraram um bichinho branco,
    0x7705 nao aparecia, 0x7404 com o ini do carnical virou cachorro; 0x7010 e 0x7710 sairam certos)"""
    for k in range(16, 256, 16) if tipo == "monster_old" else range(1, 256):
        n = gemeo & 0xFF00 | (gemeo + k) & 0xFF
        if n not in usados:
            return n
    raise ValueError(f"bloco 0x{gemeo:04x} cheio")


def planejar(lista, fichas, num, inis, usados, falta):
    """lista: [(nome, de, para)]; fichas: [(ficha, nome, jogo, corpo...)]; falta(ficha, para) -> armas que o corpo certo nao mostra
    -> ({ficha: (de, para, nome, desenho)}, {numero novo: (gemeo, nome no ids, medidas)}, {ficha: (desenho, armas)})"""
    usados, trocas, novos, ficam = set(usados), {}, {}, {}
    feito = {(num[g], medidas(inis[g + "_IWD"])): n for g, n in mc.NOVOS.items() if inis.get(g + "_IWD")}  # os que o 2650 ja criou
    for nome, de, para in lista:
        quem = [f[0] for f in fichas if ma.chave(f[1]) == ma.chave(nome) and f[3] == de and not mc.COPIA_DE_FICHA.fullmatch(f[0])]
        a, b, certo = inis.get(de), inis[para], num[para]
        for n in quem:
            x = falta(n, para)
            if x:
                ficam[n] = (para, x)
                continue
            quer = a and (PASSO_MEDIDO.get((de, para), medidas(a)[0]), *medidas(a)[1:])
            if a and quer != medidas(b):
                k = (num[para], quer)
                if k not in feito:
                    feito[k] = numero_livre(num[para], usados | set(mc.NOVOS.values()), b["tipo"])
                    usados.add(feito[k])
                    novos[feito[k]] = (num[para], f"{ma.PASSO_PROPRIO}{para}__{'_'.join(quer)}", quer)
                certo = feito[k]
            trocas[n] = (DO_2650.get(de, num[de]), certo, nome, para)
    return trocas, novos, ficam


def levantar(pasta, bgee):
    from lojas_itens import Leitor
    from provar_passo import corpo as ini
    l = Leitor(pasta)
    ids, lista = ma.ids(l, "animate"), json.loads(LISTA.read_text(encoding="utf-8"))
    num = {}
    for k, v in ids.items():
        num.setdefault(v, k)
    inis = {c: mc.ler_ini(t) for c in {x for _, a, b in lista for x in (a, b)} | {g + "_IWD" for g in mc.NOVOS} if (t := ini(l, num[c]))}
    bams, fichas, itm = l.nomes("bam"), ma.levantar(pasta, bgee), {}

    def armas(n):
        return mc.armas_da_ficha(l.ler(n, "cre"), lambda i: itm.setdefault(i, l.ler(i, "itm")))
    certos = {p for _, _, p in lista}
    ja = defaultdict(set)
    for f in fichas:
        if f[2] in ma.BG and f[3] in certos:
            ja[f[3]] |= {c for _, c in armas(f[0])}

    def falta(n, para):
        if inis[para]["tipo"].startswith("character"):
            return []
        return [c for c in mc.nao_desenha(inis[para], bams, armas(n)) if c not in ja[para]]
    usados = set(ids) | {int(n, 16) for n, t in l.jogo.recursos if t == 0x802 and re.fullmatch("[0-9a-f]{4}", n)}
    usados |= {int(p.stem, 16) for p in (Path(pasta) / "override").iterdir() if re.fullmatch(r"[0-9a-f]{4}\.ini", p.name.lower())}
    return l, ids, lista, fichas, num, inis, usados, falta


CORPO_NOVO = """END
ACTION_PHP_EACH uv_corpo_novo AS uv_c => uv_espaco BEGIN
  ACTION_IF FILE_EXISTS_IN_GAME ~%uv_c_0%.ini~ AND NOT FILE_CONTAINS_EVALUATED (~animate.ids~ ~%uv_c_2%[^A-Z_0-9]~) BEGIN FAIL ~corpos_restantes: o corpo %uv_c_0% ja e de outro~ END
  COPY_EXISTING ~%uv_c_1%.ini~ ~override/%uv_c_0%.ini~
    COUNT_REGEXP_INSTANCES ~^\\(move_scale\\|ellipse\\|personal_space\\)=[0-9]+~ uv_n
    PATCH_IF uv_n != 3 BEGIN PATCH_FAIL ~corpos_restantes: o %uv_c_1%.ini mudou de forma~ END
    REPLACE_TEXTUALLY ~^move_scale=[0-9]+~ ~move_scale=%uv_c_3%~
    REPLACE_TEXTUALLY ~^ellipse=[0-9]+~ ~ellipse=%uv_c_4%~
    REPLACE_TEXTUALLY ~^personal_space=[0-9]+~ ~personal_space=%uv_espaco%~
  ACTION_IF NOT FILE_CONTAINS_EVALUATED (~animate.ids~ ~%uv_c_2%[^A-Z_0-9]~) BEGIN APPEND ~animate.ids~ ~0x%uv_c_0% %uv_c_2%~ END
END
"""
FICHAS = """END
ACTION_DEFINE_ASSOCIATIVE_ARRAY uv_par BEGIN ~x~, ~x~ => 0 END
ACTION_PHP_EACH uv_troca AS uv_c => uv_para BEGIN
  ACTION_IF FILE_EXISTS_IN_GAME ~%uv_c_0%.cre~ BEGIN
    OUTER_SET uv_de = %uv_c_1%
    COPY_EXISTING ~%uv_c_0%.cre~ ~override~
      PATCH_IF SOURCE_SIZE > 0x2d3 BEGIN
        READ_LONG 0x8 uv_nome
        READ_LONG 0x28 uv_tem
        SET $uv_par(~%uv_nome%~ ~%uv_de%~) = uv_para  // o nome e o corpo de antes acham as copias
        PATCH_IF uv_tem = uv_de BEGIN WRITE_LONG 0x28 uv_para END
      END
    BUT_ONLY
  END
END
// as copias que os bandos e as emboscadas fizeram (uvx, uvy, uvz): o numero muda a cada montagem, o nome e o corpo dizem de quem sao
COPY_EXISTING_REGEXP GLOB ~^uv[xyz][0-9]+\\.cre$~ ~override~
  PATCH_IF SOURCE_SIZE > 0x2d3 BEGIN
    READ_LONG 0x8 uv_nome
    READ_LONG 0x28 uv_tem
    PATCH_IF VARIABLE_IS_SET $uv_par(~%uv_nome%~ ~%uv_tem%~) BEGIN WRITE_LONG 0x28 $uv_par(~%uv_nome%~ ~%uv_tem%~) END
  END
BUT_ONLY
"""


def tph(trocas, novos):
    s = ["// corpos_restantes.tph - P377 (telemetria, 31/12/2026): a mesma criatura com o mesmo desenho, no passo e no porte que ela ja tinha. Depois do 2650.",
         "// GERADO por ferramentas/corpos_restantes.py COPIA --gerar: nao editar a mao. Confere: corpos_restantes.py COPIA --conferir. Lista e motivos: docs/CORPOS-RESTANTES.md",
         "// Na ficha, so o numero do corpo muda; a que outro ja mudou de corpo fica como esta. Rodar duas vezes da no mesmo.", "",
         "// corpo novo, o de onde vem o desenho, nome, passo, circulo => espaco", "ACTION_DEFINE_ASSOCIATIVE_ARRAY uv_corpo_novo BEGIN"]
    s += [f"  ~{n:04x}~, ~{g:04x}~, ~{nome}~, ~{p}~, ~{c}~ => {e}" for n, (g, nome, (p, c, e)) in sorted(novos.items())]
    s += [CORPO_NOVO, "// ficha, corpo de hoje => corpo certo", "ACTION_DEFINE_ASSOCIATIVE_ARRAY uv_troca BEGIN"]
    por = defaultdict(list)
    for n, (de, para, nome, d) in sorted(trocas.items()):
        por[nome, d].append(f"~{n}~, {de:#06x} => {para:#06x}")
    for (nome, d), v in por.items():
        s += [f"  // {nome}: {d}"] + ["  " + "  ".join(v[k:k + 4]) for k in range(0, len(v), 4)]
    return "\n".join(s + [FICHAS])


def pagina(lista, trocas, novos, ficam, pasta):
    por = defaultdict(list)
    for n, (_, para, nome, d) in trocas.items():
        por[nome, d, para].append(n)
    s = [f"# A mesma criatura com o mesmo desenho: o que faltava depois do 2650 (P377)\n\nFeito por `ferramentas/corpos_restantes.py` sobre `{Path(pasta).name}`; não editar à mão. A lista é `docs/corpos-restantes.json`; o que fica diferente, com o porquê, está em `docs/mesma-aparencia-motivos.json`.\n",
         f"- {len(trocas)} fichas trocam de desenho; {len(novos)} corpos de número próprio, para ninguém mudar de passo, de círculo nem de espaço.", f"- {len(ficam)} fichas ficam, porque o desenho certo não mostra a arma delas.",
         "- Regras da lista: elemental e golem de água \"Menor\" usam o corpo pequeno, os outros o grande; \"Elite\" usa o corpo de elite, o orc ou goblin comum o corpo comum; nos demais, o corpo mais usado no Baldur's Gate para aquele nome.\n",
         "| Criatura | Desenho certo | Corpo | Passo, círculo e espaço no ini (os de antes, ou o passo que a partida mediu igual) | Fichas |", "|---|---|---|---|---|"]
    s += [f"| {n} | {d} | 0x{p:04X}{', próprio' if p in novos else ''} | {'/'.join(novos[p][2]) if p in novos else 'iguais nos dois'} | {', '.join(sorted(v))} |" for (n, d, p), v in sorted(por.items())]
    s += ["\n## Fichas que ficam, pela arma\n", "| Ficha | Desenho que seria | Arma que sumiria |", "|---|---|---|"]
    s += [f"| {n} | {d} | {', '.join(mc.NOMES.get(c, c) for c in x)} |" for n, (d, x) in sorted(ficam.items())]
    return "\n".join(s) + "\n"


def do_tph(texto):
    """({ficha: (de, para)}, {novo: (gemeo, nome, medidas)}) escritos no .tph"""
    t = {n: (int(a, 16), int(b, 16)) for n, a, b in re.findall(r"~([\w#-]+)~, (0x\w{4}) => (0x\w{4})", texto)}
    return t, {int(a, 16): (int(b, 16), n, tuple(m)) for a, b, n, *m in re.findall(r"~(\w{4})~, ~(\w{4})~, ~(\w+)~, ~(\d+)~, ~(\d+)~ => (\d+)", texto)}


def sobras(l, texto):
    from provar_passo import corpo as ini
    trocas, novos = do_tph(texto)
    ids, out, pares = ma.ids(l, "animate"), [], {}
    le = lambda b: struct.unpack_from("<I", b, 8) + struct.unpack_from("<I", b, 0x28)
    for n, (de, para) in sorted(trocas.items()):
        b = l.ler(n, "cre")
        if len(b) > 0x2D3:
            nome, tem = le(b)
            pares[nome, de] = para
            if tem != para:
                out.append(f"{n}: corpo 0x{tem:04x}, e devia ser 0x{para:04x}")
    for n in l.nomes("cre"):
        if mc.COPIA_DE_FICHA.fullmatch(n) and le(l.ler(n, "cre")) in pares:
            out.append(f"{n}: copia com o corpo de antes")
    for n, (g, nome, m) in sorted(novos.items()):
        a, b = ini(l, n), ini(l, g)
        if ids.get(n) != nome:
            out.append(f"0x{n:04x}: falta o nome no animate.ids")
        if not a or mc.ler_ini(a) != {**mc.ler_ini(b), **dict(zip(mc.MEDIDAS, m))}:
            out.append(f"0x{n:04x}: ini ausente ou diferente do esperado")
    return out, len(trocas), len(novos)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("copia")
    p.add_argument("--bgee", default=str(Path.home() / "Jogos/EET/bgee"))
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--gerar", action="store_true")
    g.add_argument("--conferir", action="store_true")
    a = p.parse_args(argv)
    if a.conferir:
        from lojas_itens import Leitor
        r, t, n = sobras(Leitor(a.copia), TPH.read_text(encoding="utf-8"))
        print("\n".join(r + [f"{len(r)} falta(s); {t} fichas na lista, {n} corpos de numero proprio"]))
        return 1 if r else 0
    _, ids, lista, fichas, num, inis, usados, falta = levantar(a.copia, a.bgee)
    if any(re.search(r"__\d+_\d+_\d+$", v) for v in ids.values()):
        sys.exit("a copia ja tem este componente: gerar sobre uma sem ele")
    trocas, novos, ficam = planejar(lista, fichas, num, inis, usados, falta)
    motivos = json.loads(mc.MOTIVOS.read_text(encoding="utf-8"))
    motivos.update({f"ficha:{n}": mc.motivo(x, d) for n, (d, x) in ficam.items()})
    TPH.write_text(tph(trocas, novos), encoding="utf-8")
    DOC.write_text(pagina(lista, trocas, novos, ficam, a.copia), encoding="utf-8")
    mc.MOTIVOS.write_text(json.dumps(motivos, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"{len(trocas)} fichas trocam, {len(novos)} corpos novos, {len(ficam)} ficam")
    return 0


if __name__ == "__main__":
    sys.exit(main())
