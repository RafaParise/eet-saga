#!/usr/bin/env python3
"""provar_grafia_weidu.py [JOGO] [REINSTALA] [DESINSTALA] - P197, sem abrir o jogo: o WeiDU e os nossos leitores continuam certos depois do grafia_override.py?
Tira duas copias do JOGO (reflink, somem no fim): numa passa a grafia, na outra (controle) nao. Nas duas, reinstala um componente do univo_eet por cima e desinstala outro.
Certo: sem erro do WeiDU, nenhum nome dobrado, e os dois override com os mesmos arquivos e o mesmo conteudo. Depois: passar de novo conserta o que o WeiDU soltou, a vez seguinte muda 0, os
leitores (lojas_itens.Leitor, origem_override) dao o mesmo nas duas, e --desfazer devolve todos os nomes. Saida 0 = tudo certo.
"""
import hashlib
import os
import signal
import subprocess
import sys
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import grafia_override as g

F = Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"
sys.path.insert(0, str(F))


def nomes(j):
    return sorted(os.listdir(j / "override"))


def conteudo(j):
    return {x.name.lower(): hashlib.blake2b(x.read_bytes()).digest() for x in (j / "override").iterdir()}


def weidu(j, modo, comp):
    r = subprocess.run([str(j / "weidu"), "univo_eet/univo_eet.tp2", "--game", ".", "--noautoupdate", "--no-exit-pause", "--skip-at-view", "--use-lang", "pt_BR", "--language", "0", modo, comp],
                       cwd=j, capture_output=True, text=True, errors="replace", timeout=600, stdin=subprocess.DEVNULL)
    erros = [x for x in r.stdout.splitlines() if "ERROR" in x or "NOT INSTALLED" in x]
    return r.returncode, erros[:3], comp in {x.split("#")[2].split()[0] for x in (j / "WeiDU.log").read_text(errors="replace").splitlines() if x.lower().startswith("~univo_eet/")}


def leitura(j):
    import lojas_itens
    le = lojas_itens.Leitor(j)
    h = hashlib.blake2b()
    for e in ("itm", "sto", "spl"):
        for n in le.nomes(e) if e in lojas_itens.TIPOS else ():
            h.update(n.encode() + le.ler(n, e))
    o = subprocess.run([sys.executable, str(F / "origem_override.py"), str(j / "override"), "--ref", f'BG2={F.parent}/Baldur\'s Gate II Enhanced Edition', "--nome", "sw1*"], capture_output=True, text=True)
    return h.hexdigest(), o.returncode, o.stdout.replace(str(j), "J").lower()


def main():
    a = sys.argv[1:]
    jogo, por, tira = Path(a[0] if a else Path.home() / "Jogos/_prova-final-pclx").resolve(), *(a[1:3] if len(a) > 2 else ("1160", "1150"))
    if g.aberto(jogo):
        sys.exit("partida aberta no jogo")
    from uma_saida import uma_saida  # da EET: o systemd manda dois SIGTERM, e o 2o cortava o finally
    signal.signal(signal.SIGTERM, uma_saida)  # morta por timeout, ainda apaga as duas copias do jogo
    provas = {}
    with tempfile.TemporaryDirectory(prefix="_prova-grafia-", dir=jogo.parent) as t, ThreadPoolExecutor(2) as ex:
        nova, velha = Path(t) / "nova", Path(t) / "velha"
        list(ex.map(lambda d: subprocess.run(["cp", "-a", "--reflink=always", str(jogo), str(d)], check=True), (nova, velha)))
        antes = nomes(nova)
        g.main([str(nova), "--aplicar"])
        g.main([str(nova), "--desfazer"])
        provas[f"--desfazer devolve os {len(antes)} nomes"] = nomes(nova) == antes
        provas["aplicar sai 0"] = g.main([str(nova), "--aplicar"]) == 0
        for modo, c, fica in (("--force-install", por, True), ("--force-uninstall", tira, False)):
            rs = list(ex.map(lambda d: weidu(d, modo, c), (nova, velha)))
            print(modo, c, "nova:", rs[0], "controle:", rs[1])
            provas[f"{modo} {c} igual ao controle, sem erro"] = rs[0] == rs[1] and not rs[0][1] and rs[0][2] is fica
        dobrados = [n for n, v in Counter(x.lower() for x in nomes(nova)).items() if v > 1]
        provas[f"nenhum nome dobrado {dobrados[:3]}"] = not dobrados
        n, v = ex.map(conteudo, (nova, velha))
        difere = sorted(k for k in n.keys() | v.keys() if n.get(k) != v.get(k))
        provas[f"override igual ao do controle, {len(n)} arquivos {difere[:5]}"] = not difere
        soltos = {x.lower() for x, _ in g.planejar(nova)[0]}
        provas[f"passar de novo arruma os {len(soltos)} que o WeiDU soltou"] = g.main([str(nova), "--aplicar"]) == 0
        provas["a vez seguinte muda 0"] = g.main([str(nova)]) == 0
        ln, lv = ex.map(leitura, (nova, velha))
        provas[f"Leitor igual {ln[0][:8]}"] = ln[0] == lv[0]
        provas[f"origem_override igual ({len(ln[2].splitlines())} linhas, saida {ln[1]})"] = ln[1:] == lv[1:] and "traceback" not in ln[2] and len(ln[2]) > 50
        g.main([str(nova), "--desfazer"])
        # o WeiDU troca sozinho a grafia do que mexe, com ou sem este conserto: depois dele, so esses nomes podem sair diferentes
        tocou = soltos | {x.lower() for x in set(nomes(velha)) ^ set(antes)}
        mudou = {x.lower() for x in set(nomes(nova)) ^ set(antes)}
        provas[f"depois do WeiDU, --desfazer so difere em nome que ele tocou ({len(mudou)} de {len(tocou)}) {sorted(mudou - tocou)[:4]}"] = mudou <= tocou
        provas["e o conteudo continua igual ao do controle"] = conteudo(nova) == v
    print(*(f"{'certo' if x else 'ERRADO'}: {k}" for k, x in provas.items()), sep="\n")
    return int(not all(provas.values()))


if __name__ == "__main__":
    sys.exit(main())
