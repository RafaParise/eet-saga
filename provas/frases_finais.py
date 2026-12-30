"""frases_finais.py - a frase de quem nao tem mais nada a contar, por tipo de pessoa (P306 e P307; parise-linux, 30/12/2026). PROPOSTA: o texto e da EET e do Rafael.

Regras de quem escreve aqui: serve para quem ja falou E para o vizinho que nunca falou (por isso nenhuma diz "ja contei"); nao diz o sexo nem o numero de quem fala ou de quem ouve;
nao promete nada, nao cita lugar, hora, deus nem missao. O tipo vem do corpo da criatura (ANIMATE.IDS); conversa usada por corpos de tipos diferentes fica com 'povo'.
"""
import re
import zlib

FRASES = {
    "povo": ["Não tenho nada de novo para contar. Boa viagem.", "O que se comenta por aqui você já ouviu. Passe bem.", "Agora não. Tenho mais o que fazer.", "Não sei de nada que você já não saiba.",
             "Não estou para conversa. Até outro dia.", "Se é novidade que você procura, comigo não tem.", "Com licença, preciso cuidar da vida.", "Nada de novo por aqui. Que os deuses guardem o seu caminho."],
    "guarda": ["Nada a relatar. Siga o seu caminho.", "Não tenho nada a acrescentar. Adiante.", "Se não é urgente, me deixe trabalhar.", "Você já sabe o que eu sei.", "Conversa distrai, e distração mata. Outra hora.",
               "Sem novidades. Fique longe de encrenca."],
    "nobre": ["Não tenho nada que lhe interesse. Passe bem.", "Meu tempo é precioso, e esta conversa não.", "Procure outra companhia. A minha já está tomada.", "Não há nada de novo que mereça comentário.", "Com licença. Há pessoas à minha espera."],
    "crianca": ["Não sei nenhuma história nova. Tchau!", "Agora eu quero brincar!", "Minha mãe falou para eu não ficar de conversa com estranhos.", "Não vou falar nada. É segredo!", "Conversar é chato. Vou brincar!"],
    "mendigo": ["Não tenho nada, nem novidade.", "Quem nada tem, nada conta. Siga em paz.", "Me deixe descansar os ossos.", "O que a rua conta, você já ouviu."],
    "taverna": ["Chega de conversa fiada.", "O que corre de boca em boca você já ouviu.", "Me deixe em paz com os meus pensamentos.", "História boa se conta uma vez só.", "Não tenho fofoca nova para você."],
    "clero": ["Vá em paz. Não tenho nada a acrescentar.", "O silêncio também é uma prece.", "O que me cabia dizer já foi dito.", "Que a sua fé ilumine o caminho.", "Preciso voltar às minhas orações."],
    "mago": ["Meus estudos não esperam. Com licença.", "Não há nada de novo que eu possa lhe explicar.", "Respostas se procuram nos livros. Comece por eles.", "Você atrapalha a minha concentração. Outra hora."],
    "ladino": ["Não vi nada, não ouvi nada, não sei de nada.", "Informação custa caro, e a minha acabou.", "Você faz perguntas demais.", "Aqui não tem nada para você. Siga andando."],
    "monstro": ["Chega de palavras.", "Nada a dizer. Vá embora.", "As palavras acabaram. Saia.", "Não quero conversa."],
    "deitado": ["Me deixe descansar...", "Não tenho forças para conversar agora.", "Por favor... preciso dormir."],
}
TIPOS = (("objeto", r"^KEG"), ("deitado", r"^SLEEPING"), ("crianca", r"BOY|GIRL"), ("nobre", r"NOBLE"), ("mendigo", r"BEGGAR|^SLAVE$"), ("taverna", r"HARLOT|SAILOR|PIRATE|_CHAIR|_STOOL"),
         ("clero", r"^(STATIC_)?(HUMAN)?CLERIC|^MONK"), ("mago", r"^MAGE_"), ("ladino", r"^THIEF_|^SHADOW_THIEF"), ("guarda", r"^FIGHTER_|AMNIAN_SOLDIER|FLAMING_FIST"), ("povo", r"PEASANT|FAT_(WO)?MAN"))


def tipo_do_corpo(nome):
    return next((t for t, r in TIPOS if re.search(r, nome or "", re.I)), "monstro" if nome else "povo")


def tipo_da_conversa(corpos):
    tipos = {tipo_do_corpo(c) for c in corpos}
    return tipos.pop() if len(tipos) == 1 else "povo"


def escolher(conversa, tipo, quantas=1):
    """as frases da conversa: sempre as mesmas para o mesmo nome, e vizinhos de nomes diferentes tendem a frases diferentes"""
    lista = FRASES[tipo]
    comeca = zlib.crc32(conversa.lower().encode())
    return [lista[(comeca + k) % len(lista)] for k in range(min(quantas, len(lista)))]
