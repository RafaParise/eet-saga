#!/usr/bin/env python3
"""trocar_roteiros_2060.py - P302: numa COPIA ja montada com o 2060 antigo, poe os roteiros do 2060 novo sem montar tudo de novo. (univo-core, 29/12/2026)

  gerar COPIA NOVOS           roda o conversa_ao_protagonista.py da EET sobre os originais que a COPIA guarda (univo_eet/backup/2060)
  montar COPIA NOVOS PACOTE   quem saiu da lista volta ao original; o que um componente posterior acrescentou no fim ou no comeco do roteiro fica. So le a COPIA
  aplicar COPIA PACOTE        so em _prova-*; confere que cada roteiro da COPIA e o que o pacote espera, guarda-o em .troca2060 e troca
  desfazer COPIA              devolve os guardados
Saida 0 = feito; 1 = algum roteiro nao e o esperado (nada muda).
"""
import hashlib
import json
import shutil
import sys
from pathlib import Path


def digital(p):
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else None


def refazer(hoje, velho, novo):
    """hoje = velho + o que veio depois; devolve novo + o que veio depois (None = nao da para separar)"""
    if hoje == velho:
        return novo
    cabeca, corpo = b"SC\n", lambda b: b[3:-3]  # sem SC no comeco e no fim
    if not all(b.startswith(cabeca) and b.endswith(cabeca) for b in (hoje, velho, novo)) or hoje.count(corpo(velho)) != 1:
        return None
    return cabeca + corpo(hoje).replace(corpo(velho), corpo(novo)) + cabeca


def no_disco(pasta):
    return {p.name.lower(): p for p in pasta.iterdir()} if pasta.is_dir() else {}


def do_2060(copia):
    linhas = (copia / "univo_eet/backup/2060/UNINSTALL.2060").read_text("latin-1").splitlines()
    return {x.split("/")[-1].strip().lower() for x in linhas if x.lower().strip().endswith(".bcs")}


def gerar(copia, novos):
    sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
    import conversa_ao_protagonista as c
    originais, mexidos = no_disco(copia / "univo_eet/backup/2060"), do_2060(copia)

    class DeAntes(c.Leitor):
        def __init__(self, pasta):
            super().__init__(pasta)
            self.over = {n: x for n, x in self.over.items() if n not in mexidos} | {n: x for n, x in originais.items() if n in mexidos}
    c.Leitor = DeAntes
    novos.mkdir(parents=True, exist_ok=True)
    return c.main(["montar", str(copia), str(novos)]) or 0


def montar(copia, novos, pacote, depois=("2070", "2080", "2100", "2110", "2120")):
    mods, over = copia / "univo_eet/backup", copia / "override"
    guardado, novo, disco = no_disco(mods / "2060"), no_disco(novos), no_disco(over)
    nomes, posteriores = do_2060(copia), [no_disco(mods / c) for c in depois]
    ruins, conta, plano = sorted(set(novo) - nomes), {"novo": 0, "original": 0, "apaga": 0}, {}
    shutil.rmtree(pacote, ignore_errors=True)
    (pacote / "override").mkdir(parents=True)
    for n in sorted(nomes):
        hoje = disco.get(n) or over / n
        velho = next((x for x in (c.get(n) for c in posteriores) if x), hoje)  # o 1o componente posterior guardou o que o 2060 deixou
        base = novo.get(n) or guardado.get(n)
        plano[hoje.name] = digital(hoje)
        if base is None:
            conta["apaga"] += 1  # nao existia no override antes do 2060: volta o do jogo
            if velho != hoje:
                ruins.append(n)
            continue
        b = refazer(hoje.read_bytes(), velho.read_bytes(), base.read_bytes())
        if b is None:
            ruins.append(n)
            continue
        (pacote / "override" / hoje.name).write_bytes(b)
        conta["novo" if n in novo else "original"] += 1
    (pacote / "plano.json").write_text(json.dumps(plano))
    print(conta, "sem jeito:", ruins)
    return 1 if ruins else 0


def aplicar(copia, pacote):
    if not copia.name.startswith("_prova"):
        sys.exit("so em copia _prova-*")
    over, guarda = copia / "override", copia / ".troca2060"
    if guarda.exists():
        sys.exit("ja trocado: desfazer antes")
    plano = json.loads((pacote / "plano.json").read_text())
    fora = [n for n, d in plano.items() if digital(over / n) != d]
    if fora:
        print(len(fora), "roteiros nao sao os esperados:", fora[:10])
        return 1
    guarda.mkdir()
    for n in plano:
        shutil.copy2(over / n, guarda / n)
        if (pacote / "override" / n).is_file():
            shutil.copyfile(pacote / "override" / n, over / n)
        else:
            (over / n).unlink()
    print(len(plano), "roteiros trocados")
    return 0


def desfazer(copia):
    guarda = copia / ".troca2060"
    for p in guarda.glob("*.bcs"):
        shutil.copy2(p, copia / "override" / p.name)
    shutil.rmtree(guarda)
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2 or a[0] not in ("gerar", "montar", "aplicar", "desfazer"):
        sys.exit(__doc__)
    sys.exit({"gerar": gerar, "montar": montar, "aplicar": aplicar, "desfazer": desfazer}[a[0]](*map(Path, a[1:])))
