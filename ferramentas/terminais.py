#!/usr/bin/env python3
"""terminais.py - ver e controlar, num lugar so, os terminais de todas as frentes: PC, notebook e celular (P396).

Uso: terminais                    lista as frentes, e as ultimas linhas de cada uma
     terminais abrir              uma janela do Konsole com uma aba por frente, ao vivo; digitar na aba e digitar naquela conversa. Fechar a aba nao para a frente
     terminais nova NOME PASTA "tarefa" [--em notebook] [--aplicar]    abre uma frente nova (sem --aplicar, so mostra o que faria)
     terminais parar NOME [--em notebook] [--aplicar]                  fecha uma frente aberta por aqui; as outras se fecham na aba delas
Cada frente mora num tmux fora da janela: cair a tela nao mata o trabalho. A frente nova abre no modo automatico (o motor pergunta o que for perigoso), nunca no modo sem perguntas.
"""
import argparse
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

CASA = Path(os.environ.get("XDG_RUNTIME_DIR", "/run/user/1000")) / "univo-conversas"
CONF = Path.home() / "Projetos/univo-core/bin/conversa-viva.conf"
FORA = {"notebook": "claude-univo", "a12": None}  # aparelho: com que se abre uma frente nova la (None = so olhar)
AQUI = "claude"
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


def liga(f):
    """o comando que entra na conversa"""
    cmd = [*f["tmux"], "attach", "-t", f["sessao"]]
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
    ap.add_argument("acao", nargs="?", default="ver", choices=["ver", "abrir", "nova", "parar"])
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
    fs = frentes()
    if o.acao == "abrir":
        if not fs:
            print("nenhuma frente viva")
            return 1
        arq = CASA / "abas.txt"
        arq.write_text(abas(fs, CASA))
        subprocess.Popen(["konsole", "--separate", "--show-tabbar", "--tabs-from-file", str(arq)], start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env={k: v for k, v in os.environ.items() if k != "TMUX"})
        print(f"{len(fs)} abas")
        return 0
    for f in fs:
        tela = [x for x in (roda([*f["tmux"], "capture-pane", "-p", "-t", f["sessao"]], f["maquina"]) or "").splitlines() if re.search(r"\w{3}", x)]
        print(f"■ {nome(f)}", *(f"    {x.strip()[:130]}" for x in tela[-4:]), sep="\n")
    faltam = [m for m in FORA if not any(f["maquina"] == m for f in fs)]
    if faltam:
        print("sem frente aberta:", ", ".join(faltam))
    return 0


if __name__ == "__main__":
    sys.exit(main())
