#!/usr/bin/env python3
"""mesmo_corpo.py - P377, componente 2650: as fichas com corpo "_IWD" passam ao desenho do corpo gemeo do Baldur's Gate, sem mudar de passo

  mesmo_corpo.py COPIA --gerar       escreve mods/univo_eet/lib/mesmo_corpo.tph, docs/MESMO-CORPO-2650.md e os motivos das que ficam (numa copia SEM o 2650)
  mesmo_corpo.py COPIA --conferir    sai 0 se nenhuma ficha ficou com corpo _IWD sem motivo e os corpos novos estao certos (so le)
Decisao da EET (30/12/2026): muda a aparencia, nao o passo. Goblins e golem de ferro: troca direta. Os de NOVOS andariam de 29 a 75% mais depressa (a marilith, pela metade): ganham corpo de numero
proprio, o ini do gemeo com o passo, o circulo e o espaco do corpo _IWD. O nome UV_PASSO_X diz ao mesma_aparencia.py que na tela ele e o X.
O gemeo tem de desenhar toda arma que a ficha leva na mao; senao a ficha fica como esta, com o motivo em docs/mesma-aparencia-motivos.json, chave "ficha:NOME".
Corpo do tipo "monster" desenha a arma por cima, em g1XX (XX = o codigo dela no item); o goblin ja vem com a arma no desenho: so se cobra que quem atira tenha o corpo que atira (a4).
"""
import argparse
import json
import re
import struct
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mesma_aparencia as ma  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
TPH, DOC, MOTIVOS = RAIZ / "mods/univo_eet/lib/mesmo_corpo.tph", RAIZ / "docs/MESMO-CORPO-2650.md", RAIZ / "docs/mesma-aparencia-motivos.json"
ATIRA = {15, 18, 27}  # tipo do item: arco, funda, besta
PASSO_2640 = {"GOLEM_IRON": "4"}  # o 2640, que corre antes, muda o passo deste corpo
NOVOS = {"ELEMENTAL_EARTH": 0x7F6B, "ELEMENTAL_FIRE": 0x7F6C, "GIANT_FIRE": 0x7F6D, "SAHUAGIN": 0x7F6E, "SAHUAGIN_LARGE": 0x7F6F, "MARILITH": 0xE091}  # 0x7F63 a 0x7F6A sao do 2640
MEDIDAS = ("move_scale", "ellipse", "personal_space")
NOMES = {"SS": "espada", "WH": "martelo", "AX": "machado", "SP": "lança", "CB": "besta", "BW": "arco", "BS": "arco", "DD": "adaga"}


def gemeos(corpos):
    """{numero _IWD: (numero do gemeo, nome do gemeo)}"""
    n = {v: k for k, v in corpos.items()}
    return {n[x]: (n[x[:-4]], x[:-4]) for x in sorted(n) if x.endswith("_IWD") and x[:-4] in n}


def destino(par, d):
    """o corpo que a ficha de corpo d passa a ter: o proprio, se o par tem um; senao o gemeo"""
    return NOVOS.get(par[d][1], par[d][0])


def ler_ini(texto):
    pega = {m.group(1): m.group(2) for m in re.finditer(r"^(\w+)=([^\s/]*)", texto, re.M)}
    return {**{x: pega.get(x, "") for x in MEDIDAS}, "resref": pega.get("resref", "").lower(), "tipo": re.findall(r"^\[(\w+)", texto, re.M)[1]}


def nao_desenha(ini, bams, armas):
    """as armas [(tipo, codigo)] que este corpo nao mostra; bams: nomes dos desenhos que comecam pelo resref dele"""
    resto = {b[len(ini["resref"]):] for b in bams if b.startswith(ini["resref"])}
    if ini["tipo"] == "monster":
        return sorted({c for _, c in armas if c and f"g1{c.lower()}" not in resto})
    return sorted({c for t, c in armas if t in ATIRA and "a4" not in resto})


def armas_da_ficha(b, item):
    """[(tipo, codigo)] dos quatro lugares de arma"""
    lugares, onde = struct.unpack_from("<II", b, 0x2B8)
    out = []
    for k in struct.unpack_from("<4h", b, lugares + 2 * 9):
        if k >= 0:
            i = item(b[onde + 20 * k:onde + 20 * k + 8].split(b"\0")[0].decode("latin1").lower())
            if i[:4] == b"ITM ":
                out.append((struct.unpack_from("<H", i, 0x1C)[0], i[0x22:0x24].decode("latin1").strip("\0 ").upper()))
    return out


def levantar(pasta):
    """(corpos por numero, gemeos, {ficha: (corpo, nome, armas, o que o gemeo nao mostra)}, {numero: ini})"""
    from lojas_itens import Leitor
    from provar_passo import corpo as ini
    l = Leitor(pasta)
    corpos = ma.ids(l, "animate")
    par = gemeos(corpos)
    inis = {n: ler_ini(t) for d, (p, nome) in par.items() for n in (d, p, NOVOS.get(nome)) if n and (t := ini(l, n))}
    bams, fichas = l.nomes("bam"), {}
    for n in l.nomes("cre"):
        b = l.ler(n, "cre")
        x = ma.ler_cre(b)
        d = {destino(par, d): d for d in par if par[d][1] in NOVOS}.get(x[1], x[1]) if x else None
        if d in par:
            armas = armas_da_ficha(b, lambda i: l.ler(i, "itm"))
            fichas[n] = (x[1], l.txt(x[0]), armas, nao_desenha(inis[par[d][0]], bams, armas))
    return corpos, par, fichas, inis


COPIA_DE_FICHA = re.compile(r"uv[xyz]\d+")  # bandos, emboscadas e descanso copiam fichas com numero que muda a cada montagem: o .tph as acha pelo corpo
CORPO_NOVO = """END
ACTION_PHP_EACH uv_corpo_novo AS uv_c => uv_espaco BEGIN
  ACTION_IF FILE_EXISTS_IN_GAME ~%uv_c_0%.ini~ AND NOT FILE_CONTAINS_EVALUATED (~animate.ids~ ~%uv_c_2%[^A-Z_]~) BEGIN FAIL ~2650: o corpo %uv_c_0% ja e de outro~ END
  COPY_EXISTING ~%uv_c_1%.ini~ ~override/%uv_c_0%.ini~
    COUNT_REGEXP_INSTANCES ~^\\(move_scale\\|ellipse\\|personal_space\\)=[0-9]+~ uv_n
    PATCH_IF uv_n != 3 BEGIN PATCH_FAIL ~2650: o %uv_c_1%.ini mudou de forma~ END
    REPLACE_TEXTUALLY ~^move_scale=[0-9]+~ ~move_scale=%uv_c_3%~
    REPLACE_TEXTUALLY ~^ellipse=[0-9]+~ ~ellipse=%uv_c_4%~
    REPLACE_TEXTUALLY ~^personal_space=[0-9]+~ ~personal_space=%uv_espaco%~
  ACTION_IF NOT FILE_CONTAINS_EVALUATED (~animate.ids~ ~%uv_c_2%[^A-Z_]~) BEGIN APPEND ~animate.ids~ ~0x%uv_c_0% %uv_c_2%~ END  // o UNLESS nao le variavel
END
"""
COPIAS = """// as copias que os bandos e as emboscadas fizeram (uvx, uvy, uvz) tem numero que muda a cada montagem: o corpo diz quais sao
COPY_EXISTING_REGEXP GLOB ~^uv[xyz][0-9]+\\.cre$~ ~override~
  PATCH_IF SOURCE_SIZE > 0x2d3 BEGIN
    READ_LONG 0x28 uv_tem
    PATCH_PHP_EACH uv_gemeo AS uv_de => uv_para BEGIN  // a chave e o texto 0xe24b: comparar como numero, nao buscar
      PATCH_IF uv_tem = uv_de BEGIN WRITE_LONG 0x28 uv_para END
    END
  END
BUT_ONLY"""


def tph(corpos, par, fichas, inis):
    s = ["// mesmo_corpo.tph - P377, componente 2650 (telemetria, 30/12/2026): a mesma criatura com o mesmo desenho em todos os jogos, o do Baldur's Gate, no passo que ela ja tinha",
         "// GERADO por ferramentas/mesmo_corpo.py COPIA --gerar: nao editar a mao. Depois do 2640. Confere: mesmo_corpo.py COPIA --conferir. Pares, passo e porte: docs/MESMO-CORPO-2650.md",
         "// Na ficha, so o numero do corpo muda; a que outro ja mudou de corpo fica como esta. Rodar duas vezes da no mesmo.", "",
         "// corpo novo, gemeo, nome, passo, circulo => espaco: o ini do gemeo com o passo e o porte do corpo do Icewind Dale", "ACTION_DEFINE_ASSOCIATIVE_ARRAY uv_corpo_novo BEGIN"]
    for d, (p, nome) in sorted(par.items(), key=lambda x: destino(par, x[0])):
        if nome in NOVOS:
            m = inis[d]
            s.append(f"  ~{NOVOS[nome]:04x}~, ~{p:04x}~, ~{ma.PASSO_PROPRIO}{nome}~, ~{m['move_scale']}~, ~{m['ellipse']}~ => {m['personal_space']}")
    s += [CORPO_NOVO, "ACTION_DEFINE_ASSOCIATIVE_ARRAY uv_corpo BEGIN"]
    por = defaultdict(list)
    for n, (corpo, _, _, falta) in sorted(fichas.items()):
        if not falta and not COPIA_DE_FICHA.fullmatch(n):
            por[corpo].append(n)
    for corpo, ns in sorted(por.items()):
        s.append(f"  // {corpos[corpo]} -> {corpos.get(destino(par, corpo)) or ma.PASSO_PROPRIO + par[corpo][1]}")
        s += ["  " + " ".join(f"~{n}~ => {corpo:#06x}" for n in ns[k:k + 6]) for k in range(0, len(ns), 6)]
    s += ["END", "ACTION_DEFINE_ASSOCIATIVE_ARRAY uv_gemeo BEGIN", "  " + " ".join(f"{d:#06x} => {destino(par, d):#06x}" for d in sorted(por)), "END",
          "ACTION_PHP_EACH uv_corpo AS uv_ficha => uv_de BEGIN", "  ACTION_IF FILE_EXISTS_IN_GAME ~%uv_ficha%.cre~ BEGIN", "    OUTER_SET uv_para = $uv_gemeo(~%uv_de%~)",
          "    COPY_EXISTING ~%uv_ficha%.cre~ ~override~", "      PATCH_IF SOURCE_SIZE > 0x2d3 BEGIN", "        READ_LONG 0x28 uv_tem", "        PATCH_IF uv_tem = uv_de BEGIN WRITE_LONG 0x28 uv_para END",
          "      END", "    BUT_ONLY", "  END", "END", COPIAS, ""]
    return "\n".join(s)


def motivo(falta, gemeo):
    return f"o corpo {gemeo} não desenha {' nem '.join(NOMES.get(c, c) for c in falta)}, que ela leva na mão: trocar deixaria a arma invisível (regra da EET, 30/12/2026)"


def pagina(corpos, par, fichas, inis, pasta):
    s = [f"# O mesmo corpo em todos os jogos: componente 2650 (P377)\n\nFeito por `ferramentas/mesmo_corpo.py` sobre `{Path(pasta).name}`; não editar à mão.",
         "Passo = `move_scale`; porte = `ellipse` (o círculo) e `personal_space` (o lugar que ocupa para passar). Corpo próprio = o `.ini` do gêmeo com o passo e o porte do Icewind Dale: muda a aparência, não o passo (EET, 30/12/2026).\n",
         "| Corpo do Icewind Dale | Desenho | Número | Fichas trocadas | Ficam | Passo | Diferença | Círculo | Espaço |", "|---|---|---|---|---|---|---|---|---|"]
    s[0] = s[0].replace("# O mesmo corpo", "# O mesmo desenho, no passo de cada um,")
    q = Counter((x[0], bool(x[3])) for x in fichas.values())
    for d, (p, nome) in sorted(par.items(), key=lambda x: corpos[x[0]]):
        a, b = inis[d], inis[p]
        novo = nome in NOVOS
        depois = PASSO_2640.get(nome, b["move_scale"])
        if novo:
            b, depois = a, a["move_scale"]
        dif = round(100 * (int(depois) / int(a["move_scale"]) - 1))
        s.append(f"| {corpos[d]} | {nome} | {f"0x{NOVOS[nome]:04X}, próprio" if novo else f"0x{p:04X}, o do gêmeo"} | {q[d, False]} | {q[d, True]} | {a['move_scale']} para {depois}{' (já com o 2640)' if nome in PASSO_2640 else ''} | {f'{dif:+d}%' if dif else 'igual'} | {a['ellipse']} para {b['ellipse']} | {a['personal_space']} para {b['personal_space']} |")
    s += ["\n**Provado em partida (30/12/2026, `provar_mesmo_corpo.py`):** os seis corpos próprios aparecem e chegam junto do corpo que substituem, na mesma reta. A régua anda em degraus de ~0,6 s: diferença menor que uns 14% não apareceria."]
    s += ["\n**Golem de ferro, espaço de 3 para 5:** passa a precisar de um vão maior. Não medido: se alguma área do Icewind Dale o põe num lugar estreito demais.\n", "## Fichas que ficam\n", "| Ficha | Nome | Corpo | Motivo |", "|---|---|---|---|"]
    s += [f"| {n} | {nome} | {corpos[c]} | {motivo(f, par[c][1])} |" for n, (c, nome, _, f) in sorted(fichas.items()) if f]
    s += ["\n## Fichas trocadas\n", "| Corpo novo | Fichas |", "|---|---|"]
    s += [f"| {par[c][1]} | {', '.join(n for n, x in sorted(fichas.items()) if x[0] == c and not x[3])} |" for c in sorted(par) if q[c, False]]
    return "\n".join(s) + "\n"


def sobras(corpos, par, fichas, inis, motivos):
    """o que falta: ficha que ficou com corpo _IWD, arma que o corpo novo nao mostra, e corpo novo que nao existe, sem nome ou com ini errado"""
    out = []
    for n, (c, nome, _, falta) in sorted(fichas.items()):
        if c in par and f"ficha:{n}" not in motivos:
            out.append(f"{n} ({nome}): {corpos[c]}")
        elif c not in par and falta:
            out.append(f"{n} ({nome}): o corpo novo nao mostra {' '.join(falta)}")
    for d, (p, nome) in sorted(par.items()):
        if nome in NOVOS:
            n = NOVOS[nome]
            espera = {**inis[p], **{x: inis[d][x] for x in MEDIDAS}}
            if corpos.get(n) != ma.PASSO_PROPRIO + nome:
                out.append(f"0x{n:04x}: falta o nome no animate.ids")
            if inis.get(n) != espera:
                out.append(f"0x{n:04x}: ini {inis.get(n)}, e devia ser {espera}")
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("copia")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--gerar", action="store_true")
    g.add_argument("--conferir", action="store_true")
    a = p.parse_args(argv)
    corpos, par, fichas, inis = levantar(a.copia)
    motivos = json.loads(MOTIVOS.read_text(encoding="utf-8")) if MOTIVOS.exists() else {}
    if a.conferir:
        r = sobras(corpos, par, fichas, inis, motivos)
        print("\n".join(r + [f"{len(r)} falta(s); {sum(x[0] in par for x in fichas.values())} ficha(s) com corpo _IWD, {sum(x[0] not in par for x in fichas.values())} com corpo de numero proprio"]))
        return 1 if r else 0
    if not any(x[0] in par and not x[3] for x in fichas.values()) or any(x[0] not in par for x in fichas.values()):
        sys.exit("nenhuma ficha a trocar: a copia ja tem o 2650?")
    motivos.update({f"ficha:{n}": motivo(f, par[c][1]) for n, (c, _, _, f) in fichas.items() if f})
    TPH.write_text(tph(corpos, par, fichas, inis), encoding="utf-8")
    DOC.write_text(pagina(corpos, par, fichas, inis, a.copia), encoding="utf-8")
    MOTIVOS.write_text(json.dumps(motivos, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"{sum(not x[3] for x in fichas.values())} fichas trocam, {sum(bool(x[3]) for x in fichas.values())} ficam")
    return 0


if __name__ == "__main__":
    sys.exit(main())
