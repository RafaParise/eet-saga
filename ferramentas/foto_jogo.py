#!/usr/bin/env python3
"""foto_jogo.py - abre o jogo numa TELA VIRTUAL, clica e tira fotos (23/12/2026). "Ficou aberto" nao prova imagem; foto prova.

  python3 ferramentas/foto_jogo.py PASTA_DO_JOGO DESTINO PASSO [PASSO...]
Passos, na ordem: espera:SEG | tecla:Escape | clique:X,Y | clique:MENU/TEXTO (o botao daquele menu, achado no ui.menu do jogo: vale em qualquer interface; #N = o N-esimo, A|B = o primeiro que existir) | direito:X,Y | desce:X,Y (roda do mouse ate o fim da lista) | aponta:X,Y (so leva o mouse ate la) | texto:abc | console:N | chama:1 (o topo do historico; chama:aberto nao fecha o console)
  | heroi:N (importa o N-esimo pronto ou exportado) | equipe:N (um dos seis do Rafael, so na interface nova) | foto:NOME (vira DESTINO/NOME.png) | ponteiro:NOME (a foto COM a seta do mouse: a foto comum nunca a mostra)
  | saves:NOME[,N] (espera haver N saves rapidos e copia os saves da partida para DESTINO/NOME)
  | log:REGEX (espera o jogo.log trazer a linha, ate 40 s, e PARA a prova se nao vier; maquina cheia engana espera fixa. Sem espaco: use o ponto. Repetido em seguida, soma os prazos)
  | grava:TENTATIVAS (o comando do topo do historico, que tem de ser um SaveGame(1); sem save novo, Escape e outra vez: serve quando nao se sabe em que tela o jogo esta)
  | pula:REGEX (como o log, mas aperta Escape a cada 3 s ate a linha vir, por ate 5 min: passa filme e cena)
Exemplo: ... espera:8 tecla:Escape espera:3 tecla:Escape espera:4 foto:menu clique:888,469 espera:2 foto:campanhas

Console do jogo (cria item, viaja, da ouro): --console "C:CreateItem('uhalb3b')" (ate 5 vezes; mais, so na ordem inversa do uso) e, no lugar certo dos passos, console:1, console:2...
O comando entra pelo historico do console: digitar nao serve, porque o Shift nao chega ao jogo na tela virtual (C: vira c;). Na LeUI e na interface do IWD2 (o console sobe 214 com ela), 1280x720.

Roteiros prontos (interface LeUI, 1280x720), no lugar dos passos:
  --roteiro interface   menu, jogo novo no BG1 com o Abdel pronto, inventario, ficha, diario, mapa e opcoes
  --roteiro black-pits  cria no Black Pits, exporta o personagem e importa no BG1 (a foto bg1-ficha tem de mostrar "Abdelpits")

Nada do Rafael e tocado: o jogo roda com HOME de mentira, com uma COPIA do Baldur.lua dele (sem os saves), som mudo, 1280x720.
Saida 0 = todas as fotos sairam; 1 = faltou foto ou o jogo caiu antes do fim. O log do jogo fica em DESTINO/jogo.log.
"""
import argparse
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cliques_fixos as c  # noqa: E402

PERFIL = ".local/share/Baldur's Gate - Enhanced Edition Trilogy"


# pelo registro do jogo, nao pelo relogio: com a maquina cheia a espera fixa clicava antes de o menu existir (23/12)
# P168: o gamescope apaga o LD_PRELOAD; quem quer anotar o que o jogo abre passa a biblioteca em UVABRIU_SO (e a pasta em UVABRIU). Sem a variavel, nada muda. Com ela entram tambem todas as do lancador: ver bibliotecas()
ANOTA = '${UVABRIU_SO:+env LD_PRELOAD="$UVABRIU_SO"} '
MENU = "log:Trilogy.v2 log:Trilogy.v2 log:Trilogy.v2 espera:6 tecla:Escape log:loaded.font.NORMAL espera:4 tecla:Escape espera:5"
# 4 s entre "Um jogador" e "Novo jogo": com 2 s, em 25/12, quatro campanhas pararam nesse menu com a maquina cheia
# 9 s ate a tela de criacao: em 01/01/2027, com as bibliotecas do lancador ou a maquina cheia, ela abriu entre 4 e 8 s depois do clique; com 4 s o Importar caia no menu e a prova `equipe` ficou nele 18 vezes em 18
CRIAR = "clique:390,315 espera:4 clique:390,315 espera:9 clique:CHARGEN/IMPORT_BUTTON espera:1.5 clique:640,435 espera:2"  # ate a lista de importar
APARENCIA = "espera:2 clique:CHARGEN/APPEARANCE_BUTTON espera:1.2 clique:CHARACTER_PORTRAIT/DONE_BUTTON espera:1.2 clique:CHARACTER_COLOR/DONE_BUTTON espera:1.2 clique:CHARGEN/NAME_BUTTON espera:1.2"
JOGAR = "clique:CHARGEN_NAME/DONE_BUTTON espera:1.5 clique:CHARGEN/chargenAcceptOrExport espera:2.5 clique:CHARGEN_DIFFICULTY/VENTURE_FORTH espera:4 tecla:Escape espera:4"
FICHA = "clique:LEFT_SIDEBAR/16306 espera:2"
MOCHILA, DIARIO, MAPA, OPCOES = (f"clique:LEFT_SIDEBAR/{n}" for n in (16307, 16308, 16310, 16311))
# altura de cada campanha na lista do menu, em 1280x720; campanha nova na lista muda as de baixo: so aqui
ALTURA = {"bg1": 203, "sod": 240, "soa": 277, "tob": 315, "iwd1": 352, "iwd2": 390, "bp1": 427, "bp2": 465}


def campanha(nome):
    """do menu ate o menu daquela campanha"""
    return f"clique:888,469 espera:3 clique:427,{ALTURA[nome]} espera:5 tecla:Escape espera:2.5"


ROTEIROS = {
    "interface": f"{MENU} foto:menu {CRIAR} foto:importar heroi:4 {APARENCIA} {JOGAR} foto:jogo tecla:i espera:2 foto:inventario "
                 f"{FICHA} foto:ficha {DIARIO} espera:2 foto:diario {OPCOES} espera:2 foto:opcoes {MAPA} espera:2 foto:mapa",
    "black-pits": f"{MENU} {campanha('bp1')} foto:bp-menu {CRIAR} heroi:4 {APARENCIA} "
                  f"texto:Pits espera:0.6 {JOGAR} tecla:Escape espera:5 tecla:Escape espera:5 tecla:Escape espera:22 foto:bp-arena "
                  f"{FICHA} clique:CHARACTER/EXPORT_BUTTON espera:2 foto:bp-exportar clique:CHARACTER_EXPORT/DONE_BUTTON espera:2 tecla:Escape espera:1 "
                  f"{OPCOES} espera:2 clique:ESC_MENU/QUIT_GAME_BUTTON espera:2 clique:642,393 espera:5 "
                  f"{campanha('bg1')} {CRIAR} foto:bg1-importar "
                  f"heroi:1 {APARENCIA} {JOGAR} {FICHA} foto:bg1-ficha",
}


NORMAL = "\nSetPrivateProfileString('Program Options','Debug Mode','0')\nSetPrivateProfileString('Game Options','Cheats','0')\n"


def ler_passo(p):
    tipo, _, valor = p.partition(":")
    if tipo not in {"espera", "tecla", "clique", "direito", "desce", "aponta", "texto", "foto", "ponteiro", "console", "chama", "heroi", "equipe", "saves", "grava", "log", "pula"} or not valor:
        raise SystemExit(f"passo invalido: {p}")
    if tipo in ("heroi", "equipe"):
        return tipo, int(valor)
    if tipo in ("clique", "direito") and re.fullmatch(r"[^,/]+/[^,]+", valor):
        return tipo, valor  # botao por nome: mirar() troca pela posicao
    if tipo in ("clique", "direito", "desce", "aponta"):
        x, y = valor.split(",")
        return tipo, (int(x), int(y))
    return tipo, float(valor) if tipo == "espera" else valor


def botao(menus, alvo):
    """Centro do botao na tela de 1280x720. alvo = MENU/TEXTO (LOAD/LOAD_BUTTON), como no cliques_fixos.achar(). Posicao cravada clicou em APAGAR quando a interface mudou (24/12)."""
    p = c.achar(c.menus(menus) if isinstance(menus, str) else menus, alvo)
    if not p or not (0 <= p[0] < 1280 and 0 <= p[1] < 720):
        raise SystemExit(f"botao nao achado no ui.menu: {alvo}" + (f" (cairia em {p})" if p else ""))
    return p


def escolhe(menus, tipo, n):
    """os passos que importam um personagem da lista: heroi:N = o N-esimo do jogo ou exportado; equipe:N = o N-esimo dos seis do Rafael, que a interface nova poe no alto"""
    if c.achar(menus, f"CHARACTER_SELECT/IMPORT_BUTTON#{n}") and c.achar(menus, "CHARACTER_SELECT/IMPORT_BUTTON#2"):  # LeUI: um botao por linha
        if tipo == "equipe":
            raise SystemExit("equipe:N so existe na interface nova")
        return [f"clique:CHARACTER_SELECT/IMPORT_BUTTON#{n}"]
    linha = n + (6 if tipo == "heroi" else 0)
    return [f"clique:640,{156 + round(42.2 * (linha - 1))}", "espera:0.8", "clique:CHARACTER_SELECT/IMPORT_BUTTON"]


def mirar(passos, jogo):
    """troca clique:MENU/TEXTO pela posicao dele no ui.menu deste jogo, e heroi:N pelos cliques desta interface"""
    if not any(re.match(r"(clique|direito):[^,]+/|(heroi|equipe):", p) for p in passos):
        return passos
    menus = c.menus(next(p for p in (jogo / "override").iterdir() if p.name.lower() == "ui.menu").read_text(encoding="utf-8", errors="replace"))
    passos = [q for p in passos for q in (escolhe(menus, p.split(":")[0], int(p.split(":")[1])) if re.fullmatch(r"(heroi|equipe):\d+", p) else [p])]
    return [f"{p.split(':', 1)[0]}:{','.join(map(str, botao(menus, p.split(':', 1)[1])))}" if re.match(r"(clique|direito):[^,]+/", p) else p for p in passos]


def historico(comandos):
    """As linhas do Baldur.lua que o loadLuaHistory() da interface le."""
    return [f"\nSetPrivateProfileString('Lua Edit','String{i}',[==[{c}]==])\n" for i, c in enumerate(comandos)]


def sobe_console(jogo):
    """200 na interface do IWD2 (console acima da faixa), 0 na LeUI. Com qualquer grafia: na candidata o arquivo e UI2BAIXO.mos, e a prova clicava 200 abaixo (volta e viagem sem prova, 26/12)"""
    return 200 if any(x.name.lower() == "ui2baixo.mos" for x in (jogo / "override").glob("[Uu][Ii]2*")) else 0


def roteiro(passos, destino, sobe=0):
    """O shell que roda DENTRO do gamescope, com o DISPLAY dele. sobe = quanto o console fica acima do lugar da LeUI."""
    q, linhas, usados = shlex.quote, [], 0
    parou = q(str(destino / "parou.png"))  # a tela em que a prova desistiu: sem ela so resta adivinhar qual clique se perdeu (25/12)
    parou = (f"timeout 5 gamescopectl screenshot {parou} >/dev/null 2>&1; "
             f"for i in $(seq 25); do tail -c 12 {parou} 2>/dev/null | grep -aq IEND && break; sleep 0.2; done; ")
    for pos, (tipo, v) in enumerate(map(ler_passo, passos)):
        if tipo == "console":
            linha = int(v) - 1 + usados  # cada comando usado sobe ao topo do historico e empurra os outros
            if linha > 9:  # o historico do jogo guarda 10 (luaEditMaxHistory): o clique caia no vazio e o comando se perdia calado (02/01/2027, a Caelar que nao entrou)
                raise SystemExit(f"console:{v} cairia na linha {linha + 1} do historico, que tem 10: ponha os comandos no --console na ordem inversa do uso")
            y = 420 - sobe + 24 * linha
            usados += 1
            linhas.append(roteiro(f"tecla:ctrl+space espera:1 clique:1021,{690 - sobe} espera:0.7 clique:1100,{y} espera:0.5 clique:1021,{690 - sobe} espera:0.3 "
                                  f"clique:600,{690 - sobe} espera:0.3 tecla:Return espera:1 tecla:ctrl+space espera:0.7".split(), destino))
        elif tipo == "chama":  # o comando do topo do historico, quantas vezes for: ele volta sempre ao topo
            linhas.append(roteiro(f"tecla:ctrl+space espera:1 clique:1021,{690 - sobe} espera:0.7 clique:1100,{420 - sobe} espera:0.5 clique:1021,{690 - sobe} espera:0.3 "
                                  f"clique:600,{690 - sobe} espera:0.3 tecla:Return espera:1".split() + ["tecla:ctrl+space", "espera:1"] * (v != "aberto"), destino))
        elif tipo == "espera":
            linhas.append(f"sleep {v:g}")
        elif tipo == "tecla":
            *segura, k = v.split("+")  # ctrl+space (o console): o motor so ve o Ctrl se ele ficar apertado
            baixa, solta = ("".join(f"xdotool key{d} {q(s)}; sleep 0.15; " for s in segura) for d in ("down", "up"))
            linhas.append(f"{baixa}xdotool keydown {q(k)}; sleep 0.15; xdotool keyup {q(k)}; {solta}" if segura else f"xdotool key {q(k)}")
        elif tipo == "texto":
            linhas.append(f"xdotool type --delay 60 {q(v)}")
        elif tipo == "desce":
            linhas.append(f"xdotool mousemove {v[0]} {v[1]}; sleep 0.4; xdotool click --repeat 25 --delay 60 5")
        elif tipo == "aponta":
            linhas.append(f"xdotool mousemove {v[0]} {v[1]}; sleep 0.4")
        elif tipo in ("clique", "direito"):
            if isinstance(v, str):
                raise SystemExit(f"botao sem posicao (falta mirar): {v}")
            b = 1 if tipo == "clique" else 3
            linhas.append(f"xdotool mousemove {v[0]} {v[1]}; sleep 0.4; xdotool mousedown {b}; sleep 0.12; xdotool mouseup {b}")
        elif tipo == "saves":
            v, _, n = v.partition(",")
            s = q(str(destino / v))
            # o Black Pits grava em bpsave: sem ela os saves dele nunca apareciam (P171)
            linhas.append(f'for i in $(seq 60); do [ $(ls "$HOME/{PERFIL}"/{{save,bpsave}}/000000001-*/BALDUR.SAV 2>/dev/null | wc -l) -ge {int(n or 0)} ] && break; '
                          f'sleep 0.5; done; sleep 1; '
                          # com o PC cheio a copia saiu entre o BALDUR.gam e o BALDUR.SAV (parise-linux, 30/12): espera a pasta que ainda se grava
                          f'for i in $(seq 60); do m=; for g in "$HOME/{PERFIL}"/{{save,bpsave}}/000000001-*/BALDUR.gam; do [ ! -e "$g" ] || [ -e "${{g%.gam}}.SAV" ] || m=1; done; [ -n "$m" ] || break; sleep 0.5; done; '
                          f'rm -rf {s}; mkdir -p {s}; for d in save bpsave; do [ ! -d "$HOME/{PERFIL}/$d" ] || cp -r "$HOME/{PERFIL}/$d/." {s}; done')
        elif tipo == "grava":  # nas Opcoes e no mapa o console nao abre: quem diz que o jogo esta no mundo e o save que nasceu
            ha = f'ls "$HOME/{PERFIL}"/{{save,bpsave}}/000000001-*/BALDUR.SAV 2>/dev/null | grep -q .'
            linhas.append(f"for t in $(seq {int(v)}); do\n{ha} && break\n{roteiro(['chama:1'], destino, sobe)}\nfor i in $(seq 12); do {ha} && break 2; sleep 0.5; done; xdotool key Escape; sleep 4; done")
        elif tipo == "log":
            g = f"grep -aqE {q(v)} {q(str(destino / 'jogo.log'))}"
            ruim = f"grep -aq 'Invalid token in menu' {q(str(destino / 'jogo.log'))} && {{ kill -9 $J 2>/dev/null; exit 4; }}"  # ui.menu recusado: nao ha o que esperar
            # jogo que caiu nao escreve mais nada: em 25/12 uma prova esperou 200 s por ele, ate o tempo da rodada acabar
            morto = f"[ -z \"$J\" ] || kill -0 $J 2>/dev/null || {{ {g} || {{ echo {q('nao veio no log: ' + v + ' (o jogo morreu)')} >>{q(str(destino / 'jogo.log'))}; exit 5; }}; }}"
            linhas.append(f"for i in $(seq 80); do {g} && break; {ruim}; {morto}; sleep 0.5; done; {g} || [ {len([1 for p in passos[pos + 1:pos + 2] if p == passos[pos]])} = 1 ] || {{ echo {q('nao veio no log: ' + v)} "
                          f">>{q(str(destino / 'jogo.log'))}; {parou}kill -9 $J 2>/dev/null; exit 3; }}")
        elif tipo == "pula":
            g = f"grep -aqE {q(v)} {q(str(destino / 'jogo.log'))}"
            linhas.append(f"for i in $(seq 100); do {g} && break; xdotool key Escape; sleep 3; done; {g} || "
                          f"{{ echo {q('nao veio no log: ' + v)} >>{q(str(destino / 'jogo.log'))}; {parou}kill -9 $J 2>/dev/null; exit 3; }}")
        else:
            f = q(str(destino / f"{v}.png"))
            linhas.append(f"rm -f {f}; gamescopectl screenshot {f}; "
                          f"for i in $(seq 50); do tail -c 12 {f} 2>/dev/null | grep -aq IEND && break; sleep 0.2; done")  # IEND = PNG inteiro
            if tipo == "ponteiro":  # sem a seta a foto nao prova nada: sai de cena, e a falta dela reprova no fim
                linhas.append(f"python3 {q(str(Path(__file__).resolve().parent / 'ponteiro_x.py'))} {f} || rm -f {f}")
    return "\n".join(linhas)


def bibliotecas(jogo, pedidas, isola=False):
    """a lista do LD_PRELOAD: TODAS as que o lancador liga neste jogo, mais as pedidas; a pedida de mesmo nome entra no lugar da do lancador (prova de versao antiga ou de defeito plantado).
    Uma prova so com a biblioteca dela nao ve quando outra a cala (30/12: a gestos.so por cima da virtude.so parou a conta do furto). UVABRIU_ISOLA=1 no ambiente deixa so as pedidas"""
    pedidas = [x for x in pedidas.split() if x and x != "None"]
    if isola:
        return " ".join(pedidas)
    import crash_eet  # noqa: PLC0415
    minhas = {Path(x).name: x for x in pedidas}
    lista = [minhas.pop(Path(x).name, x) for x in crash_eet.com_convidados(jogo).get("LD_PRELOAD", "").split()]
    return " ".join(lista + list(minhas.values()))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("passos", nargs="*")
    ap.add_argument("--roteiro", choices=sorted(ROTEIROS))
    ap.add_argument("--perfil", type=Path, help="pasta cujo conteudo entra no perfil de mentira (ex.: uma com characters/)")
    ap.add_argument("--console", action="append", default=[], metavar="LUA", help="comando que fica no historico do console (ate 5)")
    ap.add_argument("--sem-depuracao", action="store_true", help="desliga o modo de depuracao e os cheats, como numa partida normal")
    ap.add_argument("--ini", action="append", default=[], metavar="[SECAO/]CHAVE=N", help="grava em 'Program Options', ou na SECAO dada, do perfil de mentira (o Lua le com Infinity_GetINIValue)")
    ap.add_argument("--audio", type=Path, metavar="WAV", help="grava neste arquivo o som que o jogo tocaria (OpenAL Soft); nada sai na caixa de som")
    a = ap.parse_args(argv)
    if bool(a.passos) == bool(a.roteiro):
        ap.error("diga os passos OU --roteiro")
    a.passos = a.passos or ROTEIROS[a.roteiro].split()
    jogo, destino = a.jogo.resolve(), a.destino.resolve()
    a.passos = mirar(a.passos, jogo)
    if os.environ.get("UVABRIU_SO"):
        os.environ["UVABRIU_SO"] = bibliotecas(jogo, os.environ["UVABRIU_SO"], bool(os.environ.get("UVABRIU_ISOLA")))
    corpo = roteiro(a.passos, destino, sobe_console(jogo))
    fotos = [destino / f"{v}.png" for t, v in map(ler_passo, a.passos) if t in ("foto", "ponteiro")]
    if not (jogo / "BaldursGateII").is_file():
        raise SystemExit(f"{jogo}: sem BaldursGateII")
    if threading.current_thread() is threading.main_thread():  # numa linha paralela o Python recusa; ali quem chama ja cuida do sinal
        from uma_saida import uma_saida
        signal.signal(signal.SIGTERM, uma_saida)  # encerrado de fora: passa pelo finally e nao deixa jogo orfao (24/12)
    destino.mkdir(parents=True, exist_ok=True)
    for f in (*fotos, destino / "parou.png"):
        f.unlink(missing_ok=True)
    inicio = time.time()
    limite = 60 + sum(v if t == "espera" else 20 * int(v) if t == "grava" else 14 if t in ("console", "chama") else 45 if t in ("log", "saves") else 310 if t == "pula" else 7 for t, v in map(ler_passo, a.passos))
    with tempfile.TemporaryDirectory(prefix="foto-eet-", dir=Path.home() / ".cache") as casa:
        perfil = Path(casa) / PERFIL
        perfil.mkdir(parents=True)
        lua = Path.home() / PERFIL / "Baldur.lua"
        if lua.is_file():
            shutil.copy2(lua, perfil)
        with (perfil / "Baldur.lua").open("a", encoding="utf-8") as f:
            f.write("".join(historico(a.console)))
            if a.sem_depuracao:
                f.write(NORMAL)
            for x in a.ini:
                chave, valor = x.split("=", 1)
                secao, _, chave = chave.rpartition("/")
                f.write(f"\nSetPrivateProfileString('{secao or 'Program Options'}','{chave}','{valor}')\n")
        if a.perfil:
            shutil.copytree(a.perfil, perfil, dirs_exist_ok=True)
        fim = Path(casa) / "fim"  # o gamescope as vezes nao fecha quando o jogo morre cedo: o roteiro avisa por arquivo
        dentro = f"trap 'echo $? >{shlex.quote(str(fim))}' EXIT\ncd {shlex.quote(str(jogo))}\n{ANOTA}./BaldursGateII >{shlex.quote(str(destino / 'jogo.log'))} 2>&1 & J=$!\n" \
                 f"{corpo}\nkill -0 $J 2>/dev/null; V=$?\nkill -9 $J 2>/dev/null\nexit $V"
        guiao = Path(casa) / "roteiro.sh"  # em arquivo: um argumento passa de 128 KB numa partida de 1 h e o sistema recusa (E2BIG)
        guiao.write_text(dentro, encoding="utf-8")
        env = {**os.environ, "HOME": casa, "XDG_DATA_HOME": f"{casa}/.local/share", "SDL_AUDIODRIVER": "dummy",
               "ALSOFT_DRIVERS": "null", "MESA_DEBUG": "1"}
        if a.audio:
            conf = Path(casa) / "alsoft.conf"
            conf.write_text(f"[general]\ndrivers = wave\nfrequency = 44100\nchannels = stereo\n[wave]\nfile = {a.audio.resolve()}\n")
            env.update(ALSOFT_DRIVERS="wave", ALSOFT_CONF=str(conf))
        p = subprocess.Popen(["gamescope", "--backend", "headless", "-W", "1280", "-H", "720", "--", "sh", str(guiao)], env=env,
                             start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        saida, ate = None, time.monotonic() + limite
        try:
            while saida is None and time.monotonic() < ate:
                time.sleep(0.3)
                texto = fim.read_text().strip() if fim.is_file() else ""
                saida = int(texto) if texto else p.poll()
            if saida is None:
                saida = 124
                print(f"passou de {limite:.0f} s: encerrado")
        finally:
            try:
                os.killpg(p.pid, signal.SIGKILL)  # so o grupo que este script abriu
            except ProcessLookupError:
                pass
            time.sleep(0.5)
            if (perfil / "Baldur.lua").is_file():  # as opcoes como o jogo as deixou: prova do que foi gravado ao sair
                shutil.copy2(perfil / "Baldur.lua", destino / "Baldur.lua")
    faltou = [f.name for f in fotos if not f.is_file()]
    try:  # para a telemetria (projeto univo-telemetria): nunca derruba a prova
        commit = subprocess.run(["git", "-C", str(Path(__file__).parent), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
        quem = [Path(x.decode(errors="replace")).name for x in Path(f"/proc/{os.getppid()}/cmdline").read_bytes().split(b"\0") if x.endswith((b".py", b".sh"))]
        (destino / "rodada.json").write_text(json.dumps({"inicio": round(inicio), "fim": round(time.time()), "jogo": str(jogo), "commit": commit, "saida": 1 if faltou or saida else 0, "prova": quem[0] if quem else "foto_jogo.py"}))
    except OSError:
        pass
    print("fotos:", *[f for f in fotos if f.is_file()], sep="\n  ")
    if faltou or saida:
        parou = destino / "parou.png"
        print(f"FALHOU: sem {faltou}, saida {saida}; veja {destino / 'jogo.log'}" + f" e a tela em que parou, {parou}" * parou.is_file())
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
