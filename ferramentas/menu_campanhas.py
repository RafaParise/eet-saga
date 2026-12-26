#!/usr/bin/env python3
"""menu_campanhas.py - lista de campanhas do menu do EET em pt-BR (o EET nao tem essa traducao) e com a sugestao de ordem.

So muda os textos `EET_*` do override/M_K#TBL.lua. A ordem fisica da lista NAO muda: o ui.menu compara a posicao com constantes do motor.
Uso:
  python3 ferramentas/menu_campanhas.py PASTA_DO_JOGO [--aplicar | --desfazer]    sem opcao so mostra; saida 1 se houver o que mudar
Tambem poe o titulo "Icewind Dale II" no alto do menu: a LeUI troca o TITLE.BAM da EET por um sem o quadro 10, e o jogo mostrava "Baldur's Gate".
O EET_end regrava o arquivo: rodar de novo depois dele. O original fica em PASTA/.menu-antes.
"""
import argparse
import re
import shutil
import struct
import sys
from pathlib import Path

from consertar_shaders import gravar

GUARDA = ".menu-antes"
NOME = "M_K#TBL.lua"
TEXTOS = {
    "EET_CMP_TITLE_BG1": "Baldur's Gate",
    "EET_CMP_TITLE_SOD": "Cerco de Dragonspear",
    "EET_CMP_TITLE_SOA": "Shadows of Amn",
    "EET_CMP_TITLE_TOB": "Throne of Bhaal",
    "EET_CMP_TITLE_BP1": "The Black Pits",
    "EET_CMP_TITLE_BP2": "Gladiadores de Thay",
    "EET_CMP_TITLE_TUT": "Tutorial",
    "EET_CMP_TEXT_BG1": '"Quem luta com monstros deve cuidar para não se tornar um monstro... quando você olha por muito tempo para o abismo, o abismo também olha para você..." -Friedrich Nietzsche\n\n'
        "Até onde a memória alcança, seu mundo sempre coube dentro das muralhas de Candlekeep. Gorion, seu pai adotivo, fez tudo o que pôde para manter você em segurança.\n\n"
        "Tudo isso está para mudar. Forçado a deixar o lar em circunstâncias misteriosas, você se vê num conflito que pôs a Costa da Espada à beira da guerra. Uma falta de ferro de origem desconhecida "
        "ameaça lançar a cidade de Baldur's Gate contra Amn. E há algo mais em ação, muito mais sinistro do que você pode imaginar...",
    "EET_CMP_TEXT_SOD": '"O destino conduz quem o segue e arrasta quem resiste." -Plutarco\n\n'
        "A ameaça da guerra paira sobre a cidade de Baldur's Gate. Uma cruzada marcha do norte, tomando suprimentos, recrutando gente à força e interrompendo o comércio na Costa da Espada. "
        "Quem lidera o exército é uma guerreira carismática, a Dama Brilhante, de passado envolto em mistério. Dizem que ela segue um propósito divino. Será que os deuses a guiam?\n\n"
        "Quanto mais você se afasta da cidade, mais percebe quantas forças têm interesse no desfecho. Baldur's Gate confia em você, mas é preciso decidir a quem você serve de verdade antes de enfrentar "
        "a Dama Brilhante nas ruínas do Castelo de Dragonspear...",
    "EET_CMP_TEXT_SOA": '"O Senhor do Assassinato perecerá, mas em sua ruína gerará uma prole mortal. O caos será semeado por onde ela passar..." -Assim diz o sábio Alaundo\n\n'
        "Sequestro. Prisão. Tortura. O mago Irenicus mantém você em cativeiro na fortaleza dele e tenta arrancar os poderes que são seus por nascimento.\n\n"
        "Você vai resistir ao mal que carrega, forjar uma lenda heroica e destruir a essência sombria que assombra seus sonhos? Ou vai abraçar a natureza monstruosa, abrir um rastro de destruição pelos "
        "reinos e ascender como o novo Senhor do Assassinato?",
    "EET_CMP_TEXT_TOB": '"Não há paz para uma cria de Bhaal. Você aprendeu essa lição muitas vezes, vendo sofrer todos os que lhe são próximos por causa do seu sangue maculado."\n\n'
        "Bem-vindo a Baldur's Gate II: Throne of Bhaal, a expansão de Shadows of Amn e o capítulo final da série Baldur's Gate. O tempo da profecia chegou.",
    "EET_CMP_TEXT_BP1": '"Venham, venham todos! Deliciem os olhos com a mais maravilhosa magnificência marcial que o Subterrâneo tem a oferecer!" -Baeloth, o Animador\n\n'
        "Nas profundezas do Subterrâneo, onde poucos ousam pisar, o drow louco Baeloth usou seu domínio da magia para obrigar uma colônia de duergar a construir uma arena do jeito dele. "
        "Convidou gente de todos os reinos, de Maztica a Menzoberranzan, e todos virão: Baeloth é conhecido como um excelente anfitrião.\n\n"
        "(Campanha à parte, com equipe própria, a partir do nível 1.)",
    "EET_CMP_TEXT_BP2": '"Venham, venham todos! Ao maior espetáculo deste lado do plano Astral!" -Dennaton\n\n'
        "Bem-vindo a Black Pits II: Gladiadores de Thay, a continuação de Black Pits. Explore a tática dos combates de alto nível de Dungeons & Dragons. Jogue seus captores uns contra os outros enquanto "
        "escapa de armadilhas e luta pela vida contra demi-liches, devoradores de mentes e os lendários githyanki.\n\n"
        "(Campanha à parte, com equipe própria e nível alto.)",
    "EET_CMP_TEXT_TUT": '"Olá, criança. Vamos continuar suas lições?" -Tutor\n\n'
        "Bem-vindo ao Palácio Ducal, a área de treino de Baldur's Gate: Enhanced Edition. É um passeio simples pelas habilidades básicas do jogo. Quando a área carregar, um personagem do jogo vai guiar você "
        "por combates, magias, habilidades de ladrão e as interações mais comuns deste mundo.",
    "EET_WARNING_TITLE": "ATENÇÃO",
    "EET_WARNING_TEXT": "A instalação do mod Baldur's Gate: Enhanced Edition Trilogy ainda não terminou.\n\nDEPOIS de instalar todos os outros mods, rode o EET_end para concluir.\n\n"
        "Em caso de dúvida, consulte o leia-me do pacote do mod.",
    "EET_CHAPTER": "Capítulo ",
}

# So existem depois do IWD_EET_Integration 100 (passo iwd-menu). O mod traz so "Welcome to Icewind Dale".
DO_IWD = {
    "EET_CMP_TEXT_ID1": "Bem-vindo a Icewind Dale. No extremo norte de Faerûn, a vila de Easthaven prepara uma expedição a Kuldahar, onde o frio esconde um mal antigo.\n\n"
        "(Campanha à parte, com equipe própria. Na saga, a sua equipe chega aqui pela viagem depois do Baldur's Gate 1.)",
    "EET_CMP_TEXT_ID2": "Bem-vindo a Icewind Dale II. Décadas depois, as Dez Cidades estão cercadas por goblins e orcs, e Targos contrata aventureiros para defender o porto.\n\n"
        "(Campanha à parte, com equipe própria. Na saga, a sua equipe chega aqui pela viagem em Shadows of Amn. Boa parte dos textos está em inglês.)",
}


ICEWIND = (4021, 349, 449, 605, 108, 0, 0)  # onde a LeUI guarda o titulo "Icewind Dale"


def lua(texto):
    return '"' + texto.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'


def traduzir(dados):
    """Devolve (texto novo, chaves nao achadas)."""
    faltam = []
    for chave, valor in {**TEXTOS, **DO_IWD}.items():
        padrao = re.compile(r'(?m)^(\s*' + re.escape(chave) + r'\s*=\s*)"(?:[^"\\\n]|\\.)*"')
        dados, n = padrao.subn(lambda m: m.group(1) + lua(valor), dados)
        if n != 1 and not (n == 0 and chave in DO_IWD):
            faltam.append(chave)
    return dados, faltam


def titulo_iwd2(bam):
    """O TITLE.BAM da LeUI (10 quadros) com o quadro 10: o "Icewind Dale" dela e mais dois "I" do mesmo desenho. None se nao e o caso.
    O quadro 10 da EET original NAO serve: e o titulo do Planescape: Torment (visto em foto, 23/12/2026)."""
    if bam[:8] != b"BAM V2  ":
        return None
    nf, nc, nb, of, oc, ob = struct.unpack_from("<6I", bam, 8)
    if nf != 10 or nc != 1:
        return None
    w, h, x, y, b, n = struct.unpack_from("<HHhhHH", bam, of + 12 * 9)
    if n != 1 or struct.unpack_from("<7I", bam, ob + 28 * b) != ICEWIND:
        return None
    pag, px, py = ICEWIND[:3]
    # no quadro de 605 de largura o desenho vai de 105 a 497, e o "I" de 107 a 155; o conjunto fica centrado
    blocos = b"".join(struct.pack("<7I", pag, px + de, py, larg, h, para, 0) for de, larg, para in ((105, 392, 50), (107, 48, 456), (107, 48, 504)))
    quadros = bam[of:of + 12 * nf] + struct.pack("<HHhhHH", w, h, x, y, nb, 3)
    ini = 0x20
    return (bam[:8] + struct.pack("<6I", nf + 1, nc, nb + 3, ini, ini + len(quadros), ini + len(quadros) + 4)
            + quadros + struct.pack("<HH", nf + 1, 0) + bam[ob:ob + 28 * nb] + blocos)


def achar_titulo(jogo):
    """o TITLE.BAM no override, com a grafia que tiver: o passo do P197 troca a dos nomes"""
    return next((p for p in (jogo / "override").iterdir() if p.name.lower() == "title.bam"), jogo / "override/TITLE.BAM")


def titulo(jogo, aplicar):
    """True se ha o que mudar (e muda, se aplicar)."""
    alvo = achar_titulo(jogo)
    novo = titulo_iwd2(alvo.read_bytes()) if alvo.is_file() else None
    if novo is None:
        return False
    if aplicar:
        (jogo / GUARDA).mkdir(exist_ok=True)
        shutil.copy2(alvo, jogo / GUARDA / "TITLE.BAM")
        gravar(alvo, novo)
    return True


def main(argv=None):
    ap = argparse.ArgumentParser(description="Menu de campanhas do EET em pt-BR")
    ap.add_argument("jogo", type=Path)
    modo = ap.add_mutually_exclusive_group()
    modo.add_argument("--aplicar", action="store_true")
    modo.add_argument("--desfazer", action="store_true")
    a = ap.parse_args(argv)
    alvo, guarda = a.jogo / "override" / NOME, a.jogo / GUARDA / NOME
    if not alvo.is_file():
        print(f"nao achei {alvo}")
        return 2
    if a.desfazer:
        velho = a.jogo / GUARDA / "TITLE.BAM"
        if velho.is_file():
            gravar(achar_titulo(a.jogo), velho.read_bytes())
            velho.unlink()
        if not guarda.is_file():
            print("nada a desfazer")
            return 0
        gravar(alvo, guarda.read_bytes())
        print("menu original devolvido")
        return 0
    antes = alvo.read_bytes()
    novo, faltam = traduzir(antes.decode("utf-8"))
    if faltam:
        print(f"o arquivo mudou de forma; nao achei uma vez so: {', '.join(faltam)}. Nada gravado.")
        return 2
    falta_titulo = titulo(a.jogo, a.aplicar)
    if falta_titulo:
        print("titulo do Icewind Dale II " + ("posto no menu" if a.aplicar else "falta no menu; rode com --aplicar"))
    if novo.encode("utf-8") == antes:
        print("menu ja em pt-BR")
        return int(falta_titulo and not a.aplicar)
    if not a.aplicar:
        print(f"menu em ingles; rode com --aplicar")
        return 1
    guarda.parent.mkdir(exist_ok=True)
    shutil.copy2(alvo, guarda)
    gravar(alvo, novo.encode("utf-8"))
    print(f"menu em pt-BR; original em {guarda}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
