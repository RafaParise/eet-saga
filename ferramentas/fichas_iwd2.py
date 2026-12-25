#!/usr/bin/env python3
"""As linhas de ficha do Icewind Dale 2 (bonus, dano, magias do item) em portugues por REGRA, com os termos do proprio jogo.
O modelo local erra nelas ("May not turn undead" virou "Pode nao se transformar em morto-vivo"), e ficha errada engana o jogador.

regra(linha) devolve a linha em portugues ou None (ai vale a traducao a mao ou a do modelo). Usado pelo traduzir_local.py.
"""
import re

ATRIB = {"strength": "Força", "dexterity": "Destreza", "constitution": "Constituição", "intelligence": "Inteligência", "wisdom": "Sabedoria", "charisma": "Carisma"}
ARMA = {"dagger": "Adaga", "dart": "Dardo", "crossbow": "Besta", "axe": "Machado", "large swords": "Espadas Grandes", "bow": "Arco", "longbow": "Arco Longo",
        "shortbow": "Arco Curto", "sling": "Funda", "mace": "Maça", "short sword": "Espada Curta", "long sword": "Espada Longa", "war hammer": "Martelo de Guerra",
        "scimitar/wakizashi/ninjato": "Cimitarra/Wakizashi/Ninjato", "flail/morning star": "Mangual/Maça-Estrela", "quarterstaff": "Cajado", "spear": "Lança",
        "halberd": "Alabarda", "club": "Clava", "two-handed sword": "Montante", "bastard sword": "Espada Bastarda"}
DANO = {"slashing": "Corte", "piercing": "Perfuração", "crushing": "Esmagamento", "missile": "Projétil", "magic": "Magia", "cold": "Frio", "electrical": "Eletricidade",
        "none": "Nenhum", "piercing/slashing": "Perfuração/Corte", "missile (piercing)": "Projétil (Perfuração)"}
DE = {"fire": "de fogo", "cold": "de frio", "acid": "de ácido", "electrical": "elétrico", "electric": "elétrico", "slashing": "de corte", "piercing": "de perfuração",
      "crushing": "de esmagamento", "poison": "de veneno"}
MAGIA = {"bless": "Abençoar", "barkskin": "Pele de Casca de Árvore", "cure critical wounds": "Curar Ferimentos Críticos", "cure light wounds": "Curar Ferimentos Leves",
         "remove fear": "Remover o Medo", "exaltation": "Exaltação", "prayer": "Prece", "chant": "Louvação", "blur": "Embaçar", "melf's acid arrow": "Flecha Ácida de Melf",
         "otiluke's resilient sphere": "Esfera Resistente de Otiluke", "stoneskin": "Pele de Pedra", "sanctuary": "Santuário", "fireball": "Bola de Fogo",
         "beast claw": "Garra da Besta", "gedlee's electric loop": "Laço Elétrico de Gedlee", "blink": "Piscar", "bull's strength": "Força do Touro",
         "magic missile": "Projétil Mágico", "ice dagger": "Adaga de Gelo", "death ward": "Proteção contra Morte", "inflict moderate wounds": "Causar Ferimentos Moderados",
         "inflict critical wounds": "Causar Ferimentos Críticos", "see invisibility": "Ver Invisibilidade", "protection from petrification": "Proteção contra Petrificação",
         "draw upon holy might": "Poder Sagrado", "protection from evil": "Proteção contra o Mal", "charm person": "Encantar Pessoa", "sleep": "Dormir",
         "mage armor": "Armadura do Mago", "bane": "Perdição", "shield": "Escudo", "flesh to stone": "Carne para Pedra", "holy smite": "Golpe Sagrado",
         "minor mirror image": "Imagem de Espelho Menor", "web": "Teia", "entangle": "Emaranhar", "goodberry": "Frutas Boas", "dispel magic": "Dissipar Magia",
         "shocking grasp": "Aperto Chocante", "lightning bolt": "Raio", "remove curse": "Remover Maldição", "contagion": "Contágio", "shadow conjuration": "Conjuração das Sombras",
         "invisibility": "Invisibilidade", "protection from normal missiles": "Proteção contra Projéteis Normais", "icelance": "Lança de Gelo", "horror": "Horror",
         "ghoul touch": "Toque do Carniçal", "skull trap": "Armadilha da Caveira", "glyph of warding": "Glifo de Proteção", "grease": "Graxa",
         "circle of death": "Círculo da Morte", "confusion": "Confusão", "emotion: fear": "Emoção: Medo", "charm person or animal": "Encantar Pessoa ou Animal",
         "agannazar's scorcher": "Incinerador de Agannazar", "poison": "Veneno", "doom": "Perdição", "hold person": "Imobilizar Pessoa", "nondetection": "Não Detecção",
         "blood rage": "Fúria de Sangue"}
DOM = {"lay on hands": "Curar pelas Mãos", "ilmater's endurance": "Resistência de Ilmater", "moon motes": "Centelhas Lunares", "moonblade": "Lâmina da Lua",
       "wall of moonlight": "Muralha de Luar", "secret word": "Palavra Secreta", "cloak of fear": "Capa de Medo", "domination": "Dominação", "cure disease": "Curar Doença",
       "apparel with shadows": "Vestir-se de Sombras", "favor of ilmater": "Favor de Ilmater", "champion's strength": "Força do Campeão", "entropy shield": "Escudo de Entropia",
       "divine bond": "Vínculo Divino", "aura of good": "Aura do Bem", "aura of courage": "Aura de Coragem", "aura of resolve": "Aura de Determinação"}
TENDENCIA = {f"{a} {b}": f"{y} e {x}" for a, x in (("lawful", "Ordeiro"), ("chaotic", "Caótico"), ("neutral", "Neutro")) for b, y in (("good", "Bom"), ("neutral", "Neutro"), ("evil", "Mau"))}
TENDENCIA["true neutral"] = "Neutro Legítimo"
SALVA = {"fortitude": "Fortitude", "will": "Vontade", "reflex": "Reflexos"}
POVO = {"skeletal undead": "mortos-vivos esqueléticos", "spectral undead": "mortos-vivos espectrais", "undead": "mortos-vivos", "goblins": "goblins", "giants": "gigantes",
        "trolls": "trolls", "humans": "humanos", "good creatures": "criaturas boas", "evil creatures": "criaturas malignas", "chaotic creatures": "criaturas caóticas",
        "lawful creatures": "criaturas ordeiras", "missile weapons": "projéteis", "crushing": "esmagamento", "slashing": "corte"}
VEZES = {"once": "uma vez", "twice": "duas vezes", "thrice": "três vezes", "1": "1 vez", "2": "2 vezes", "3": "3 vezes", "4": "4 vezes"}
# rotulo da linha: o que vem antes dos dois-pontos
ROTULO = {"thac0": "PACA0", "thaco": "PACA0", "damage": "Dano", "damage type": "Tipo de Dano", "armor class": "Classe de Armadura", "armor class bonus": "Bônus de Classe de Armadura",
          "armor bonus": "Bônus de Armadura", "weight": "Peso", "speed factor": "Fator de Velocidade", "proficiency type": "Tipo de Proficiência", "type": "Tipo",
          "special": "Especial", "spell power": "Poder Mágico", "spellward": "Proteção Mágica", "saving throw bonus": "Bônus de Jogada de Salvamento",
          "saving throws": "Jogadas de Salvamento", "saving throw": "Jogada de Salvamento", "open locks": "Abrir Trancas", "find traps": "Achar Armadilhas",
          "deflection bonus": "Bônus de Deflexão", "regeneration": "Regeneração", "lore": "Conhecimento", "luck": "Sorte", "pick pocket skill": "Bater Carteiras",
          "move silently skill": "Mover-se em Silêncio", "move silently": "Mover-se em Silêncio", "hide skill": "Esconder-se nas Sombras", "resistance": "Resistência",
          "magic resistance": "Resistência à Magia", "spell resistance": "Resistência à Magia", "cold resistance": "Resistência ao Frio", "fire resistance": "Resistência ao Fogo",
          "slashing resistance": "Resistência a Corte", "crushing resistance": "Resistência a Esmagamento", "piercing resistance": "Resistência a Perfuração",
          "missile resistance": "Resistência a Projéteis", "poison resistance": "Resistência a Veneno", "damage reduction": "Redução de Dano", "hit point bonus": "Bônus de Pontos de Vida",
          "disruption": "Ruptura", "venom": "Peçonha", "returning": "Retorno", "keen": "Afiada", "stunning": "Atordoamento", "crushing": "Esmagamento", "wounding": "Ferimento",
          "shock": "Choque", "speed": "Velocidade", "flame": "Chama", "frost": "Gelo", "frost burst": "Explosão de Gelo", "corrosive burst": "Explosão Corrosiva",
          "corrosion": "Corrosão", "corrosive": "Corrosão", "silenced": "Silenciosa", "vampiric": "Vampírica", "defending": "Defensora", "shadowed": "Sombria",
          "spell process": "Efeito Mágico", "barbed": "Farpada", "infrequent spell": "Magia Ocasional", "holy": "Sagrada", "sacred": "Sacra", "evil": "Maligna",
          "flaming burst": "Explosão Flamejante", "shocking burst": "Explosão Elétrica", "bane": "Algoz", "invigoration": "Vigor", "brilliant energy": "Energia Brilhante",
          "slashing": "Corte", "piercing": "Perfuração", "energy drain": "Dreno de Energia", "dispelling": "Dissipação", "lawful": "Ordeira", "chaotic": "Caótica",
          "impact": "Impacto", "penetration": "Penetração", "strike terror": "Terror", "wail": "Lamento", "penalty": "Penalidade", "cursed": "Amaldiçoado", "willpower": "Força de Vontade",
          "doom-edged": "Gume da Perdição", "retribution": "Represália", "constant effect": "Efeito Constante", "lolth's curse": "Maldição de Lolth", "lolth's blessing": "Bênção de Lolth",
          "berserk": "Fúria", "range": "Alcance", "duration": "Duração", "area of effect": "Área de Efeito", "casting time": "Tempo de Lançamento", "requires": "Requer",
          "level": "Nível", "note": "Nota", "components": "Componentes", "melee": "Corpo a corpo", "thrown": "Arremesso", "equipped abilities": "Habilidades Equipadas",
          "combat abilities": "Habilidades de Combate", "charge abilities": "Habilidades de Carga", "max dex bonus": "Bônus Máximo de Destreza",
          "armor check penalty": "Penalidade de Armadura", "arcane spell failure": "Falha de Magia Arcana", "lightweight": "Leve", "light weight": "Leve",
          "lightning": "Relâmpago", **{a: b for a, b in ATRIB.items()}}


def _magia(n):
    n = n.strip(" ,.").lower()
    return MAGIA.get(n)


def _dom(n):
    return DOM.get(n.strip().lower()) or _magia(n)


def _vezes(n):
    return f"{VEZES[n.lower()]} por dia"


def _salva(m):
    return SALVA[m.lower()]


def corpo(b, rot=""):
    """o que vem depois do rotulo; None se sobrar algo sem regra"""
    s = re.sub(r"\s+", " ", b.strip())
    ponto = "." if s.endswith(".") else ""
    s = s.rstrip(".").strip()
    if not s:
        return ""
    baixo = s.lower()
    if rot == "damage type" and baixo in DANO:
        return DANO[baixo]
    m = rot == "damage type" and re.fullmatch(r"(\w+) \((melee|thrown)\)", baixo)
    if m and m[1] in DANO:
        return DANO[m[1]] + (" (corpo a corpo)" if m[2] == "melee" else " (arremesso)")
    if rot == "proficiency type" and baixo in ARMA:
        return ARMA[baixo]
    if rot == "type":
        return {"1-handed": "Uma mão", "one-handed": "Uma mão", "2-handed": "Duas mãos", "two-handed": "Duas mãos"}.get(baixo)
    if baixo in ("none",):
        return "Nenhuma" if rot == "saving throw" else "Nenhum"
    # magia lancada pelo item
    m = re.fullmatch(r"(?:Can cast|Casts)(?: the Wizard| the| wizard)?(?: spell)?[,:]? *(.+?)[, ]*(?:(\d|once|twice|thrice)(?:/| per )day|(once)|(No Limit per Day))?", s, re.I)
    if m and _magia(m[1]):
        return f"lança {_magia(m[1])}" + (f" {_vezes(m[2])}" if m[2] else " uma vez" if m[3] else ", sem limite por dia" if m[4] else "") + ponto
    m = re.fullmatch(r"May (?:cast|use) (?:the )?(.+?)(?: ability)? once per day(?:\. Gains one use at level 1 and an additional use every (\d+) levels thereafter)?", s, re.I)
    if m and _dom(m[1]):
        return f"Pode usar {_dom(m[1])} uma vez por dia" + (f". Ganha um uso no nível 1 e mais um a cada {m[2]} níveis" if m[2] else "") + ponto
    m = re.fullmatch(r"(\d+)(?:st|nd|rd|th) level: (.+)", s, re.I)
    if m and (x := corpo(m[2])):
        return f"Nível {m[1]}: {x[:1].lower() + x[1:]}" + ponto
    m = re.fullmatch(r"Gains (.+?) passive ability", s, re.I)
    if m and _dom(m[1]):
        return f"Ganha a habilidade passiva {_dom(m[1])}" + ponto
    m = re.fullmatch(r"Alignment restricted to (.+)", s, re.I)
    if m:
        t = [TENDENCIA.get(x.strip().lower()) for x in re.split(r",? and |, ", m[1])]
        if all(t):
            return "Tendência restrita a " + (", ".join(t[:-1]) + " e " if len(t) > 1 else "") + t[-1] + ponto
    m = re.fullmatch(r"Immun(?:e|ity) to (?:the )?(?:effects of |spells? )?(.+?)(?: spells?)?", s, re.I)
    if m:
        p = [_magia(x) for x in re.split(r" and ", m[1])]
        if all(p):
            return "imunidade a " + " e ".join(p) + ponto
        if m[1].lower() == "silence":
            return "imunidade a magias de silêncio" + ponto
    m = re.fullmatch(r"(\d+)% chance of casting (?:the spell )?(.+?) on target(?: per hit)?", s, re.I)
    if m and _magia(m[2]):
        return f"{m[1]}% de chance de lançar {_magia(m[2])} no alvo" + (" a cada acerto" if "per hit" in baixo else "") + ponto
    m = re.fullmatch(r"(\d+)% chance target is affected by (?:the )?spell (.+)", s, re.I)
    if m and _magia(m[2]):
        return f"{m[1]}% de chance de o alvo sofrer {_magia(m[2])}" + ponto
    for a, f in REGRAS:
        s = re.sub(a, f, s, flags=re.I)
    if re.search(r"[A-Za-z]{2}", RESTO.sub(" ", s)):
        return None
    return s + ponto


def _contra(m):
    return " contra " + POVO[m[1].lower()]


REGRAS = [
    # jogadas de salvamento entre parenteses ou depois de virgula
    (r"[ ,]*\(?(Fortitude|Will|Reflex) save for 1/2 damage\)?", lambda m: f" (Jogada de Salvamento de {_salva(m[1])} para 1/2 do dano)"),
    (r"[ ,]*\((Fortitude|Will|Reflex) save (?:to resist|negates)\)", lambda m: f" (Jogada de Salvamento de {_salva(m[1])} para resistir)"),
    (r"[ ,]*\(?(Fortitude|Will|Reflex)(?: save)? for none\)?", lambda m: f" (Jogada de Salvamento de {_salva(m[1])} para evitar)"),
    (r"[ ,]*\((Fortitude) negates\)", " (Jogada de Salvamento de Fortitude para evitar)"),
    (r"[ ,]*\((Fortitude|Will|Reflex) save\)", lambda m: f" (Jogada de Salvamento de {_salva(m[1])})"),
    (r" ?\(save vs Will\)", " (Jogada de Salvamento de Vontade)"),
    (r"\(Fortitude -2 to save\)", "(Jogada de Salvamento de Fortitude com -2)"),
    (r"\(Save vs\. Spell for half\)", "(Jogada de Salvamento contra Magia para metade)"),
    (r"All undead and outsiders hit by weapon must make a Fortitude(?: save)? or be destroyed", "todo morto-vivo ou extraplanar atingido precisa passar numa Jogada de Salvamento de Fortitude ou é destruído"),
    (r"(\d+)% chance of disruption\. ", r"\1% de chance. "),
    (r"(\d+)% chance all undead and outsiders hit by weapon must make a Fortitude save or be destroyed", r"\1% de chance de todo morto-vivo ou extraplanar atingido precisar passar numa Jogada de Salvamento de Fortitude ou ser destruído"),
    (r"(\d+)% chance of \+(\d+) points of poison damage every second for (\d+) seconds", r"\1% de chance de +\2 pontos de dano de veneno por segundo durante \3 segundos"),
    (r"\+(\d+) points of poison damage every second for (\d+) seconds", r"+\1 pontos de dano de veneno por segundo durante \2 segundos"),
    (r"Inflicts (\d+) additional points? of dama?ge per round for (\d+) rounds", lambda m: f"causa {m[1]} ponto{'s' if m[1] != '1' else ''} a mais de dano por rodada durante {m[2]} rodadas"),
    (r"Causes (\d+) hit points of damage per round for (\d+) rounds\. Multiple wounds are cumulative\.", r"causa \1 pontos de dano por rodada durante \2 rodadas. Os ferimentos se acumulam."),
    (r"(?:(\d+)% chance (?:for|of) )?(\d+d\d+) hit points drained from target and (temporarily )?added to wielder",
     lambda m: (f"{m[1]}% de chance de " if m[1] else "") + f"{m[2]} pontos de vida drenados do alvo e somados{' por um tempo' if m[3] else ''} aos de quem a empunha"),
    (r"(\d+)% chance (\d+d\d+) hit points drained from target and temporarily added to wielder", r"\1% de chance de \2 pontos de vida drenados do alvo e somados por um tempo aos de quem a empunha"),
    (r"Fortitude save or target is stunned for 1/2 combat round", "o alvo fica atordoado por 1/2 rodada de combate, salvo se passar na Jogada de Salvamento de Fortitude"),
    (r"(\d+)% chance target is stunned for 1/2 (?:combat )?round", r"\1% de chance de o alvo ficar atordoado por 1/2 rodada de combate"),
    (r"target is Stunned for (\d+) combat rounds?", r"o alvo fica atordoado por \1 rodadas de combate"),
    (r"Increase[sd]? chance of scoring a critical hit(?: on target)?", "aumenta a chance de acerto crítico"),
    (r"(?:Arrow )?returns to (?:user|wielder)(?:'s hand)?(?: once thrown| after being thrown)?", "volta para quem a lançou"),
    (r"(?:One extra|1 additional|1 extra) attack per (?:combat )?round", "1 ataque a mais por rodada"),
    (r"(\d+) attacks per combat round", r"\1 ataques por rodada"),
    (r"All attacks ignore targets? (?:shield and armor|armor and shield) bonuses", "os ataques ignoram os bônus de armadura e escudo do alvo"),
    (r"User under the effects of the spell Death Ward while equipped", "quem usa fica sob o efeito de Proteção contra Morte"),
    (r"Non-detection while equipped", "Não Detecção enquanto equipado"),
    (r"(?:Wearer heals|User Regenerates|Regain) 1 hit point eve(?:r|ry) (\d+) (?:combat )?rounds", r"recupera 1 ponto de vida a cada \1 rodadas"),
    (r"1 hit point every (\d+) rounds while equipped", r"1 ponto de vida a cada \1 rodadas enquanto equipado"),
    (r"(\d+)% chance to Web target", r"\1% de chance de prender o alvo numa Teia"),
    (r"(\d+)% chance to Blind target", r"\1% de chance de cegar o alvo"),
    (r"(\d+)% chance to deafen struck target", r"\1% de chance de ensurdecer o alvo"),
    (r"(\d+)% chance of Silencing target", r"\1% de chance de silenciar o alvo"),
    (r"(\d+)% chance of blindness on wielder", r"\1% de chance de cegar quem a empunha"),
    (r"(\d+)% chance target succumbs to Fear", r"\1% de chance de o alvo ser tomado pelo medo"),
    (r"(\d+)% chance target is Slowed", r"\1% de chance de o alvo ficar lento"),
    (r"(\d+)% chance target becomes Confused", r"\1% de chance de o alvo ficar confuso"),
    (r"(\d+)% chance target flees in fear", r"\1% de chance de o alvo fugir de medo"),
    (r"(\d+)% chance target takes \+?(\d+d\d+) Crushing damage to the head", r"\1% de chance de +\2 de dano de esmagamento na cabeça do alvo"),
    (r"(\d+)% chance each hit does \+?(\S+) fire damage and", r"\1% de chance de cada acerto causar +\2 de dano de fogo e"),
    (r"(?:(\d+)% chance )?Dispel Magic on target", lambda m: (f"{m[1]}% de chance de " if m[1] else "") + "Dissipar Magia no alvo"),
    (r"Attempts to place target under the effects of a charm spell \(Will save negates\)", "tenta encantar o alvo"),
    (r"This item requires a Remove Curse spell to be unequipped|Can only be (?:removed|unequipped) (?:by|with) a '?Remove Curse'? spell|Once equipped can only be removed by a Remove Curse spell|Once donned, this armor cannot be removed without a Remove Curse spell",
     "só sai com a magia Remover Maldição"),
    (r"During battle, user may become berserk", "em combate, quem a usa pode entrar em fúria"),
    (r"Inflicts electrical damage to all objects in path of electrical bolt", "causa dano elétrico a tudo no caminho do raio"),
    (r"Double damage to undead", "dano dobrado contra mortos-vivos"),
    (r"Armor weighs half as much as ordinary chainmail", "pesa a metade de uma cota de malha comum"),
    (r"Armor is half normal weight of half-plate mail", "pesa a metade de uma meia-armadura comum"),
    (r"(\d+)% chance attacker suffers (\d+d\d+) cold damage per successful hit on wearer of Glacial Resilience \(melee only\)", r"\1% de chance de o atacante sofrer \2 de dano de frio a cada acerto em quem a veste (só corpo a corpo)"),
    (r"(\d+)% chance attacker will succumb to the effects of the spell Poison \(Melee Only\)", r"\1% de chance de o atacante sofrer Veneno (só corpo a corpo)"),
    (r"for a single opponent|to a single opponent", "em um só oponente"),
    (r"(\d+)% chance for each of the two heads", r"\1% de chance para cada uma das duas cabeças"),
    # bonus de ataque e dano contra um povo
    (r"\+(\d+) Attack Bonus(?: vs ([\w ]+?))? and (?:an additional )?\+?(\S+)(?: damage(?: bonus)?)? vs ([\w ]+)", lambda m: f"+{m[1]} de ataque e +{m[3]} de dano contra {POVO[m[4].lower()]}"),
    (r"-(\d+) to Attack Bonus / -(\d+) to damage, -(\d+) to max hit points", r"-\1 no ataque, -\2 no dano e -\3 nos pontos de vida máximos"),
    (r" damage (?:to|against) ((?:good|evil|chaotic|lawful) creatures)", lambda m: " de dano contra " + POVO[m[1].lower()]),
    (r" against (evil creatures)", _contra),
    (r"(\d+)% chance of (\+\S+)", r"\1% de chance de \2"),
    (r"(\d+)% chance (\+\S+)", r"\1% de chance de \2"),
    (r"(\d+)% chance\b", r"\1% de chance"),
    (r"(\S*\d) (?:additional |extra )?(fire|cold|acid|electrical|electric|slashing|piercing|crushing|poison) damage", lambda m: f"{m[1]} de dano {DE[m[2].lower()]}"),
    (r"^(\d+d\d+) fire\b", r"\1 de fogo"),
    (r"\(\+(\S+) fire\)", r"(+\1 de fogo)"),
    (r" (?:an extra )?([+-]\d+) vs\. (missile weapons|Spectral Undead|Goblins|Good Creatures|Slashing|Crushing)", lambda m: f" {m[1]} contra {POVO[m[2].lower()]}"),
    (r"(\d) vs\. (Slashing|Crushing|Goblins|missile weapons)", lambda m: f"{m[1]} contra {POVO[m[2].lower()]}"),
    (r"\+(\d+) to all (?:saving throws|saves)", r"+\1 em todas as Jogadas de Salvamento"),
    (r"\+(\d+) to (Reflex|Fortitude|Will) saves", lambda m: f"+{m[1]} em {_salva(m[2])}"),
    (r"([+-]\d+) to (Hide|Move Silently) skill", lambda m: f"{m[1]} em {'Esconder-se nas Sombras' if m[2].lower() == 'hide' else 'Mover-se em Silêncio'}"),
    (r"\+(\d+) (?:to maximum|to max|max) hit points(?: when equipped)?", r"+\1 pontos de vida máximos"),
    (r"\+(\d+) hit points", r"+\1 pontos de vida"),
    (r"([+-]\d+) (Magic|Cold|Acid|Electrical|Fire) Resistance", lambda m: f"{m[1]} de Resistência {dict(magic='à Magia', cold='ao Frio', acid='a Ácido', electrical='a Eletricidade', fire='ao Fogo')[m[2].lower()]}"),
    (r"\+(\d+) Deflection Bonus", r"+\1 de bônus de deflexão"),
    (r"([+-]\d+) bonus", r"\1 de bônus"),
    (r"([+-]\d+) penalty", r"\1 de penalidade"),
    (r"(\d+) Strength", r"\1 de Força"),
    (r"\(max\. (\d+)\)", r"(máx. \1)"),
    (r" \(by random\)", " (por sorteio)"),
    (r"\bor \+", "ou +"),
    (r"\(Missile\)", "(projétil)"),
    (r"\(Melee\)", "(corpo a corpo)"),
    (r"\(piercing\)", "(perfuração)"),
    (r"(\d+) lb\b\.?", r"\1 lb"),
    (r"(\d+)-foot radius|(\d+)-ft\.? radius", lambda m: f"raio de {m[1] or m[2]} pés"),
    (r"(\d+) ft\b\.?", r"\1 pés"),
    (r"(\d+) hours?/level", lambda m: f"{m[1]} hora/nível"),
    (r"(\d+) hours?", lambda m: f"{m[1]} hora{'s' if m[1] != '1' else ''}"),
    (r"(\d+) rounds", r"\1 rodadas"),
    (r"(\d+) seconds", r"\1 segundos"),
    (r"1 creature", "1 criatura"),
    (r"^Touch$", "Toque"),
    (r"^Caster$", "O conjurador"),
    (r"^Visual range of the caster$", "Alcance da visão do conjurador"),
    (r"^Balance$", "Equilíbrio"),
    (r"^Power$", "Poder"),
    (r"^Accuracy$", "Precisão"),
    (r"(\S) and (\d)", r"\1 e \2"),
]
# palavras portuguesas que as regras escrevem: o que sobrar fora delas ainda e ingles
_ESCRITAS = " ".join([r for _, r in REGRAS if isinstance(r, str)] + list(DE.values()) + list(POVO.values()) + list(ATRIB.values()) + list(MAGIA.values()) + list(SALVA.values())) + (
    " Jogada de Salvamento para do dano resistir evitar com causa pontos ponto a mais por rodada durante rodadas chance somados drenados vida aos quem empunha um tempo e"
    " contra em Esconder-se nas Sombras Mover-se Silêncio Resistência à Magia ao Frio Ácido Eletricidade Fogo raio pés hora horas nível alvo no Dissipar ataque d D")
RESTO = re.compile(r"\b\d*[dD]\d+\b|(?<![\w])(?:" + "|".join(sorted({re.escape(w) for w in re.findall(r"[^\W\d_]+", _ESCRITAS)}, key=len, reverse=True)) + r")(?![\w])")


def regra(linha):
    m = re.fullmatch(r"(\s*)((?:-\s*)?)(.*?)(\s*)", linha, re.S)
    ini, traco, s, fim = m.groups()
    traco = "- " if traco else ""
    r = None
    m = re.fullmatch(r"([A-Za-z][A-Za-z0'\- ]*?)(?: (\((?:Melee|Thrown|Missile)\)))?:\s*(.*)", s, re.S | re.I)
    if m and m[1].lower() in ROTULO:
        rot = m[1].lower()
        b = corpo(m[3], rot)
        if b is not None:
            meio = {"(melee)": " (corpo a corpo)", "(thrown)": " (arremesso)", "(missile)": " (projétil)"}.get((m[2] or "").lower(), "")
            r = f"{ROTULO[rot]}{meio}:" + (f" {b}" if b else "")
    elif not m:
        r = corpo(s) if re.search(r"\d|cast|restricted", s, re.I) and len(s) < 160 else None
        if r:
            r = r[:1].upper() + r[1:]
    return None if r is None else ini + traco + r + fim


if __name__ == "__main__":
    import sys
    for x in sys.argv[1:]:
        print(regra(x))
