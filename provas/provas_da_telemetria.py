#!/usr/bin/env python3
"""provas_da_telemetria.py - as provas da telemetria na versão final, num comando só: magias, itens, mods, livros, diário, viagem, estresse e a prisão (27/12/2026)

Usa o motor do provas_da_final.py (univo-core): mesma fila de partidas, e prova que já saiu 0 com a mesma montagem não repete. Aqui muda só a lista e onde fica o resultado.
Uso: python3 provas_da_telemetria.py estado COPIA             o que passou, falhou e falta (só lê)
     python3 provas_da_telemetria.py rodar COPIA leitura      só as que não abrem o jogo (~1 min, sem vaga)
     python3 provas_da_telemetria.py rodar COPIA [NOME ...]   as que faltam, ou as nomeadas (~1 h tudo; pôr por systemd-run)
Saída 0 = todas em 0; 1 = alguma falhou; 2 = falta rodar
FORA daqui, por escolha (as duas num comando: provas_de_fora.py): provar_estresse_feiticos.py (P180), que ARMA a cópia e estragaria a medida das outras: roda por último, numa cópia só dela; foto_diario.py (P232), que pede olho na foto.
"""
import re
import subprocess
import sys
from pathlib import Path

import provas_da_final as f

E, SAIDA = f.EET, Path.home() / ".cache/provas-da-telemetria"
SAGA = ["--base", f.VOLTA, "--equipe", str(f.CRIADOS)]
# nome: (pedido, abre o jogo?, programa, argumentos). {C} = a cópia, {D} = a pasta desta prova, {S} = a pasta de todas
TODAS = {
    "tempo": ("P276", False, "tempo_do_livro.py", ["--conferir", "--jogo", "{C}"]),
    "escola": ("P276", False, "escola_do_livro.py", ["--conferir", "--jogo", "{C}"]),
    "duracao": ("P276", False, "duracao_do_livro.py", ["--conferir", "--jogo", "{C}"]),
    "mortos": ("P276", False, "mortos_do_livro.py", ["--conferir", "--jogo", "{C}"]),
    "itens": ("P138", False, "itens_certos.py", ["--provar", "--jogo", "{C}"]),
    "iguais": ("P153", False, "feiticos_iguais.py", ["--jogo", "{C}"]),
    "bugs": ("P175", False, E / "bugs_conhecidos.py", ["conferir", "{C}"]),
    "foruns": ("P175", False, E / "conferir_foruns.py", ["{C}"]),
    "combinacoes": ("P176", False, "combinacoes_de_mods.py", ["{C}"]),
    "listas": ("P165", False, "listas_sem_guarda.py", ["{C}"]),  # clique fora das linhas
    "chefes": ("P169", False, "provas_da_telemetria.py", ["chefes", "{C}"]),  # so reprova nome fora de CHEFES_LIDOS
    "livros": ("P233", False, E / "livros_da_saga.py", ["{C}", "--conferir"]),
    "anuncio": ("P322", False, E / "anuncio_repetido.py", ["{C}"]),  # a Evasao dita 42 vezes; a foto do fim nao serve, a recarga limpa o registro
    "remocoes": ("P154", False, E / "remocoes_no_texto.py", ["{C}"]),  # a lista de protecoes que cada magia tira
    "prisao": ("P175", True, "provar_prisao_candlekeep.py", ["{C}", "{D}"]),
    "livros-tela": ("P233", True, E / "provar_livros.py", ["{C}", "{D}"]),
    "viagem": ("P233 P232", True, E / "provar_viagem.py", ["{C}", "{D}", *SAGA]),
    "viagem-2": ("P233 P232", True, E / "provar_viagem.py", ["{C}", "{D}", *SAGA, "--segunda"]),
    "livros-viagem": ("P233", False, E / "livros_nas_passagens.py", ["{S}/viagem/partida", "--de", "viagem"]),
    "livros-viagem-2": ("P233", False, E / "livros_nas_passagens.py", ["{S}/viagem-2/partida", "--de", "viagem2"]),
    "avisos": ("P285", True, "provar_avisos_passagens.py", ["{C}", "{D}", *SAGA]),  # componente 2010
    "avisos-conversa": ("P285", True, "provar_avisos_conversa.py", ["{C}", "{D}", *SAGA]),
    "diario": ("P232", True, E / "provar_diario_iwd.py", ["{C}", "{D}"]),
    "magias": ("P138 P276", True, "medir_magias_livro.py", ["{C}", "{D}"]),
    "recrutas": ("P166", True, E / "provar_estresse_recrutas.py", ["{C}", "{D}"]),
    "telas-mundo": ("P165 P168", True, "estresse.py", ["{C}", "{D}", "--semente", "33", "--inicio", "mundo"]),
    "telas-menu": ("P165 P168", True, "estresse.py", ["{C}", "{D}", "--semente", "34", "--inicio", "menu"]),
    "gatilhos": ("P169", True, E / "provar_gatilhos_area.py", ["{C}", "{D}"]),
    "briga-convidado": ("P23 P227", True, "provar_briga_convidado.py", ["{C}", "{D}", *SAGA]),
}
# acusados pelo chefes_presos.py e absolvidos lendo os blocos (docs/gatilhos-conhecidos.json da EET, 27/12)
CHEFES_LIDOS = {"gorgoli": "cena", "sengua04": "cena", "lassal02": "também conta por morte", "sarevo": "também conta por morte", "ppbodhi4": "sonho", "vvbodhi": "poção de combate",
                **{x: "doente que só se cura" for x in ("riftc01", "riftc02", "riftm01", "riftm02", "riftw01")}}
LEITURA = [n for n, (_, joga, *_r) in TODAS.items() if not joga and not n.startswith("livros-viagem")]  # estas duas leem a partida da viagem


def comando(nome, copia, saida):
    _, joga, prog, args = TODAS[nome]
    c = ["python3", str(f.AQUI / prog)] + [x.replace("{C}", str(copia)).replace("{D}", str(saida / nome)).replace("{S}", str(saida)) for x in args]
    return [str(f.VAGA), *c] if joga else c


def chefes_novos(texto):
    """acusados que ninguém leu ainda; None = o programa não chegou à conta final"""
    if "criaturas com vida minima" not in texto:
        return None
    return sorted(set(re.findall(r"^(?:nunca|janela)\s+(\S+)", texto, re.M)) - set(CHEFES_LIDOS))


def chefes(copia):
    r = subprocess.run(["python3", str(E / "chefes_presos.py"), copia], capture_output=True, text=True)
    novos = chefes_novos(r.stdout)
    print(r.stdout + r.stderr, "sem prova: o programa não terminou" if novos is None else f"sem leitura ainda: {novos or 'nenhum'}", sep="\n")
    return 2 if novos is None else int(bool(novos))


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    if a[:1] == ["chefes"] and len(a) == 2:
        return chefes(a[1])
    if a[2:] == ["leitura"]:
        a[2:] = LEITURA
    antes = f.PROVAS, f.SAIDA, f.comando, f.SORTEIO, f.__doc__
    f.PROVAS, f.SAIDA, f.comando, f.SORTEIO, f.__doc__ = TODAS, SAIDA, comando, {}, __doc__
    try:
        return f.main(a)
    finally:
        f.PROVAS, f.SAIDA, f.comando, f.SORTEIO, f.__doc__ = antes


if __name__ == "__main__":
    sys.exit(main())
