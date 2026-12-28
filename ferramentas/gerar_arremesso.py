#!/usr/bin/env python3
"""gerar_arremesso.py - P299 e P300: gera mods/univo_eet/lib/arremesso.tph (componente 2000) da tabela aprovada em docs/ARREMESSO-VARIANTES.md

O que faz: 63 armas de arremesso e 24 municoes novas (uvr*), que completam a linha +1 a +4 e os quatro elementos; e a escada a venda em cada jogo.
Regras:
  - Elemento: 1d6 a mais, so no arremesso (de perto a arma nao se gasta: seria uma arma de fogo barata e eterna), e a salvaguarda contra feitico anula, como no Dardo de Fogo do BG1.
  - Preco: a escada do virote e da flecha do jogo (10, 15, 20, 35); a arma de arremesso custa uma vez e meia. O elemento custa o degrau de cima.
  - Loja: a que ja vende arma de verdade (uma em cada 20 coisas ou mais: mago com um punhal na prateleira nao vira armeiro), ate o melhor encantamento que ela ja vende. Loja de dois jogos segue o mais fraco. Jogo sem loja daquele degrau: as melhores dele.
  - Icone: pintado na instalacao, pela paleta do icone do jogo (nenhum desenho do jogo entra no mod).
Uso: python3 ferramentas/gerar_arremesso.py JOGO [--ver]     JOGO = copia ja com o 1970 e SEM o 2000 (so le); --ver mostra as lojas e nao grava
"""
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from arremesso_variantes import ARMAS_DE_TIRO, ESCADA, POUCO, TIPOS, lojas_por_jogo  # noqa: E402
from lojas_itens import Leitor, ler_sto  # noqa: E402

TPH = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib/arremesso.tph"
FOGO, GELO, ACIDO, ELET = "fogo", "frio", "acido", "eletricidade"
# elemento: (letra, dano do efeito 12, cor na mao, cor do icone, como se diz o dano)
ELEMENTO = {FOGO: ("f", 0x80000, 216, (255, 105, 25), "fogo"), GELO: ("g", 0x20000, 68, (105, 200, 255), "frio"),
            ACIDO: ("a", 0x10000, 69, (110, 225, 60), "ácido"), ELET: ("e", 0x40000, 151, (190, 140, 255), "eletricidade")}
# o que ja existe: {tipo: {encantamento: item}} e {tipo: {(encantamento, elemento): item}}
LISO = {"adaga": ("dagg05", "bddagg04", "uvdagg2"), "machado": ("ax1h04", "bdax1h04", "uvaxe2"), "martelo": ("bdhamm03", "bdhamm04", "uvhamm2", "z0hamt05", "z0hamt06"),
        "lanca": ("sper04", "uvsper1", "uvsper2"), "dardo": ("dart01", "dart02", "ohdart50", "ohdart51", "z0dart91"), "bala": ("bull01", "bull02", "bull03", "bull05", "bull06"),
        "flecha": ("arow01", "arow02", "arow11", "arow15", "oharow50"), "virote": ("bolt01", "bolt02", "bolt06", "bolt09", "ohbolt50")}
TEM = {("dardo", 1, FOGO): "dart09", ("dardo", 1, GELO): "dart10", ("dardo", 1, ACIDO): "dart11", ("bala", 1, FOGO): "bull07", ("bala", 1, GELO): "bull08",
       ("bala", 1, ELET): "bull09", ("bala", 1, ACIDO): "z0bull96", ("bala", 2, FOGO): "ubull4a", ("flecha", 1, ACIDO): "arow04", ("flecha", 1, ELET): "z0arow99",
       ("flecha", 2, FOGO): "arow08", ("virote", 1, FOGO): "bdbolt01", ("virote", 1, GELO): "bdbolt02", ("virote", 1, ELET): "z0bolt05", ("virote", 1, ACIDO): "z0bolt96"}
# preco por unidade: liso de +1 a +4 e elemento de +1 a +3
PRECO = {"arma": ((15, 22, 30, 52), (22, 30, 52)), "dardo": ((8, 12, 22, 35), (10, 25, 35)), "municao": ((10, 15, 20, 35), (15, 25, 35))}
# os do Icewind Dale 2 vem de outro mod com o preco da pilha cobrado por unidade (1830 por um martelo): entram na escada
REPRECO = {"uvdagg2": 22, "uvaxe2": 22, "uvhamm2": 22, "uvsper2": 22, "z0hamt05": 30, "z0hamt06": 52, "z0dart91": 35, "z0bull96": 15, "z0arow99": 15, "z0bolt05": 15, "z0bolt96": 15}
# as copias que o 1970 poe a venda (uvj*) nascem antes do 2000, com o preco velho: seguem o original, achadas pela tabela dele (uvj465 custava 1830; univo-core, 28/12)
NORTE = TPH.with_name("itens_do_norte.tph")
GEMEAS = {c: REPRECO[o] for c, o in re.findall(r"~(uvj\d+) (\w+)~", NORTE.read_text(encoding="utf-8")) if o in REPRECO}
SABER = {1: 10, 2: 20, 3: 40, 4: 50}
# lisos novos: a cor do martelo do mesmo degrau (z0hamt05 e 06): lamina, cabo, icone
LISO_COR = {3: (17, 57, (125, 185, 215)), 4: (99, 92, (240, 180, 80))}
FORCA = {1: 45, 2: 65, 3: 85, 4: 85}  # quanto o icone puxa para a cor
MAIS = {1: 75, 2: 83, 3: 90}
# onde a conta comum deixava o icone longe da figura na mao (cor_e_figura.py, P129, 28/12): cor, forca e se pinta so a lamina, deixando a madeira
AJUSTE = {("adaga", FOGO): ((255, 255, 150), MAIS, 0), ("martelo", FOGO): (ELEMENTO[FOGO][3], MAIS, 0), ("martelo", GELO): ((101, 179, 247), MAIS, 0),
          **{("lanca", x): (ELEMENTO[x][3], FORCA, 1) for x in ELEMENTO}}
# tipo: letra, base, icone, icone do botao de arremesso, dado, soma do arremesso, soma de perto (None = municao ou dardo), lote
FORMA = {"adaga": ("a", "uvdagg2", "bdidag04", "", "1d4", 0, 0, 10), "machado": ("x", "uvaxe2", "bdiaxe04", "bdtaxe04", "1d6", 1, 0, 10),
         "martelo": ("m", "uvhamm2", "bdiham04", "bdtham04", "1d4", 1, 1, 10), "lanca": ("l", "uvsper2", "isper04", "", "1d6", 0, 0, 10),
         "dardo": ("d", "dart02", "idart02", "", "1d3", 0, None, 20), "bala": ("b", "bull02", "ibull02", "", "1d4", 1, None, 20),
         "flecha": ("f", "arow02", "iarow02", "", "1d6", 0, None, 20), "virote": ("v", "bolt02", "ibolt02", "", "1d8", 0, None, 20)}
# nome: "%s" recebe o elemento
NOME = {"adaga": "Adaga de Arremesso", "machado": "Machado de Arremesso", "martelo": "Martelo de Arremesso", "lanca": "Azagaia", "dardo": "Dardo", "bala": "Bala", "flecha": "Flecha", "virote": "Seta"}
DE = {FOGO: " de Fogo", GELO: " de Gelo", ACIDO: " de Ácido", ELET: " de Eletricidade"}
FRASE = {"adaga": "Uma adaga leve, de cabo curto, equilibrada para o arremesso.", "machado": "Um machado de cabo curto, equilibrado para o arremesso. Não volta à mão de quem o arremessa.",
         "martelo": "Um martelo de cabeça compacta, equilibrado para o arremesso.", "lanca": "Uma lança curta e leve, feita para ser arremessada, mas que também serve no corpo a corpo.",
         "dardo": "Um dardo pequeno, com penas curtas, fácil de esconder na manga.", "bala": "Uma bala de chumbo polida, feita para a funda.",
         "flecha": "Uma flecha de haste reta e penas bem aparadas.", "virote": "Uma seta curta e pesada, feita para a besta."}
PARTE = {"adaga": "A lâmina", "machado": "A lâmina", "martelo": "A cabeça", "lanca": "A ponta", "dardo": "A ponta", "bala": "A superfície", "flecha": "A ponta", "virote": "A ponta"}
FAZ = {FOGO: "guarda uma brasa que não se apaga e se abre em chamas quando acerta depois do voo.", GELO: "está sempre coberta de geada, e o frio se solta quando acerta depois do voo.",
       ACIDO: "foi temperada num ácido que só corrói o alvo, e que escorre quando acerta depois do voo.", ELET: "estala de leve ao toque, e descarrega o raio que guarda quando acerta depois do voo."}
FAZ_LISO = {3: "leva um encantamento forte, que poucos ferreiros sabem repetir.", 4: "leva um encantamento raro, que fere até criaturas que quase nenhuma arma alcança."}
FICHA = {"adaga": ("1d3", "Perfuração", 1, "Adaga", 3, 0), "machado": ("1d6", "Corte", 3, "Machado", 4, 0), "martelo": ("1d3", "Esmagamento", 2, "Martelo de Guerra", 6, 1),
         "lanca": ("1d6", "Perfuração", 6, "Lança", 5, 5)}
LANCADOR = {"bala": "Funda", "flecha": "Arco", "virote": "Besta"}


def tinta(t, e, x):
    """os numeros do uv_pinta deste icone"""
    rgb, forca, lamina = AJUSTE.get((t, x)) or (ELEMENTO[x][3] if x else LISO_COR[e][2], FORCA, 0)
    return f"INT_VAR r = {rgb[0]} g = {rgb[1]} b = {rgb[2]} forca = {forca[e]}" + " lamina = 1" * lamina


def novos():
    """[(codigo, tipo, encantamento, elemento ou None)]: o que falta para a linha ficar inteira"""
    out = []
    for t in FORMA:
        out += [(f"uvr{FORMA[t][0]}{e}", t, e, None) for e in range(len(LISO[t]), 5)]
        out += [(f"uvr{FORMA[t][0]}{e}{ELEMENTO[x][0]}", t, e, x) for e in (1, 2, 3) for x in ELEMENTO if (t, e, x) not in TEM]
    return out


CODIGO = {(t, e, x): c for c, t, e, x in novos()} | TEM | {(t, e, None): i for t, l in LISO.items() for e, i in enumerate(l)}


def preco(t, e, x):
    liso, com = PRECO["dardo" if t == "dardo" else "municao" if t in LANCADOR else "arma"]
    return (com if x else liso)[e - 1]


def nome(t, e, x):
    if t == "flecha" and x == ACIDO:
        return f"Flecha Ácida +{e}"
    return f"{NOME[t]}{DE.get(x, '')} +{e}"


def soma(n):
    return f"+{n}" if n else ""


def descricao(t, e, x):
    dado, arr, perto = FORMA[t][4:7]
    mais = f", +1d6 de dano de {ELEMENTO[x][4]} (Salvamento contra Feitiço anula o efeito)" if x else ""
    L = [f"{FRASE[t]} {PARTE[t]} {FAZ[x] if x else FAZ_LISO[e]}", "", "ESTATÍSTICAS:", "", f"PACA0: +{e}"]
    if t in FICHA:
        d, tipo, vel, per, forca, peso = FICHA[t]
        L += [f"Dano (corpo a corpo): {d}{soma(e + perto)}", f"Dano (arremessado): {dado}{soma(e + arr)}{mais}", f"Tipo de Dano (corpo a corpo): {tipo}", "Tipo de Dano (arremessado): Projétil",
              f"Fator de Velocidade: {vel}", f"Tipo de Proficiência: {per}", "Tipo: Uma mão", "Requer:", f" {forca} Força"]
    elif t == "dardo":
        L += [f"Dano: {dado}{soma(e + arr)}{mais}", "Tipo de Dano: Projétil", "Fator de Velocidade: 1", "Tipo de Proficiência: Dardo", "Tipo: Uma mão"]
        peso = 0
    else:
        L += [f"Dano: {dado}{soma(e + arr)}{mais}", "Tipo de Dano: Projétil", f"Lançador: {LANCADOR[t]}"]
        peso = 0
    return "\n".join([*L, "", f"Peso: {peso}"])


def escada(jogo):
    """[(item, encantamento)] a venda sem fim naquele jogo, pela tabela aprovada"""
    lisos, com = ESCADA[jogo]
    return [(CODIGO[t, e, None], e) for t in FORMA for e in range(lisos + 1)] + [(CODIGO[t, e, x], e) for t in FORMA for e, xs in com.items() for x in xs]


# lojas que nenhuma conversa ligou a uma area: o jogo de cada uma, lido no nome da area ou na loja irma
JOGO_DA_LOJA = {**dict.fromkeys("hendak lehtinan trmer04a wmart1 wmart2".split(), "BG2"),
                **dict.fromkeys("taeru2 taeru3 frien2 frien3 highhed2 highhed3 sto2606 st24803 st34803 sto3201".split(), "BG1")}
FRACO = ["Black Pits 1", "BG1", "Dragonspear", "Icewind Dale 1", "Black Pits 2", "Icewind Dale 2", "BG2", "Trono de Bhaal"]


def lojas(l, fora=()):
    """{loja: (jogo, melhor encantamento)} das que vendem arma de verdade: loja, taverna ou estalagem. fora = itens nossos, que nao contam para a regua"""
    enc = {}
    for n in l.nomes("itm"):
        d = l.ler(n, "itm")
        if len(d) >= 0x72:
            c, = struct.unpack_from("<H", d, 0x1C)
            if 0x0F <= c <= 0x1E and c != 0x1C or c in (0x39, 0x45):
                enc[n] = struct.unpack_from("<I", d, 0x60)[0]
    nossos = {i for t in ("adaga", "machado", "martelo", "lanca") for i in LISO[t][:3]}
    de, _ = lojas_por_jogo(l)
    out = {}
    for s in sorted(l.nomes("sto")):
        d = l.ler(s, "sto")
        if d[:8] != b"STORV1.0" or struct.unpack_from("<I", d, 8)[0] > 2 or not struct.unpack_from("<I", d, 0x10)[0] & 1:
            continue
        its = ler_sto(d)[2]
        armas = [enc[i] for i, *_ in its if i in enc and i not in nossos and i not in fora and not i.startswith("uvr")]
        js = de.get(s) or ({JOGO_DA_LOJA[s]} if s in JOGO_DA_LOJA else set())
        if len(armas) * 20 >= len(its) and armas and js:
            out[s] = min(js, key=FRACO.index), max(armas)
    return out


def prateleiras(ls):
    """{loja: [(item, lote, sem fim)]}"""
    lote = {c: FORMA[t][7] for (t, _, _), c in CODIGO.items()}
    out = {}
    for j in FRACO:
        minhas = {s: m for s, (k, m) in ls.items() if k == j}
        if not minhas:
            continue
        teto = max(minhas.values())
        for s, m in minhas.items():
            # loja fraca vende ate onde ja vendia; o degrau que nenhuma alcanca vai para as melhores do jogo
            cabe = lambda e, m=m: e <= m or e > teto and m == teto  # noqa: E731
            out[s] = [(i, lote[i], 1) for i, e in escada(j) if cabe(e)] + [(i, 1, 1) for i in ARMAS_DE_TIRO]
            if j in POUCO:
                e, quais = POUCO[j]
                if s in quais or not quais and cabe(e):
                    out[s] += [(CODIGO[t, e, None], lote[CODIGO[t, e, None]], 0) for t in FORMA]
    return out


FUNCOES = r"""
// icone: puxa a paleta do desenho do jogo para a cor pedida; a parte colorida (o cabo, a pena) muda um terco. As cores 0 e 1 sao o fundo e a sombra
DEFINE_ACTION_FUNCTION uv_pinta INT_VAR r = 0 g = 0 b = 0 forca = 50 lamina = 0 STR_VAR de = ~~ para = ~~ BEGIN
  COPY_EXISTING ~%de%.bam~ ~override/%para%.bam~
    READ_ASCII 0 uv_ass (4)
    PATCH_IF ~%uv_ass%~ STR_EQ ~BAMC~ BEGIN READ_LONG 8 uv_tam DECOMPRESS_REPLACE_FILE 12 (SOURCE_SIZE - 12) uv_tam END
    READ_ASCII 0 uv_ass (8)
    PATCH_IF NOT ~%uv_ass%~ STR_EQ ~BAM V1  ~ BEGIN PATCH_FAIL ~%de%.bam: nao e BAM V1~ END
    READ_LONG 0x10 uv_p
    FOR (uv_i = 2; uv_i < 256; ++uv_i) BEGIN
      uv_o = uv_p + 4 * uv_i
      uv_b = BYTE_AT uv_o  uv_g = BYTE_AT (uv_o + 1)  uv_r = BYTE_AT (uv_o + 2)
      uv_luz = (uv_r * 30 + uv_g * 59 + uv_b * 11) / 100
      uv_max = uv_r > uv_g ? uv_r : uv_g  uv_max = uv_max > uv_b ? uv_max : uv_b
      uv_min = uv_r < uv_g ? uv_r : uv_g  uv_min = uv_min < uv_b ? uv_min : uv_b
      uv_f = uv_max - uv_min > 60 ? forca / 3 : forca
      PATCH_IF lamina = 1 AND uv_r > uv_b + 20 BEGIN uv_f = 0 END // a madeira fica madeira
      uv_t = uv_luz * r / 150  uv_t = uv_t > 255 ? 255 : uv_t
      WRITE_BYTE (uv_o + 2) ((uv_r * (100 - uv_f) + uv_t * uv_f) / 100)
      uv_t = uv_luz * g / 150  uv_t = uv_t > 255 ? 255 : uv_t
      WRITE_BYTE (uv_o + 1) ((uv_g * (100 - uv_f) + uv_t * uv_f) / 100)
      uv_t = uv_luz * b / 150  uv_t = uv_t > 255 ? 255 : uv_t
      WRITE_BYTE uv_o ((uv_b * (100 - uv_f) + uv_t * uv_f) / 100)
    END
END

// item: valores finais, nunca soma. voo e perto = bonus de dano; tiro 0 = o da base; dano 0 = sem elemento
DEFINE_PATCH_FUNCTION uv_arremesso INT_VAR enc = 0 preco = 0 saber = 0 voo = 0 perto = 0 lamina = 0 cabo = 0 dano = 0 tiro = 0 STR_VAR icone = ~~ botao = ~~ BEGIN
  WRITE_LONG 0x18 (THIS BOR 0x40)
  WRITE_LONG 0x34 preco
  WRITE_ASCIIE 0x3a ~%icone%~ #8
  WRITE_SHORT 0x42 saber
  WRITE_LONG 0x60 enc
  READ_LONG 0x64 uv_ho  READ_SHORT 0x68 uv_hn  READ_LONG 0x6a uv_eo  READ_SHORT 0x6e uv_eg  READ_SHORT 0x70 uv_en
  FOR (uv_h = 0; uv_h < uv_hn; ++uv_h) BEGIN
    uv_a = uv_ho + 0x38 * uv_h
    WRITE_SHORT (uv_a + 0x14) enc
    PATCH_IF BYTE_AT uv_a = 2 BEGIN
      WRITE_SHORT (uv_a + 0x1a) voo
      WRITE_ASCIIE (uv_a + 4) ~%botao%~ #8
      PATCH_IF tiro > 0 BEGIN WRITE_SHORT (uv_a + 0x2a) tiro END
    END ELSE BEGIN
      WRITE_SHORT (uv_a + 0x1a) perto
      WRITE_ASCIIE (uv_a + 4) ~%icone%~ #8
    END
  END
  // a cor na mao: lamina no lugar 21, cabo no 20. O desenho no ar le estes dois
  PATCH_IF lamina > 0 BEGIN
    uv_l = 0  uv_k = 0
    FOR (uv_i = uv_eg; uv_i < uv_eg + uv_en; ++uv_i) BEGIN
      uv_e = uv_eo + 0x30 * uv_i
      PATCH_IF SHORT_AT uv_e = 7 AND LONG_AT (uv_e + 8) = 21 BEGIN WRITE_LONG (uv_e + 4) lamina  uv_l = 1 END
      PATCH_IF SHORT_AT uv_e = 7 AND LONG_AT (uv_e + 8) = 20 AND cabo > 0 BEGIN WRITE_LONG (uv_e + 4) cabo END
      PATCH_IF SHORT_AT uv_e = 7 AND LONG_AT (uv_e + 8) = 20 BEGIN uv_k = 1 END
    END
    PATCH_IF NOT uv_l BEGIN LPF ADD_ITEM_EQEFFECT INT_VAR opcode = 7 target = 1 timing = 2 parameter1 = lamina parameter2 = 21 END END
    PATCH_IF NOT uv_k BEGIN LPF ADD_ITEM_EQEFFECT INT_VAR opcode = 7 target = 1 timing = 2 parameter1 = cabo parameter2 = 20 END END
  END
  PATCH_IF dano > 0 BEGIN
    LPF ADD_ITEM_EFFECT INT_VAR type = 2 opcode = 12 target = 2 timing = 1 parameter2 = dano dicenumber = 1 dicesize = 6 savingthrow = 1 probability1 = 100 END
  END
END
"""


def texto(prat):
    L = ["// arremesso.tph - P299 e P300 (Rafael, 27/12/2026: \"sim para a tabela\"): a linha inteira das armas de arremesso e da municao, sempre a venda",
         "// GERADO por ferramentas/gerar_arremesso.py, de onde se le o porque de cada parte. Nao editar a mao. Tabela aprovada: docs/ARREMESSO-VARIANTES.md. Rodar duas vezes da no mesmo.",
         "INCLUDE ~univo_eet/lib/vender.tpa~", FUNCOES,
         "// a flecha de fogo, a de gelo e a acida usam o tiro que o jogo ja da a elas; o resto usa o comum, que toma a cor do icone",
         "ACTION_DEFINE_ASSOCIATIVE_ARRAY uv_tiro BEGIN fogo => arow08 frio => arow09 acido => arow04 END",
         "ACTION_PHP_EACH uv_tiro AS uv_x => uv_i BEGIN",
         "  COPY_EXISTING ~%uv_i%.itm~ ~override~ READ_LONG 0x64 uv_o READ_SHORT (uv_o + 0x2a) $uv_flecha(~%uv_x%~) BUT_ONLY", "END", ""]
    for c, t, e, x in novos():
        _, base, ico, bot, _, voo, perto, _ = FORMA[t]
        lam, cabo, rgb = (ELEMENTO[x][2], 0, ELEMENTO[x][3]) if x else LISO_COR[e]
        if t == "dardo":
            cabo = cabo or 48  # o dardo nao tem cor na mao: ganha a madeira
        cor = tinta(t, e, x)
        L.append(f"LAF uv_pinta {cor} STR_VAR de = ~{ico}~ para = ~{c}~ END")
        if bot:
            L.append(f"LAF uv_pinta {cor} STR_VAR de = ~{bot}~ para = ~{c}t~ END")
        v = {"enc": e, "preco": preco(t, e, x), "saber": SABER[e], "voo": e + voo, "perto": e + (perto or 0)}
        if t not in LANCADOR:
            v |= {"lamina": lam, "cabo": cabo}
        if x:
            v["dano"] = ELEMENTO[x][1]
        if t == "flecha":
            v["tiro"] = 2 if x == ELET else f"$uv_flecha(~{x}~)"
        elif t in ("virote", "bala"):
            v["tiro"] = {"virote": 12, "bala": 17}[t]
        L += [f"COPY_EXISTING ~{base}.itm~ ~override/{c}.itm~",
              f"  LPF uv_arremesso INT_VAR {' '.join(f'{k} = {n}' for k, n in v.items())} STR_VAR icone = ~{c}~ botao = ~{c}{'t' if bot else ''}~ END",
              f"  SAY NAME2 ~{nome(t, e, x)}~", f"  SAY DESC ~{descricao(t, e, x)}~", ""]
    L += ["// preco dos que ja existiam, na mesma escada"]
    L += [f"COPY_EXISTING ~{i}.itm~ ~override~ WRITE_LONG 0x34 {p} BUT_ONLY" for i, p in REPRECO.items()]
    L += [f"COPY_EXISTING ~{i}.itm~ ~override~ WRITE_LONG 0x34 {p} BUT_ONLY IF_EXISTS" for i, p in GEMEAS.items()]
    dois = [(c, FORMA[t][1]) for c, t, *_ in novos() if t in FICHA] + [(i, i) for i in ("uvdagg2", "uvaxe2", "uvhamm2", "uvsper1", "uvsper2")]
    molde = {"uvdagg2": "bddagg04", "uvaxe2": "bdax1h04", "uvhamm2": "bdhamm04", "uvsper1": "sper04", "uvsper2": "sper04"}
    L += ["", "// o nome dos dois ataques (arremessar, de perto) na tela; os cinco do componente 100 tambem estavam sem", "COPY_EXISTING ~tooltip.2da~ ~override~",
          "  PATCH_FOR_EACH uv_l IN", *(f"    ~{c} {molde[b]}~" for c, b in dois), "  BEGIN",
          "    INNER_PATCH_SAVE uv_c ~%uv_l%~ BEGIN REPLACE_TEXTUALLY EVALUATE_REGEXP ~ .*~ ~~ END",
          "    INNER_PATCH_SAVE uv_m ~%uv_l%~ BEGIN REPLACE_TEXTUALLY EVALUATE_REGEXP ~^[^ ]* ~ ~~ END",
          "    COUNT_REGEXP_INSTANCES ~^%uv_c%[ %TAB%]~ uv_ja",
          "    PATCH_IF uv_ja = 0 BEGIN",
          "      COUNT_REGEXP_INSTANCES ~^%uv_m%[ %TAB%]~ uv_ha",
          "      PATCH_IF uv_ha != 1 BEGIN PATCH_FAIL ~tooltip.2da: %uv_m% aparece %uv_ha% vezes~ END",
          "      REPLACE_TEXTUALLY EVALUATE_REGEXP ~^\\(%uv_m%\\)\\([ %TAB%].*\\)$~ ~\\1\\2%WNL%%uv_c%\\2~", "    END", "  END", "BUT_ONLY", ""]
    # lojas com a mesma prateleira num bloco so
    grupos = {}
    for s, its in prat.items():
        grupos.setdefault(tuple(its), []).append(s)
    for its, ss in sorted(grupos.items(), key=lambda g: g[1]):
        L += [f"ACTION_FOR_EACH uv_s IN {' '.join(sorted(ss))} BEGIN", "  COPY_EXISTING ~%uv_s%.sto~ ~override~"]
        for lote, fim in sorted({(n, f) for _, n, f in its}):
            quais = [i for i, n, f in its if (n, f) == (lote, fim)]
            L += [f"    PATCH_FOR_EACH item IN {' '.join(quais)} BEGIN LPF uv_vender INT_VAR lote = {lote} {'infinito = 1' if fim else 'estoque = 2'} STR_VAR item END END"]
        L += ["  BUT_ONLY", "END"]
    return "\n".join(L) + "\n"


def main():
    if len(sys.argv) < 2:
        sys.exit(print(__doc__) or 2)
    l = Leitor(sys.argv[1])
    todos = set(l.nomes("itm"))
    if x := {i for i in todos if i.startswith("uvr")}:
        sys.exit(f"o jogo ja tem {len(x)} itens uvr: gerar de uma copia SEM o 2000 (as lojas mudam)")
    if x := {i for i in [*(i for v in LISO.values() for i in v), *TEM.values(), *ARMAS_DE_TIRO, "arow09"]} - todos:
        sys.exit(f"faltam no jogo: {sorted(x)}")
    ls = lojas(l)
    prat = prateleiras(ls)
    if "--ver" in sys.argv:
        for j in FRACO:
            print(j, {s: m for s, (k, m) in ls.items() if k == j})
        return
    TPH.write_text(texto(prat), encoding="utf-8")
    print(len(novos()), "itens novos;", len(prat), "lojas;", TPH)


if __name__ == "__main__":
    main()
