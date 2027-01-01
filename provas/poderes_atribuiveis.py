#!/usr/bin/env python3
"""poderes_atribuiveis.py - P317: todo feitico e poder que uma criatura lanca serve a um personagem que o ganhe pelo EEKeeper? (so le; univo-core, 30/12/2026)

A criatura lanca por ordem do roteiro, que nao olha botao, alvo nem icone; a pessoa lanca pela barra. As regras sao do motor (IESDP, spl_v1: https://gibberlings3.github.io/iesdp/file_formats/ie_formats/spl_v1.htm):
  BOTAO   posicao da forma: 4 = botao de habilidades especiais, 2 = botao de lancar feitico (que guerreiro e ladrao nao tem), outra = botao nenhum. O de mago ou sacerdote serve com 2 ou 4, menos o que nao tem pagina no livro (mago fora do 1 ao 9,
          sacerdote fora do 1 ao 7), que so se da como habilidade: 4, como todos os outros
  TIPO    o botao de habilidades so lanca feitico que nao e de mago nem de sacerdote, e de nivel 1 para cima: os outros aparecem na barra, o clique fecha o menu e nada acontece
          (medido em partida, 30/12, o mesmo feitico com cada tipo e nivel: provar_poderes_dados.py --gemeos)
  ALVO    0, 2, 6 e acima de 7 = nao se consegue ativar a mao
  ICONE   sem icone da forma (o do botao) ou com um que nao existe no jogo
  NIVEL   a primeira forma pede mais que o 1o nivel: antes dele, nada acontece (dito, nao reprova)
  CONTRA  a invocacao usa o lado da ficha chamada, que e inimiga, ou se alinha contra o alvo: a criatura vem contra quem lancou
  DONO    tudo o que o poder faz depende de quem lanca ser de certa raca, classe, tipo ou lado (efeito 326 em si mesmo; 318 e 324 sao imunidade, nao contam)
  VAZIO   so som, desenho, texto ou variavel: sem o roteiro do dono, nao faz nada. Estado (328) que algum feitico consulta conta como efeito
Peca de cena, sem nome ou sem texto, nao se da a ninguem: fica de fora (quem julga e o poderes_textos.py).
Nome, texto e icone do livro sao do componente 2230 (poderes_com_texto.py). Aqui nao se prova em partida.
Uso: python3 poderes_atribuiveis.py JOGO [--md ARQ] [--json ARQ] [--consertos ARQ.tph]     (~40 s)
Saida 0 = nenhum poder com defeito de BOTAO, TIPO, ALVO, ICONE, CONTRA, DONO ou VAZIO sem motivo escrito em poderes-atribuiveis-motivos.json; 1 = ha; 2 = falta dado
"""
import argparse
import collections
import json
import struct
import sys
from pathlib import Path

import poderes_textos as pt

MOTIVOS = Path(__file__).with_name("poderes-atribuiveis-motivos.json")
ORDEM = ("BOTAO", "TIPO", "ALVO", "ICONE", "CONTRA", "DONO", "VAZIO")
SO_DIZ = ("NIVEL",)
# sem icone nenhum, ou com uma figura que nao veio do Icewind Dale (visto em jogo, 30/12: buraco preto na barra). A do irmao de mesmo nome; Golpe Arterial e Cortar Tendao nao tem irmao: a de causar ferimentos
ICONES = {"idwi899": "spwi819c", "iwin231": "spcl423c", "iwin277": "sppr510c", "iwin278": "sppr414c", "iwin967": "uvmw122c", "iwwi122": "uvmw122c", "iwpr117": "uvmp117c", "iwpr219": "spwi801c", "iwpr222": "uvmp222c",
          "iwpr801": "uvmp801c", "iwwi227": "uvmw227c", "iwwi422": "spwi429c"}
DO_LIVRO = {1: 9, 2: 7}
# {original: copia nata}: criatura que tem o original no livro e pergunta se ainda o tem (HaveSpellRES da Madae) ficaria muda com o tipo trocado. O original fica, e a pessoa ganha a copia
COPIAS = {"iwpr801": "uvpr801"}
# 30/12, em partida: com o op 232 so em quem lanca, ele chega antes da area e o motor recusa o resto do mesmo feitico; quem lancava ficava sem os outros sete efeitos. Pela area, chega por ultimo, e todos ganham o que a descricao promete. No jogo todo so a Aura Sagrada e assim.
GATILHO = """// Aura Sagrada: a cegueira de quem ataca (op 232) vai pela area, como os outros efeitos: so em quem lanca, ela barrava o resto para ele (medido em partida, 30/12/2026)
ACTION_IF FILE_EXISTS_IN_GAME ~iwpr801.spl~ BEGIN
  COPY_EXISTING ~iwpr801.spl~ ~override~
    READ_LONG 0x6a uv_o
    FOR (uv_k = uv_o; uv_k + 47 < SOURCE_SIZE; uv_k += 48) BEGIN
      READ_SHORT uv_k uv_e
      READ_BYTE (uv_k + 2) uv_a
      PATCH_IF uv_e = 232 AND uv_a = 1 BEGIN WRITE_BYTE (uv_k + 2) 2 END
    END
  BUT_ONLY
END
"""
CLICA = {1, 3, 4, 5, 7}
PEDE_ALGUEM = {102: "lado", 104: "raca", 105: "classe", 106: "especifico", 107: "sexo"}
CRIA = 67
ESTADO = 110  # linha da splprot: tem o estado p1?
TIRA_FEITICO = {220, 221}  # para o texto sao "so imagem"; aqui sao o efeito de Detectar Ilusoes


def formas(d):
    """[(posicao no arquivo, posicao na barra, icone, alvo)]"""
    o, n = struct.unpack_from("<IH", d, 0x64)
    return [(p, struct.unpack_from("<H", d, p + 2)[0], d[p + 4:p + 12].split(b"\0")[0].decode("latin-1").lower(), d[p + 12]) for p in range(o, o + 40 * n, 40) if p + 40 <= len(d)]


def certas(tipo, nivel):
    """as posicoes que servem; a primeira e a que se poe"""
    return (2, 4) if do_livro(tipo, nivel) else (4,)


def do_livro(tipo, nivel):
    return 1 <= nivel <= DO_LIVRO.get(tipo, 0)


def nao_sai(tipo, nivel):
    """o defeito TIPO, ou None"""
    if do_livro(tipo, nivel) or tipo not in DO_LIVRO and nivel > 0:
        return None
    return f"tipo {tipo}, nivel {nivel}: aparece na barra e nao lanca"


def soltos(J, s):
    """os efeitos do feitico e os dos .eff que ele aplica"""
    for e in pt.todos(s):
        yield e
        if e.op in (177, 283) and e.r in J["E"]:
            yield J["E"][e.r]


def consultados(J):
    """os estados (efeito 328) que algum feitico do jogo pergunta se a pessoa tem: 318, 324 e 326 com a linha ESTADO da splprot"""
    if "consultados" not in J:
        J["consultados"] = {e.p1 for s in J["S"].values() for e in pt.todos(s) if e.op in (318, 324, 326) and e.p2 == ESTADO}
    return J["consultados"]


def vivo(J, e):
    return e.op not in pt.MUDO or e.op in TIRA_FEITICO or e.op == 328 and e.p2 in consultados(J)


def lado(J, n):
    d = J["l"].ler(n, "cre") if n else b""
    return d[0x270] if d[:8] == b"CRE V1.0" else None


def julgar(J, n, bams):
    s, d = J["S"][n], J["l"].ler(n, "spl")
    fs, out = formas(d), {}
    boas = certas(s["tipo"], s["nivel"])
    errado = sorted({p for _, p, _, _ in fs} - set(boas))
    if errado or not fs:
        out["BOTAO"] = f"posicao {errado}, devia ser {boas[0]}" if fs else "sem forma nenhuma"
    if m := nao_sai(s["tipo"], s["nivel"]):
        out["TIPO"] = m
    if m := sorted({a for *_, a in fs} - CLICA):
        out["ALVO"] = f"alvo {m}: nao se ativa a mao"
    if falta := sorted({i or "(nenhum)" for _, _, i, _ in fs if not i or bams and i not in bams and i[:-1] + "b" not in bams}):
        out["ICONE"] = f"icone do botao {falta}"
    if s["h"] and s["h"][0]["nivel"] > 1:
        out["NIVEL"] = f"so a partir do nivel {s['h'][0]['nivel']}"
    contra = sorted({e.r for e in soltos(J, s) if e.op == CRIA and (e.p2 == 5 or e.p2 not in (0, 1, 3) and (lado(J, e.r) or 0) >= 200)})
    if contra:
        out["CONTRA"] = "chama contra quem lanca: " + ", ".join(contra)
    vivos = [e for e in pt.todos(s) if vivo(J, e) and e.op not in (318, 324)]
    dono = sorted({f"{PEDE_ALGUEM[e.p2]} {e.p1}" for e in vivos if e.op == 326 and e.p2 in PEDE_ALGUEM and e.t in (1, 9)})
    if dono and all(e.op == 326 and e.p2 in PEDE_ALGUEM and e.t in (1, 9) for e in vivos):
        out["DONO"] = "em si mesmo, so se for " + ", ".join(dono)
    if not any(vivo(J, e) for e in pt.todos(s)):
        out["VAZIO"] = "so som, desenho, texto ou variavel"
    return out


def medir(jogo):
    J = pt.ler(Path(jogo))
    try:
        bams = set(J["l"].nomes("bam"))
    except KeyError:
        bams = set()
    J["bams"] = bams
    poderes = [n for n in sorted(J["S"]) if J["S"][n]["nome"] and len(J["S"][n]["desc"]) >= 40 and pt.classificar(J, n)[0] == "poder"]
    return J, poderes, {n: z for n in poderes if (z := julgar(J, n, bams))}, bool(bams)


def consertos(J, ruins):
    """o .tph: a posicao na barra, o icone do botao que falta e existe no livro, e o tipo e o nivel de quem nao sai do botao de habilidades"""
    tipos = "\n".join(f"  ~{n}~" for n, z in ruins.items() if "TIPO" in z and n not in COPIAS)
    copias = "\n".join(f"  ~{n}~ => ~{COPIAS[n]}~" for n, z in ruins.items() if "TIPO" in z and n in COPIAS)
    lista = [f"  ~{n} {certas(J['S'][n]['tipo'], J['S'][n]['nivel'])[0] if 'BOTAO' in z else 0}~" for n, z in ruins.items() if "BOTAO" in z or "ICONE" in z and (J["S"][n]["ic"] or n in ICONES)]
    return """// poderes_atribuiveis.tph - P317: poder que so o roteiro conseguia lancar passa a ter botao e icone para a pessoa que o ganhar. GERADO por poderes_atribuiveis.py; nao editar a mao
// Fonte: IESDP, spl_v1, Extended Header 0x02 (posicao na barra) e 0x04 (icone). O roteiro nao olha estes campos: para a criatura, nada muda. "nome 0" = so falta o icone. Os que tem nome escrito la embaixo citavam figura que nao existe no jogo
ACTION_FOR_EACH uv_l IN
""" + "\n".join(lista) + """
BEGIN
  OUTER_PATCH_SAVE uv_n ~%uv_l%~ BEGIN REPLACE_TEXTUALLY EVALUATE_REGEXP ~ .*~ ~~ END
  OUTER_PATCH_SAVE uv_p ~%uv_l%~ BEGIN REPLACE_TEXTUALLY EVALUATE_REGEXP ~.* ~ ~~ END
  ACTION_IF FILE_EXISTS_IN_GAME ~%uv_n%.spl~ BEGIN
    COPY_EXISTING ~%uv_n%.spl~ ~override~
      READ_LONG 0x64 uv_o
      READ_SHORT 0x68 uv_q
      READ_ASCII 0x3a uv_i
      SET uv_t = 0
""" + "".join(f"      PATCH_IF ~%uv_n%~ STRING_EQUAL_CASE ~{n}~ BEGIN SPRINT uv_i ~{i}~ WRITE_ASCIIE 0x3a ~%uv_i%~ #8 SET uv_t = 1 END\n" for n, i in ICONES.items()) + """      FOR (uv_k = 0; uv_k < uv_q; ++uv_k) BEGIN
        PATCH_IF uv_p > 0 BEGIN WRITE_SHORT (uv_o + 40 * uv_k + 2) uv_p END
        READ_BYTE (uv_o + 40 * uv_k + 4) uv_c
        PATCH_IF (uv_c = 0 OR uv_t) AND NOT ~%uv_i%~ STRING_EQUAL ~~ BEGIN WRITE_ASCIIE (uv_o + 40 * uv_k + 4) ~%uv_i%~ #8 END
      END
    BUT_ONLY
  END
END
""" + (f"""// do botao de habilidades so sai feitico que nao e de mago nem de sacerdote, de nivel 1 para cima (medido em partida, 30/12). O nivel que globo e imunidade olham e o de cada efeito, e esse nao muda
ACTION_FOR_EACH uv_n IN
{tipos}
BEGIN
  ACTION_IF FILE_EXISTS_IN_GAME ~%uv_n%.spl~ BEGIN
    COPY_EXISTING ~%uv_n%.spl~ ~override~
      READ_SHORT 0x1c uv_t
      READ_LONG 0x34 uv_v
      PATCH_IF uv_t = 1 OR uv_t = 2 BEGIN WRITE_SHORT 0x1c 4 END
      PATCH_IF uv_v < 1 BEGIN WRITE_LONG 0x34 1 END
    BUT_ONLY
  END
END
""" if tipos else "") + (GATILHO + f"""// o dono pergunta se ainda tem o original no livro: o original fica, e a pessoa ganha a copia nata
ACTION_DEFINE_ASSOCIATIVE_ARRAY uv_copias BEGIN
{copias}
END
ACTION_PHP_EACH uv_copias AS uv_n => uv_c BEGIN
  ACTION_IF FILE_EXISTS_IN_GAME ~%uv_n%.spl~ BEGIN
    COPY_EXISTING ~%uv_n%.spl~ ~override/%uv_c%.spl~
      WRITE_SHORT 0x1c 4
      READ_LONG 0x34 uv_v
      PATCH_IF uv_v < 1 BEGIN WRITE_LONG 0x34 1 END
      READ_LONG 0x6a uv_o
      FOR (uv_k = uv_o; uv_k + 47 < SOURCE_SIZE; uv_k += 48) BEGIN
        READ_ASCII (uv_k + 20) uv_r (8) NULL
        PATCH_IF ~%uv_r%~ STRING_EQUAL_CASE ~%uv_n%~ BEGIN WRITE_ASCIIE (uv_k + 20) ~%uv_c%~ #8 END
      END
  END
END
""" if copias else "")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    for x in ("md", "json", "consertos"):
        ap.add_argument(f"--{x}", type=Path)
    o = ap.parse_args(argv)
    J, poderes, ruins, tem_bam = medir(o.jogo)
    if not poderes:
        print("SEM PROVA: nenhum poder lido")
        return 2
    motivos = json.loads(MOTIVOS.read_text(encoding="utf-8")) if MOTIVOS.exists() else {}
    conta = collections.Counter(k for z in ruins.values() for k in z)
    abertos = {n: q for n, z in ruins.items() if (q := [k for k in ORDEM if k in z and f"{k}:{n}" not in motivos])}
    print(f"{len(poderes)} poderes lancados por criatura; {len(abertos)} com defeito sem motivo; " + ", ".join(f"{k} {conta[k]}" for k in ORDEM + SO_DIZ if conta[k]) + ("" if tem_bam else "; ICONE so confere se esta vazio (lista de desenhos nao lida)"))
    m = ["# Poderes que se podem dar a um personagem (P317)", "", "Gerado por `poderes_atribuiveis.py JOGO --md`. Não editar à mão. Regras do motor: https://gibberlings3.github.io/iesdp/file_formats/ie_formats/spl_v1.htm", "",
         f"{len(poderes)} poderes lançados por criatura; {len(poderes) - len(abertos)} servem como estão.", ""]
    for k in ORDEM + SO_DIZ:
        q = [n for n in ruins if k in ruins[n]]
        m += [f"## {k}: {len(q)}", "", "| Código | Nome | Tipo | Defeito | Motivo escrito |", "|---|---|---|---|---|"] if q else []
        m += [f"| {n} | {(J['S'][n]['nome'] or '(sem nome)').replace('|', '/')} | {('especial', 'mago', 'sacerdote', 'psiônico', 'nato', 'canção')[min(J['S'][n]['tipo'], 5)]} | {ruins[n][k]} | {motivos.get(f'{k}:{n}', '')} |" for n in q] + ([""] if q else [])
    if o.md:
        o.md.write_text("\n".join(m) + "\n", encoding="utf-8")
    if o.json:
        o.json.write_text(json.dumps(ruins, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    if o.consertos:
        o.consertos.write_text(consertos(J, ruins), encoding="utf-8")
    for k in ORDEM + SO_DIZ:
        q = [n for n in ruins if k in ruins[n]]
        for n in q[:12]:
            print(f"  {k:7}{n:9} {J['S'][n]['nome'][:34]:35}{ruins[n][k][:110]}")
    return int(bool(abertos))


if __name__ == "__main__":
    sys.exit(main())
