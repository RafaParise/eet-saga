#!/usr/bin/env python3
"""conferir_componentes.py - P168: os componentes que so mudam tabela, tela, som ou imagem fizeram efeito, e nenhum mod posterior desfez? (so le)

Esses nao tem o que por em cena no provar_desfile.py. Aqui o efeito que cada um promete e cobrado no arquivo FINAL que o jogo le, nao no registro da instalacao.
Quando o mod traz o arquivo pronto, o final tem de dizer o mesmo que ele; quando muda parte, cobra-se a regra.
Uso: python3 ferramentas/conferir_componentes.py JOGO [--so MOD:NUMERO]
Saida 0 = todo componente instalado da lista fez efeito; 1 = algum foi desfeito; 2 = componente da lista que nao esta instalado.
"""
import argparse
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cobertura_componentes import componentes  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

SOLTAS = ("FIGHTER_MAGE", "FIGHTER_CLERIC", "FIGHTER_THIEF", "FIGHTER_MAGE_THIEF", "MAGE_THIEF", "CLERIC_MAGE", "CLERIC_THIEF", "FIGHTER_DRUID", "FIGHTER_MAGE_CLERIC", "CLERIC_RANGER")
DRUIDAS, PATRULHEIROS = ("11", "16"), ("12", "18")


def tabela(b):
    """(colunas, {linha: [celulas]}) de um 2DA"""
    z = [x.split() for x in b.decode("latin-1").splitlines()]
    return z[2], {x[0].upper(): x[1:] for x in z[3:] if x}


class Jogo:
    def __init__(self, pasta):
        self.pasta, self.l = Path(pasta), Leitor(pasta)
        self.soltos = {str(p.relative_to(self.pasta)).lower(): p for d in ("cdtweaks", "iwdification/2da", "arestorationp", "NostalgiaPack", "PPE/copy", "BGEEClassicMovies/logos", "movies", "univo_eet/cursor")
                       for p in (self.pasta / d).rglob("*") if p.is_file()}

    def ler(self, nome):
        n, _, t = nome.lower().rpartition(".")
        p = self.l.over.get(nome.lower())
        return p.read_bytes() if p else self.l.ler(n, t) if t in ("2da", "itm", "spl", "cre", "are", "bcs", "dlg", "bam") else b""

    def t(self, nome):
        return tabela(self.ler(nome + ".2da"))

    def mod(self, caminho):
        return self.soltos[caminho.lower()].read_bytes()

    def pasta_mod(self, prefixo):
        return {k.rpartition("/")[2]: p for k, p in self.soltos.items() if k.startswith(prefixo.lower() + "/")}

    def kits(self, classes):
        """{nome do kit: tabela de poderes} das classes pedidas"""
        return {x[0]: x[4].lower() for x in self.t("kitlist")[1].values() if len(x) > 7 and x[7] in classes}


def igual_2da(final, fonte):
    return lambda j: [] if j.t(final) == tabela(j.mod(fonte)) else [f"{final}.2da difere de {fonte}"]


def sabedoria(j):
    """a do cdtweaks, ou ela com as linhas da Tabela 5 do livro que o nosso 1730 poe por cima (19 a 25; quem cobra o 1730 e o regras_livro.py)"""
    cs, ls = tabela(j.mod("cdtweaks/2da/mxsplwis.2da"))
    tph = (Path(__file__).resolve().parent.parent / "mods/univo_eet/lib/tabelas_do_livro.tph").read_text(encoding="utf-8")
    livro = {k: v.split() for k, v in re.findall(r"~(\d+)~ => ~([\d ]+)~", tph.split("uv_sab BEGIN")[1].split("\nEND")[0])}
    return [] if j.t("mxsplwis") in ((cs, ls), (cs, ls | livro)) else ["mxsplwis.2da nao e a do cdtweaks nem a do livro (1730)"]


def iguais(prefixo):
    """todo arquivo da pasta do mod esta no jogo, byte a byte"""
    def f(j):
        z = j.pasta_mod(prefixo)
        return ["pasta do mod vazia: " + prefixo] if not z else [f"{n} difere do mod" for n, p in sorted(z.items()) if j.ler(n) != p.read_bytes()]
    return f


def celulas(nome, regra):
    """regra(colunas, linhas) -> [problemas]"""
    return lambda j: regra(*j.t(nome))


def livre(quais):
    """as linhas pedidas de CLSRCREQ existem e aceitam as sete racas; quais=None: todas"""
    return celulas("clsrcreq", lambda cs, ls: [f"{k} sumiu" for k in quais or () if k not in ls] + [f"{k} nega {[c for c, v in zip(cs, x) if v != '1']}" for k, x in ls.items() if (quais is None or k in quais) and x[:len(cs)] != ["1"] * len(cs)])


def druidas(j):
    ls, quer = j.t("alignmnt")[1], ["0", "1", "0", "1", "1", "1", "0", "1", "0"]  # um eixo neutro basta
    return [f"{k}: {ls.get(k)}" for k in ["DRUID", "FIGHTER_DRUID", *j.kits(DRUIDAS)] if ls.get(k.upper()) != quer]


def rastrear(j):
    return [f"{k} ({c}) sem GA_SPCL922" for k, c in [("RANGER", "clabrn01"), *j.kits(PATRULHEIROS).items()] if b"GA_SPCL922" not in j.ler(c + ".2da").upper()]


def humor(j):
    ls = j.t("happy")[1]
    return [f"reputacao {k}: {x}" for k, x in ls.items() if any(int(v) < -160 for v in x)]


def neutros(j):
    ls = j.t("happy")[1]
    return [f"reputacao {k}: neutro em {ls[str(k)][1]}" for k in range(7, 13) if ls[str(k)][1] != "80"]


def saves(j):
    """so os que tem numero: o salvamento por intervalo (3354) e os capitulos do Icewind Dale chegaram depois, com nome proprio"""
    z = {k: j.l.tlk[int(x[0])] for k, x in j.t("savename")[1].items()}
    return [f"{k}: {x!r}" for k, x in z.items() if int(k) < 40 and not re.match(r"\d{9}-\(<CHARNAME>\)-", x)]


def cores(j):
    cs, ls = j.t("randcolr")
    quer = {"AthPeasantMajor": "114 107 36 37 38 39 40 41 42 43".split(), "AthPeasantMinor": "63 64 65 66 87 91 92 93 94 95".split()}
    return [f"{c} {k}: {ls[str(k)][cs.index(c)]}, prometido {v}" for c, x in quer.items() for k, v in enumerate(x, 1) if ls[str(k)][cs.index(c)] != v]


def perfil(j):
    b = j.ler("baldur.gam")
    return [] if b and struct.unpack_from("<I", b, 0x60)[0] & 1 else ["baldur.gam comeca com a IA da equipe ligada"]


def sem_mais(j):
    """nome unico sem o +N, o que a wiki do mod chama de Unique: a lista dele, pelo texto final"""
    fontes = [("cdtweaks/lib/unique_names_bgee.tph", 200000), ("cdtweaks/lib/unique_names_bg2ee.tph", 0)]
    z = [int(m[1]) + soma for f, soma in fontes for m in re.finditer(rb"^\s*(\d+)\s*=>", j.mod(f), re.M)]
    return [f"{i}: {j.l.tlk[i]!r}" for i in z if i < len(j.l.tlk) and re.search(r"\s\+\d+\s*$", j.l.tlk[i])] if z else ["lista do mod vazia"]


def ladrao(j):
    """o SCS repete a ordem cinco vezes; a tela do IWD2, que veio depois, faz o mesmo com um laco. As ordens que esvaziam os pontos ao cancelar andam de 1 em 1 e nao contam"""
    txt = j.ler("ui.menu").decode("utf-8", "replace")
    laco = txt.count("for i = 1, 5 do createCharScreen:OnThiefSkillPlusMinusButtonClick(v.id, cellNumber == 2) end")
    lados = [re.search(r"(?:" + re.escape(f"createCharScreen:OnThiefSkillPlusMinusButtonClick(chargen.thief_skill[currentChargenThiefSkill].id, {x})") + r"\s*){5}", txt) for x in ("true", "false")]
    cs, ls = j.t("thiefskl")
    return ([] if laco or all(lados) else ["o botao nao anda de 5 em 5"]) + [f"{k} {c}: {v}" for k, x in ls.items() for c, v in zip(cs, x) if c in ("START_POINTS", "LEVEL_POINTS") and int(v) % 5]


def desejos(j):
    cs, ls = j.t("hidespl")
    return [f"{k} escondida da escolha" for k in ("SPWI126", "SPWI228", "SPPR116") if k in ls and ls[k][0] != "0"]


def promal(j):
    """uma linha a mais da Protecao contra o Mal (SPCL213), do nivel 2 ao 40, nas quatro tabelas do BG e nas tres do IWD2"""
    out = []
    for n in ("clabpa01", "clabpa02", "clabpa03", "clabpa04", "ohplhelm", "ohplilm", "ohplmyst"):
        x = j.t(n)[1].get("UVPROMAL", [])
        out += [] if x[:1] == ["****"] and x[1:40] == ["GA_SPCL213"] * 39 else [f"{n}: {x[:3]}"]
    return out


def atalhos(j):
    z = set(re.findall(r"\{\s*\d+,\s*\d+,\s*'(SP(?:WI|PR)\d+)'", j.ler("bgee.lua").decode("utf-8", "replace")))
    return [f"so {len(z)} magias com atalho"] if len(z) < 200 else [f"{x} nao existe" for x in sorted(z) if not j.ler(x + ".spl")]


def logos(j):
    z = {n: p for k, p in j.soltos.items() if k.startswith("bgeeclassicmovies/logos/replace/") and (n := k.rpartition("/")[2]).endswith(".wbm")}
    return [f"{n} nao e o do mod" for n, p in sorted(z.items()) if not (q := j.l.over.get(n) or j.soltos.get("movies/" + n)) or q.read_bytes() != p.read_bytes()] if z else ["o mod nao traz logotipo"]


def luz(**quer):
    """o valor escolhido na instalacao esta escrito em cada programa de desenho que tem o ajuste"""
    def f(j):
        out, achei = [], 0
        for n in ("fpdraw", "fpfont", "fpseam", "fpselect", "fpsprite", "fptone", "fpyuv", "fpyuvgry"):
            b = j.ler(n + ".glsl").decode("latin-1")
            for k, v in quer.items():
                m = re.search(rf"\b{k}\s*=\s*([-\d.]+);", b)
                achei += bool(m)
                out += [f"{n}.glsl {k} = {m[1] if m else 'ausente'}, prometido {v}"] if not m or float(m[1]) != v else []
        return out
    return f


def sorte(j):
    ls = j.t("banttimg")[1]
    return [f"{k}: {ls[k][0]}, prometido {v}" for k, v in (("FREQUENCY", "600"), ("PROBABILITY", "25")) if ls[k][0] != v]


EFEITOS = {
    "BGEECLASSICMOVIES:6": ("logotipos clássicos na abertura", logos),
    "IWDIFICATION:150": ("magias do bardo pela tabela do Icewind Dale", igual_2da("mxsplbrd", "iwdification/2da/un_mxsplbrd.2da")),
    "IWDIFICATION:110": ("Rastrear para todo patrulheiro e todo kit dele", rastrear),
    "PPE:10": ("retratos de Isandir inteiros no jogo", iguais("PPE/copy/Isandir")),
    "CDTWEAKS:100": ("camponês em cor apagada", cores),
    "CDTWEAKS:140": ("o guincho certo do Boo", lambda j: [] if j.ler("gam_48.wav") == j.mod("cdtweaks/wav/gam_48.wav") else ["gam_48.wav nao e o do mod"]),
    "CDTWEAKS:150": ("item de nome próprio sem o +N", sem_mais),
    "CDTWEAKS:2211": ("grão-mestria pelas regras do Baldur's Gate 2", lambda j: igual_2da("wspecial", "cdtweaks/2da/bg2_wspecial.2da")(j) + igual_2da("wspatck", "cdtweaks/2da/bg2_wspatck.2da")(j)),
    "CDTWEAKS:2581": ("magias a mais por Sabedoria", sabedoria),
    "CDTWEAKS:2360": ("toda raça em toda classe simples", livre(("MAGE", "FIGHTER", "CLERIC", "THIEF", "BARD", "PALADIN", "DRUID", "RANGER", "SORCERER", "MONK", "SHAMAN"))),
    "CDTWEAKS:2380": ("toda raça em todo kit", livre(None)),
    "CDTWEAKS:2371": ("classe dupla para quem não é humano", livre(("DUALCLASS",))),
    "CDTWEAKS:2357": ("toda raça em toda multiclasse", livre(SOLTAS)),
    "CDTWEAKS:2391": ("magias do paladino até o 6º círculo", igual_2da("mxsplpal", "cdtweaks/2da/alt_mxsplpal.2da")),
    "CDTWEAKS:2401": ("magias do patrulheiro até o 5º círculo", igual_2da("mxsplran", "cdtweaks/2da/alt_mxsplran.2da")),
    "CDTWEAKS:2410": ("druida com um eixo neutro qualquer", druidas),
    "CDTWEAKS:3030": ("aprender magia sem falhar", celulas("intmod", lambda cs, ls: [f"inteligência {k}: {x[0]}%" for k, x in ls.items() if int(x[0]) < 100])),
    "CDTWEAKS:3121": ("reclama da reputação, mas não vai embora", humor),
    "CDTWEAKS:3125": ("neutro contente com reputação média", neutros),
    "CDTWEAKS:3292": ("nome do protagonista no save automático", saves),
    "CDTWEAKS:3310": ("jogo novo com a IA da equipe desligada", perfil),
    "STRATAGEMS:4115": ("ladrão distribui pontos de 5 em 5", ladrao),
    "LIGHTINGPACK:2": ("contraste, brilho e gama um pouco acima", luz(a7contrast=1.2, a7brightness=0.1, a7gamma=1.1)),
    "LIGHTINGPACK:102": ("temperatura de cor de luz do dia, 6.500 K", luz(a7kelvin=6500)),
    "NOSTALGIAPACK:30": ("figuras do inventário do Baldur's Gate 1", lambda j: iguais("NostalgiaPack/bg1_paperdolls")(j) + iguais("NostalgiaPack/bg1_inventory_p")(j)),
    "HIDDENGAMEPLAYOPTIONS:103": ("tecla de atalho para magia de mago e de sacerdote", atalhos),
    "UNIVO_EET:1040": ("um uso a mais da Proteção contra o Mal por nível", promal),
    "UNIVO_EET:610": ("Luzes Dançantes, Escuridão e Fogo das Fadas na escolha", desejos),
    "UNIVO_EET:1120": ("cursores do Icewind Dale 2", iguais("univo_eet/cursor")),
    "A7-BANTERACCELERATOR:21": ("conversas entre companheiros a cada 40 s, 25%", sorte),
}


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("jogo", type=Path)
    a.add_argument("--so", action="append")
    a = a.parse_args(argv)
    ha, j, ruim, fora = {f"{m}:{n}" for m, n, *_ in componentes(a.jogo)}, Jogo(a.jogo), 0, 0
    for c, (oque, f) in EFEITOS.items():
        if a.so and c not in a.so:
            continue
        if c not in ha:
            fora += 1
            print(f"{c} {oque}: NAO INSTALADO")
            continue
        z = f(j)
        ruim += bool(z)
        print(f"{c} {oque}: " + ("certo" if not z else f"{len(z)} erro(s): " + "; ".join(z[:6])))
    print(f"{ruim} desfeito(s), {fora} fora da montagem")
    return 1 if ruim else 2 if fora else 0


if __name__ == "__main__":
    sys.exit(main())
