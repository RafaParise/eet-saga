"""as racas novas sem arquivo do jogo: efeitos, textos, roteiro e o Lua da criacao com um motor de mentira"""
import struct
import subprocess
from pathlib import Path

import gerar_aparencias as g
import gerar_racas as r

MOD = Path(__file__).resolve().parent.parent / "mods" / "univo_aparencia"
RACAS = r.dados()
CINZA = [[(i, i, i)] * 12 for i in range(256)]


def efeitos(b):
    o, n = struct.unpack_from("<I", b, 0x6A)[0], struct.unpack_from("<H", b, 0x72 + 0x1E)[0]
    assert len(b) == o + 48 * n
    return [(*struct.unpack_from("<H2xii", b, o + 48 * i), struct.unpack_from("<i", b, o + 48 * i + 0x2C)[0]) for i in range(n)]


def test_cada_raca_leva_os_numeros_do_livro():
    for nome, x in RACAS.items():
        e = efeitos(r.magia(r.da_raca(nome, x)))
        assert e[0] == (72, r.RACAS[nome][1], 2, 0)
        assert [p for op, p, *_ in e if op == 18] == ([x["vida_nivel_1"]] if x["vida_nivel_1"] else [])
        assert [(p, t) for op, p, t, _ in e if op == 0] == ([(x["ca"], 16)] if x["ca"] < 10 else []) + ([(-1, 0)] if r.grande(x) else [(1, 0)] if nome == "kobold" else [])
        assert [p for op, p, *_ in e if op == 278] == ([-1] if r.grande(x) else [])  # SRD 3.5, tamanho grande (P341)
    assert [(p, s) for op, p, _, s in efeitos(r.magia(r.da_raca("meio-ogro", RACAS["meio-ogro"]))) if op == 178] == [(6, -4), (4, -2)]


def test_numeros_e_siglas_sem_repeticao_e_corpo_existente():
    assert len({x[1] for x in r.RACAS.values()}) == len({x[0] for x in r.RACAS.values()}) == 12
    assert set(r.RACAS) == set(RACAS) == {x[0] for x in g.RACAS[6:]}


def test_nenhuma_classe_do_livro_fica_de_fora_sem_aviso():
    for x in RACAS.values():
        for c in [*x["niveis"], *x["multi"]]:
            assert c in r.CLASSES or c in r.SEM_MOTOR


def test_poder_a_vontade_tira_e_devolve():
    molde = bytearray(r.magia([r.efeito(20, res=b"SPWI206")]))
    b = r.inata(molde, "UVOINV", "SPWI206", True)
    o = struct.unpack_from("<I", b, 0x6A)[0]
    assert [e[0] for e in efeitos(b)] == [172, 171, 20]
    assert [b[o + 48 * i + 0x14:o + 48 * i + 0x1C].rstrip(b"\0") for i in range(3)] == [b"UVOINV"] * 3
    assert struct.unpack_from("<H", b, 0x1C)[0] == 4 and b[0x72 + 2] == 4


def test_roteiro_tem_um_bloco_por_pessoa():
    t = r.roteiro({})
    assert t.count("UVRSOL") == 6 and all(t.count(f'"UVOGM{n}"') == 6 for n in range(2, 6))


MOTOR = """
textos = { [1096] = 'Humano', [201096] = 'Humano(a)' }
function Infinity_FetchString(n) return textos[n] or 'T' .. n end
createCharScreen, const = {}, { STEP_DUALCLASS_CLASS = 99 }
passo, tela = 1, createCharScreen
function createCharScreen:GetCurrentStep() return passo end
e = {} function e:GetActiveEngine() return tela end
chargen = { races = {}, class = {}, alignment = {}, ability = {} }
for i = 1, 7 do chargen.races[i] = { name = i, desc = i, id = i } end
for i = 1, 21 do chargen.class[i] = { id = i } end
for i, a in ipairs({ 0x11, 0x12, 0x13, 0x21, 0x22, 0x23, 0x31, 0x32, 0x33 }) do chargen.alignment[i] = { id = a } end
function rola(...) for i, v in ipairs({ ... }) do chargen.ability[i] = { roll = v } end end
function getRaceSubraceTitle() return 'titulo' end
function zzSubrClaickable() return true end
function classOrGeneralHelp() return 'c' end
function alignmentOrGeneralHelp() return 'a' end
function abilityOrGeneralHelp() return 'n' end
function zzCreateCharInfo(t) return t end
function ids(t) local n, l = 0, {} for _ in pairs(t) do n = n + 1 end assert(n == #t, "chave a mais na lista") for i, x in ipairs(t) do l[i] = x.id end return table.concat(l, ' ') end
function escolhe(corpo) getRaceSubraceTitle(0) for i, x in ipairs(chargen.races) do if x.uv and x.uv.corpo == corpo or not x.uv and x.id == -corpo then currentChargenRace = i end end end
"""


def lua(prova):
    dados = r.lua(RACAS, CINZA)
    for i, s in enumerate(x[0] for x in r.RACAS.values()):
        dados = dados.replace(f"%uv_n{s}%", str(9000 + i)).replace(f"%uv_d{s}%", str(9100 + i))
    codigo = MOTOR + dados + (MOD / "m_uvraca.lua").read_text(encoding="utf-8") + "\nuvRacaInfo('')\n" + prova
    p = subprocess.run(["luajit", "-"], input=codigo, capture_output=True, text=True, timeout=20)
    assert p.returncode == 0, p.stderr
    return p.stdout.split("\n")[:-1]


CORPO = {x[0]: i for i, x in enumerate(g.RACAS)}


def test_lista_ganha_doze_linhas_uma_vez_so():
    assert lua("getRaceSubraceTitle(0) getRaceSubraceTitle(0) print(#chargen.races, chargen.races[8].id, chargen.races[16].uv.magia)") == ["19\t1\tUVROGM"]


def test_classes_do_ogro_e_volta_ao_humano():
    s = lua(f"escolhe({CORPO['ogro']}) classOrGeneralHelp() print(ids(chargen.class), zzSubrClaickable()) escolhe({CORPO['orc']}) classOrGeneralHelp() print(ids(chargen.class))"
            " escolhe(-1) classOrGeneralHelp() print(#chargen.class, zzSubrClaickable())")
    assert s == ["2 21\tfalse", "2 3 4 9 21", "21\ttrue"]


def test_so_o_ogro_mago_perde_tendencia():
    s = lua(f"escolhe({CORPO['ogro mago']}) alignmentOrGeneralHelp() print(ids(chargen.alignment)) escolhe({CORPO['kobold']}) alignmentOrGeneralHelp() print(#chargen.alignment)")
    assert s == ["17 18 19", "9"]


def test_atributos_somam_o_ajuste_e_param_no_limite():
    s = lua(f"escolhe({CORPO['ogro']}) rola('18/76', 15, 12, 10, 9, 3) abilityOrGeneralHelp() currentChargenClass = 2 classOrGeneralHelp() for _, a in ipairs(uvRacaAcoes()) do print(a) end")
    assert s == [f'ApplySpellRES("{x}",Myself)' for x in ("UVROGR", "UVN120", "UVN208", "UVN314", "UVN408", "UVN602")]


def test_ladrao_leva_a_tabela_dele_e_a_classe_dupla_nao_conta():
    s = lua(f"escolhe({CORPO['goblin']}) rola(10, 10, 10, 10, 10, 10) abilityOrGeneralHelp() classOrGeneralHelp() for i, c in ipairs(chargen.class) do if c.id == 4 then currentChargenClass = i end end"
            " print(table.concat(uvRacaAcoes(), ' ')) passo = 99 print(uvRacaNova(), uvRacaAcoes())")
    assert s == ['ApplySpellRES("UVRGOB",Myself) ApplySpellRES("UVN109",Myself) ApplySpellRES("UVN609",Myself) ApplySpellRES("UVTGOB",Myself)', "nil\tnil"]


def test_resumo_mostra_a_raca_verdadeira():
    s = lua(f"escolhe({CORPO['orc']}) rola(17, 10, 10, 10, 10, 10) abilityOrGeneralHelp() print(uvRacaInfo('Nome\\nHumano(a)\\nGuerreiro'))")
    assert s[:3] == ["Nome", "T9000", "Guerreiro"] and "FOR 17 -> 18 (de 6 a 18)" in s and "CAR 10 -> 8 (de 3 a 12)" in s


def test_minotauro_patrulheiro_forca_20_e_imune_a_labirinto():
    s = lua(f"escolhe({CORPO['minotauro']}) rola('18/76', 15, 18, 10, 9, 9) abilityOrGeneralHelp() classOrGeneralHelp() print(ids(chargen.class)) currentChargenClass = 1 print(table.concat(uvRacaAcoes(), ' '))")
    assert s[0] == "1 2 4 7 9 12" and all(x in s[1] for x in ("UVRMIN", "UVN120", "UVN214", "UVN320", "UVN507", "UVN607"))
    e = efeitos(r.magia(r.da_raca("minotauro", RACAS["minotauro"])))
    assert {(101, 0, 213, 0), (23, 3, 0, 0), (63, 0, 0, 0), (18, 6, 0, 0)} <= set(e)


def test_ataque_natural_saca_recolhe_e_nao_acumula():
    """cada botao gasta a si mesmo e devolve o outro; a arma FIXA o numero de ataques (modo 1), nao soma ao do guerreiro"""
    for nome, (cod, ataques, dados_, faces, *_) in r.NATURAL.items():
        x = r.do_natural(nome)
        nomes = lambda b: [b[0x9A + 48 * i + 0x14:0x9A + 48 * i + 0x1C].rstrip(b"\0").decode() for i in range(3)]  # noqa: E731
        assert [e[0] for e in efeitos(x[f"{cod}S.spl"])] == [172, 111, 171] and nomes(x[f"{cod}S.spl"]) == [cod + "S", cod + "S", cod + "R"]
        assert [e[0] for e in efeitos(x[f"{cod}R.spl"])] == [172, 112, 171] and nomes(x[f"{cod}R.spl"]) == [cod + "R", cod + "S", cod + "S"]
        i = x[f"{cod}S.itm"]
        assert struct.unpack_from("<HH", i, 0x72 + 0x16) == (faces, dados_) and struct.unpack_from("<H2xii", i, 0x72 + 56) == (1, ataques, 1) and len(i) == 0x72 + 56 + 48 * (2 if nome == "minotauro" else 1)
        assert all(struct.unpack_from("<H", x[n], 0x1C)[0] == 4 and struct.unpack_from("<I", x[n], 0x34)[0] == 1 for n in x if n.endswith("spl"))  # a regra do botao (P317)
        assert len(cod) == 6 and r.natos(nome) == sorted([cod + "S", *r.pr.ao_nascer(nome)])


def test_pixie_confunde_uma_pessoa_pelo_toque_e_dissipa_como_mago_de_oitavo():
    um = r.magia([r.efeito(128), r.efeito(58, 0, 0x20001)])
    dois = bytearray(um[:0x72] + um[0x72:0x9A] * 2 + um[0x9A:])
    struct.pack_into("<HI", dois, 0x68, 2, 0x72 + 80)
    b = r.da_pixie("UVPCON", bytes(dois))
    assert struct.unpack_from("<HI", b, 0x68) == (1, 0x9A) and b[0x72 + 0xC] == 1 and struct.unpack_from("<H", b, 0x72 + 0xE)[0] == 1 and len(b) == 0x9A + 96
    assert [e for e in efeitos(r.da_pixie("UVPDIS", um)) if e[0] == 58] == [(58, 8, 0x20002, 0)]
    assert len(r.natos("pixie")) == 4


def test_forma_gasosa_nao_cura_e_tem_texto():
    """30/12: a copia do Dragonspear devolvia 13 pontos de vida por segundo ao ogro mago de nivel 1"""
    b = r.magia([r.efeito(98, 13, 2, timing=0, dur=18), r.efeito(142, 0, 56, timing=0, dur=18), r.efeito(86, 100, 1, timing=0, dur=18)])
    d = r.da_nevoa(b)
    assert len(d) == len(b) and [e[0] for e in efeitos(d)] == [142, 142, 86]
    tp2 = (MOD / "univo_aparencia.tp2").read_text(encoding="utf-8")
    assert tp2.index("raca/spl~ ~override~") < tp2.index("WRITE_LONG 0x50 uv_gasosa") and "~" not in r.GASOSA


def test_confusao_da_pixie_guarda_o_brilho_de_quem_conjura_e_so_os_efeitos_do_primeiro_nivel():
    """a magia de outra leva ja vem com efeito de quem conjura na frente (30/12): o indice da habilidade nao e mais 0"""
    import struct

    import gerar_racas as r
    for cn in (0, 2):
        efs = [bytes([op]) + bytes(47) for op in [*[50] * cn, 1, 2, 3, 4]]
        b = bytearray(0x72 + 80)
        struct.pack_into("<IHIHH", b, 0x64, 0x72, 2, 0x72 + 80, 0, cn)
        for h, p in enumerate((cn, cn + 2)):
            struct.pack_into("<HH", b, 0x72 + 40 * h + 0x1E, 2, p)
        b = r.da_pixie("UVPCON", bytes(b) + b"".join(efs))
        ho, hn, fo, cp, n = struct.unpack_from("<IHIHH", b, 0x64)
        q, p = struct.unpack_from("<HH", b, ho + 0x1E)
        assert (hn, cp, n, q, p) == (1, 0, cn, 2, cn) and [b[fo + 48 * i] for i in range(cn + 2)] == [50] * cn + [1, 2] and len(b) == fo + 48 * (cn + 2)


def test_so_o_que_um_mod_nosso_leva_pronto_pode_ser_regravado(tmp_path):
    for q in ("univo_eet/desenhos/uvoinv.spl", "outro_mod/uvoenc.spl", "univo_eet/dificuldade/UVOSON.SPL", "univo_eet/x.itm"):
        (tmp_path / q).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / q).touch()
    assert g.da_casa(tmp_path, "spl") == {"UVOINV", "UVOSON"}


def test_a_criacao_cita_o_livro_do_poder_novo():
    fim = {n: r.descricao(n, RACAS[n]).split("Fonte: ")[1] for n in ("ogro", "orc", "minotauro")}
    assert fim == {"ogro": "The Complete Book of Humanoids.", "orc": "The Complete Book of Humanoids e Baldur's Gate 3.",
                   "minotauro": "The Complete Book of Humanoids, Player's Option: Skills & Powers e Monsters of the Multiverse."}


def test_o_2460_reconhece_o_couro_do_kobold_e_nao_o_repete():
    tph = (MOD.parent / "univo_eet/lib/racas_livro.tph").read_text(encoding="utf-8")
    para = tph.split("de = ~- Classes: ~ para = ~")[1].split("~")[0]
    assert "Couro escamoso" in para and para in r.descricao("kobold", RACAS["kobold"])


def test_raca_separada_em_tracos_vale_pela_soma():
    """P390: o 2870 deixa um feitico por traco; a ordem e o nivel de poder do 171 nao contam, e um efeito a menos conta (01/01/2027)"""
    import gerar_racas as r
    a, b = r.efeito(18, 4), r.efeito(171, res=b"UVVELHO")
    c = bytearray(r.efeito(171, res=b"UVNOVO"))
    c[3] ^= 1
    inteira = r.soma([r.magia([a, b])], {"uvvelho": "uvnovo"})
    assert r.soma([r.magia([bytes(c)]), r.magia([a])]) == inteira
    assert r.soma([r.magia([bytes(c)])]) != inteira and r.soma([r.magia([a, a, bytes(c)])]) != inteira
