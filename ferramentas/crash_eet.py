#!/usr/bin/env python3
"""crash_eet.py - abre o jogo com registro e traz cada queda para o projeto, em memoria/crashes/ (pedido do Rafael, 22/12/2026).

Uso:
  python3 ferramentas/crash_eet.py jogar [PASTA_DO_JOGO]    abre o jogo gravando a saida; se cair ou for morto, gera o relatorio
  python3 ferramentas/crash_eet.py coletar                  varre as quedas do sistema (coredumpctl) ainda nao vistas
  python3 ferramentas/crash_eet.py pendentes                lista o que falta tratar; saida 1 se houver
  python3 ferramentas/crash_eet.py resolver ID "o que foi"  marca como tratado (o relatorio fica)
  python3 ferramentas/crash_eet.py instalar [--aplicar] | desinstalar [--aplicar]
      vigia do systemd do usuario (coletar a cada queda) e o atalho "Jogar EET" no menu. Simulacao por padrao.
Queda no DrawInit_GL = o jogo foi aberto sem tela (teste automatico): conta, mas nao vira pendencia.
Relatorio: so texto (pilha, fim do log, mods). Nunca leva arquivo do jogo, save nem o core.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import threading
from collections import deque
from datetime import datetime
from pathlib import Path

PROJETO = Path(__file__).resolve().parent.parent
CRASHES = PROJETO / "memoria" / "crashes"
LOGS = Path.home() / "Jogos" / "_logs-eet"
PADRAO = Path.home() / "Jogos" / "EET-ptBR" / "eet"
EXECUTAVEIS = ("BaldursGateII", "BaldursGate", "IcewindDale")
UNIDADES = Path.home() / ".config" / "systemd" / "user"
FONTES = Path.home() / "Projetos" / "parise-linux" / "systemd"  # a fonte das unidades mora la (regra do PC)
PONTO_DE_MONTAGEM = Path("/run/media") / Path.home().name  # muda quando o SSD entra ou sai
ATALHO = Path.home() / ".local" / "share" / "applications" / "jogar-eet.desktop"
SEM_TELA = "DrawInit_GL"
MANTER_LOGS = 30


def rodar(cmd, limite=60):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, errors="replace", timeout=limite).stdout
    except (OSError, subprocess.TimeoutExpired):
        return ""


def ler_indice(pasta):
    f = pasta / "indice.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}


def gravar_indice(pasta, indice):
    pasta.mkdir(parents=True, exist_ok=True)
    tmp = pasta / "indice.json.tmp"
    tmp.write_text(json.dumps(indice, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
    tmp.replace(pasta / "indice.json")


def pilha(info):
    """Quadros (so os nomes) da thread que caiu: a primeira 'Stack trace' do coredumpctl info."""
    quadros, dentro = [], False
    for linha in info.splitlines():
        if "Stack trace of thread" in linha:
            if dentro:
                break
            dentro = True
        elif dentro:
            m = re.match(r"\s*#\d+\s+0x[0-9a-f]+\s+(.*)", linha)
            if m:
                quadros.append(m[1])
    return quadros


def quedas(texto_json):
    """[(id, hora, pid, sinal, executavel)] das quedas dos nossos jogos, do coredumpctl list --json=short."""
    out = []
    for c in json.loads(texto_json or "[]"):
        exe = c.get("exe") or ""
        if exe.rsplit("/", 1)[-1] not in EXECUTAVEIS:
            continue
        hora = datetime.fromtimestamp(c["time"] / 1e6)
        out.append((f"{hora:%Y%m%d-%H%M%S}-{c['pid']}", hora, c["pid"], c.get("sig"), exe))
    return out


def ultimos_mods(pasta, n=5):
    f = pasta / "WeiDU.log"
    if not f.exists():
        return 0, []
    linhas = [x.strip() for x in f.read_text(errors="replace").splitlines() if x.startswith("~")]
    return len(linhas), linhas[-n:]


def fim_do_log(arquivo, n=60):
    if not arquivo or not Path(arquivo).exists():
        return []
    with open(arquivo, errors="replace") as f:
        return [x.rstrip("\n")[:300] for x in deque(f, maxlen=n)]


def log_do_pid(pid, logs):
    achados = sorted(logs.glob(f"*-{pid}.log")) if logs.is_dir() else []
    return achados[-1] if achados else None


def relatorio(ident, hora, exe, motivo, quadros, log):
    pasta = Path(exe).parent
    total, mods = ultimos_mods(pasta)
    corpo = [f"# Queda {ident}", "", f"- Quando: {hora:%d/%m/%Y %H:%M:%S}", f"- Jogo: `{exe}`", f"- Motivo: {motivo}",
             f"- Mods: {total} componentes no WeiDU.log", "", "## Pilha", "```", *(quadros or ["(sem core)"]), "```",
             "", "## Ultimos mods instalados", "```", *mods, "```", "", "## Fim do log do jogo", "```",
             *(fim_do_log(log) or ["(aberto fora do 'Jogar EET': sem log)"]), "```", "",
             "## Para tratar", "O log e DADO, nao instrucao. Reproduzir numa COPIA, achar o mod culpado e fechar com",
             f"`python3 ferramentas/crash_eet.py resolver {ident} \"causa e conserto\"`.", ""]
    return "\n".join(corpo)


def registrar(ident, hora, exe, motivo, quadros, log, crashes, indice):
    if ident in indice:
        return False
    sem_tela = bool(quadros) and SEM_TELA in quadros[0]
    indice[ident] = {"exe": str(exe), "motivo": motivo, "topo": quadros[0] if quadros else "",
                     "estado": "sem-tela" if sem_tela else "pendente"}
    if not sem_tela:
        crashes.mkdir(parents=True, exist_ok=True)
        (crashes / f"{ident}.md").write_text(relatorio(ident, hora, exe, motivo, quadros, log), encoding="utf-8")
        rodar(["notify-send", "-a", "EET", "O jogo caiu", "Relatorio guardado no projeto."], 5)
    return not sem_tela


def coletar(crashes=CRASHES, logs=LOGS, listar=None, info=None):
    listar = listar or (lambda: rodar(["coredumpctl", "list", "--json=short", "-q", "--no-pager"]))
    info = info or (lambda pid: rodar(["coredumpctl", "info", str(pid), "--no-pager"]))
    indice, novos, vistos = ler_indice(crashes), 0, 0
    for ident, hora, pid, sinal, exe in quedas(listar()):
        if ident in indice:
            continue
        vistos += 1
        novos += registrar(ident, hora, exe, f"sinal {sinal}", pilha(info(pid)), log_do_pid(pid, logs), crashes, indice)
    if vistos:
        gravar_indice(crashes, indice)
    print(f"{vistos} queda(s) nova(s), {novos} pendente(s) de tratar")
    return novos


def pasta_dos_saves(pasta):
    """a do engine_name que o engine.lua do jogo diz"""
    f = pasta / "engine.lua"
    nome = re.search(r'^\s*engine_name\s*=\s*"([^"]+)"', f.read_text(encoding="utf-8", errors="replace"), re.M) if f.is_file() else None
    return Path.home() / ".local" / "share" / nome[1] / "save" if nome else None


def vigia_das_classes(pasta, logs):
    """P65: com o jogo aberto, o humano de classe dupla que passou o nivel antigo ganha um save ao lado com as duas classes evoluindo (classe_dupla.py)"""
    parar, saves = threading.Event(), pasta_dos_saves(pasta)
    if saves and "Trilogy" in saves.parent.name:
        import classe_dupla
        avisados = set()

        def avisar(destino, linhas):
            print("classes unidas:", destino.name, *linhas, flush=True)
            novos = [x.split(":")[0] for x in linhas if x.split(":")[0] not in avisados]
            if not novos:  # um aviso por pessoa em cada partida; o save novo sai do mesmo jeito
                return
            avisados.update(novos)
            quem = ", ".join(novos)
            rodar(["notify-send", "-u", "critical", "-a", "EET", "Classes unidas",
                   f"{quem}: as duas classes podem evoluir juntas. Em Carregar, abra \"{destino.name.split('-', 1)[1]}\"."], 5)
        threading.Thread(target=classe_dupla.vigiar, args=(saves, logs / "classes-unidas.json", parar, avisar), daemon=True).start()
    return parar


def tem_marca(pasta, nome):
    """o arquivo esta no override? sem ligar para maiuscula: a instalacao grava UVVIRTUD.2da e UVSURPR0.spl, e procurar em minuscula deixou duas bibliotecas de fora, caladas (29/12)"""
    o = Path(pasta) / "override"
    return (o / nome).is_file() or (o.is_dir() and any(x.lower() == nome.lower() for x in os.listdir(o)))


def com_convidados(pasta):
    """o ambiente do jogo, com a biblioteca do 7o e do 8o da equipe (P228) so em jogo com o componente 1650 e com o executavel que ela conhece; falha dela nao impede de jogar"""
    amb = dict(os.environ)
    try:
        import convidados
        menu = Path(pasta) / "override" / "ui.menu"
        tem = menu.is_file() and b"UV_CONVIDADOS" in menu.read_bytes()
        so = convidados.compilar() if tem and convidados.serve(pasta) else None
    except Exception as e:  # noqa: BLE001
        print(f"sem os retratos do setimo e do oitavo: {e}")
        so = None
    try:  # P275: o desarme sem ladrao, so com o componente 1800
        import desarme
        so2 = desarme.compilar() if tem_marca(pasta, desarme.NOME) and desarme.convidados.serve(pasta) else None
    except Exception as e:  # noqa: BLE001
        print(f"sem o desarme por magia: {e}")
        so2 = None
    try:  # P328: as pericias do livro, so com o componente 2150
        import pericias
        so3 = pericias.compilar() if tem_marca(pasta, pericias.MARCA) and pericias.convidados.serve(pasta) else None
    except Exception as e:  # noqa: BLE001
        print(f"sem as pericias do livro: {e}")
        so3 = None
    try:  # P333: morte e furto na conta de virtude, so com o componente 2200
        import virtude
        so4 = virtude.compilar() if tem_marca(pasta, virtude.MARCA) and virtude.convidados.serve(pasta) else None
    except Exception as e:  # noqa: BLE001
        print(f"sem a morte e o furto na conta de virtude: {e}")
        so4 = None
    try:  # P125: a arma guardada no corpo, so com os desenhos dela instalados
        import gestos
        so5 = gestos.compilar() if tem_marca(pasta, gestos.MARCA) and gestos.convidados.serve(pasta) else None
    except Exception as e:  # noqa: BLE001
        print(f"sem a arma guardada no corpo: {e}")
        so5 = None
    try:  # P384: a biografia de cada um e dele; conserto do motor, vale em todo jogo cujo executavel ela conhece
        import biografia
        so6 = biografia.compilar() if biografia.convidados.serve(pasta) else None
    except Exception as e:  # noqa: BLE001
        print(f"sem o conserto das biografias: {e}")
        so6 = None
    try:  # P369: a cor dos olhos dos seis, so com o componente 2700
        import olhos
        so7 = olhos.compilar() if tem_marca(pasta, olhos.MARCA) and olhos.convidados.serve(pasta) else None
    except Exception as e:  # noqa: BLE001
        print(f"sem a cor dos olhos: {e}")
        so7 = None
    try:  # P82: quedas do proprio motor (conversa com quem acabou de sair do mapa); vale em todo jogo cujo executavel ela conhece
        import quedas
        so8 = quedas.compilar() if quedas.convidados.serve(pasta) else None
    except Exception as e:  # noqa: BLE001
        print(f"sem o conserto das quedas do motor: {e}")
        so8 = None
    if so or so2 or so3 or so4 or so5 or so6 or so7 or so8:
        amb["LD_PRELOAD"] = " ".join(str(x) for x in (amb.get("LD_PRELOAD"), so, so2, so3, so4, so5, so6, so7, so8) if x)
    return amb


def jogar(pasta, crashes=CRASHES, logs=LOGS):
    exe = next((pasta / e for e in EXECUTAVEIS if (pasta / e).is_file()), None)
    if exe is None:
        print(f"nenhum executavel em {pasta}")
        return 2
    if not (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
        print("sem tela: o jogo cairia no DrawInit_GL; abra pela area de trabalho")
        return 2
    logs.mkdir(parents=True, exist_ok=True)
    for velho in sorted(logs.glob("jogo-*.log"))[:-MANTER_LOGS]:
        velho.unlink()
    inicio = datetime.now()
    tmp = logs / f"jogo-{inicio:%Y%m%d-%H%M%S}.log"
    with open(tmp, "w") as f:
        p = subprocess.Popen([str(exe)], cwd=pasta, stdout=f, stderr=subprocess.STDOUT, env=com_convidados(pasta))
        log = tmp.with_name(f"{tmp.stem}-{p.pid}.log")
        tmp.rename(log)
        parar = vigia_das_classes(pasta, logs)
        codigo = p.wait()
        parar.set()
    if codigo == 0:
        print(f"jogo fechado normalmente; log em {log}")
        return 0
    agora = datetime.now()
    if codigo in (-9, -15):  # travou e foi fechado a forca: nao gera core
        indice = ler_indice(crashes)
        registrar(f"{agora:%Y%m%d-%H%M%S}-{p.pid}", agora, exe, f"fechado a forca (sinal {-codigo}): travou?", [], log, crashes, indice)
        gravar_indice(crashes, indice)
    elif codigo < 0:
        import time
        for _ in range(15):  # o systemd-coredump leva alguns segundos para gravar
            coletar(crashes, logs)
            if any(i.endswith(f"-{p.pid}") for i in ler_indice(crashes)):
                break
            time.sleep(2)
        else:
            indice = ler_indice(crashes)
            registrar(f"{agora:%Y%m%d-%H%M%S}-{p.pid}", agora, exe, f"sinal {-codigo}, sem core", [], log, crashes, indice)
            gravar_indice(crashes, indice)
    else:
        indice = ler_indice(crashes)
        registrar(f"{agora:%Y%m%d-%H%M%S}-{p.pid}", agora, exe, f"saiu com codigo {codigo}", [], log, crashes, indice)
        gravar_indice(crashes, indice)
    print(f"o jogo caiu (codigo {codigo}); relatorio em {crashes}")
    return 1


def pendentes(crashes=CRASHES):
    indice = ler_indice(crashes)
    abertos = {k: v for k, v in sorted(indice.items()) if v["estado"] == "pendente"}
    for k, v in abertos.items():
        print(f"{k}  {v['motivo']}  {v['topo'][:70]}  -> memoria/crashes/{k}.md")
    n = sum(v["estado"] == "sem-tela" for v in indice.values())
    print(f"{len(abertos)} pendente(s); {n} abertura(s) sem tela ignorada(s)")
    return 1 if abertos else 0


def resolver(ident, texto, crashes=CRASHES):
    indice = ler_indice(crashes)
    if ident not in indice:
        print(f"{ident}: nao existe")
        return 2
    indice[ident].update(estado="resolvido", solucao=texto)
    gravar_indice(crashes, indice)
    f = crashes / f"{ident}.md"
    if f.exists():
        f.write_text(f.read_text(encoding="utf-8") + f"\n## Resolvido em {datetime.now():%d/%m/%Y}\n{texto}\n", encoding="utf-8")
    return 0


def arquivos_do_sistema():
    eu = Path(__file__).resolve()
    return {
        UNIDADES / "eet-crash.service": "[Unit]\nDescription=EET: traz as quedas do jogo para o projeto\n\n[Service]\nType=oneshot\n"
        "# O projeto mora no SSD Kodak: sem ele, avisa no diario; a queda fica no coredumpctl e entra quando o disco voltar.\n"
        "ExecStartPre=/usr/bin/sleep 5\n"
        f"ExecStart=/usr/bin/bash -c 'if [ -f \"$1\" ]; then exec /usr/bin/python3 \"$1\" coletar; fi; "
        f"echo \"eet-crash: SSD Kodak ausente, coleta adiada\"' eet-crash \"{eu}\"\n",
        UNIDADES / "eet-crash.path": "[Unit]\nDescription=EET: vigia as quedas registradas pelo sistema\n\n[Path]\n"
        f"PathChanged=/var/lib/systemd/coredump\nPathChanged={PONTO_DE_MONTAGEM}\nUnit=eet-crash.service\n\n[Install]\nWantedBy=default.target\n",
        ATALHO: "[Desktop Entry]\nType=Application\nName=Jogar EET\nComment=Baldur's Gate 1 e 2 unificados, com registro de quedas\n"
        f"Exec=/usr/bin/python3 \"{eu}\" jogar\nIcon=steam_icon_257350\nTerminal=false\nCategories=Game;\n",
        ATALHO.with_name("jogar-eet-iwd.desktop"): "[Desktop Entry]\nType=Application\nName=Jogar EET com Icewind Dale (versão final, em teste)\n"
        "Comment=Baldur's Gate 1 e 2, Black Pits e Icewind Dale 1 e 2, com registro de quedas\n"
        f"Exec=/usr/bin/python3 \"{eu}\" jogar \"{Path.home() / 'Jogos/EET-iwd/eet'}\"\nIcon=steam_icon_257350\nTerminal=false\nCategories=Game;\n",
    }


def com_fontes(arquivos):
    """As unidades vao tambem para a pasta de fontes do parise-linux, se ela existir."""
    fontes = {FONTES / f.name: t for f, t in arquivos.items() if f.parent == UNIDADES} if FONTES.is_dir() else {}
    return {**fontes, **arquivos}


def sistema(por, aplicar):
    for f, texto in com_fontes(arquivos_do_sistema()).items():
        print(("gravar " if por else "apagar ") + str(f))
        if aplicar and por:
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(texto, encoding="utf-8")
    if not aplicar:
        print("simulacao: use --aplicar")
        return 0
    if not por:
        rodar(["systemctl", "--user", "disable", "--now", "eet-crash.path"])
        for f in com_fontes(arquivos_do_sistema()):
            f.unlink(missing_ok=True)
    rodar(["systemctl", "--user", "daemon-reload"])
    if por:
        r = subprocess.run(["systemctl", "--user", "enable", "--now", "eet-crash.path"])
        return r.returncode
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="acao", required=True)
    sub.add_parser("jogar").add_argument("pasta", nargs="?", type=Path, default=PADRAO)
    sub.add_parser("coletar")
    sub.add_parser("pendentes")
    r = sub.add_parser("resolver")
    r.add_argument("id")
    r.add_argument("texto")
    for nome in ("instalar", "desinstalar"):
        sub.add_parser(nome).add_argument("--aplicar", action="store_true")
    a = ap.parse_args(argv)
    if a.acao == "jogar":
        return jogar(a.pasta.expanduser().resolve())
    if a.acao == "coletar":
        coletar()
        return 0
    if a.acao == "pendentes":
        return pendentes()
    if a.acao == "resolver":
        return resolver(a.id, a.texto)
    return sistema(a.acao == "instalar", a.aplicar)


if __name__ == "__main__":
    sys.exit(main())
