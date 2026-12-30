#!/usr/bin/env python3
"""modelos_por_cima.py - P104: os 16 corpos novos numa montagem PRONTA, sem tirar o componente 975 nem o que esta sobre ele (pc-linux, 27/12/2026)

O caminho de sempre (gerar_aparencias.py) refaz a janela, e tudo o que veio depois dela teria de ser reposto. Aqui um componente proprio, `univo_modelos` #0, entra por ultimo e so ACRESCENTA:
  as animacoes Y01B a Y16B, as fichas 6180 a 618F, os estados UVB/UVC 235 a 250 (o corpo volta depois de ressuscitar) e as linhas do ANIMATE.IDS;
  e regrava o que lista os modelos: M_UVAPAD.LUA, as 256 figuras UVFcc da janela, UVCORPO.SPL e M_UVMARC.LUA. Nenhum corpo do jogo muda.
O pacote guarda a lista INTEIRA da janela: mudou o univo_aparencia (raca nova), montar de novo; devolver o velho tira os corpos novos da janela (30/12: 26 deles).
O pacote fica em ~/Jogos/_mod-univo_modelos (ou EET_GERADOS), fora de qualquer git: os desenhos sao de terceiros (Sentrizeal: so uso pessoal; Moinesse: CC BY-NC).

Uso: python3 modelos_por_cima.py montar COPIA                 gera o pacote contra esta copia (~1 min, so le o jogo)
     python3 modelos_por_cima.py instalar|tirar COPIA --aplicar     pelo WeiDU; so em _prova-* (a final e da EET)
     python3 modelos_por_cima.py conferir JOGO                 0 = tudo no lugar; 1 = nao
Depois, na EET: os 16 numeros novos (235 a 250) tem de entrar no docs/modelos-marca.json; `marcas JOGO` escreve o texto do arquivo na tela, sem gravar.
"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import provar_janela_pacotes as pj
import provar_ressuscita_pacotes as pr

pm, gf = pj.pm, pr.gf
MOD = pm.g.GERADOS / "_mod-univo_modelos/univo_modelos"
FAIXA = range(pm.NUMERO, pm.NUMERO + 16)
TP2 = """// univo_modelos - 16 corpos do Sentrizeal 1.6 e do Moinesse na janela de aparencia (P104 do Rafael). Gerado por entregas-eet/modelos_por_cima.py
BACKUP ~univo_modelos/backup~
AUTHOR ~Rafael e Univo~
VERSION ~v0.1~
BEGIN ~Mais 16 modelos de personagem na janela de aparência~ DESIGNATED 0 LABEL ~univo_modelos-corpos~
REQUIRE_PREDICATE FILE_EXISTS_IN_GAME ~M_UVAPAD.lua~ ~Falta a janela de aparência (univo_aparencia)~
REQUIRE_PREDICATE FILE_EXISTS_IN_GAME ~UVCORPO.spl~ ~Falta o componente 3 do univo_aparencia~
MAKE_BIFF ~uvmodel0~ BEGIN ~univo_modelos/dados/bam0~ ~^.+\\.bam$~ END
MAKE_BIFF ~uvmodel1~ BEGIN ~univo_modelos/dados/bam1~ ~^.+\\.bam$~ END
COPY ~univo_modelos/dados/solto~ ~override~
"""


def lua_marcas(marca):
    return "-- gerado por ferramentas/gerar_corpo_fica.py: modelo -> numero da marca\nuvMarca = { " + ", ".join(f"[{k}] = {n}" for k, n in marca.items()) + " }\n"


def marcas(jogo):
    """as que o jogo ja usa, na ordem dele, e as 16 no fim"""
    lua = next(p for p in (jogo / "override").iterdir() if p.name.upper() == "M_UVMARC.LUA").read_text()
    velhas = {int(a): int(b) for a, b in re.findall(r"\[(\d+)\] = (\d+)", lua)}
    return gf.marcas(FAIXA, velhas)


def linhas_ids():
    return [x for x in (pj.JANELA / "dados/ids.txt").read_text().splitlines() if x and int(x.split()[0], 16) in FAIXA]


def montar(jogo):
    pj.montar(jogo)
    shutil.rmtree(MOD, ignore_errors=True)
    for d in ("bam0", "bam1", "solto"):
        (MOD / "dados" / d).mkdir(parents=True)
    tudo = pj.muda(jogo) | pr.magias(jogo)
    novas = sorted(n for n in tudo if n.startswith("Y"))
    for i, n in enumerate(novas):  # so os corpos vao em BIF; o resto troca coisa que ja existe e fica no override
        (MOD / f"dados/bam{i % 2}" / n).write_bytes(tudo.pop(n))
    for n, b in tudo.items():
        (MOD / "dados/solto" / n).write_bytes(b)
    (MOD / "dados/solto/M_UVMARC.lua").write_text(lua_marcas(marcas(jogo)))
    (MOD / "univo_modelos.tp2").write_text(TP2 + "".join(f"APPEND ~animate.ids~ ~{x}~ UNLESS ~{x.split()[0]}~\n" for x in linhas_ids()), encoding="utf-8")
    print(len(novas), "animacoes,", len(tudo) + 1, "arquivos soltos,", len(linhas_ids()), "linhas de ANIMATE.IDS")
    return 0


def instalado(jogo):
    return bool(re.search(r"^~univo_modelos/univo_modelos\.tp2~ #\d+ #0 ", (jogo / "WeiDU.log").read_text(errors="replace"), re.M | re.I))


def conferir(jogo):
    k = pm.g.K(jogo)
    k.pega("ANIMATE", 0x3F0)
    lua = k.ov["M_UVAPAD.LUA"].read_text(encoding="utf-8")
    ids = [int(x) for x in re.findall(r"\{ id = (\d+)", lua)]
    falhas = [] if instalado(jogo) else ["univo_modelos fora do WeiDU.log"]
    falhas += [f"0x{i:04X} fora da janela" for i in FAIXA if i not in ids] + [f"0x{i:04X} repetido na janela" for i in FAIXA if ids.count(i) > 1]
    # a lista que o univo_aparencia DESTA copia montou: a tabela de numeros nao serve de regua, porque o pacote velho troca as duas juntas
    dele = next((p for p in Path(jogo).glob("univo_aparencia/dados/solto/*") if p.name.upper() == "M_UVAPAD.LUA"), None)
    base = [int(x) for x in re.findall(r"\{ id = (\d+)", dele.read_text(encoding="utf-8"))] if dele else []
    marcados = {int(a) for a in re.findall(r"\[(\d+)\] = ", k.ov["M_UVMARC.LUA"].read_text())} if "M_UVMARC.LUA" in k.ov else set()
    if not base:
        falhas.append("sem a lista do univo_aparencia para comparar")
    if fora := [f"0x{i:04X}" for i in base if i not in ids or i not in marcados]:
        falhas.append(f"{len(fora)} corpo(s) do univo_aparencia fora da janela ou sem numero, o pacote e velho (montar de novo): {' '.join(fora[:6])}")
    anim = k.pega("ANIMATE", 0x3F0).decode("latin1").upper()
    falhas += [f"0x{i:04X} aparece {len(re.findall(f'(?m)^0X{i:04X} ', anim))} vezes no ANIMATE.IDS" for i in FAIXA if len(re.findall(f"(?m)^0X{i:04X} ", anim)) != 1]
    for p in sorted((MOD / "dados").rglob("*")):
        if p.is_file():
            n, e = p.name.upper().rsplit(".", 1)
            try:
                b = k.ov[p.name.upper()].read_bytes() if p.name.upper() in k.ov else k.ler(n, {"BAM": 1000, "INI": 0x802, "SPL": 0x3EE}[e])
            except (KeyError, StopIteration):
                b = None
            if b != p.read_bytes():
                falhas.append(f"{p.name} falta ou difere")
    return falhas


def weidu(jogo, *acao):
    r = subprocess.run(["./weidu", "univo_modelos/univo_modelos.tp2", "--game", ".", "--noautoupdate", "--no-exit-pause", "--skip-at-view", "--use-lang", "pt_BR", "--language", "0", *acao, "0"],
                       cwd=jogo, stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="replace")
    return r.returncode, r.stdout


def main(argv):
    if len(argv) < 2 or argv[0] not in ("montar", "instalar", "tirar", "conferir", "marcas"):
        sys.exit(__doc__)
    acao, jogo = argv[0], Path(argv[1]).resolve()
    if acao == "montar":
        return montar(jogo)
    if acao == "marcas":
        print(json.dumps({f"0x{k:04X}": n for k, n in marcas(jogo).items()}, indent=0))
        return 0
    if acao == "conferir":
        falhas = conferir(jogo)
        print(*falhas[:20] or ["os 16 corpos na janela, com desenho, ficha e marca"], sep="\n")
        return int(bool(falhas))
    if not jogo.name.startswith("_prova"):
        sys.exit("so em copia _prova-*")
    if "--aplicar" not in argv:
        print(f"simulacao: {acao} em {jogo} (instalado agora: {'sim' if instalado(jogo) else 'nao'})")
        return 0
    if acao == "instalar":
        if instalado(jogo):
            sys.exit("ja instalado: tirar antes")
        shutil.rmtree(jogo / "univo_modelos", ignore_errors=True)
        shutil.copytree(MOD, jogo / "univo_modelos")
    r, saida = weidu(jogo, "--force-install" if acao == "instalar" else "--force-uninstall")
    certo = r == 0 and "WARNING" not in saida and "ERROR" not in saida and instalado(jogo) == (acao == "instalar")
    print("feito" if certo else saida[-2500:])
    return int(not certo)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
