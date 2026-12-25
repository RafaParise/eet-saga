#!/usr/bin/env python3
"""abrir_projeto.py - abre a conversa do EET no lugar certo (NVMe), sem duas ao mesmo tempo e sem perder nada (24/12/2026).

abrir_projeto.py            so diz o que faria: quem esta aberto e se pedidos e historico estao copiados
abrir_projeto.py --aplicar  guarda a copia dos pedidos e abre o Konsole na pasta nova; se ja houver conversa la, nao abre outra
abrir_projeto.py --icone    poe "Continuar o EET" no menu de aplicativos (--tirar-icone desfaz)

Nao mata nem fecha conversa nenhuma. Quem escolhe entre continuar e comecar pelo ESTADO e o univo-core (conversa grande: nova).
"""
import os
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ICONE = Path.home() / ".local/share/applications/continuar-eet.desktop"


def abertas(proc=Path("/proc")):
    """[(pid, pasta)] das conversas do Claude Code abertas em qualquer copia do EET deste computador"""
    out = []
    for p in proc.iterdir():
        if not p.name.isdigit():
            continue
        try:
            nome, pasta = (p / "comm").read_text().strip(), os.readlink(p / "cwd")
        except OSError:
            continue
        if nome == "claude" and Path(pasta).name == RAIZ.name:
            out.append((int(p.name), pasta))
    return sorted(out)


def main():
    op = sys.argv[1] if len(sys.argv) > 1 else ""
    if op not in ("", "--aplicar", "--icone", "--tirar-icone"):
        sys.exit(__doc__)
    if op == "--tirar-icone":
        ICONE.unlink(missing_ok=True)
        return 0
    if op == "--icone":
        ICONE.write_text(f'[Desktop Entry]\nType=Application\nName=Continuar o EET\nComment=Abre a conversa do projeto EET no NVMe\n'
                         f'Exec=/usr/bin/python3 "{RAIZ}/ferramentas/abrir_projeto.py" --aplicar\nIcon=utilities-terminal\nTerminal=false\nCategories=Development;\n')
        print("no menu: Continuar o EET")
        return 0
    todas = abertas()
    for pid, pasta in todas:
        print(f"aberta: {pid} em {pasta}")
    if any(Path(p).resolve() == RAIZ for _, p in todas):
        print("ja ha conversa aberta na pasta nova: use aquela janela")
        return 0
    if op != "--aplicar":
        print("abriria o Konsole em", RAIZ)
        return 0
    r = subprocess.run([sys.executable, str(RAIZ / "ferramentas/guardar_pedidos.py")], capture_output=True, text=True, cwd=RAIZ)
    print((r.stdout + r.stderr).strip())
    if r.returncode:
        return 1
    subprocess.Popen(["systemd-run", "--user", "--collect", "--quiet", f"--setenv=PATH={Path.home()}/.local/bin:/home/linuxbrew/.linuxbrew/bin:/usr/local/bin:/usr/bin:/bin",
                      *[f"--setenv={v}={os.environ[v]}" for v in ("DISPLAY", "WAYLAND_DISPLAY") if v in os.environ],
                      "/usr/bin/konsole", "--workdir", str(RAIZ), "-e", "univo-core", "--livre", "--claude"])
    print("aberto em", RAIZ)
    return 0


if __name__ == "__main__":
    sys.exit(main())
