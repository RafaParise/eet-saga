#!/usr/bin/env python3
"""terminais.py - ver e controlar, num lugar so, os terminais de todas as frentes: PC, notebook e celular (P396).

Uso: terminais                    lista as frentes, e as ultimas linhas de cada uma
     terminais painel             o que cada frente faz AGORA (trabalhando, parada, esperando voce), renovado sozinho; numero + Enter entra nela, F10 volta (no celular: volume para cima + 0)
     terminais abrir              uma janela do Konsole com o painel na frente e uma aba por frente; digitar na aba e digitar naquela conversa. Fechar a aba nao para a frente
     terminais nova NOME PASTA "tarefa" [--em notebook] [--aplicar]    abre uma frente nova (sem --aplicar, so mostra o que faria)
     terminais parar NOME [--em notebook] [--aplicar]                  fecha uma frente aberta por aqui; as outras se fecham na aba delas
Cada frente mora num tmux fora da janela: cair a tela nao mata o trabalho. A frente nova abre no modo automatico (o motor pergunta o que for perigoso), nunca no modo sem perguntas.
"""
import argparse
import os
import re
import select
import shlex
import subprocess
import sys
import time
from pathlib import Path

CASA = Path(os.environ.get("XDG_RUNTIME_DIR", "/run/user/1000")) / "univo-conversas"
CONF = Path.home() / "Projetos/univo-core/bin/conversa-viva.conf"
FORA = {"notebook": "claude-univo", "a12": None}  # aparelho: com que se abre uma frente nova la (None = so olhar)
AQUI = "claude"
# o Konsole sempre abre mais uma aba, vazia, e e ela que fica na frente (31/12: o Rafael viu so ela, "nada ocorre"): ela vira o painel
PAINEL = ["-p", "tabtitle=PAINEL", "-e", sys.executable, os.path.realpath(__file__), "painel"]
FORMATO = "#{session_name}|#{pane_current_command}|#{pane_current_path}|#{pane_title}"


def roda(cmd, maquina=None, espera=12):
    """saida do comando, aqui ou no aparelho; None se nao deu"""
    if maquina:
        cmd = ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=6", maquina, shlex.join(cmd)]
    amb = {k: v for k, v in os.environ.items() if k != "TMUX"}
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=espera, env=amb)
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return None
    return r.stdout if r.returncode == 0 else None


def frentes():
    """[{maquina, tmux: [comeco do comando], sessao, pasta, titulo}]"""
    out = []

    def poe(maquina, tmux):
        vistas = set()
        for linha in (roda([*tmux, "list-panes", "-a", "-F", FORMATO], maquina) or "").splitlines():
            sessao, programa, pasta, titulo = linha.split("|", 3)
            if programa == "tmux":  # janela que so mostra outra conversa, ja listada
                continue
            if sessao in vistas:
                continue
            vistas.add(sessao)
            out.append({"maquina": maquina, "tmux": tmux, "sessao": sessao, "pasta": pasta, "titulo": re.sub(r"^\W+", "", titulo)})
    for s in sorted(CASA.glob("*.sock")):
        poe(None, ["tmux", "-S", str(s)])
    for m in FORA:
        poe(m, ["tmux"])
    return out


def nome(f):
    return f"{(f['maquina'] or 'pc').upper()} · {Path(f['pasta']).name[:24]}" + (f" · {f['titulo'][:40]}" if f["titulo"] else "")


def estado(tela):
    """trabalhando, ESPERA VOCE ou parada, pelo que esta escrito na tela da frente"""
    fim = "\n".join([x for x in tela.splitlines() if x.strip()][-25:])
    if re.search(r"enter to (confirm|select)|Do you want to|Esc to cancel", fim, re.I):
        return "ESPERA VOCE"
    return "trabalhando" if "esc to interrupt" in fim else "parada"


def resumo(tela):
    """a ultima linha que diz o que a frente faz: sem a caixa de digitar, o rodape e as dicas"""
    pula = r"^\W*$|UNIVO │|⏵⏵|^\s*❯|Tip:|ctrl\+|enter to confirm|tokens\)|tokens ·"
    boas = [x.strip() for x in tela.splitlines() if re.search(r"\w{3}", x) and not re.search(pula, x, re.I)]
    return boas[-1] if boas else ""


def tela_de(f):
    return roda([*f["tmux"], "capture-pane", "-p", "-t", f["sessao"]], f["maquina"]) or ""


def painel():
    """a lista viva; numero + Enter entra na frente"""
    cores = {"trabalhando": "32", "ESPERA VOCE": "1;33", "parada": "2"}
    while True:
        fs = frentes()
        larg = os.get_terminal_size().columns - 1
        linhas = [f"\033[1mFRENTES\033[0m  {time.strftime('%H:%M:%S')}", ""]
        for i, f in enumerate(fs, 1):
            tela = tela_de(f)
            e = estado(tela)
            linhas += [f"\033[1m{i}\033[0m \033[{cores[e]}m{e}\033[0m {nome(f)[:max(10, larg - 16)]}", "    " + resumo(tela)[:larg - 4]]
        fora = [m for m in FORA if not any(f["maquina"] == m for f in fs)]
        linhas += [f"sem frente aberta: {', '.join(fora)}"] if fora else []
        print("\033[H\033[2J" + "\n".join(linhas) + "\n\nnumero + Enter entra; F10 volta para ca; s + Enter sai > ", end="", flush=True)
        if not select.select([sys.stdin], [], [], 5)[0]:
            continue
        r = sys.stdin.readline()
        if not r or r.strip().lower() == "s":
            return 0
        if r.strip().isdigit() and 1 <= int(r) <= len(fs):
            f = fs[int(r) - 1]
            # F10 so solta quem entrou pelo painel (marca no-detach-on-destroy; a active-pane nao aparece em client_flags no tmux 3.8); nas outras janelas a tecla segue para a conversa
            roda([*f["tmux"], "bind-key", "-n", "F10", "if-shell", "-F", "#{m:*no-detach-on-destroy*,#{client_flags}}", "detach-client", "send-keys F10"], f["maquina"])
            subprocess.run(["bash", "-c", liga(f, "-f", "no-detach-on-destroy")])


def liga(f, *extra):
    """o comando que entra na conversa"""
    cmd = [*f["tmux"], "attach", *extra, "-t", f["sessao"]]
    return shlex.join(["env", "-u", "TMUX", *cmd]) if not f["maquina"] else shlex.join(["ssh", "-t", f["maquina"], shlex.join(cmd)])


def abas(fs, casa):
    """o arquivo de abas do Konsole: uma por frente. O comando de cada aba mora num arquivo, porque o Konsole nao entende aspas dentro de aspas"""
    linhas = []
    for i, f in enumerate(fs):
        (casa / f"aba-{i}.sh").write_text(f"{liga(f)}\nread -p 'frente fechada; Enter fecha a aba'\n")
        linhas.append(f"title: {re.sub('[;\n]', ' ', nome(f))};; command: /usr/bin/bash {casa / f'aba-{i}.sh'}\n")
    return "".join(linhas)


def cria(titulo, pasta, tarefa, maquina):
    dentro = [FORA[maquina] if maquina else AQUI, *([] if maquina else ["--permission-mode", "auto"]), tarefa]
    if maquina:
        return ["tmux", "new-session", "-d", "-s", titulo, "-x", "160", "-y", "45", "-c", pasta, "bash", "-lc", shlex.join(dentro)]
    sock = CASA / f"frente-{titulo}.sock"
    return ["systemd-run", "--user", "--scope", "--quiet", "--collect", "--expand-environment=no", f"--unit=univo-conversa-frente-{titulo}", "--", "tmux", "-S", str(sock), "-f", str(CONF),
            "new-session", "-d", "-s", "conversa", "-x", "160", "-y", "45", "-c", pasta, "--", "env", "UNIVO_SEM_TMUX=1", "bash", "-lc", shlex.join(dentro)]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("acao", nargs="?", default="ver", choices=["ver", "painel", "abrir", "nova", "parar"])
    ap.add_argument("resto", nargs="*")
    ap.add_argument("--em", choices=[m for m, c in FORA.items() if c])
    ap.add_argument("--aplicar", action="store_true")
    o = ap.parse_args(argv)
    if o.acao in ("nova", "parar"):
        if len(o.resto) != (3 if o.acao == "nova" else 1) or not re.fullmatch(r"[a-z0-9-]{2,20}", o.resto[0]):
            ap.error("nova NOME PASTA \"tarefa\", ou parar NOME (NOME em minusculas, sem espaco)")
        if o.acao == "nova":
            cmd = cria(o.resto[0], o.resto[1], o.resto[2], o.em)
        else:
            cmd = ["tmux", *([] if o.em else ["-S", str(CASA / f"frente-{o.resto[0]}.sock")]), "kill-session", "-t", f"={o.resto[0] if o.em else 'conversa'}"]
        if not o.aplicar:
            print("faria:", shlex.join(cmd)[:600])
            return 0
        CASA.mkdir(mode=0o700, exist_ok=True)
        ok = roda(cmd, o.em, 25) is not None
        print("feito" if ok else "nao deu (nome ja em uso, pasta que nao existe ou aparelho fora do ar)")
        return int(not ok)
    if o.acao == "painel":
        try:
            return painel()
        except KeyboardInterrupt:
            return 0
    fs = frentes()
    if o.acao == "abrir":
        if not fs:
            print("nenhuma frente viva")
            return 1
        arq = CASA / "abas.txt"
        arq.write_text(abas(fs, CASA))
        subprocess.Popen(["konsole", "--separate", "--show-tabbar", "--tabs-from-file", str(arq), *PAINEL], start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env={k: v for k, v in os.environ.items() if k != "TMUX"})
        print(f"{len(fs)} abas")
        return 0
    for f in fs:
        toda = tela_de(f)
        tela = [x for x in toda.splitlines() if re.search(r"\w{3}", x)]
        print(f"■ [{estado(toda)}] {nome(f)}", *(f"    {x.strip()[:130]}" for x in tela[-4:]), sep="\n")
    faltam = [m for m in FORA if not any(f["maquina"] == m for f in fs)]
    if faltam:
        print("sem frente aberta:", ", ".join(faltam))
    return 0


if __name__ == "__main__":
    sys.exit(main())
