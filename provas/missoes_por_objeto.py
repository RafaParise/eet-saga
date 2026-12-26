#!/usr/bin/env python3
"""missoes_por_objeto.py - P184, 2a passada: missoes dos guias publicos que nao tem "quem da", presas pelo objeto ou pela criatura que o jogo pos na area (univo-core, 26/12/2026)

Cada linha: nome no guia, area, criatura que aparece como pessoa ("" = nenhuma), prova (criatura ou item que TEM de estar na area) e o nome do guia publico.
Uso: python3 missoes_por_objeto.py JOGO [--json ARQ]     confere cada prova no jogo montado; --json grava as que passam, na forma do missoes-sem-diario.json da EET
Saida 0 = todas provadas; 1 = alguma sem a prova na area
"""
import argparse
import json
import struct
import sys
from pathlib import Path

LISTA = """
Jasper e Bassano|oh3020|rsjasper|rsbassan|Jasper e Bassano
Os mercenários da máquina de Korlasz|bd0130|bdkorme1|bdkorme3|Mercenários da sala do aparelho
Os ladrões na porta da estalagem|bd0040|bdasery|bddirla|Ladrões na porta (Asery, Dirla, Gott, Lluis)
O poço das visões|bd1200||bdscry|Raised Pool (poço de visões)
A dragoa Morentherene|bd7210|bdmorent|bdscaleg|Dragon Morentherene
Os refugiados da estrada|bd7100|bdure7a|bdure7b|Refugiados (esmola)
O porão do vampiro e o martelo Sundermaul|bd7410||bdhamm01|Porão e esconderijo do vampiro
A chave do curral dos trolls|bd4300||bdkey01|Troll Pen Key
O curral dos trolls|bd4000||bdulori|Curral dos trolls
O cambion preso|ar0602|idemon01|idemon01|Free the cambion (libertar o cambion)
As armadilhas da sala do trono|ar0603||misc4h|Throne room wand traps (armadilhas do trono)
Os enigmas do gênio do circo|ar0600|kgenie1|kgenie1|Genie's riddles at the circus (enigmas do gênio)
O corredor proibido da Coroa de Cobre|ar0406|guard2|guard3|Restricted hallway guards (corredor restrito)
As três cabeças do Mangual das Eras|ar1302||blun14a|Flail of Ages (Mangual das Eras)
Os enigmas da estátua|ar1512|ppstat01|ppridd|Stone face and statue riddles (rostos e estátuas)
A máquina das fichas de mitral|ar1514||miscal|Token contraption (máquina de fichas)
O enigma dos diabretes|ar2300|sahimp01|sahimp02|Riddle of the Imps (enigma dos diabretes)
O Dente de Sekolah|ar2300||key26|Sekolah's Tooth (dente de Sekolah)
O cinto das Lâminas Errantes|oh4000|ohrcless|ohrbelt2|Vagrant Blades belt (cinto dos Vagrant Blades)
A briga entre anões e humanos|ar5000|sardw01|sardw02|Dwarves vs. humans (briga)
A vingança da jovem|ar5000|sarpro01|sarpro01|Young harlot's revenge (a falsa cortesã)
O minério caído do céu|ar5014||compon08|Starfall Ore (minério para Cespenar)
O espírito da prisão|ar5006||sarskul|Prison Spirit (enigma do fantasma)
Os presos de Saradush|ar5007|sarpris1|sarpris1|Free the prisoners
A bainha de Fflar|ar5007||compon03|Fflar's Scabbard
A Lágrima de Ninfa|ar5202||compon14|Nymph's Tear
A escrava de Yaga-Shura|ar5204|hgslv01|hgslv01|Free Ehlastra (escrava)
A página do golem de pedra|ar5204||tome03a|Stone Golem Page
Ekim Cyre e a poção do fôlego|ar6001|werewyv2|bazplo07|Ekim Cyre and the Breath Potion
O monge preso|ar6002|bazmonk|bazmonk|Imprisoned monk (corda)
Os aventureiros de pedra|ar6003|bazpat01|scrlpet|Bondari's adventurers (Bronze Pantalettes)
A runa de Clangeddin|ar6111||compon09|Rune of Clangeddin
A casa de Hjollder|id2109||slng02|Hjollder's house (saque)
As duas chaves do Templo do Lobo Negro|id3501||keyprst|Gate Key and Sanctum Key
O duelo com Presio|id4003|presio|presdag|Presio's Duel (EE)
Os aldeões sumidos|id4002|cfcapvil|cmcapvil|Lost villagers (aldeões sumidos)
O barril de água pura|id7004||water|Barrel of pure water
Os golens de Malavon|id8010||malavon|Malavon's Golems (EE)
A emboscada da Justiça Pálida|id8009||zz57pj|Pale Justice ambush (EE)
Pensamentos Vexatórios|id9400|vexing|vexing|Vexing Thoughts
O escudo partido de Tiernon|id9501|tiernon|tiernon|Tiernon's Sundered Shield
Convencer a Vidente|id9502|seer|seer|Convince the Seer
O Sangue de Kossuth|id9502||kossuth|Kossuth's Blood
O portão das Terras Altas|iw2001||z2keyhg1|Highland Gate
A jaula dos besouros|iw3002||30beetq|Bug Zoo
Os presos do espelho|iw4102|41bishop|dw#haspt|The Talisman (espelho)
O mestre de escravos|iw5101|51dargab|51dargab|Mestre de escravos duergar
O caixão da Tumba do Corvo|iw5203||z0flalsr|Caixão da Raven Tomb
O ovo de dragão branco|iw5200||z0misc40|Ovo de wyrm branco
O tesouro do templo da serpente|iw6051|60ytcook|60vifang|Tesouro do templo
Os prisioneiros dos yuan-ti|iw6101|61prisi1|61prisf2|Prisioneiros dos yuan-ti
Blahg'mah e Kratuuk|iw6200|62puuk|62kratu|Blahgmah e Kratuuk
As peles de lobo do inverno|bg4803|shopkn|shopkn|Wolf Pelts (peles de lobo)
O Sr. Shade e as calças douradas|bg0104|mrshade|mrshade|Mr. Shade e as calças douradas
O cão na jaula|bd1000|bdbdog|bddeadog|Cão na jaula
A caverna dos trolls na estrada|bd0060||bdtrol1d|Caverna de trolls e poço (mapas ao sair)
O buraco na mata|bd0066||bdgob03|Gaping Pit (mapas ao sair)
O clone que escapou|ar0603|clone1|clone1|Rescue/defeat the clone (o clone)
O ensopado de cachorro|ar1300||misc7v|Dog Stew (ensopado de cachorro)
A chave do esgoto|ar1202||key29|Tazok's Sewer Key (chave do esgoto)
Grancor e Falik|ar1202|firwlf01|firwlf02|Grancor and Falik (Grancor e Falik)
As três pedras de invocação|oh5110||ohdsums1|Fil, Winterbrook, Xachrimos stones (pedras de invocação)
O pagamento da câmara de tortura|ar2200|dadrow12|dadrow12|Torture chamber payment (pagamento da câmara)
A chave no quartel de Gromnir|ar5005||sarkey04|Gromnir's Barracks (chave dos esgotos)
O equipamento de Jon Honesto|iw1000|10jon|10jon|Equipamento de Honest John
A ponte quebrada e a viga|iw2101||21supprt|Consertar a ponte com a madeira
As pedras de proteção|iw3002||z3istone|Pedras de proteção (Iron e Black Ward Stones)
Os geradores de relâmpago|iw5302||53liggen|Geradores de raio
"""


def itens():
    return [dict(zip(("nome", "area", "criatura", "prova", "guia"), l.split("|"))) for l in LISTA.strip().splitlines()]


def da_area(ler, area):
    """{recursos}: criaturas da area, o que elas carregam e o que ha nos baus; None se a area nao existe"""
    d = ler(area, "are")
    if not d:
        return None
    nome = lambda b: b.split(b"\0")[0].decode("latin1").lower()
    ao, na = struct.unpack_from("<I", d, 0x54)[0], struct.unpack_from("<H", d, 0x58)[0]
    io, ni = struct.unpack_from("<I", d, 0x78)[0], struct.unpack_from("<H", d, 0x76)[0]
    cres = {nome(d[z + 0x80:z + 0x88]) for z in range(ao, ao + 0x110 * na, 0x110)}
    out = cres | {nome(d[z:z + 8]) for z in range(io, io + 20 * ni, 20)}
    for c in cres:
        if x := ler(c, "cre"):
            o, n = struct.unpack_from("<II", x, 0x2BC)
            out |= {nome(x[z:z + 8]) for z in range(o, o + 20 * n, 20)}
    return out


def conferir(ler, lista):
    """[(item, falta)]: falta = o que o jogo nao tem na area, ou '' """
    vistas, out = {}, []
    for x in lista:
        a = vistas.setdefault(x["area"], da_area(ler, x["area"])) if x["area"] not in vistas else vistas[x["area"]]
        out.append((x, "a area nao existe" if a is None else " ".join(r for r in (x["criatura"], x["prova"]) if r and r not in a)))
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("jogo", type=Path)
    p.add_argument("--json", type=Path)
    a = p.parse_args(argv)
    sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
    from lojas_itens import Leitor
    r = conferir(Leitor(a.jogo).ler, itens())
    for x, falta in r:
        if falta:
            print(f"{x['nome']} ({x['area']}): falta {falta}")
    certas = [{k: x[k] for k in ("nome", "area", "criatura", "guia")} for x, falta in r if not falta]
    print(f"{len(certas)} de {len(r)} com a prova na area")
    if a.json:
        a.json.write_text(json.dumps(certas, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return int(len(certas) < len(r))


if __name__ == "__main__":
    sys.exit(main())
