#!/usr/bin/env python3
"""provas_das_regras.py - as provas em partida das regras novas (componentes 1200 a 2710) que nenhuma bateria chamava (31/12/2026)

Achado em 31/12: 103 provas daqui nao estavam no provar_final.sh nem nas baterias do univo-core e da telemetria; a versao final sairia sem elas.
Usa o motor do provas_da_final.py (univo-core): uma por vez, pela fila das partidas; a que ja saiu 0 com a mesma montagem nao repete.
Uso: python3 provas_das_regras.py estado COPIA            o que passou, falhou e falta (so le)
     python3 provas_das_regras.py rodar COPIA [NOME ...]  as que faltam, ou as nomeadas (~4 h tudo; por systemd-run, numa COPIA so desta bateria: varias trocam arquivo durante a partida)
     python3 provas_das_regras.py orfas                   prova desta pasta que nao esta em bateria nenhuma nem em FORA com motivo (saida 1 se houver)
Saida 0 = todas em 0; 1 = alguma falhou; 2 = falta rodar
"""
import re
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
CORE = Path.home() / "Projetos/univo-core/entregas-eet"
sys.path.insert(0, str(CORE))
import provas_da_final as f  # noqa: E402

SAIDA = Path.home() / ".cache/provas-das-regras"
SAGA, EQ, BASE = f.OITO, f.OITO[2:], f.OITO[:2]
SAVES = Path.home() / ".cache/eet-saves-das-provas"  # copias de saves que provas antigas deixaram: no Vale, no Baldur's Gate, na chegada do Icewind Dale, no Baldur's Gate 2 e o do heroi mau
RACAS = {"1": ("orc:clerigo:f", "hobgoblin:ladrao:f", "kobold:clerigo/ladrao:f", "gnoll:xama:f", "bugbear:guerreiro/ladrao:f"),
         "2": ("goblin:ladrao:f", "meio-ogro:guerreiro:f", "ogro:guerreiro:f", "ogro mago:guerreiro:f", "pixie:ladrao:f"), "3": ("homem-lagarto:xama:f", "minotauro:patrulheiro:f")}  # ate cinco por save
MORTES = ("poquelin-desintegrar", "poquelin-pedra", "poquelin-morte", "poquelin-prisao", "irenicus-desintegrar", "isair-desintegrar", "isair-prisao", "madae-desintegrar")
# nome: (pedido, prova, argumentos depois de COPIA e DESTINO)
PROVAS = {
    # regras de combate e de magia
    "a-vista": ("P319", "a_vista", EQ),
    "uso-na-volta": ("P51 P319", "uso_na_volta", []),  # o 2970
    "espada": ("P82", "espada_myrloch", []),  # o 2960
    "besta": ("P82", "besta_muller", []),  # o 2960
    "biblioteca": ("P322", "biblioteca", EQ),
    "poderes-novos": ("P341 P200", "poderes_novos", []),
    "recrutas-livro": ("P319 P322", "recrutas_do_livro", EQ),
    "escultura": ("P322 P336", "escultura", EQ),
    "aliados": ("P336", "aliados", []),
    "armadura": ("P336", "armadura", []),
    "barreiras": ("P336", "barreiras", []),
    "dano-do-tempo": ("P336", "dano_do_tempo", []),
    "detectar": ("P336", "detectar", []),
    "do-livro": ("P336", "do_livro", []),
    "invocados": ("P336", "invocados", []),
    "mal": ("P336", "mal", []),
    "pergaminho-prazo": ("P336", "pergaminho_prazo", []),
    "ver-longe": ("P336", "ver_longe", []),
    "alinhamento": ("P337", "alinhamento", []),
    "pressa": ("P340", "pressa", []),
    "equilibrio": ("P321 P340", "equilibrio", []),
    "estilos": ("P313", "estilos", []),
    "defesa-por-tipo": ("P310", "defesa_por_tipo", SAGA),
    "dado-arma": ("P308 P312", "dado_arma", []),
    "bastarda": ("P308", "bastarda2m", BASE),
    "tipo-dano": ("P308 P311", "tipo_dano", SAGA),
    "resistencias": ("P163", "resistencias", []),
    "furia-longe": ("P82", "furia_longe", BASE),
    "gatilho-do-familiar": ("P82", "gatilho_do_familiar", BASE),
    "bebida-histachii": ("P82", "bebida_histachii", BASE),
    "rendicao": ("P82 P174", "rendicao", BASE),
    "risco": ("P138", "risco", SAGA),
    "terremoto": ("P162", "terremoto", []),
    "tempo-parado": ("P180", "tempo_parado", []),
    "faixas": ("P138", "faixas", []),
    "estados": ("P391", "estados", []),
    "monstro-do-guia": ("P395", "monstro_do_guia", []),
    "prazos-originais": ("P154", "prazos_originais", []),
    "entrega-esquecida": ("P89", "entrega_esquecida", ["--instalado"]),
    "livros-classica": ("P85 P233", "livros", ["--classica"]),
    # pericias
    "busca": ("P329", "busca", EQ),
    "punga": ("P330", "punga", EQ),
    "mask": ("P275", "mask", SAGA),
    "magias-resgatadas": ("P392", "magias_resgatadas", []),
    "poderes-racas": ("P374", "poderes_racas", []),
    "poderes-dos-seis": ("P370 P378", "poderes_dos_seis", []),
    "toques": ("P385 P386 P387 P388", "toques", []),
    "desarme-magia": ("P275", "desarme_magia", SAGA),
    "desarme-jogos": ("P275", "desarme_jogos", SAGA),
    "raio-armadilhas": ("P175", "raio_das_armadilhas", []),
    # virtude e lado mau
    "virtude": ("P333 P182 P331", "virtude", []),
    "paga": ("P331 P333", "paga", []),
    "troca": ("P182 P333", "troca", []),
    "caido": ("P401 P333", "caido", []),
    "queda": ("P401 P333", "queda", ["--instalado"]),
    "retratos-telas": ("P419 P373", "retratos_telas", []),
    "retratos-recrutaveis": ("P419", "retratos_recrutaveis", []),
    "cores": ("P183", "cores", []),
    # desenho, corpo e movimento
    "aparencia": ("P98", "aparencia", BASE),
    "brilho-pares": ("P343", "brilho_pares", ["pares"]),
    "brilho-casos": ("P343", "brilho_pares", ["casos"]),
    "desenhos": ("P344", "desenhos", []),
    "gestos": ("P125 P356", "gestos", SAGA),
    "racas-livro": ("P191 P304", "racas_livro", SAGA),
    "sugestao-racas": ("P191", "sugestao_racas", []),
    "vagas": ("P390", "vagas", SAGA),
    "inimigos-raca": ("P191", "inimigos_raca", []),
    "gigantes": ("P122", "gigantes", SAGA),
    "modelos": ("P393", "modelos", []),
    "mesmo-corpo": ("P377", "mesmo_corpo", []),
    "musica": ("P175", "musica", []),
    # a saga e a equipe
    "poderes-passagens": ("P370 P378", "poderes_passagens", [*BASE, "--equipe", "{SEIS}"]),
    "bhaal-passagens": ("P223", "bhaal_passagens", SAGA),
    "matador-trono": ("P223", "matador_trono", []),
    "volta-do-matador": ("P175", "volta_do_matador", []),
    "protagonista": ("P302", "protagonista", SAGA),
    "norte": ("P289", "norte", SAGA),
    "lista-vazia": ("P50", "lista_vazia", []),
    "templos": ("P174", "templos", []),
    "alameda": ("P168", "cena_alameda", []),
    "mina": ("P169 P82", "mina", []),
    "irenicus": ("P169", "irenicus", ["--casos", "como-esta"]),
    **{f"morte-{c}": ("P169 P82", "morte_subita", ["--caso", c]) for c in MORTES},
    "equipe": ("P38 P39 P71", "equipe", []),
    "fila-equipe": ("P166", "fila_equipe", []),
    "volta-no-caminho": ("P166", "volta_no_caminho", []),
    "cancelar-e-subir": ("P69", "cancelar_e_subir", SAGA),
    "convite-tela": ("P227", "convite_tela", SAGA),
    "captura-convidado": ("P227", "captura_convidado", SAGA),
    "telas-convidado": ("P228", "telas_convidado", SAGA),
    "retratos-convidado": ("P228", "retratos_convidado", SAGA),
    "chegada-iwd": ("P50", "cena_chegada", ["--base", str(SAVES / "vale")]),  # o "id1006" e de depois da conversa com o Hrothgar
    "plano-de-bolso": ("P176", "plano_de_bolso", ["--base", str(SAVES / "trono")]),
    "imoen-epilogo": ("P50 P82", "imoen_epilogo", []),
    "chegadas-siege": ("P82", "chegadas_siege", []),
    "aerie-recusada": ("P35 P151", "aerie_recusada", []),
    "feiticos-originais": ("P398 P399 P400", "feiticos_originais", []),
    "animais": ("P154", "animais", ["--magia", "sppr402,sppr501,sppr602,sppr604"]),
    "sem-flecha": ("P154", "sem_flecha", []),
    "fim-de-jogo": ("P175", "fim_de_jogo", ["--vale", str(SAVES / "vale"), "--bg", str(SAVES / "bg")]),
    "volta-mapa": ("P284", "volta_mapa", ["--base", str(SAVES / "bg2")]),
    "yoshimo-ao-mau": ("P332", "yoshimo_ao_mau", ["--base", str(SAVES / "vilao")]),
    "bandos": ("P239 P240", "bandos", ["--montado", "{C}/override"]),
    "descanso": ("P239 P240", "descanso", ["--montado", "{C}/override"]),
    **{f"saga-racas-{k}": ("P112 P318", "saga_racas", list(r)) for k, r in RACAS.items()},
    **{f"subida-racas-{k}": ("P318", "subida_racas", ["--criadas", "cria", "--so", *(x for x in r if "/" not in x)]) for k, r in RACAS.items()},  # so classe pura; sobe quem a saga-racas criou
    # as compridas, no fim
    "corpos-restantes": ("P377", "corpos_restantes", []),
    "guerra": ("P303", "guerra", []),
}
ESTUDO = "estudo do motor ou da ideia: a regra que saiu dele tem prova propria"
MINIATURA = "instala um remendo num jogo em miniatura, na hora de escrever; na copia pronta quem confere e o conferidor do componente"
FORA = {  # prova que nao entra em bateria, e por que
    **dict.fromkeys(["contra_raca", "convidado", "dois_convidados", "encontros", "letras", "sorteios", "talentos", "brilho", "barreira_gravada"], ESTUDO),
    **dict.fromkeys(["elmos_iguais", "icones_certos", "kits_iwd2", "remendo_tinta", "talentos_menu", "univo_eet", "2960"], MINIATURA),
    **dict.fromkeys(["companheiros", "masmorra", "fichas", "visual"], "so tira foto, sem veredito: a passagem, os corpos e o arsenal conferem por programa"),
    "arsenal": "o monte de hoje (2660) tem o monte-jogo do provar_final.sh",
    "dele": "abre a versao modificada dele, nao a EET",
    "desfile": "precisa da pasta do que cada prova abriu: roda depois de todas, pelo conferir_componentes.py (P168)",
    "passo": "o mesmo-corpo e o corpos-restantes chamam a medida dele; os golens se medem caso a caso, tres por partida (P376)",
    "todas_areas": "ela mesma pede as vagas e leva horas: o eet-areas a roda sozinha (P82)",
    "visao_e_raio": "a parte da visao se le nas fotos; o raio do Guardiao ficou fechado em 01/01/2027 (P176)",
    "titulos": "o componente dos titulos esta desligado ate o Rafael ler a lista (P385 a P388)",
}

def save_dos_seis(saida):
    """o save da poderes-dos-seis DESTA bateria em que os seis acabaram de receber os poderes, ou None (02/01/2027: com a equipe comum a poderes-passagens nao tinha o que medir)"""
    return max((x.parent for x in (saida / "poderes-dos-seis/poderes/s0").glob("000000001-*/*") if x.name.lower() == "baldur.gam"), key=lambda x: x.stat().st_mtime, default=None)


def comando(nome, copia, saida):
    _, prova, args = PROVAS[nome]
    if prova == "saga_racas":  # roteiro de quatro programas, sem pasta de destino
        return [str(f.VAGA), "bash", str(AQUI / "provar_saga_racas.sh"), str(copia), *args]
    if "{SEIS}" in args:
        if not (seis := save_dos_seis(Path(saida))):
            return ["bash", "-c", "echo 'SEM PROVA: rode antes a poderes-dos-seis nesta copia, o save dela e a equipe desta'; exit 2"]
        args = [str(seis) if x == "{SEIS}" else x for x in args]
    return [str(f.VAGA), "python3", str(AQUI / f"provar_{prova}.py"), str(copia), str(saida / nome), *(x.replace("{C}", str(copia)) for x in args)]


def chamadas(texto):
    """nomes de prova que o texto de uma bateria chama: pelo arquivo, ou pela lista `case a|b)` de quem monta o nome com $n"""
    r = set(re.findall(r"\bprovar_(\w+)\.py", texto))
    for m in re.finditer(r"^\s*([\w|\[\]-]+)\)[^\n]*provar_\$n\.py", texto, re.M):
        r |= set(m[1].split("|"))
    return r | set(re.findall(r"\[\w+\]=(\w+)", texto))


def orfas(pasta=AQUI, core=CORE):
    r = set()
    for t in [*pasta.glob("prov*_*.sh"), pasta / "conferir_sem_partida.sh", *core.glob("provas_*"), Path.home() / "Projetos/univo-telemetria/scripts/provas_depois_da_leva.py"]:
        if t.is_file():
            r |= chamadas(t.read_text(encoding="utf-8", errors="ignore"))
    r |= {p for _, p, _ in PROVAS.values()} | set(FORA)
    return sorted(p.stem[7:] for p in pasta.glob("provar_*.py") if p.stem[7:] not in r)


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    if a == ["orfas"]:
        o = orfas()
        for n in o:
            print(n, "- ninguem a julgou: por em PROVAS, noutra bateria, ou em FORA com o motivo")
        print(len(o), "provas orfas")
        return int(bool(o))
    antes = f.PROVAS, f.SAIDA, f.comando, f.SORTEIO, f.__doc__
    f.PROVAS, f.SAIDA, f.comando, f.SORTEIO, f.__doc__ = PROVAS, SAIDA, comando, dict.fromkeys(PROVAS, 2), __doc__
    try:
        return f.main(a)
    finally:
        f.PROVAS, f.SAIDA, f.comando, f.SORTEIO, f.__doc__ = antes


if __name__ == "__main__":
    sys.exit(main())
