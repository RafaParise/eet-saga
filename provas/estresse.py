#!/usr/bin/env python3
"""estresse.py - P165 da EET: milhares de cliques e teclas sorteados numa CÓPIA, em todas as telas, sem queda nem trava, e o save abrindo no fim.

  python3 estresse.py COPIA DESTINO [--semente N] [--acoes 1000] [--partidas 3] [--base SAVE] [--segundos 280] [--inicio mundo|menu|menu-direto|criacao|nivel]
  python3 estresse.py COPIA DESTINO --repetir DESTINO/s7/acoes.txt      as mesmas ações, na mesma ordem e com as mesmas esperas

Cada menu do jogo avisa no jogo.log quando aparece ("tela NOME") e bate a cada 2 s. O sorteador lê isso e mira num botão da tela aberta (6 em 10), num ponto qualquer (2 em 10) ou aperta uma tecla do jogo.
De tempos em tempos uma loja, uma estalagem, um templo ou uma subida de nível se abre pela ação do próprio jogo, para o clique chegar a essas telas também.
Com --inicio menu a partida volta ao menu inicial pelos cliques de gente (Escape, "Sair do jogo", "Menu principal"; menu-direto chama a função do botão a partir do mapa, sem abrir as opções);
--inicio criacao entra em "Novo jogo" e --inicio nivel dá experiência de sobra à equipe. Nas telas de criação e de subir de nível o sorteio tem rumo (escolhe na lista, aperta "Pronto", abre o próximo passo): sem isso ele nunca passava da segunda. No menu: campanhas, criação de personagem, importar, carregar e opções, aonde quase ninguém chega sorteando a partir do mapa.
QUEDA    o processo do jogo morreu         TRAVA  nenhuma tela bateu por 20 s        ERRO  linha de erro do Lua no jogo.log (com a ação que a precedeu)
No fim a tecla de gravar é apertada no mundo, e uma partida nova abre o último save. Sair do jogo e abrir página da internet viram só um aviso no log: não são defeito, e acabariam a prova.
Grava em DESTINO/s<semente>: acoes.txt, jogo.log, queda.png ou trava.png; e DESTINO/resumo.json. Saída 0 = tudo certo; 1 = há defeito; 2 = sem vaga ou uso errado.
NÃO prova: que cada tela faz o que devia. Só que ninguém derruba nem trava o jogo clicando."""
import argparse
import json
import os
import random
import re
import shlex
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path[:0] = [str(Path.home() / "Projetos-locais/Enhanced Edition Trilogy (EET)/ferramentas")]
import cliques_fixos as c  # noqa: E402
import foto_jogo as f  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_reforma as r  # noqa: E402

BASE = Path.home() / "Jogos/_fotos-provas/folha-p129/base-escudos"
TECLAS = "i r j m p g k o s a q Escape space Return Tab 1 2 3 4 5 6 7 8 F1 F2 F5 equal".split()
PARADO = 20  # segundos sem nenhuma tela bater
ERRO = re.compile(r"attempt to|syntax error|bad argument|stack traceback|Invalid token|Assert")
CONHECIDO = re.compile(r"attempt to index field '\?'")  # o motor desenhando a ficha antes de ela chegar: aparece em toda partida, com ou sem os nossos mods
LUA = r"""
uvTelas, uvBate, uvEspera = {}, 0, {}
function uvSoNoMundo(f) uvEspera[#uvEspera + 1] = f end
function uvNoMundo(t)
  for _, m in ipairs({'BACKGROUND', 'START', 'START_MAIN', 'START_SP', 'START_CAMPAIGN_SELECT', 'LOAD'}) do
    if t - (uvTelas[m] or -9999) < 1500 then return false end
  end
  return true
end
function uvTela(nome)
  local t = Infinity_GetClockTicks()
  if t - (uvTelas[nome] or -9999) > 700 then uvTelas[nome] = t uvLog('tela ' .. nome) end
  if nome == 'WORLD_ACTIONBAR' and uvEspera[1] and uvNoMundo(t) then table.remove(uvEspera, 1)() uvLog('abriu no mundo') end
  return ''
end
Infinity_ShutdownGame = function() uvLog('pediu para sair') end
Infinity_LaunchURL = function() uvLog('pediu a internet') end
"""
ABRE = ['StartStore("UVRUPERT",Player1)', 'StartStore("INN2616",Player1)', 'StartStore("TEM4003",Player1)', 'StartStore("STO4803",Player1)', "AddXPObject(Player1,20000)", "AddXPObject(Player2,90000)", 'GiveItemCreate("BAG02",Player1,1,0,0)', "RestParty()"]


def no_mundo(acao):
    """a ação espera o mundo na tela: loja aberta por cima do menu principal derruba o jogo (01/01/2027), e mão de jogador não chega lá"""
    return f"uvSoNoMundo(function() {r.eval_(acao)} end)"


CRIA = re.compile(r"CHARGEN_|CHARACTER_(PORTRAIT|COLOR|SOUND)$")
SAIR = "espera:4 tecla:Escape espera:2 foto:opcoes clique:ESC_MENU/QUIT_GAME_BUTTON espera:1.5 foto:aviso clique:POPUP_FOURBUTTON/rightText espera:8 foto:menu"


def avisa_tela(menu):
    """todo menu com o aviso dele, e sem as saídas que acabariam a prova"""
    menu = menu.replace("startEngine:OnQuitButtonClick()", "uvLog('pediu para sair')")
    menu = menu.replace("startEngine:OnMultiPlayerButtonClick()", "uvLog('pediu o jogo em rede')")  # o saguão mostra partidas de gente de verdade (25/12): clique sorteado não entra lá
    partes = re.split(r"(?m)^(?=menu\b)", menu)
    for i, m in enumerate(partes[1:], 1):
        nome = re.search(r"(?m)^\s*name\s+['\"]([^'\"]+)['\"]", m)
        onde = re.search(r"(?m)^[ \t]*(label|button|text|list|edit)[ \t]*$", m)
        if nome and onde and "CHOOSE_SPELLS" not in nome[1]:  # fecha a si mesmo pelo gancho e derruba o jogo (provar_reforma.gancho)
            partes[i] = m[:onde.start()] + f"\tlabel\n\t{{\n\t\tarea 0 0 1 1\n\t\ttext lua \"uvTela('{nome[1]}')\"\n\t\ttext style \"label\"\n\t}}\n" + m[onde.start():]
    return "".join(partes)


def alvos(texto):
    """{menu: [centro de cada elemento que recebe clique]} na tela de 1280x720"""
    ms = c.menus(texto)
    out = {}
    for nome, (_, its) in ms.items():
        pts = [c.centro(ms, nome, i) for i, it in enumerate(its) if it[0] in c.CLICA | {"slot"} and it[1][2] > 4 and it[1][3] > 4]
        out[nome] = [(x, y) for x, y in pts if 0 <= x < 1280 and 0 <= y < 720]
        if CRIA.match(nome):
            out["pronto " + nome] = [c.achar(ms, "|".join(f"{nome}/{b}" for b in ("DONE_BUTTON", "OnDoneButtonClick", "VENTURE_FORTH", "uvAparPronto"))) or (804, 675)]
    return out


def rumo(rnd, telas, mapa):
    """nas telas de criação e de subir de nível: o que uma pessoa faria a seguir; None = sorteio comum"""
    passo, q = [x for x in telas if CRIA.match(x)], rnd.random()
    if passo:
        t = passo[-1]
        if t == "CHARGEN_NAME" and q < 0.4:
            return ("texto", "ze", "", 120)
        if q < 0.5:  # a lista da esquerda, com o "escolher por mim" das magias embaixo dela
            return ("clique", rnd.randrange(485, 800), rnd.randrange(110, 625), 120)
        return ("clique", *rnd.choice(mapa.get("pronto " + t) or [(804, 675)]), 250) if q < 0.88 else None
    if "CHARGEN" in telas and q < 0.85:  # os passos, de cima para baixo, e o "Aceitar"
        return ("clique", *rnd.choice([(641, y) for y in (155, 196, 239, 281, 323, 365, 406, 449)] * 2 + [(1007, 675)]), 250)
    if "WORLD_LEVEL_UP_BUTTONS" in telas and q < 0.12 and mapa.get("WORLD_LEVEL_UP_BUTTONS"):
        return ("clique", *rnd.choice(mapa["WORLD_LEVEL_UP_BUTTONS"]), 500)
    return None


def sorteia(rnd, telas, mapa):
    """uma ação: (verbo, a, b, espera em ms)"""
    if a := rumo(rnd, telas, mapa):
        return a
    espera = rnd.choice((60, 120, 120, 250, 500))
    q = rnd.random()
    pontos = [x for t in telas for x in mapa.get(t, ())]
    if q < 0.6 and pontos:
        x, y = rnd.choice(pontos)
        return ("direito" if rnd.random() < 0.12 else "clique", x + rnd.randint(-4, 4), y + rnd.randint(-4, 4), espera)
    if q < 0.8:
        return ("direito" if rnd.random() < 0.15 else "clique", rnd.randrange(1280), rnd.randrange(720), espera)
    return ("tecla", "Escape" if rnd.random() < 0.3 else rnd.choice(TECLAS), "", espera)


def faz(a):
    verbo, x, y, ms = a
    cmd = ["key", str(x)] if verbo == "tecla" else ["type", "--delay", "60", str(x)] if verbo == "texto" else ["mousemove", str(x), str(y), "sleep", "0.05", "mousedown", b := "3" if verbo == "direito" else "1", "sleep", "0.06", "mouseup", b]
    subprocess.run(["xdotool", *cmd], check=False, timeout=20)
    time.sleep(int(ms) / 1000)


class Vigia:
    """lê o que o jogo escreveu de novo: as telas vivas, os erros e quando foi a última batida"""

    def __init__(self, log):
        self.f, self.vistas, self.vivas, self.erros, self.batida = log.open(errors="replace"), set(), {}, [], time.monotonic()

    def olha(self, ultima=""):
        agora, antes = time.monotonic(), ""
        for linha in self.f:
            if m := re.search(r"UVREF tela (\S+)", linha):
                self.vistas.add(m[1])
                self.vivas[m[1]] = self.batida = agora
            elif ERRO.search(linha) and not CONHECIDO.search(linha):
                # "stack traceback:" sozinho nao diz nada: vai a linha de antes, que e a mensagem (25/12, a tela de atalhos)
                self.erros.append(((antes if "stack traceback" in linha else linha).strip()[:300], ultima))
            antes = linha
        return [t for t, q in self.vivas.items() if agora - q < 1.2]


def dentro(destino, pid, semente, quantas, segundos, repetir=None):
    """roda na tela virtual, ao lado do jogo"""
    destino, rnd, ate = Path(destino), random.Random(semente), time.monotonic() + segundos
    mapa, vigia, feitas = json.loads((destino / "alvos.json").read_text()), Vigia(destino / "jogo.log"), []
    fila = [tuple(x.split("\t")) for x in Path(repetir).read_text().splitlines()] if repetir else None
    fim, vivo = "completo", lambda: Path(f"/proc/{pid}").exists() and "zombie" not in Path(f"/proc/{pid}/status").read_text()
    with (destino / "acoes.txt").open("w") as saida:
        for i in range(len(fila) if fila else quantas):
            a = fila[i] if fila else sorteia(rnd, vigia.olha(feitas[-1] if feitas else ""), mapa)
            feitas.append(" ".join(map(str, a[:3])))
            saida.write("\t".join(map(str, a)) + "\n")
            saida.flush()  # a ação que derruba o jogo tem de estar no arquivo
            faz(a)
            if not vivo():
                fim = "QUEDA"
                break
            vigia.olha(feitas[-1])
            if time.monotonic() - vigia.batida > PARADO:
                fim = "TRAVA"
                break
            if time.monotonic() > ate:
                fim = "tempo"
                break
    voltou = False
    if fim in ("completo", "tempo"):
        for _ in range(25):  # fechar o que ficou aberto até o mundo aparecer sozinho
            vigia.olha("fechando")
            time.sleep(2.7)
            if "WORLD_ACTIONBAR" in vigia.olha("fechando") or "RIGHT_SIDEBAR" in vigia.vivas and len(vigia.olha()) < 9:
                voltou = True
            if voltou or not vivo():
                break
            faz(("tecla", "Escape", "", 300))
        faz(("tecla", "q", "", 6000))
        if not vivo():  # caiu fechando as telas: a queda de 25/12 veio 1 s depois da última ação e saiu como "completo"
            fim = "QUEDA"
    if fim in ("QUEDA", "TRAVA"):
        subprocess.run(["timeout", "5", "gamescopectl", "screenshot", str(destino / f"{fim.lower()}.png")], check=False, stdout=subprocess.DEVNULL)
        time.sleep(1)
    subprocess.run(["timeout", "5", "gamescopectl", "screenshot", str(destino / "fim.png")], check=False, stdout=subprocess.DEVNULL)
    time.sleep(1.5)
    saves = Path(os.environ["HOME"]) / f.PERFIL / "save"
    novos = sorted((x for x in saves.glob("*/*.gam") if x.stat().st_size), key=lambda x: x.stat().st_mtime) or sorted(saves.glob("*/*.GAM"), key=lambda x: x.stat().st_mtime)
    if novos:
        shutil.rmtree(destino / "ultimo", ignore_errors=True)
        shutil.copytree(novos[-1].parent, destino / "ultimo")
    (destino / "fim.json").write_text(json.dumps({"fim": fim, "acoes": len(feitas), "telas": sorted(vigia.vistas), "erros": vigia.erros, "ultimas": feitas[-8:], "save": novos[-1].parent.name if novos else None}, ensure_ascii=False, indent=1))


def joga(argv):
    """no lugar do foto_jogo.py: entra na partida com os passos dele e, no último, passa a vez ao sorteador"""
    de_verdade, op = f.roteiro, json.loads(os.environ["UV_ESTRESSE"])

    def roteiro(passos, destino, sobe=0):  # lá dentro o HOME é de mentira: a pasta das ferramentas vai por fora
        op_ = op["casos"][destino.name]
        fila = f" --repetir {shlex.quote(op['repetir'])}" if op["repetir"] else ""
        (destino / "alvos.json").parent.mkdir(parents=True, exist_ok=True)
        (destino / "alvos.json").write_text(json.dumps(op["alvos"]))
        return de_verdade(passos[:-1], destino, sobe) + f"\nPYTHONPATH={shlex.quote(str(Path(c.__file__).parent))} python3 {shlex.quote(__file__)} --dentro {shlex.quote(str(destino))} $J {op_} {op['acoes']} {op['segundos']}{fila} 2>{shlex.quote(str(destino / 'sorteador.log'))}"
    f.roteiro = roteiro
    return f.main(argv)


def rodar(copia, destino, sementes, acoes, segundos, base, repetir, juntos, inicio="mundo", carregador=False):
    casos = {f"s{s}": [(1200, "uvLog('comeca')")] + [(int(1000 * segundos / 14), no_mundo(f"ActionOverride(Player1,{x})")) for x in random.Random(s).sample(ABRE, len(ABRE))] for s in sementes}
    if inicio == "nivel":
        casos = {n: [(1200, "uvLog('comeca')")] + [(int(1000 * segundos / 20), r.eval_(f"ActionOverride(Player{k % 6 + 1},AddXPObject(Myself,{250000 * (k // 6 + 1)}))")) for k in range(18)] for n in casos}
    elif inicio != "mundo":  # uvEntra abre o save sozinho a cada volta ao menu: já entrou, desliga
        casos = {n: [(1500, "uvLog('comeca')" + " uvEntra = function() return '' end" * (not carregador))] + [(1000, "optionsScreen:QuitGame()")] * (inicio == "menu-direto") for n in casos}
    entra = {"mundo": "", "menu": SAIR + " ", "menu-direto": "espera:9 ", "nivel": "", "criacao": SAIR + " clique:390,315 espera:4 clique:390,315 espera:4 clique:390,315 espera:4 foto:criacao "}[inicio]
    menu = next(x for x in (copia / "override").iterdir() if x.name.lower() == "ui.menu").read_text(encoding="utf-8")
    os.environ["UV_ESTRESSE"] = json.dumps({"casos": {f"s{s}": s for s in sementes}, "acoes": acoes, "segundos": segundos, "repetir": repetir and str(repetir), "alvos": alvos(menu)})
    antes, p.f.__file__, gancho = p.f.__file__, str(Path(__file__).resolve()), r.gancho
    r.gancho = lambda m, g=None: avisa_tela(gancho(m, g))
    try:
        p.rodar(copia, destino, casos, dict.fromkeys(casos, entra + f"espera:{segundos + 110}"), base=base, juntos=juntos, extra=LUA)
    finally:
        p.f.__file__, r.gancho = antes, gancho
        del os.environ["UV_ESTRESSE"]
    return {n: json.loads((destino / n / "fim.json").read_text()) if (destino / n / "fim.json").is_file() else {"fim": "NÃO ENTROU", "acoes": 0, "telas": [], "erros": [], "save": None} for n in casos}


def abre_saves(copia, destino, casos, juntos):
    """o último save de cada partida, aberto numa partida nova: {caso: abriu}"""
    bases = {n: destino / n / "ultimo" for n in casos if (destino / n / "ultimo").is_dir()}
    if not bases:
        return {}
    fases = {n: [(2500, "uvLog('abriu ' .. tostring(Infinity_GetNumCharacters()))"), (500, "uvLog('fim')")] for n in bases}
    saiu = p.rodar(copia, destino / "abre", fases, dict.fromkeys(fases, f"foto:abriu {p.FIM}"), base=bases, juntos=juntos)
    return {n: any(re.match(r"abriu [1-6]$", x) for x in linhas) for n, linhas in saiu.items()}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["--dentro"]:
        d, pid, s, n, t, *resto = argv[1:]
        return dentro(d, int(pid), int(s), int(n), int(t), resto[1] if resto else None)
    if "UV_ESTRESSE" in os.environ:
        return joga(argv)
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--semente", type=int, default=1)
    ap.add_argument("--acoes", type=int, default=1000, help="por partida")
    ap.add_argument("--partidas", type=int, default=3)
    ap.add_argument("--segundos", type=int, default=280, help="teto dos cliques de cada partida")
    ap.add_argument("--base", type=Path, default=BASE)
    ap.add_argument("--inicio", choices=("mundo", "menu", "menu-direto", "criacao", "nivel"), default="mundo")
    ap.add_argument("--repetir", type=Path)
    ap.add_argument("--carregador", action="store_true", help="deixa ligado o gancho que abre o save sozinho ao voltar ao menu (só para repetir a queda do P165)")
    a = ap.parse_args(argv)
    if not a.copia.resolve().name.startswith("_prova"):
        ap.error("só em cópia _prova-*")
    if a.segundos > 290:
        ap.error("no máximo 290 s: a prova rápida encerra a partida em 400")
    abertas = int(subprocess.run(["pgrep", "-xc", "BaldursGateII"], capture_output=True, text=True).stdout or 0)
    if abertas >= 3:
        print(f"{abertas} partidas abertas na máquina: esperar (o limite combinado é 3)")
        return 2
    a.destino.mkdir(parents=True, exist_ok=True)
    sementes = range(a.semente, a.semente + a.partidas)  # com --repetir, a mesma lista em todas
    res = rodar(a.copia.resolve(), a.destino.resolve(), sementes, a.acoes, a.segundos, a.base, a.repetir and a.repetir.resolve(), 3 - abertas, a.inicio, a.carregador)
    abriu = abre_saves(a.copia.resolve(), a.destino.resolve(), res, 3 - abertas)
    telas, erros = set(), {}
    for n, x in res.items():
        x["save_abre"] = abriu.get(n, False)
        telas |= set(x["telas"])
        for linha, acao in x["erros"]:
            erros.setdefault(re.sub(r"^.*?(LUA|ERROR)", r"\1", linha), []).append((n, acao))
        print(f"{n}: {x['fim']}, {x['acoes']} ações, {len(x['telas'])} telas, {len(x['erros'])} erros, save {'abre' if x['save_abre'] else 'NÃO ABRE'}", *([f"   antes: {x['ultimas']}"] if x["fim"] in ("QUEDA", "TRAVA") else []), sep="\n")
    for e, onde in sorted(erros.items(), key=lambda y: -len(y[1])):
        print(f"ERRO {len(onde)}x {e}\n   depois de {onde[0][1]!r} em {onde[0][0]}")
    (a.destino / "resumo.json").write_text(json.dumps({"partidas": res, "telas": sorted(telas), "erros": erros}, ensure_ascii=False, indent=1))
    print(f"{sum(x['acoes'] for x in res.values())} ações, {len(telas)} telas vistas: {' '.join(sorted(telas))}")
    return int(bool(erros) or any(x["fim"] not in ("completo", "tempo") or not x["save_abre"] for x in res.values()))


if __name__ == "__main__":
    sys.exit(main())
