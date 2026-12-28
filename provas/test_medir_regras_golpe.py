"""medir_regras_golpe: a conta de cada regra com registro e save inventados, sem abrir o jogo. Por regra: um caso igual, um diferente e um vazio."""
import re

import medir_regras_golpe as m
import regras_na_final as rf

QUEM = {"Fulana": "ladrao", "Beltrano": "guerreiro", "Ciclano": "guerreiro 2", "Dynaheir": "maga"}
CAB = "INFO: LUA: UVREF "
VEL = {m.ADAGA: 2, m.LENTA: 10}
SAVE = {"antes_soco": 6, "soco": 1, "adaga": 0}
def soco(dano, fim="Inconsciente", pericia=0):  # noqa: E302
    return f"Beltrano: Roll:2  +DamageMod:0  +Hand bonus:0 (+Proficiency {pericia}+Melee bonus 0+Fist bonus 0) +Strength:7 // ^0xff7e93beOgro^-: ^0xffbed7d7Beltrano causou {dano} de dano em Ogro^- // ^0xff7e93beOgro^-: ^0xffbed7d7{fim}^-"


REGRAS = ("pelas costas", "alvo dormindo", "atacar por tras", "atacante cego", "punho", "magia de toque", "velocidade")


def golpe(nome, dado, dano=None, cima="", parte="Weapon Bonus 0"):
    """a conta de um golpe como o motor escreve com Extra Feedback; dano = (dado do dano, Forca, dano que saiu) quando acerta; cima = partes de cima a mais"""
    x = f"^0xff000000{nome}^-: ^0xffbed7d7Roll:{dado} +Luck:0 +SpecialAC:0  +Right:1 (+{parte}+Proficiency 1+STR 0+STREX 0) +Invisible:0  +Invisible Target:0  +Range:0{cima}^-"
    return x + (f" // {nome}: Roll:{dano[0]}  +DamageMod:0  +Hand bonus:0 (+Proficiency 0) +Strength:{dano[1]} // ^0xffOgro^-: {nome} causou {dano[2]} de dano em Ogro" if dano else "")


def so_dano(nome, dado=3, saiu=3):
    """acerto sem jogada: so a conta do dano"""
    return f"{nome}: Roll:{dado}  +DamageMod:0  +Hand bonus:0 (+Proficiency 0) +Strength:0 // Ogro: {nome} causou {saiu} de dano em Ogro"


def etapa(nome, *gs):
    return f"{CAB}ETAPA {nome}\n" + "".join(f"{CAB}REG {g}\n" for g in gs)


def iniciativa(adaga=800, espada=3000, voltas=4):
    t = etapa("iniciativa")
    for k in range(voltas):
        o = 100000 + 20000 * k
        t += f"{CAB}ORDEM {o}\n"
        for ms, quem in sorted(((adaga, "Beltrano"), (espada, "Ciclano"), (adaga + 6000, "Beltrano"), (espada + 6000, "Ciclano"))):
            t += f"{CAB}HORA {o + ms}\n{CAB}REG {golpe(quem, 12)}\n"
    return t


def partes(**troca):
    """{etapa: texto} da partida em que tudo sai como o livro; troca muda uma etapa ("" apaga)"""
    base = {
        "frente": etapa("frente", golpe("Fulana", 10, (3, 2, 5)), golpe("Beltrano", 10, (4, 0, 4)), golpe("Ciclano", 11, (4, 0, 4))),
        "costas": etapa("costas", golpe("Fulana", 9, (2, 2, 4), " +Rear:2"), golpe("Beltrano", 9, cima=" +Rear:2"), golpe("Ciclano", 9, cima=" +Rear:2")),
        "furtivo": etapa("furtivo", golpe("Fulana", 15, (4, 2, 10)), golpe("Fulana", 14, (5, 2, 12))),  # 2x(4) + 2 e 2x(5) + 2
        "cego": etapa("cego", golpe("Beltrano", 8), golpe("Ciclano", 8)),
        "iniciativa": iniciativa(),
        "toque_aberto": etapa("toque_aberto", golpe("Dynaheir", 12, (5, 0, 6)), golpe("Dynaheir", 7, (2, 0, 3))),
        "blindado": etapa("blindado", golpe("Beltrano", 5), golpe("Ciclano", 6), golpe("Beltrano", 20, (3, 0, 3))),
        "toque_blindado": etapa("toque_blindado", golpe("Dynaheir", 5), golpe("Dynaheir", 9), golpe("Dynaheir", 20, (4, 0, 5))),
        "dormindo": etapa("dormindo", so_dano("Beltrano"), so_dano("Ciclano"), so_dano("Beltrano")),
        "soco": etapa("soco", soco(12), soco(9)),
        "adaga": etapa("adaga", golpe("Beltrano", 12, (4, 0, 4))),
    }
    return "".join({**base, **troca}.values())


def linhas(log=None, s=SAVE, vel=VEL):
    out = m.comparar(partes() if log is None else log, QUEM, s, vel)
    return {next(r for r in REGRAS if x[0].startswith(r)): x for x in out}


def test_tudo_como_o_livro():
    x = linhas()
    assert len(x) == 7 and all(z[2] is not None and z[3] for z in x.values()), [z for z in x.values() if not z[3]]


def test_pelas_costas():
    assert linhas()["pelas costas"][2].startswith("Forca fora do multiplicador em 2 de 2")
    x = linhas(partes(furtivo=etapa("furtivo", golpe("Fulana", 15, (4, 2, 12)))))["pelas costas"]  # 2x(4+2): a Forca multiplicada
    assert x[3] is False and "multiplicada em 1" in x[2]
    assert linhas(partes(furtivo=""))["pelas costas"][2] is None
    assert linhas(partes(frente=etapa("frente", golpe("Fulana", 10, (3, 2, 5)), golpe("Fulana", 10, (3, 2, 7)))))["pelas costas"][2] is None  # resto que varia: sem controle


def test_dormindo():
    dorme = lambda diretos, com_dado: linhas(partes(dormindo=etapa("dormindo", *[so_dano("Beltrano")] * diretos, *[golpe("Ciclano", 4)] * com_dado)))["alvo dormindo"]  # noqa: E731
    assert dorme(5, 1)[3]  # um golpe ja vinha quando o sono pegou
    assert dorme(3, 3)[2] and not dorme(3, 3)[3]  # metade com dado: nao e sempre
    assert dorme(1, 1)[2] is None and linhas(partes(dormindo=""))["alvo dormindo"][2] is None
    assert linhas(partes(blindado=etapa("blindado", golpe("Beltrano", 20, (3, 0, 3)))))["alvo dormindo"][2] is None  # o controle acordado nao errou nunca: nada se prova


def test_por_tras():
    assert linhas()["atacar por tras"][2] == {"guerreiro": 2, "guerreiro 2": 2, "ladrao": 2}
    x = linhas(partes(costas=etapa("costas", golpe("Beltrano", 9), golpe("Ciclano", 9))))["atacar por tras"]
    assert x[2:] == ({"guerreiro": 0, "guerreiro 2": 0}, False)
    assert linhas(partes(costas=""))["atacar por tras"][2] is None


def test_cego_o_registro_nao_pode_descontar_outra_vez():
    assert list(linhas()["atacante cego"][2:]) == [{"guerreiro": 0, "guerreiro 2": 0}, True]
    outra = etapa("cego", *(golpe(q, 8).replace("Invisible Target:0", "Invisible Target:-4") for q in ("Beltrano", "Ciclano")))
    assert not linhas(partes(cego=outra))["atacante cego"][3]
    assert linhas(partes(cego=""))["atacante cego"][2] is None


def test_punho():
    assert linhas()["punho"][2].startswith("derrubou 2 vez(es) sem matar, com 21")
    x = linhas(partes(soco=etapa("soco", soco(12), soco(9, "Morreu"))), s={**SAVE, "soco": 0})["punho"]
    assert x[3] is False and x[2].startswith("o punho matou")
    x = linhas(partes(soco=etapa("soco", soco(12), soco(9), soco(15, "Morreu", pericia=3))), s={**SAVE, "soco": 0})["punho"]
    assert x[3] is True and "com 21 de dano" in x[2]  # a adaga da outra mao matou, nao o punho
    assert linhas(partes(soco=etapa("soco", soco(3, ""))))["punho"][2] is None
    assert linhas(partes(soco=""))["punho"][2] is None and linhas(s={})["punho"][2] is None
    assert linhas(s={**SAVE, "adaga": 1})["punho"][2] is None  # a adaga nao matou: o ogro ainda nao podia morrer


def test_toque():
    x = linhas(partes(toque_blindado=etapa("toque_blindado", so_dano("Dynaheir"), so_dano("Dynaheir"))))["magia de toque"]
    assert x[3] is False and "2 sem jogada" in x[2]
    assert linhas(partes(toque_aberto="", toque_blindado=""))["magia de toque"][2] is None


def test_iniciativa():
    x = linhas()["velocidade"]
    assert x[0] == "velocidade 2 contra 10: quem golpeia antes na rodada" and "0.8 s" in x[2] and "rodada de 6.0 s" in x[2]
    assert linhas(partes(iniciativa=iniciativa(adaga=3000, espada=800)))["velocidade"][3] is False
    assert linhas(partes(iniciativa=""))["velocidade"][2] is None and linhas(vel={})["velocidade"][2] is None


def test_o_juiz_le_as_linhas(monkeypatch):
    """o regras_na_final.py julga esta medida com MINIMO['golpe'] = 7: igual passa, diferente reprova (1), vazio e falta (2)"""
    monkeypatch.setitem(rf.MINIMO, "golpe", 7)
    saida = lambda log=None, s=SAVE: "\n".join(m.linha(*z) for z in m.comparar(partes() if log is None else log, QUEM, s, VEL))  # noqa: E731
    assert rf.julgar(saida(), "golpe")[0] == 0
    assert rf.julgar(saida(partes(soco=etapa("soco", soco(12), soco(9, "Morreu"))), {**SAVE, "soco": 0}), "golpe")[0] == 1
    assert rf.julgar(saida(""), "golpe")[0] == 2 and rf.julgar("", "golpe")[0] == 2


def test_leitura_vazia_e_sem_prova(tmp_path):
    (tmp_path / "partida").mkdir()
    assert m.main([str(tmp_path), str(tmp_path), "--so-comparar"]) == 2
    (tmp_path / "partida/jogo.log").write_text("so o comeco\n")
    assert m.main([str(tmp_path), str(tmp_path), "--so-comparar"]) == 2


def test_lua_e_passos():
    x, s = m.lua(), " ".join(m.passos())
    assert x.index("uvTickOuve = uvTick") < x.index("uvTickHora = uvTick") < x.index("uvTickVira = uvTick")
    assert all(f"foto:{e} " in s for e in m.ETAPAS) and [z.split(",")[0] for z in m.passos() if z.startswith("saves:")] == [f"saves:{n}" for n in m.PARADAS]
    fases = [int(z) for z in re.findall(r"UVREF\.fase\.(\d+)", s)]
    assert fases == sorted(fases) and fases[-1] == len(m.fases())
    assert x.count("ETAPA furtivo") == m.VEZES_COSTAS and x.count("ORDEM") == m.RODADAS and all(len(n) <= 8 for n in m.magias())
    assert x.index("UVRACORD") < x.index("ETAPA soco") and x.index("UVRMORRE") < x.index("UVRVIDA6") < x.index("ETAPA soco")


def test_soco_sem_a_armadura_e_adaga_com_quem_a_empunha():
    """28/12: a armadura da etapa blindado ficou no ogro e nenhum soco acertou; o guerreiro nao empunhou a adaga de novo; e a janela fechava antes do 1o golpe"""
    x = m.lua()
    assert x.index("UVRBLIND") < x.index("UVRNU") < x.index("ETAPA soco")
    assert f'ActionOverride("{m.LADRAO}",Attack(' in next(y for _, y in m.fases() if "ETAPA adaga" in y)
    assert all(ms >= 12000 for ms, y in m.fases() if "ETAPA iniciativa" in y or "ETAPA toque" in y)
