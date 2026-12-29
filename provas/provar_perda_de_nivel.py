#!/usr/bin/env python3
"""provar_perda_de_nivel.py - P292, numa COPIA: o que o motor faz com o NIVEL de quem perde experiencia (oitava rodada do Duet, 28/12/2026).

Uma partida so, na forma do em-obra/medir_regras_vida.py (reaproveitado por import, com o jogar() e a dificuldade normal dele).
Completa o provas/medir_experiencia_baixa.py, que ja mede nivel, vida e TAC0 depois de baixar, dormir e devolver, com o que faltava:
  - um CONTROLE: UVT2 nao perde nada; se a ficha dele mudar, a medida nao vale (saida 1);
  - a RECARGA: depois de baixar, salva, carrega esse save pela tela Carregar (sem fechar o jogo) e le de novo;
  - o BOTAO DE SUBIR: Infinity_CanLevelUp(retrato), o mesmo que o menu WORLD_LEVEL_UP_BUTTONS usa, lido antes, depois de baixar,
    depois de recarregar e depois de devolver a experiencia tirada. Devolver tudo volta ao numero de antes, que nao dava botao:
    se o botao aparecer ai, apareceu antes da hora. No fim o controle ganha 5.000.000 e o botao TEM de aparecer: e a prova de que a leitura funciona.
Dois jeitos de baixar, um em cada pessoa: a acao AddXPObject com valor negativo (UVT3) e o efeito 104 somando negativo (UVT4),
que e a outra forma de baixar que o pacote usa (medir_experiencia_baixa.py). Cada um tira TODA a experiencia da pessoa: fica abaixo do
limiar de qualquer nivel acima do 1, sem precisar ler a tabela XPLEVEL.

Uso: python3 provar_perda_de_nivel.py COPIA DESTINO [--so-comparar]      (~3 min; COPIA = pasta _prova-*, uma partida pela eet-vaga)
Resposta, uma linha por pessoa e por momento: "nivel fica", "nivel cai" ou "SEM MEDIDA", sem julgar qual e o certo.
Saida 0 = todas as linhas medidas; 1 = reprovado (o controle mudou, ou o botao do controle acendeu sem experiencia nova), dizendo onde;
      2 = sem prova (partida sem saves, log sem botao, recarga que nao aconteceu, experiencia que nao baixou; leitura vazia e sempre 2).
Nao rodado por quem escreveu: escrito sem o jogo. O roteiro de tela (passos) copia o do medir_experiencia_baixa.py e a recarga do provar_volta.py --recarrega.
"""
import argparse
import re
import struct
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
EET = Path.home() / "Projetos/Enhanced Edition Trilogy (EET)"
for _p in (AQUI, EET / "ferramentas", EET / "provas", EET / "em-obra"):  # o ultimo inserido vem primeiro: vale o de em-obra/
    sys.path.insert(0, str(_p))

CONTROLE, ACAO, EFEITO = "UVT2", "UVT3", "UVT4"
PESSOAS = {CONTROLE: "controle (nao perde nada)", ACAO: "acao AddXPObject negativa", EFEITO: "efeito 104 somando negativo"}
PARADAS = ("antes", "baixou", "recarregou", "devolveu")
SOBE_CONTROLE = 5000000  # o bastante para qualquer nivel da tabela: com o teto aberto (P13) o botao tem de acender
RECARGA_MS = 45000  # o roteiro carrega o save nesse intervalo; a fila Lua espera o mundo voltar (PRONTO)
MARCA = "UVPNSUJO"  # posta DEPOIS do save "baixou": se aparecer no save "recarregou", a recarga nao aconteceu


def vaga(nome):
    """UVTn fica na vaga n+1 (o protagonista e a 0), como no medir_experiencia_baixa.py; o retrato e a mesma vaga [Provavel]"""
    return int(nome[3:]) + 1


def mv():
    import medir_regras_vida  # noqa: E402  so na hora de jogar: o teste importa este arquivo sem o projeto
    return medir_regras_vida


def xp_da_equipe(equipe_save):
    """{UVTn: experiencia} lida do save da equipe antes da partida, na ordem em que o provar_familiar.jogar a monta"""
    m = mv()
    gam = m.v.gam_de(equipe_save).read_bytes()
    return {f"UVT{i}": struct.unpack_from("<I", cre, 0x18)[0] for i, (_, cre) in enumerate(m.v.criados(gam))}


def magias(xp_efeito):
    b = bytearray(mv().des.magia(104, -xp_efeito, 0))
    struct.pack_into("<BBI", b, 0x9A + 12, 1, 0, 0)  # permanente: com os 600 s do des.magia so muda o valor passageiro, e o save fica igual (28/12/2026)
    return {"UVPNMENO": bytes(b)}


def botoes(fase):
    """linha de log com o botao de subir de cada retrato"""
    return "uvLog('botao " + fase + " ' .. " + " .. ' ' .. ".join(f"'{i}=' .. tostring(Infinity_CanLevelUp({i}))" for i in range(6)) + ")"


def fases(xp):
    m = mv()
    ev = m.r.eval_
    salva = (12000, ev("SaveGame(1)"))

    def em(quem, acao):
        return ev(f'ActionOverride("{quem}",{acao})')
    tira = em(ACAO, f'AddXPObject("{ACAO}",-{xp[ACAO]})') + " " + em(EFEITO, 'ApplySpellRES("UVPNMENO",Myself)')
    devolve = " ".join(em(q, f'AddXPObject("{q}",{xp[q]})') for q in (ACAO, EFEITO))
    return [(3000, "uvLog('comeca') " + botoes("antes")), salva,                                   # 1, 2: antes
            (5000, tira), (3000, botoes("baixou")), salva,                                       # 3 a 5: baixou
            (2000, ev(f'SetGlobal("{MARCA}","GLOBAL",1)')), (RECARGA_MS, "uvLog('recarrega')"),  # 6, 7: o roteiro carrega o save
            (3000, botoes("recarregou")), salva,                                                 # 8, 9: recarregou
            (5000, devolve), (3000, botoes("devolveu")), salva,                                  # 10 a 12: devolveu
            (5000, em(CONTROLE, f'AddXPObject("{CONTROLE}",{SOBE_CONTROLE})')), (3000, botoes("controle")),  # 13, 14
            (1000, "uvLog('fim')")]


def lua(xp):
    m = mv()
    return m.r.MOTOR + "uvP = {\n" + "".join(f"  {{{ms}, function() {m.p.PRONTO}{x} end}},\n" for ms, x in fases(xp)) + "}\n"


def passos(xp):
    m = mv()
    fs = fases(xp)
    onde = [i for i, (_, x) in enumerate(fs, 1) if "SaveGame" in x]
    recarga = next(i for i, (_, x) in enumerate(fs, 1) if "recarrega" in x)
    t = m.v.ABRE
    for nome, i in zip(PARADAS, onde):
        t += f"pula:UVREF.fase.{i}[.] espera:3 saves:{nome},1 "
        if nome == "baixou":  # Escape cai nas Opcoes; Carregar > 1a linha (o save rapido mais novo) > Carregar, como no provar_volta.py
            t += (f"log:UVREF.fase.{recarga}[.] tecla:Escape espera:1.5 clique:ESC_MENU/LOAD_GAME_BUTTON espera:1.5 clique:637,390 espera:3 "
                  "foto:lista clique:LOAD/LOAD_BUTTON espera:9 foto:recarregou ")
    return (t + "log:UVREF.botao.controle espera:1 foto:fim").split()  # sem esperar, o jogo fechava no ultimo save e o controle nunca era lido


def ler_botoes(log):
    """{fase: {vaga: True/False}} das linhas 'UVREF botao FASE 0=true 1=false ...'; a ultima linha de cada fase vale"""
    out = {}
    for fase, resto in re.findall(r"UVREF botao (\w+) ((?:\d=\w+ ?)+)", log):
        out[fase] = {int(k): v in ("true", "1") for k, v in re.findall(r"(\d)=(\w+)", resto)}  # retrato i = vaga i; o motor responde 0 ou 1
    return out


def ler(save):
    """{vaga: (experiencia, nivel, vida maxima, TAC0)} pelo leitor do medir_experiencia_baixa.py; + marca de recarga"""
    import medir_experiencia_baixa as mx
    return mx.ler(save), MARCA.encode() in mv().v.gam_de(save).read_bytes().upper()


def nivel(a, b):
    if b[0] >= a[0]:
        return "SEM MEDIDA (a experiencia nao baixou)"
    return "nivel cai" if b[1] < a[1] else "nivel fica" if b[1] == a[1] else f"SEM MEDIDA (nivel subiu: {a[1]} -> {b[1]})"


def julgar(fichas, marcas, bot):
    """fichas = {parada: {vaga: (xp, nivel, vida, TAC0)}}; marcas = {parada: marca de recarga no save}; bot = {fase: {vaga: bool}}
    -> (linhas, ruim, sem): linhas = [(quem, momento, resposta)]; ruim = [onde reprovou]; sem = [o que ficou sem prova]"""
    linhas, ruim, sem = [], [], []
    faltam = [x for x in PARADAS if not fichas.get(x)]
    if faltam:
        return linhas, ruim, [f"a partida nao gravou: {', '.join(faltam)}"]
    a, b, c, d = (fichas[x] for x in PARADAS)
    vc = vaga(CONTROLE)
    if any(vc not in f for f in (a, b, c, d)):
        return linhas, ruim, ["o controle nao esta no save"]
    for parada in ("baixou", "recarregou", "devolveu"):
        if fichas[parada][vc] != a[vc]:
            ruim.append(f"controle {CONTROLE} mudou de 'antes' para '{parada}': {a[vc]} -> {fichas[parada][vc]}")
    recarregou = not marcas.get("recarregou", True)
    if not recarregou:
        sem.append("a recarga nao aconteceu: o save 'recarregou' tem a marca posta depois do 'baixou'")
    for q in (ACAO, EFEITO):
        n = vaga(q)
        if any(n not in f for f in (a, b, c, d)):
            sem.append(f"{q} nao esta no save")
            continue
        linhas.append((PESSOAS[q], "depois de baixar", nivel(a[n], b[n]) + f" | antes {a[n]}, depois {b[n]}"))
        linhas.append((PESSOAS[q], "depois de recarregar", (nivel(a[n], c[n]) + f" | {c[n]}") if recarregou else "SEM MEDIDA (sem recarga)"))
        mudou = [nome for nome, i in (("vida maxima", 2), ("TAC0", 3)) if b[n][i] != a[n][i]]
        linhas.append((PESSOAS[q], "vida maxima e TAC0 depois de baixar", ("mudou " + ", ".join(mudou)) if b[n][0] < a[n][0] and mudou else "ficam" if b[n][0] < a[n][0] else "SEM MEDIDA"))
    # botao: o controle tem de acender so no fim; quem antes ja tinha o botao nao serve para "antes da hora"
    funciona = bot.get("controle", {}).get(vc) is True
    for fase in ("antes", "baixou", "recarregou", "devolveu"):
        if bot.get(fase, {}).get(vc) is True:
            ruim.append(f"o botao do controle {CONTROLE} acendeu em '{fase}', sem experiencia nova")
    for q in (ACAO, EFEITO):
        n = vaga(q)
        antes, depois = bot.get("antes", {}).get(n), bot.get("devolveu", {}).get(n)
        if not funciona or antes is None or depois is None:
            resposta = "SEM MEDIDA (a leitura do botao nao provou que funciona)" if not funciona else "SEM MEDIDA (sem linha de botao no log)"
        elif antes:
            resposta = "SEM MEDIDA (o botao ja estava aceso antes de baixar)"
        elif n in d and d[n][0] != a[n][0]:
            resposta = f"SEM MEDIDA (a experiencia nao voltou ao numero de antes: {a[n][0]} -> {d[n][0]})"
        else:
            caiu = n in d and d[n][1] < a[n][1]
            resposta = ("botao nao aparece antes da hora" if not depois else
                        f"botao aparece para devolver o nivel perdido (nivel no save: {d[n][1]}, antes {a[n][1]})" if caiu else "botao aparece antes da hora")
        linhas.append((PESSOAS[q], "botao de subir com a experiencia de antes devolvida", resposta))
    if not bot:
        sem.append("o log nao tem nenhuma linha de botao")
    return linhas, ruim, sem


def saida(linhas, ruim, sem):
    """0 = tudo medido; 1 = reprovado; 2 = sem prova. Nada lido e sempre 2"""
    if ruim:
        return 1
    if sem or not linhas or all(r.startswith("SEM MEDIDA") for _, _, r in linhas):
        return 2
    return 2 if any(r.startswith("SEM MEDIDA") for _, _, r in linhas) else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        m = mv()
        xp = xp_da_equipe(m.ida.equipe())
        if any(q not in xp for q in PESSOAS) or not xp[ACAO] or not xp[EFEITO]:
            print("SEM PROVA: a equipe do save nao tem UVT2, UVT3 e UVT4 com experiencia")
            return 2
        if not m.jogar(a, magias(xp[EFEITO]), lua(xp), passos(xp)):
            return 2
    log = a.destino / "partida/jogo.log"
    texto = log.read_text(encoding="utf-8", errors="replace") if log.is_file() else ""
    print(*re.findall(r"UVREF ERRO.*", texto), sep="\n")
    fichas, marcas = {}, {}
    for nome in PARADAS:
        x = mv().v.ultimo(a.destino / "partida" / nome) if (a.destino / "partida" / nome).is_dir() else None
        if x:
            fichas[nome], marcas[nome] = ler(x)
    linhas, ruim, sem = julgar(fichas, marcas, ler_botoes(texto))
    for quem, momento, resposta in linhas:
        print(f"{quem} | {momento} | {resposta}")
    for r in ruim:
        print("REPROVADO:", r)
    for s in sem:
        print("SEM PROVA:", s)
    return saida(linhas, ruim, sem)


if __name__ == "__main__":
    sys.exit(main())
