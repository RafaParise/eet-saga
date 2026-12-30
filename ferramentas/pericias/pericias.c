/* pericias.c - P327 a P330: as pericias de ladrao com efeito proprio, no lugar da conta unica do motor.
 *
 * Entra por LD_PRELOAD, ao lado da convidados.so e da desarme.so (nao divide funcao com elas). So age no executavel do BuildID abaixo e so depois de
 * conferir os bytes que troca; em qualquer outro caso nao faz nada. Compilar e testar: ferramentas/pericias.py. Regras e livros: docs/PERICIAS-E-PASSIVAS.md
 *
 * P328. O motor usa (Silencio + Esconder-se) / 2 tanto no ato de se esconder (Hide) quanto na conferencia de quem esta escondido (CheckModal, a cada
 * HIDE_FREQUENCY = 3 rodadas): as duas pericias sao uma so. Aqui, so durante a chamada, as duas valem a que conta naquela hora, e a media vira ela:
 *   - no ato, e na conferencia de quem ficou parado desde a anterior: Esconder-se, com a claridade do lugar;
 *   - na conferencia de quem andou: Silencio, e a claridade nao conta;
 *   - no primeiro golpe de quem se escondeu: 1d100 contra o Silencio. Passou, a vitima que nao estava lutando e surpreendida: magia uvsurpr0 a 6, o numero
 *     e o bonus de Destreza que ela perde na armadura (Player's Handbook, efeitos da surpresa e tabela 2). Quem ve o invisivel nao se surpreende.
 * P329. O motor acha a armadilha quando a pericia iguala a dificuldade, sem dado, e pula a dificuldade 100. Aqui, so durante a busca, as que a classe nao acha valem 100:
 *   - ladrao e as mistas dele: todas, como sempre;
 *   - monge: so as mecanicas (Search, regras abertas da 3a edicao: so o ladrao acha a de dificuldade acima de 20, e toda magica passa disso);
 *   - xama: so as magicas, porque os espiritos do lugar contam o que se fez ali (Spells & Magic, Shaman), com a pericia que ele ja tem para as ilusoes, no mesmo botao.
 *   Magica ou mecanica: override/uvarmad.txt (armadilhas.py). Sem ficha, o monge acha como antes e o xama nao acha.
 * P330. O motor recusa a punga em quem ja e inimigo. Aqui, quem e da equipe e acerta um golpe corpo a corpo tenta sozinho, uma vez por rodada, com a outra mao livre
 *   (Steal: Pathfinder, Advanced Player's Guide, p. 322). O dado e nosso: 1d100 contra a Punga menos a da vitima. Passou, quem tira o item e a funcao do motor, com a vitima dada
 *   por neutra so durante a chamada. Nunca saem: arma em uso, armadura, botas, aneis e punho, item preso e item de historia (override/uvhistor.txt, itens_historia.py).
 *   Falhou e foi notado (Player's Handbook: dado >= 100 - 3 x nivel da vitima): magia uvpunga, um ataque a mais para ela nesta rodada.
 * P319 (poderes das fichas). O motor so deixa o Dancarino das Sombras (kit 33) se esconder com inimigo olhando, e pergunta isso num lugar so, no Hide. Quem esta em
 *   override/uvavista.txt (classe, kit e nivel; componente 2190) passa por ele so durante a chamada. Sem o arquivo, ninguem a mais.
 *   Todo efeito novo passa por AddEffect antes da salvaguarda e da duracao, ja com quem o lancou. override/uvpoder.txt diz quem tem o que: regra classe kit nivel lugar [magia], em que
 *   lugar = qual dos tres niveis da ficha. Regras: cura (magia de sacerdote devolve 2 mais o circulo), chama (invocado fica mais metade do nivel em rodadas), coragem (salvaguarda contra
 *   medo), preciso (golpe com a outra mao vazia), busca (acha armadilha sem o botao, com a pericia dele) e caca (golpe marcado em inimigo predileto). A magia esculpida fica gravada na
 *   ficha como efeito 328, estado 222 (2 dados a mais) ou 223 (o dobro do tempo), com o nome dela. Cura com 0x5556 no campo especial: 01cc gasta uma magia decorada do circulo cc e cura
 *   1d8 por circulo; 0200 devolve de 10% a 60% da vida perdida. Sem a biblioteca, essas duas curam 0.
 *   O que a magia esculpida faz por um subfeitico (146 e 326) chega com o nome dele: a biblioteca lembra de que magia ele saiu (29/12/2026, provar_escultura.py).
 * P343. O elemento por cima do brilho da escola (2320, efeito 140) dura o tempo da magia; aqui ele encurta para o tempo de quem conjura mais depressa.
 * P340 (componente 2400, override/uvpressa.txt). O motor soma tudo que encurta o tempo de conjurar e deixa chegar a 0: Traje de Vecna, Sangue de Kossuth e Chapeu de Mago faziam 83% das
 *   magias do nivel 20 sairem na hora. Aqui, para a equipe e quem esta do lado dela, o total segue a magia Alacrity (Tome of Magic, p. 24): tempo 2 a 5 perde no maximo 1, 6 ou mais perde no
 *   maximo 2, tempo 1 nao muda. Penalidade passa inteira. Inimigo fica como era: a pressa dele e da criatura, e os sequenciadores do SCS usam menos 10 por 1 segundo.
 * UtilRandInt (0x5a7b80) fica intacta: a prova do nucleo engancha ali. UVPERICIAS_LOG=arquivo anota cada decisao; UVPERICIAS_DADO="90 10": os d100 seguidos (so para a prova). */
#define _GNU_SOURCE
#include <elf.h>
#include <link.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <sys/mman.h>
#include <sys/random.h>
#include <unistd.h>

static const unsigned char ID[20] = {0x42, 0x47, 0x82, 0x1a, 0x11, 0x69, 0x2c, 0xc5, 0xa3, 0xe5, 0xa2, 0xa5, 0x5b, 0x72, 0x12, 0x54, 0xf0, 0xb1, 0x04, 0xeb};
static uintptr_t base;
#define EM(t, d) (*(t *)((char *)(d)))
#define F(ret, desloc, ...) ((ret(*)(__VA_ARGS__))(base + (desloc)))


#define ESCONDE 0x444d10 /* CGameSprite::Hide */
#define CONFERE 0x42d630 /* CGameSprite::CheckModal */
#define ESCURO 0x47e250  /* CGameSprite::InDark: 0 a 100 de claridade; so Hide e CheckModal chamam */
#define GOLPE 0x431800   /* CGameSprite::Hit(vitima, arma, habilidade, int&, mao) */
#define ve_invisivel F(int, 0x460c00, char *)
#define novonome F(void, 0x5a84a0, void *, const char *) /* CResRef */
#define lanca F(void, 0x559ac0, char *, const void *, char *, int, unsigned, void *, int, int) /* CGameAIBase::FireSpell, como o CheckModal chama no canto do bardo */
#define FREQUENCIA EM(int, base + 0xacfc5c)
#define ID_DE(o) EM(int, (o) + 0x48)
#define ATRIB(s) ((s) + (EM(int, (s) + 0x4e8c) ? 0x1120 : 0x1dc0)) /* a mesma escolha que o motor faz */
#define SILENCIO(s) EM(short, ATRIB(s) + 0x38)
#define SOMBRAS(s) EM(int, ATRIB(s) + 0x74)
#define ACHAR(s) EM(short, ATRIB(s) + 0x3a)
#define ILUSOES(s) EM(int, ATRIB(s) + 0x78)
#define CLASSE(s) EM(unsigned char, (s) + 0x3b)
#define KIT_ALTO(s) EM(unsigned short, (s) + 0x79c) /* como o Hide le: o alto primeiro, e a marca 0x4000 de fora */
#define KIT_BAIXO(s) EM(unsigned short, (s) + 0x79e)
#define DANCARINO 33
#define MONGE 20
#define XAMA 21
#define AREA(o) EM(char *, (o) + 0x18)
#define NOME(o) EM(char *, (o) + 0x30)
#define getshare F(unsigned char, 0x2d9fe0, int, char **, int)
#define DESTREZA(s) EM(short, ATRIB(s) + 0x56)
#define INVISIVEL(s) (EM(int, ATRIB(s)) & 0x10)
#define MODO(s) EM(unsigned char, (s) + 0x3a11) /* 2 busca, 3 furtividade */
#define RELOGIO(s) EM(unsigned, (s) + 0x3a4)
#define ACAO(s) EM(short, (s) + 0x3f8)
/* Attack, GroupAttack, AttackNoSound, AttackOneRound, AttackReevaluate, Spell, SpellPoint, ForceSpell, ForceSpellPoint, UseItem, UseItemPoint, ProtectPoint, ProtectObject */
static const int LUTANDO[] = {0xad22b0, 0xad2208, 0xad2200, 0xad21f2, 0xad21b8, 0xad2278, 0xad2206, 0xad21e2, 0xad21e0, 0xad2274, 0xad2202, 0xad2280, 0xad2216};

#define ROUBA 0x445340 /* CGameSprite::PickPockets(vitima) */
#define ENTRE F(int, 0x5427b0, const int *, const int *) /* CAIUtil::CountSquares */
#define ENXERGA F(int, 0x178b10, char *, const void *, const void *, const void *, int, int) /* CGameArea::CheckLOS */
#define RETRATO F(short, 0x2e4d70, char *, int)          /* CInfGame::GetCharacterPortraitNum: -1 = nao e da equipe */
#define EXIGE F(int, 0x29bb20, char *, int)              /* CRuleTables::GetSlotStealSkill: a linha da sltsteal.2da; 0 = nunca */
#define TEMPO 0x15d210
#define DEMORA F(int, TEMPO, char *, int)                /* CDerivedStats::GetCastingTime: o tempo de conjurar desta pessoa */
#define NIVEL F(short, 0x15c550, char *, int)            /* CDerivedStats::GetMaximumLevel */
#define TIPO_ITEM F(short, 0x232ba0, char *)
#define MARCAS_ITEM F(unsigned, 0x232d90, char *) /* CItem::GetFlagsFile: 2 duas maos, 4 pode cair */
#define HABILIDADE F(unsigned char *, 0x232970, char *, int)
#define LANCADOR F(short, 0x4734c0, char *, int, int)
#define JOGO EM(char *, EM(char *, base + 0xd235a0) + 0x10e0)
#define CHANCE_OURO 0xacfc4c /* 3 = ouro em 1 de cada 3 sucessos, tirado de lugar nenhum: a cada rodada seria ouro sem fim */
#define PUNGA(s) EM(short, ATRIB(s) + 0x3c)
#define LUGAR(s, k) EM(char *, (s) + 0xfc0 + 8 * (k))
#define LUGARES 39
#define MOCHILA 18

static struct furtivo { int quem, x, y, andou, gasto; unsigned visto; } furt[64]; /* gasto = ja deu o golpe desta vez */
static int sem_claridade;

static void anota(const char *o, char *s, int a, int b) {
    const char *l = getenv("UVPERICIAS_LOG");
    FILE *f = l ? fopen(l, "a") : 0;
    if (!f) return;
    fprintf(f, "%s %d %d %d %.32s\n", o, s ? ID_DE(s) : 0, a, b, s && EM(char *, s + 0x3910) ? EM(char *, s + 0x3910) : "-"); /* o nome que a pessoa mostra */
    fclose(f);
}

static int dado(unsigned lados) {
    unsigned v, teto = 4294967295u - 4294967295u % lados;
    do
        if (getrandom(&v, sizeof v, 0) != sizeof v) return (int)lados / 2;
    while (v >= teto);
    return 1 + (int)(v % lados);
}

static int d100(void) {
    static const char *fixo;
    static int leu;
    if (!leu) leu = 1, fixo = getenv("UVPERICIAS_LOG") ? getenv("UVPERICIAS_DADO") : 0;
    if (!fixo) return dado(100);
    char *fim;
    int v = (int)strtol(fixo, &fim, 10);
    if (*fim) fixo = fim;
    return v;
}

/* a ficha desta pessoa; sem ela, se nova, a mais antiga cede o lugar */
static struct furtivo *ficha(char *s, int nova) {
    struct furtivo *v = furt;
    for (int i = 0; i < 64; i++) {
        if (furt[i].quem == ID_DE(s)) return &furt[i];
        if (!furt[i].quem || (v->quem && furt[i].visto < v->visto)) v = &furt[i];
    }
    if (!nova) return 0;
    *v = (struct furtivo){ID_DE(s), EM(int, s + 0xc), EM(int, s + 0x10), 0, 0, RELOGIO(s)};
    return v;
}

static int a_vista(char *s) { /* assassino do 13 e patrulheiro do 17 em diante */
    static struct { int classe, kit, nivel; } quem[16];
    static int n = -1;
    if (n < 0) {
        FILE *f = fopen("override/uvavista.txt", "r");
        n = 0;
        while (f && n < 16 && fscanf(f, "%d %d %d", &quem[n].classe, &quem[n].kit, &quem[n].nivel) == 3) n++;
        if (f) fclose(f);
    }
    int kit = (int)((unsigned)KIT_ALTO(s) << 16 | KIT_BAIXO(s)) & ~0x4000;
    for (int i = 0; i < n; i++)
        if (quem[i].classe == CLASSE(s) && quem[i].kit == kit && NIVEL(ATRIB(s), CLASSE(s)) >= quem[i].nivel) return 1;
    return 0;
}

/* ---- P340: o tempo de conjurar com o teto do livro */
#define FICHA_NOVA 0x1120 /* os dois lugares da ficha calculada dentro da pessoa, os mesmos da ATRIB */
#define FICHA_VELHA 0x1dc0
#define PESSOA (base + 0xcf9530) /* a tabela de funcoes do CGameSprite: diz que ali comeca uma pessoa */
#define LADO(s) EM(unsigned char, (s) + 0x38) /* EA.IDS: 1 a 30 = a equipe e quem esta do lado dela */

static int teto_da_pressa(int tempo) { return tempo >= 6 ? 2 : tempo >= 2 ? 1 : 0; }

static int demora_nova(char *d, int tempo) { /* o GetCastingTime inteiro: 5 lugares o chamam, sempre com a ficha de dentro de uma pessoa */
    static int ligado = -1;
    int modo = EM(int, d + 0xcc), v = EM(short, d + 0xd0);
    if (modo == 1) return v;
    if (modo) return tempo < v ? tempo : v;
    if (ligado < 0) ligado = !access("override/uvpressa.txt", F_OK);
    if (ligado && v > teto_da_pressa(tempo)) {
        char *s = d - FICHA_NOVA; /* esta conta fica dentro da pessoa nos dois casos; a outra, so se esta falhar */
        if (EM(uintptr_t, s) != PESSOA) s = d - FICHA_VELHA;
        if (EM(uintptr_t, s) == PESSOA && LADO(s) >= 1 && LADO(s) <= 30 && (v < 10 || RETRATO(JOGO, ID_DE(s)) != -1)) anota("pressa", s, tempo, v), v = teto_da_pressa(tempo);
    }
    return tempo > v ? tempo - v : 0;
}

/* ---- poderes das fichas */
#define RECEBE 0x42ab20 /* CGameSprite::AddEffect(efeito, lista, sem salvaguarda, ja) */
#define ESCULPE_DADO 222
#define ESCULPE_TEMPO 223
#define CACA 229
static struct poder { char regra[12]; int classe, kit, nivel, lugar; char magia[12]; } pod[256];
static int npod = -1;

static int nivel_em(char *s, int lugar) { return EM(unsigned short, ATRIB(s) + 0x44 + 2 * lugar); }

static struct poder *poder(char *s, const char *regra) { /* a linha de nivel mais alto que esta pessoa alcanca */
    if (npod < 0) {
        FILE *f = fopen("override/uvpoder.txt", "r");
        npod = 0;
        while (f && npod < 256 && fscanf(f, "%11s %d %d %d %d %11s", pod[npod].regra, &pod[npod].classe, &pod[npod].kit, &pod[npod].nivel, &pod[npod].lugar, pod[npod].magia) == 6) npod++;
        if (f) fclose(f);
    }
    int kit = (int)((unsigned)KIT_ALTO(s) << 16 | KIT_BAIXO(s)) & ~0x4000;
    struct poder *r = 0;
    for (int i = 0; i < npod; i++)
        if (pod[i].classe == CLASSE(s) && pod[i].kit == kit && !strcmp(pod[i].regra, regra) && nivel_em(s, pod[i].lugar) >= pod[i].nivel && (!r || pod[i].nivel > r->nivel)) r = &pod[i];
    return r;
}

struct no { struct no *prox, *ant; intptr_t dado; };

static int mesma(const char *a, const char *b) { return !strncasecmp(a, b, 8); }

static int gravado(char *s, int estado, const char *magia) { /* efeito 328 guardado na ficha, com o nome da magia no recurso */
    for (struct no *n = EM(struct no *, s + 0x49f0); n; n = n->prox) {
        char *e = (char *)n->dado;
        if (e && EM(int, e + 0x10) == 328 && EM(int, e + 0x20) == estado && (!magia || mesma(e + 0x30, magia))) return 1;
    }
    return 0;
}

static int predileto(char *s, char *v) { /* o da criacao, ou um dos escolhidos depois (efeito 178, tabela 4 = raca) */
    int raca = EM(unsigned char, v + 0x3a);
    if (raca && EM(short, ATRIB(s) + 0x72) == raca) return 1;
    for (struct no *n = EM(struct no *, s + 0x49f0); n; n = n->prox) {
        char *e = (char *)n->dado;
        if (e && EM(int, e + 0x10) == 178 && EM(int, e + 0x20) == 4 && EM(int, e + 0x1c) == raca) return 1;
    }
    return 0;
}

static int gasta(char *s, int circulo) { /* uma magia de sacerdote decorada e ainda nao usada */
    if (circulo < 1 || circulo > 7) return 0;
    for (struct no *n = EM(struct no *, s + 0xc08 + 56 * (circulo - 1) + 8); n; n = n->prox) {
        unsigned short *m = (unsigned short *)(n->dado + 8);
        if (n->dado && *m & 1) {
            *m &= (unsigned short)~1;
            return 1;
        }
    }
    return 0;
}

static int repetida(int de, int em, const char *magia, unsigned agora) { /* os misseis da mesma magia: os dados a mais entram uma vez em cada alvo */
    static struct { int de, em; char magia[8]; unsigned quando; } feitas[32];
    static unsigned vez;
    for (int i = 0; i < 32; i++)
        if (feitas[i].de == de && feitas[i].em == em && mesma(feitas[i].magia, magia) && agora - feitas[i].quando < 60) return 1;
    unsigned i = vez++ % 32;
    feitas[i].de = de, feitas[i].em = em, feitas[i].quando = agora;
    memcpy(feitas[i].magia, magia, 8);
    return 0;
}

/* o que a magia esculpida faz por um subfeitico (146 e 326) chega com o nome do subfeitico: por uns segundos ele vale pela mae */
static struct { int de; char filho[8], mae[8]; unsigned quando; } parte[64];
static const char *mae_de(int de, const char *magia, unsigned agora) {
    for (int i = 0; i < 64; i++)
        if (parte[i].de == de && parte[i].filho[0] && mesma(parte[i].filho, magia) && agora - parte[i].quando < 90) return parte[i].mae;
    return magia;
}

static void lembra(int de, const char *filho, const char *mae, unsigned agora) {
    static unsigned vez;
    unsigned i = 0;
    while (i < 64 && !(parte[i].de == de && mesma(parte[i].filho, filho))) i++;
    if (i == 64) i = vez++ % 64;
    char m[8];
    memcpy(m, mae, 8);
    parte[i].de = de, parte[i].quando = agora;
    memcpy(parte[i].filho, filho, 8);
    memcpy(parte[i].mae, m, 8);
}

static void ajusta(char *s, char *e) {
    int op = EM(int, e + 0x10), tempo = EM(int, e + 0x24), *valor = &EM(int, e + 0x1c), *dura = &EM(int, e + 0x28), *dados = &EM(int, e + 0x38), esp = EM(int, e + 0x48);
    const char *magia = e + 0x94;
    char *de = 0;
    struct poder *r;
    if (op == 17 && (esp >> 16) == 0x5556) {
        EM(int, e + 0x48) = 0;
        if ((esp >> 8 & 255) == 1 && gasta(s, esp & 255)) *dados = esp & 255, EM(int, e + 0x3c) = 8;
        if ((esp >> 8 & 255) == 2) {
            int falta = EM(short, ATRIB(s) + 4) - EM(short, s + 0x57c);
            if (falta > 0) *valor = (falta * dado(6) + 9) / 10;
        }
        anota("cura-propria", s, *valor, *dados);
        return;
    }
    int conta = tempo == 0 || tempo == 10;
    int chama = op == 67 || op == 127 || op == 331; /* os tres efeitos de invocar */
    int abre = op == 146 || op == 326;
    if (op != 12 && op != 17 && op != 24 && !chama && !abre && !(conta && *dura > 0)) return;
    if (op == 24 && EM(int, e + 0x40) & 0x1f && (r = poder(s, "coragem"))) {
        int n = nivel_em(s, r->lugar), mais = n >= 18 ? 5 : 1 + (n - 2) / 4;
        EM(int, e + 0x44) += mais;
        anota("coragem", s, mais, EM(int, e + 0x44));
    }
    if (op == 140 && tempo == 10 && *valor && !EM(int, e + 0x20) && *dura % 10 == 4 && *dura <= 104) {
        /* o elemento por cima do brilho (componente 2320) dura tempo x 10 + 4: quem conjura mais depressa o via queimar segundos depois de a magia sair */
        int antes = *dura, t = DEMORA(ATRIB(s), antes / 10);
        if (t >= 0 && t < antes / 10) *dura = t * 10 + 4, anota("brilho", s, antes, *dura);
    }
    if (getshare(EM(int, e + 0x110), &de, 0) || !de || EM(unsigned char, de + 8) != 0x31) return;
    const char *mae = mae_de(ID_DE(de), magia, RELOGIO(de));
    if (abre && e[0x30] && (gravado(de, ESCULPE_TEMPO, mae) || gravado(de, ESCULPE_DADO, mae))) lembra(ID_DE(de), e + 0x30, mae, RELOGIO(de));
    if (op == 17 && !strncasecmp(magia, "SPPR", 4) && !(EM(int, e + 0x20) & 0xffff) && (*valor > 0 || *dados > 0) && poder(de, "cura")) {
        *valor += 2 + magia[4] - '0';
        anota("cura", de, *valor, *dados);
    }
    if (chama && conta && *dura > 0 && (r = poder(de, "chama"))) {
        int n = nivel_em(de, r->lugar) / 2, antes = *dura;
        *dura += (n > 0 ? n : 1) * (tempo ? 90 : 6);
        anota("chama", de, antes, *dura);
    }
    if (op == 12 && *dados > 0 && gravado(de, ESCULPE_DADO, mae) && !repetida(ID_DE(de), ID_DE(s), mae, RELOGIO(s))) {
        *dados += 2;
        anota("esculpe-dado", de, *dados, EM(int, e + 0x3c));
    }
    if (conta && *dura > 0 && gravado(de, ESCULPE_TEMPO, mae)) {
        *dura *= 2;
        anota("esculpe-tempo", de, op, *dura);
    }
}

static void (*recebe_velho)(char *, char *, unsigned char, int, int);
static void recebe_novo(char *s, char *e, unsigned char lista, int livre, int ja) {
    if (s && e && EM(unsigned char, s + 8) == 0x31) ajusta(s, e);
    recebe_velho(s, e, lista, livre, ja);
}

static int (*esconde_velho)(char *);
static int esconde_novo(char *s) {
    short antes = SILENCIO(s);
    int p = SOMBRAS(s);
    struct furtivo *f = ficha(s, 1);
    f->x = EM(int, s + 0xc), f->y = EM(int, s + 0x10), f->andou = f->gasto = 0, f->visto = RELOGIO(s);
    SILENCIO(s) = (short)p;
    unsigned short alto = KIT_ALTO(s), baixo = KIT_BAIXO(s);
    int vista = a_vista(s);
    if (vista) KIT_ALTO(s) = 0, KIT_BAIXO(s) = 0x4000 | DANCARINO;
    int r = esconde_velho(s);
    if (vista) KIT_ALTO(s) = alto, KIT_BAIXO(s) = baixo;
    SILENCIO(s) = antes;
    anota("esconde", s, p, MODO(s) == 3); /* a invisibilidade chega depois, por mensagem */
    return r;
}

static struct { char area[9], nome[33], tipo; } arms[2048];
static int narm = -1;

static void le_tabela(void) {
    char l[160];
    FILE *f = fopen("override/uvarmad.txt", "r");
    narm = 0;
    if (!f) return;
    while (narm < 2048 && fgets(l, sizeof l, f)) /* a 1a linha, das falas, nao tem a letra do tipo */
        if (sscanf(l, "%8[^\t]\t%32[^\t]\t%c", arms[narm].area, arms[narm].nome, &arms[narm].tipo) == 3 && strchr("mg", arms[narm].tipo)) narm++;
    fclose(f);
}

static char tipo_da(char *o) { /* m, g ou 0 */
    char area[9] = {0};
    if (!NOME(o)) return 0;
    memcpy(area, AREA(o) + 0x204, 8);
    for (int i = 0; i < narm; i++)
        if (!strcasecmp(arms[i].area, area) && !strcasecmp(arms[i].nome, NOME(o))) return arms[i].tipo;
    return 0;
}

/* a marca de armada; 4 bytes antes vem a dificuldade de achar e 2 depois a marca de achada (chao, bau e porta, lidos no proprio CheckModal) */
static unsigned short *marca(char *o) {
    int t = EM(unsigned char, o + 8);
    return (unsigned short *)(t == 0x41 ? o + 0x5c0 : t == 0x11 ? o + 0x964 : t == 0x21 ? o + 0x648 : 0);
}

static void (*confere_velho)(char *);
static void busca(char *s) {
    static const int LISTAS[3] = {0xc30, 0xc68, 0xca0};
    static struct { unsigned short *onde, era; char *o; } troca[1024];
    int n = 0, xama = CLASSE(s) == XAMA, fora = 0, vistas = 0;
    if (narm < 0) le_tabela();
    for (int k = 0; k < 3; k++)
        for (struct no *e = EM(struct no *, AREA(s) + LISTAS[k] + 8); e && n < 1024; e = e->prox) {
            char *o = 0;
            if (getshare((int)e->dado, &o, 0) || !o || AREA(o) != AREA(s)) continue;
            unsigned short *m = marca(o);
            if (!m || !m[0] || m[1] || m[-2] == 100) continue;
            char t = tipo_da(o);
            if (xama ? t == 'g' : t != 'g') vistas++, troca[n].onde = 0; /* fica na lista so para o registro */
            else troca[n].onde = m - 2, troca[n].era = m[-2], m[-2] = 100, fora++;
            troca[n++].o = o;
        }
    short antes = ACHAR(s);
    if (xama && ILUSOES(s) > antes) ACHAR(s) = (short)ILUSOES(s);
    anota("busca", s, ACHAR(s), vistas * 1000 + fora);
    confere_velho(s);
    ACHAR(s) = antes;
    for (int i = 0; i < n; i++) {
        if (troca[i].onde) *troca[i].onde = troca[i].era;
        else if (marca(troca[i].o)[1]) anota(tipo_da(troca[i].o) == 'g' ? "achou-magica" : "achou-mecanica", s, marca(troca[i].o)[-2], ID_DE(troca[i].o));
    }
}

static void confere_novo(char *s) {
    if (MODO(s) == 2 && (CLASSE(s) == MONGE || CLASSE(s) == XAMA) && AREA(s) && RELOGIO(s) % 100 == (unsigned)ID_DE(s) % 100) {
        busca(s);
        return;
    }
    if (MODO(s) != 3) {
        int sozinho = !MODO(s) && AREA(s) && RELOGIO(s) % 100 == (unsigned)ID_DE(s) % 100 && poder(s, "busca");
        if (sozinho) MODO(s) = 2, anota("olho", s, ACHAR(s), 0);
        confere_velho(s);
        if (sozinho && MODO(s) == 2) MODO(s) = 0;
        return;
    }
    struct furtivo *f = ficha(s, 1);
    int x = EM(int, s + 0xc), y = EM(int, s + 0x10);
    if (RELOGIO(s) - f->visto > 2) f->andou = 0; /* save aberto agora, ou o numero passou a outra pessoa */
    else if (f->x != x || f->y != y) f->andou = 1;
    f->x = x, f->y = y, f->visto = RELOGIO(s);
    /* a mesma conta do motor: uma chamada em cada 100 age, e uma em cada HIDE_FREQUENCY dessas joga o dado */
    int joga = RELOGIO(s) % 100 == (unsigned)ID_DE(s) % 100 && (EM(unsigned, s + 0x4e34) + 1) % (unsigned)FREQUENCIA == 0;
    if (!joga) {
        confere_velho(s);
        return;
    }
    short silencio = SILENCIO(s);
    int sombras = SOMBRAS(s), andou = f->andou, p = andou ? silencio : sombras;
    SILENCIO(s) = (short)p, SOMBRAS(s) = p, sem_claridade = andou;
    confere_velho(s);
    SILENCIO(s) = silencio, SOMBRAS(s) = sombras, sem_claridade = 0;
    f->andou = 0;
    anota(andou ? "andou" : "parado", s, p, EM(int, s + 0x4e38)); /* 1 = continua escondido */
}

static signed char (*escuro_velho)(char *);
static signed char escuro_novo(char *s) { return sem_claridade ? 0 : escuro_velho(s); }

static int lutando(char *s) {
    for (unsigned i = 0; i < sizeof LUTANDO / sizeof *LUTANDO; i++)
        if (ACAO(s) == EM(short, base + LUTANDO[i])) return 1;
    return 0;
}

static void magia(char *de, char *em, const char *nome) {
    char res[16] = {0};
    novonome(res, nome);
    lanca(de, res, em, 0, 0xffffffffu, 0, 1, 0);
}

static int perde_destreza(int d) { return d < 15 ? 0 : d < 18 ? d - 14 : d < 21 ? 4 : d < 24 ? 5 : 6; }

static void surpreende(char *s, char *v) {
    struct furtivo *f = ficha(s, 0);
    if (!f || f->gasto || !INVISIVEL(s) || RELOGIO(s) - f->visto > 100u * (unsigned)FREQUENCIA) return;
    f->gasto = 1;
    if (lutando(v) || ve_invisivel(v)) {
        anota("atento", v, ACAO(v), 0);
        return;
    }
    int d = d100(), p = SILENCIO(s);
    anota(d <= p ? "surpreende" : "percebeu", v, p, d);
    if (d > p) return;
    char nome[9];
    snprintf(nome, sizeof nome, "UVSURPR%d", perde_destreza(DESTREZA(v)));
    magia(s, v, nome);
}

static struct { int quem, vitima, cheia; unsigned visto, quando; } pung[16]; /* visto = relogio do ladrao; quando = relogio da vitima */
static struct { char nome[9]; } hist[4096];
static int nhist = -1;

static int de_historia(char *item) {
    if (nhist < 0) {
        char l[32];
        FILE *f = fopen("override/uvhistor.txt", "r");
        nhist = 0;
        while (f && nhist < 4096 && fgets(l, sizeof l, f))
            if (sscanf(l, "%8s", hist[nhist].nome) == 1) nhist++;
        if (f) fclose(f);
    }
    char nome[9] = {0};
    memcpy(nome, item + 0x10, 8);
    for (int i = 0; i < nhist; i++)
        if (!strcasecmp(hist[i].nome, nome)) return 1;
    return !nhist; /* sem a lista, nada sai */
}

static int sai(char *s, char *v, int k, int arma, int lanca_de) {
    char *i = LUGAR(v, k);
    int pede;
    if (!i || k == arma || k == lanca_de || k == 1 || k == 3 || k == 7 || k == 8 || k == 10 || EM(int, i + 0x24) & 10) return 0;
    pede = EXIGE(JOGO, k);
    return pede && EM(short, s + 0x1120 + 0x3c) >= pede && MARCAS_ITEM(i) & 4 && TIPO_ITEM(i) != 0x24 && !de_historia(i);
}

static void punga(char *s, char *v, char *arma, int hab) {
    char *a = ATRIB(s), *era[LUGARES];
    int k, n = 0, cheia = 1, livre = 0, minha = PUNGA(s), dela = PUNGA(v);
    if (minha <= 0 || EM(short, s + 0x1120 + 0x3c) <= 0 || s == v || !AREA(s) || AREA(s) != AREA(v) || RETRATO(JOGO, ID_DE(s)) == -1 || RETRATO(JOGO, ID_DE(v)) != -1) return;
    if (EM(int, a + 0xb1c) || EM(int, v + 0x51d8) || EM(int, ATRIB(v)) & 0x800 || EM(int, ATRIB(v) + 0x1b0) != -1) return; /* armadura que nao deixa; vitima morta ou copia ilusoria */
    unsigned char *h = HABILIDADE(arma, hab);
    if (!h || h[0] != 1 || MARCAS_ITEM(arma) & 2 || LUGAR(s, 9)) return; /* corpo a corpo e a outra mao livre */
    int aqui[2] = {EM(int, s + 0xc) / 16, EM(int, s + 0x10) / 12}, la[2] = {EM(int, v + 0xc) / 16, EM(int, v + 0x10) / 12};
    if (ENTRE(aqui, la) > 2 || !ENXERGA(AREA(s), v + 0xc, s + 0xc, s + 0x3c01, 0, (short)(EM(unsigned char, s + 0x52d8) << 5))) return; /* mais longe o motor manda andar e estraga o ataque */
    for (k = 0; k < 16; k++) {
        if (pung[k].quem == ID_DE(s)) livre = k;
        if (pung[k].quem && pung[k].vitima == ID_DE(v) && RELOGIO(v) - pung[k].quando < 15) return; /* o item de outro ainda esta saindo dela */
    }
    if (pung[livre].quem != ID_DE(s))
        for (livre = k = 0; k < 16; k++)
            if (!pung[k].quem || (pung[livre].quem && RETRATO(JOGO, pung[k].quem) == -1)) livre = k;
    if (pung[livre].quem == ID_DE(s) && RELOGIO(s) - pung[livre].visto < 100) return;
    int naarma = EM(unsigned char, v + 0x10f8), lancador = LANCADOR(v, naarma, EM(short, v + 0x10fa));
    for (k = 0; k < LUGARES; k++) n += sai(s, v, k, naarma, lancador);
    if (!n) return; /* nada a tirar: nem tenta, senao o aviso do motor voltaria a cada rodada */
    for (k = MOCHILA; k < MOCHILA + EM(short, base + 0xacc2f4); k++) cheia &= !!LUGAR(s, k);
    int avisou = pung[livre].quem == ID_DE(s) && pung[livre].cheia;
    pung[livre].quem = ID_DE(s), pung[livre].vitima = ID_DE(v), pung[livre].visto = RELOGIO(s), pung[livre].quando = RELOGIO(v), pung[livre].cheia = cheia;
    if (cheia && avisou) return;
    int d = d100(), chance = minha - dela, nivel = NIVEL(ATRIB(v), CLASSE(v));
    if (dela == 255 || d > chance) {
        int notou = d >= 100 - 3 * nivel;
        anota(notou ? "punga-notada" : "punga-falhou", s, chance, d);
        if (notou) magia(v, v, "UVPUNGA");
        return;
    }
    for (k = 0; k < LUGARES; k++) {
        era[k] = LUGAR(v, k);
        if (era[k] && k != naarma && k != lancador && !sai(s, v, k, naarma, lancador)) LUGAR(v, k) = 0;
    }
    char lado = EM(char, v + 0x38), *antes[LUGARES];
    int na_v = PUNGA(v), ouro = EM(int, base + CHANCE_OURO);
    memcpy(antes, s + 0xfc0, sizeof antes);
    EM(char, v + 0x38) = (char)128, PUNGA(v) = -1000, EM(int, base + CHANCE_OURO) = 1 << 20;
    F(int, ROUBA, char *, char *)(s, v);
    EM(char, v + 0x38) = lado, PUNGA(v) = (short)na_v, EM(int, base + CHANCE_OURO) = ouro;
    memcpy(v + 0xfc0, era, sizeof era); /* o motor so tira por mensagem, depois: aqui dentro ninguem mexe nos lugares dela */
    int lugar = -1;
    for (k = 0; k < LUGARES; k++)
        if (!antes[k] && LUGAR(s, k)) lugar = k;
    anota(lugar >= 0 ? "punga-tirou" : cheia ? "punga-cheia" : "punga-nada", s, chance, d);
    if (lugar >= 0 && getenv("UVPERICIAS_LOG")) {
        char nome[24] = "item ";
        memcpy(nome + 5, LUGAR(s, lugar) + 0x10, 8);
        anota(nome, v, lugar, n);
    }
}

static unsigned char (*golpe_velho)(char *, char *, void *, int, int *, int);
static unsigned char golpe_novo(char *s, char *v, void *arma, int hab, int *r, int mao) {
    if (s && v) surpreende(s, v);
    unsigned char acertou = golpe_velho(s, v, arma, hab, r, mao);
    if (acertou && s && v && arma) {
        struct poder *r = poder(s, "preciso");
        unsigned char *h = HABILIDADE(arma, hab);
        if (r && h && h[0] == 1 && !(MARCAS_ITEM(arma) & 2) && !LUGAR(s, 9)) magia(s, v, r->magia), anota("preciso", s, r->nivel, 0);
        if ((r = poder(s, "caca")) && gravado(s, CACA, 0) && predileto(s, v)) magia(s, v, r->magia), anota("caca", s, 0, 0);
        punga(s, v, arma, hab);
    }
    return acertou;
}

static void salto(unsigned char *p, const void *alvo) { /* 13 bytes: movabs r11, alvo; jmp r11 */
    uintptr_t a = (uintptr_t)alvo;
    p[0] = 0x49, p[1] = 0xbb;
    memcpy(p + 2, &a, 8);
    p[10] = 0x41, p[11] = 0xff, p[12] = 0xe3;
}

static int troca(uintptr_t onde, const void *alvo) {
    uintptr_t pag = onde & ~4095ul;
    if (mprotect((void *)pag, 8192, PROT_READ | PROT_WRITE | PROT_EXEC)) return 0;
    salto((unsigned char *)onde, alvo);
    mprotect((void *)pag, 8192, PROT_READ | PROT_EXEC);
    return 1;
}

static int acha(struct dl_phdr_info *i, size_t n, void *certo) { /* o primeiro e sempre o executavel */
    (void)n;
    for (int k = 0; k < i->dlpi_phnum; k++) {
        const ElfW(Phdr) *p = &i->dlpi_phdr[k];
        if (p->p_type != PT_NOTE) continue;
        for (const char *q = (const char *)(i->dlpi_addr + p->p_vaddr), *f = q + p->p_memsz; q + 12 < f;) {
            const ElfW(Nhdr) *h = (const void *)q;
            const char *nome = q + 12, *d = nome + ((h->n_namesz + 3) & ~3u);
            if (h->n_type == NT_GNU_BUILD_ID && h->n_descsz == 20 && !memcmp(nome, "GNU", 4) && !memcmp(d, ID, 20)) *(int *)certo = 1;
            q = d + ((h->n_descsz + 3) & ~3u);
        }
    }
    base = i->dlpi_addr;
    return 1;
}

__attribute__((constructor)) static void entra(void) {
    static const struct { int onde, n; unsigned char b[16]; void *novo, *velho; } G[] = { /* inicios que se copiam sem conserto: nenhum endereco relativo */
        {ESCONDE, 14, {0xf3, 0x0f, 0x1e, 0xfa, 0x55, 0x48, 0x89, 0xe5, 0x41, 0x57, 0x41, 0x56, 0x41, 0x55}, (void *)esconde_novo, &esconde_velho},
        {CONFERE, 14, {0xf3, 0x0f, 0x1e, 0xfa, 0x55, 0x48, 0x89, 0xe5, 0x41, 0x57, 0x41, 0x56, 0x41, 0x55}, (void *)confere_novo, &confere_velho},
        {ESCURO, 15, {0xf3, 0x0f, 0x1e, 0xfa, 0x41, 0x55, 0x48, 0x8d, 0x77, 0x0c, 0x41, 0x54, 0x49, 0x89, 0xfc}, (void *)escuro_novo, &escuro_velho},
        {GOLPE, 16, {0xf3, 0x0f, 0x1e, 0xfa, 0x55, 0x48, 0x89, 0xe5, 0x41, 0x57, 0x41, 0x56, 0x4c, 0x8d, 0x7d, 0xa0}, (void *)golpe_novo, &golpe_velho},
        {RECEBE, 16, {0xf3, 0x0f, 0x1e, 0xfa, 0x41, 0x57, 0x41, 0x56, 0x41, 0x89, 0xce, 0x41, 0x55, 0x41, 0x89, 0xd5}, (void *)recebe_novo, &recebe_velho}};
    enum { N = sizeof G / sizeof *G };
    int certo = 0;
    dl_iterate_phdr(acha, &certo);
    if (!certo) return;
    for (int i = 0; i < N; i++)
        if (memcmp((void *)(base + G[i].onde), G[i].b, G[i].n)) return;
    static const unsigned char TEMPO_ERA[] = {0xf3, 0x0f, 0x1e, 0xfa, 0x48, 0x83, 0xec, 0x28, 0x8b, 0x97, 0xcc, 0x00, 0x00, 0x00}; /* trocada inteira: nao precisa do inicio velho */
    if (memcmp((void *)(base + TEMPO), TEMPO_ERA, sizeof TEMPO_ERA)) return;
    unsigned char *t = mmap(0, 4096, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    if (t == MAP_FAILED) return;
    for (int i = 0; i < N; i++) {
        memcpy(t + 64 * i, G[i].b, G[i].n);
        salto(t + 64 * i + G[i].n, (void *)(base + G[i].onde + G[i].n));
        *(void **)G[i].velho = t + 64 * i;
    }
    mprotect(t, 4096, PROT_READ | PROT_EXEC);
    for (int i = 0; i < N; i++)
        if (!troca(base + G[i].onde, G[i].novo)) return;
    if (!troca(base + TEMPO, (void *)demora_nova)) return;
    if (mprotect((void *)((base + CHANCE_OURO) & ~4095ul), 4096, PROT_READ | PROT_WRITE)) nhist = 0; /* sem escrever ali, nada de punga: sem lista nada sai */
    anota("entrou", 0, N, 0);
}
