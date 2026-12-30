/* gestos.c - P125: o que o personagem faz e carrega, visto no corpo dele. SO MEXE NO DESENHO: nenhuma regra, tempo, dado ou save passa por aqui.
 *
 * Entra por LD_PRELOAD, ao lado das outras (nao divide funcao com nenhuma). So age no executavel do BuildID abaixo e so depois de conferir os bytes que troca.
 * Compilar, conferir e testar: ferramentas/gestos.py. O que o motor permite e o que se decidiu: docs/GESTOS.md
 *
 * Arma guardada. O motor (CGameAnimationTypeCharacter) tem quatro figuras por personagem, na ordem em que as desenha: corpo, elmo, escudo e arma. A arma esta sempre na
 *   mao, em paz ou em luta, e some enquanto se conjura. Aqui, em paz e ao conjurar, a figura da arma aponta para outro arquivo so durante o desenho: o CONJUNTO+LETRAS+GD do
 *   guardadas.py, com ela nas costas ou na cintura; o escudo vai as costas so ao conjurar. Como e a mesma figura, a cor do item e o brilho vem juntos. Depois do desenho tudo volta ao que era.
 *   Em luta = golpeando, atirando, levando dano ou com ordem de atacar, agora ou ha menos de GUARDA ticks do relogio do jogo (a pausa nao conta). A pose de guarda nao
 *   serve de sinal: o motor deixa a pessoa nela tambem em paz (29/12, visto em partida).
 * Varinha, pocao e pergaminho (P185, P186). Quem usa um deles, parado, toma por instantes a pose de um arquivo que o corpo ja tem (tiro de arco, de besta, conjurar) com o objeto na mao, do
 *   icone do item; a arma vai ao corpo. O uso e do motor, no tempo dele: aqui so se anota quem usou o que. Andar, golpear, levar dano ou conjurar vencem a pose na hora. Desenhos e
 *   lugares da mao: usadas.py (uvusar.txt, uvmaos.bin, UVUSnnnn).
 * Pergaminho que lanca magia (P357). O motor le o pergaminho e, em seguida, faz a pessoa conjurar. Conjuracao que comeca logo depois de um pergaminho e dele: ele flutua diante da pessoa,
 *   abaixo do brilho e aberto para quem olha a tela (ciclo FLUTUA do desenho), ate ela acabar; de costas o corpo o taparia, e ele fica ao lado. Magia da memoria nao tem pergaminho antes, e nao mostra nada.
 * Arremesso (P347). O motor joga toda arma com o golpe de cima (movimento 8), embora o reves e a estocada ja estejam carregados. Aqui, logo depois de ele comecar o movimento, as figuras passam ao
 *   golpe sorteado pelos tres pesos do ataque de longe do item (golpes_no_arremesso.tph). O movimento continua a ser o 8 para o motor: tempo, som e hora de soltar a arma nao mudam. O sorteio e daqui,
 *   e nao gasta numero do jogo.
 * UVGESTOS_LOG=arquivo anota cada mudanca em arquivo.PID (um por partida), e UVGESTOS_CEGA=1 anota sem mudar o desenho (so para a prova). */
#define _GNU_SOURCE
#include <elf.h>
#include <link.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <sys/mman.h>
#include <unistd.h>

static const unsigned char ID[20] = {0x42, 0x47, 0x82, 0x1a, 0x11, 0x69, 0x2c, 0xc5, 0xa3, 0xe5, 0xa2, 0xa5, 0x5b, 0x72, 0x12, 0x54, 0xf0, 0xb1, 0x04, 0xeb};
static uintptr_t base;
#define EM(t, d) (*(t *)((char *)(d)))
#define F(ret, desloc, ...) ((ret(*)(__VA_ARGS__))(base + (desloc)))

#define DESENHA 0x401650 /* CGameAnimationTypeCharacter::Render */
#define MEDE 0x3e2d30    /* CGameAnimationTypeCharacter::CalculateFxRect */
#define DESENHA_V 0x401de0 /* as mesmas duas em CGameAnimationTypeCharacterOld, os corpos do Baldur's Gate 1 */
#define MEDE_V 0x3e30d0
#define ESPELHA EM(int, base + 0xdcbb18) /* CGameAnimationType::MIRROR_BAM: 0 = o corpo antigo usa os arquivos E, do lado direito */
#define figura_nova F(void, 0x5ba4a0, char *, uint64_t)          /* CVidCell::CVidCell(CResRef) */
#define comprimento F(short, 0x5babe0, char *, unsigned short)   /* CVidCell::GetSequenceLength */
#define RELOGIO(s) EM(unsigned, (s) + 0x3a4)
#define ACAO(s) EM(short, (s) + 0x3f8)
#define USA 0x441490       /* CGameSprite::UseItem */
#define USA_PONTO 0x442d40 /* CGameSprite::UseItemPoint */
#define GASTA 0x440670     /* CGameSprite::CheckIfUsedUp: na hora do uso, com o item ainda vivo */
#define MOVE 0x467aa0      /* CGameSprite::SetSequence */
#define MOVE_N 0x3e1060    /* CGameAnimationTypeCharacter::SetSequence */
#define MOVE_V 0x3de820    /* o mesmo em CGameAnimationTypeCharacterOld */
#define ataque_do_item F(char *, 0x232970, char *, int) /* CItem::GetAbility */
#define MOVIMENTO(s) EM(short, (s) + 0x46f8)
#define NA_MAO(s) EM(char *, (s) + 0xfc0 + 8 * EM(unsigned char, (s) + 0x10f8))
#define ATAQUE(s) EM(short, (s) + 0x10fa)
enum { ATIRA = 8, REVES = 12, ESTOCADA = 13 };
#define ESPERA(s) EM(short, (s) + 0x3ec)
#define ITEM(s) EM(char *, (s) + 0x4ad0)
#define LIBERADO(s) EM(int, (s) + 0x497c) /* 0 = a rodada ainda esta ocupada: o motor segura o uso, e a pose espera com ele */
#define FIGURAS(s) EM(char *, (s) + 0x3c28)
#define FEITO EM(short, base + 0xabf84c)
#define ERRO EM(short, base + 0xabf846)
static const int ATACANDO[] = {0xad22b0, 0xad2208, 0xad2200, 0xad21f2, 0xad21b8}; /* Attack, GroupAttack, AttackNoSound, AttackOneRound, AttackReevaluate */

/* onde mora cada coisa em CGameAnimationTypeCharacter (N) e em CGameAnimationTypeCharacterOld (V): a figura em uso de cada parte e a de cada arquivo */
enum { VAZIA, CORPO, ELMO, ESCUDO, ARMA };
struct forma {
    int parte[5];                          /* pela ordem acima */
    int g1, g1e, w2, w2e, ca, cae;         /* figuras do corpo; 0 = esta forma nao tem */
    int arma_g1, escudo_g1, direcao, com_arma, com_elmo, na_frente, ultima;
    int por_grupo, dano, chao;             /* ciclos por movimento do G1; do dano ao chao o motor fica como e */
};
static const struct forma N = {{0, 0xd00, 0x1db0, 0x1888, 0x1360}, 0xd10, 0, 0, 0, 0xe48, 0, 0x1370, 0x1898, 0x240a, 0x240c, 0x2414, 0x241c, 0x2425, 9, 4, 6},
                          V = {{0, 0xcf8, 0x34e8, 0x2868, 0x1be8}, 0xd10, 0xe48, 0xf80, 0x10b8, 0x11f0, 0x1328, 0x1c00, 0x2880, 0x528a, 0x528c, 0x5294, 0x529c, 0x52a5, 8, 5, 7};
#define DIRECAO(a) EM(short, (a) + f->direcao)
#define COM_ARMA(a) EM(int, (a) + f->com_arma)
#define COM_ELMO(a) EM(int, (a) + f->com_elmo)
#define ARMA_NA_FRENTE(a) EM(int, (a) + f->na_frente)
#define ULTIMA_DIRECAO(a) EM(unsigned char, (a) + f->ultima) /* dai em diante e espelho, ou o arquivo E no corpo antigo */
#define PALETA_PROPRIA(a) EM(int, (a) + 0xba8)
#define SOMBRA_V(a) EM(char *, (a) + 0x43d0) /* o corpo antigo tem a sombra em figura a parte, desenhada sempre; o novo a traz no proprio corpo */
/* CVidCell */
#define RECURSO 0x108
#define NOME 0x110
#define QUADRO(f) EM(short, (f) + 0x118)
#define CICLO(f) EM(unsigned short, (f) + 0x11a)
#define PRONTO(f) EM(void *, (f) + 0x128)
#define GUARDA 45 /* ticks: tres segundos de jogo depois da ultima pose de luta */

static FILE *diario;
static int cega; /* so para a prova: anota os tempos e nao desenha nada, para comparar */

/* ---------- que armas tem desenho guardado ---------- */
static char (*lista)[8];
static int nlista = -1;
static int ordem(const void *a, const void *b) { return strncasecmp(a, b, 8); }

static void le_lista(void) {
    nlista = 0;
    FILE *f = fopen("override/uvguard.txt", "r");
    char l[32];
    if (!f) return;
    while (fscanf(f, "%31s", l) == 1) {
        if (!(nlista & 255)) {
            void *m = realloc(lista, (nlista + 256) * 8);
            if (!m) break;
            lista = m;
        }
        memset(lista[nlista], 0, 8);
        memcpy(lista[nlista++], l, strnlen(l, 8));
    }
    fclose(f);
    qsort(lista, nlista, 8, ordem);
}

/* o arquivo que troca o fim (duas letras) do nome de uma figura: a arma dela guardada (GD), o corpo e o elmo em outra pose (SA, SX, CA) */
struct outro { uint64_t de; char fim[4]; char *fig; };
static struct outro feito[8192];

static char *figura(uint64_t de, const char *fim) { /* 0 = nao ha */
    if (!de) return 0;
    uint32_t f4 = 0;
    memcpy(&f4, fim, strlen(fim));
    unsigned h = ((de ^ f4) * 0x9e3779b97f4a7c15ull) >> 51;
    for (int k = 0; k < 8192; k++, h = (h + 1) & 8191) {
        struct outro *g = &feito[h];
        if (g->de == de && !memcmp(g->fim, &f4, 4)) return g->fig;
        if (g->de) continue;
        char n[12] = {0};
        memcpy(n, &de, 8);
        size_t t = strlen(n);
        g->de = de;
        memcpy(g->fim, &f4, 4);
        if (*fim) {
            if (t < 6) return 0;
            if (!strcmp(fim, "GD")) {
                if (nlista < 0) le_lista();
                if (t < 7 || strcasecmp(n + t - 2, "G1")) return 0;
                char chave[8] = {0};
                memcpy(chave, n, t - 2);
                if (!nlista || !bsearch(chave, lista, nlista, 8, ordem)) return 0;
            }
            strcpy(n + t - 2, fim);
            if (strlen(n) > 8) return 0;
            if (n[0] >= 'a' && n[0] <= 'z') for (char *p = n + t - 2; *p; p++) *p |= 32; /* CResRef guarda minusculas ou maiusculas conforme veio: segue o original */
        }
        uint64_t nome;
        memcpy(&nome, n, 8);
        char *c = calloc(1, 0x138);
        if (!c) return 0;
        figura_nova(c, nome);
        if (EM(void *, c + RECURSO)) g->fig = c;
        if (diario) fprintf(diario, "desenho %.8s %s\n", n, g->fig ? "ok" : "falta"), fflush(diario);
        return g->fig;
    }
    return 0;
}
static char *desenho(char *f) { return figura(EM(uint64_t, f + NOME), "GD"); } /* a figura da arma na mao -> a dela guardada, ou 0 */

/* ---------- o que se usa com a mao ---------- */
enum { VARINHA, BEBER, LER };
struct item { char nome[8]; uint64_t obj; int gesto; };
struct maos { char corpo[8]; signed char xy[3][16][2]; };
static struct item *itens;
static struct maos *maos;
static int nitens = -1, nmaos;
static const char *const POSE[3] = {"SA", "SX", "CA"};
/* os quadros da pose, um por tique; o ultimo fica, e so com ele o objeto aparece: antes, a mao ainda nao chegou ao lugar dele. [corpo novo, corpo antigo]. O ultimo e o FICA do usadas.py, onde a mao foi medida */
static const unsigned char SOBE[2][3][6] = {{{2, 3, 4, 5, 6, 6}, {3, 4, 5, 6, 7, 8}, {10, 11, 30, 30, 30, 30}}, {{1, 2, 3, 5, 5, 5}, {3, 4, 5, 6, 6, 6}, {0, 0, 0, 0, 0, 0}}};
static const int SOBRA[3] = {10, 24, 10}; /* tiques que a pose dura depois do uso: a pocao sai na hora, e e so aqui que se ve beber */
#define LOGO 30   /* tiques entre o uso do pergaminho e a conjuracao que e dele */
#define MINIMO 24 /* o que esperou pela rodada sai na hora: a pose dura ao menos isto */
#define FLUTUA 16 /* o ciclo do pergaminho aberto, no usadas.py */
/* o meio dele, a partir do pe, por direcao de 0 (frente) a 8 (costas). O brilho do motor fica a mesma altura do chao em corpo alto e baixo (33 pontos; de costas, 50), medido em p357/c e p357/d */
static const signed char EMBAIXO[9][2] = {{0, -15}, {-12, -15}, {-22, -16}, {-29, -17}, {-31, -18}, {-30, -22}, {-27, -26}, {-22, -30}, {-18, -32}};
#define RODADA 130 /* tiques depois do uso em que a conjuracao dele ja acabou de certeza: a mais longa leva 100 */
#define QUADRADO 40 /* o quadro do objeto, com o centro no meio */

static void le_usos(void) {
    nitens = 0;
    char l[64], n[16], o[16];
    int g;
    FILE *f = fopen("override/uvusar.txt", "r"), *m = fopen("override/uvmaos.bin", "rb");
    if (f && m) {
        while (fgets(l, sizeof l, f)) {
            if (sscanf(l, "%8s %8s %d", n, o, &g) != 3 || g < 0 || g > 2) continue;
            if (!(nitens & 255)) {
                void *p = realloc(itens, (nitens + 256) * sizeof *itens);
                if (!p) break;
                itens = p;
            }
            struct item *i = &itens[nitens++];
            memset(i, 0, sizeof *i);
            memcpy(i->nome, n, strlen(n)), i->gesto = g;
            if (*o != '-') memcpy(&i->obj, o, strlen(o));
        }
        fseek(m, 0, SEEK_END);
        long t = ftell(m);
        rewind(m);
        if (t > 0 && (maos = malloc(t))) nmaos = fread(maos, sizeof *maos, t / sizeof *maos, m);
        qsort(itens, nitens, sizeof *itens, ordem);
        qsort(maos, nmaos, sizeof *maos, ordem);
    }
    if (f) fclose(f);
    if (m) fclose(m);
}

static int segunda_arma(char *f) { /* CONJUNTO+LETRAS+O+G1; sem o O e escudo, que so vai para as costas de quem conjura */
    char c = ((char *)(f + NOME))[5];
    return c == 'O' || c == 'o';
}

/* ---------- em paz ou em luta, por personagem ---------- */
struct visto { char *a; unsigned luta; char paz; unsigned agora, desde, ate; struct item *usa; char conjura, flutua; short acao; }; /* agora: o relogio no ultimo desenho; desde e ate: do comeco ao fim do uso */
static struct visto vistos[2048];
static struct visto *de_quem(char *a) {
    unsigned h = ((uintptr_t)a >> 4) * 2654435761u >> 21;
    for (int k = 0; k < 8; k++) if (vistos[(h + k) & 2047].a == a) return &vistos[(h + k) & 2047];
    for (int k = 0; k < 8; k++) if (!vistos[(h + k) & 2047].a) { h += k; break; }
    struct visto *v = &vistos[h & 2047];
    *v = (struct visto){.a = a, .paz = 1};
    return v;
}

static int grupo(const struct forma *f, char *a, int *ca) { /* o movimento que o corpo mostra agora; -1 = golpe ou tiro. Grupos do G1: 0 anda, 1 e 3 em guarda, 2 parado */
    char *c = EM(char *, a + f->parte[CORPO]);
    int o = c ? c - a : 0;
    *ca = o && (o == f->ca || o == f->cae);
    if (o && (o == f->w2 || o == f->w2e)) return 0; /* o corpo antigo anda nas direcoes impares por outro arquivo */
    return o && (*ca || o == f->g1 || o == f->g1e) ? CICLO(c) / f->por_grupo : -1;
}

static void repara(const struct forma *f, char *a, char *s) { /* so depois do desenho: medida e desenho do mesmo quadro usam a mesma resposta */
    struct visto *v = de_quem(a);
    int ca, g = grupo(f, a, &ca);
    unsigned agora = RELOGIO(s);
    int luta = g < 0 || (!ca && g == f->dano);
    for (unsigned i = 0; i < sizeof ATACANDO / sizeof *ATACANDO; i++) luta |= ACAO(s) == EM(short, base + ATACANDO[i]);
    if (luta) v->luta = agora ? agora : 1;
    char paz = !v->luta || agora - v->luta > GUARDA;
    if (diario && paz != v->paz) fprintf(diario, "%u %d %s\n", agora, EM(int, s + 0x48), paz ? "guarda" : "saca"), fflush(diario);
    if (ca && !v->conjura) {
        v->flutua = v->usa && v->usa->gesto == LER && v->usa->obj && agora - v->ate <= LOGO;
        v->acao = ACAO(s);
        if (diario) fprintf(diario, "%u %d conjura%s, acao %d\n", agora, EM(int, s + 0x48), v->flutua ? " do pergaminho" : "", v->acao), fflush(diario);
    }
    if (v->flutua && (!ca || ACAO(s) != v->acao || agora - v->ate > RODADA)) { /* outra magia logo em seguida nao passa por fora da pose: quem diz que esta acabou e a acao */
        v->flutua = 0;
        if (diario) fprintf(diario, "%u %d some o pergaminho, acao %d\n", agora, EM(int, s + 0x48), ACAO(s)), fflush(diario);
    }
    v->conjura = ca;
    v->paz = paz, v->agora = agora;
}

static char *usando; /* quem esta dentro do UseItem agora */
static void marca(char *s) { /* o uso comecou, ou continua */
    char *i = ITEM(s), *a = FIGURAS(s);
    if (nitens < 0) le_usos();
    if (!i || !a || !nitens) return;
    struct item *u = bsearch(i + 0x10, itens, nitens, sizeof *itens, ordem);
    if (!u) return;
    struct visto *v = de_quem(a);
    unsigned agora = RELOGIO(s);
    if (v->usa != u || agora - v->ate > 30) {
        v->desde = agora;
        if (diario) fprintf(diario, "%u %d usa %.8s\n", agora, EM(int, s + 0x48), u->nome), fflush(diario);
    }
    v->usa = u, v->ate = agora;
}

/* ---------- a troca, so enquanto se mede ou se desenha ---------- */
struct troca { char *f; uint64_t res, nome; short quadro; unsigned short ciclo; void *pronto; };
static void veste(struct troca *t, char *f, char *g, int ciclo, int quadro) {
    *t = (struct troca){f, EM(uint64_t, f + RECURSO), EM(uint64_t, f + NOME), QUADRO(f), CICLO(f), PRONTO(f)};
    EM(uint64_t, f + RECURSO) = EM(uint64_t, g + RECURSO), EM(uint64_t, f + NOME) = EM(uint64_t, g + NOME);
    CICLO(f) = ciclo, QUADRO(f) = quadro, PRONTO(f) = 0;
}
static void despe(struct troca *t) {
    if (!t->f) return;
    EM(uint64_t, t->f + RECURSO) = t->res, EM(uint64_t, t->f + NOME) = t->nome;
    QUADRO(t->f) = t->quadro, CICLO(t->f) = t->ciclo, PRONTO(t->f) = t->pronto;
}

struct antes { char *parte[5]; int com_arma, com_elmo, na_frente; struct troca a, e, c, h; int mexeu; char *obj; int x, y, obj_atras; };

/* a pose de quem usa um objeto: o que por no lugar do corpo e do elmo, e onde fica o objeto. 0 = nao esta usando nada */
struct pose { char *corpo, *elmo, *obj; int ciclo, quadro, ca, rabo, x, y; };
static struct maos *maos_de(const struct forma *f, char *a) {
    char chave[8] = {0};
    memcpy(chave, a + f->ca + NOME, 8);
    size_t n = strnlen(chave, 8);
    if (n < 6 || !nmaos) return 0;
    chave[n - 2] = chave[n - 1] = 0;
    return bsearch(chave, maos, nmaos, sizeof *maos, ordem);
}
static int pose(const struct forma *f, char *a, int g, int d, int lado_e, struct pose *p) {
    struct visto *v = de_quem(a);
    if (!v->usa || g < 1 || g >= f->dano) return 0;
    int passou = v->agora - v->ate, t = v->agora - v->desde, q = v->usa->gesto;
    if ((passou > SOBRA[q] && t > MINIMO) || passou < -30) return 0;
    uint64_t nome = EM(uint64_t, a + f->ca + NOME);
    struct maos *m = maos_de(f, a);
    if (!m) return 0;
    char fim[4];
    snprintf(fim, sizeof fim, "%s%s", POSE[q], lado_e ? "E" : "");
    char *elmo = COM_ELMO(a) && EM(char *, a + f->parte[ELMO]) ? a + f->parte[ELMO] + (f->g1 - f->parte[CORPO]) : 0;
    *p = (struct pose){figura(nome, fim), elmo ? figura(EM(uint64_t, elmo + NOME), fim) : 0, v->usa->obj ? figura(v->usa->obj, "") : 0, f == &N ? d : d / 2,
                       SOBE[f == &V][q][t < 0 ? 0 : t > 5 ? 5 : t], q == LER, 0, m->xy[q][d][0], m->xy[q][d][1]};
    if (p->quadro != SOBE[f == &V][q][5]) p->obj = 0;
    return !!p->corpo;
}

/* as vagas, na ordem em que o motor as desenha, por direcao: [frente] = a arma sai por ultimo (o motor le ARMA_NA_FRENTE so de lado) */
static const unsigned char *vagas(const struct forma *f, int d, int frente) {
    static const unsigned char RESTO[4] = {CORPO, ELMO, ESCUDO, ARMA}, LADO[4] = {ARMA, CORPO, ELMO, ESCUDO}, COSTAS_N[4] = {ARMA, CORPO, ESCUDO, ELMO},
                               COSTAS_V[4] = {ESCUDO, ARMA, CORPO, ELMO}, DIREITA[4] = {ESCUDO, CORPO, ELMO, ARMA};
    if (d < 3) return RESTO;
    if (d < 8) return frente ? RESTO : LADO;
    if (f == &N) return COSTAS_N;
    return d > 8 && !frente ? DIREITA : COSTAS_V; /* do lado direito o motor le ARMA_NA_FRENTE ao contrario */
}

static int arruma(const struct forma *f, char *a, int d, char **l, int n, char *corpo) { /* poe as n figuras de l nas vagas sem mudar a ordem. 0 = nao cabe */
    for (int frente = 0; frente < 2; frente++) {
        const unsigned char *v = vagas(f, d, frente);
        for (int justo = 1; justo >= !!PALETA_PROPRIA(a); justo--) /* de preferencia o corpo na vaga dele; com cor propria, so nela */
            for (int m = 1; m < 16; m++) {
                if (__builtin_popcount(m) != n) continue;
                char *p[5] = {0};
                for (int i = 0, k = 0; i < 4; i++) if (m >> i & 1) p[v[i]] = l[k++];
                if (justo ? p[CORPO] != corpo : !p[CORPO]) continue; /* a vaga do corpo e a unica que o motor nao deixa vazia */
                for (int i = CORPO; i <= ARMA; i++) EM(char *, a + f->parte[i]) = p[i];
                if (d > 2 && d != 8) ARMA_NA_FRENTE(a) = frente;
                return 1;
            }
    }
    return 0;
}

static void tira(const struct forma *, char *, struct antes *);
static void poe(const struct forma *f, char *a, struct antes *b, int desenhando) {
    memset(b, 0, sizeof *b);
    if (cega) return;
    int ca, g = grupo(f, a, &ca);
    if (g < 0) return;
    if (!ca && g >= f->dano && g <= f->chao) return; /* dano, queda e chao: como o motor faz */
    int d = DIRECAO(a), direita = d > ULTIMA_DIRECAO(a), espelho = direita;
    struct pose u = {0};
    if (!ca && d >= 0 && d < 16) {
        int e = direita && f == &V && !ESPELHA;
        if (f == &N || !(d & 1)) pose(f, a, g, direita && !e ? 16 - d : d, e, &u);
    }
    if (!ca && !u.corpo && !de_quem(a)->paz) return;
    char *arma = a + f->arma_g1, *corpo = EM(char *, a + f->parte[CORPO]), *nova = EM(void *, a + f->parte[ARMA]) ? desenho(arma) : 0;
    struct visto *v = de_quem(a);
    char *solto = ca && v->conjura && v->flutua ? figura(v->usa->obj, "") : 0;
    if (!nova && !u.corpo && !solto) return;
    if (d < 0 || d > 15) return;
    if (direita && (f == &N || ESPELHA)) d = 16 - d, direita = 0;
    int q = QUADRO(corpo), dirs = f == &N ? 9 : 16;
    if (d >= dirs) return;
    if (direita && f == &V) espelho = 0;
    if (u.corpo) { /* o fim da fila do GD: SA e depois SX; o que se le com o CA conta como conjurar */
        q = u.quadro;
        if (nova && u.ca) {
            char *g1 = f == &N ? arma : a + (direita ? f->g1e : f->g1);
            for (int c = u.ciclo; c < (f == &N ? 99 : 72); c += f->por_grupo) q += comprimento(g1, c);
        } else if (nova) {
            int n = comprimento(nova, d) + comprimento(nova, dirs + d), k = comprimento(u.corpo, u.ciclo);
            q += n - (de_quem(a)->usa->gesto == VARINHA ? 2 : 1) * k;
        }
        ca = 1;
    } else if (!nova) {
    } else if (f == &N) { /* a fila do GD: os grupos do G1 e, em seguida, os do CA */
        for (int c = d; c < (ca ? 99 : 9 * g); c += 9) q += comprimento(arma, c);
        if (ca) for (int c = d; c < 9 * g; c += 9) q += comprimento(corpo, c);
    } else if (!(d & 1)) { /* o mesmo, contado no corpo: o mangual antigo tem outra conta de quadros */
        char *g1 = a + (direita ? f->g1e : f->g1);
        for (int c = d / 2; c < (ca ? 72 : 8 * g); c += 8) q += comprimento(g1, c);
        if (ca) for (int c = d / 2; c < 8 * g; c += 8) q += comprimento(corpo, c);
    } else if (corpo != a + f->w2 && corpo != a + f->w2e) return; /* direcao impar so tem quadro andando */
    int atras = nova && comprimento(nova, d) > 0;
    *b = (struct antes){.com_arma = COM_ARMA(a), .com_elmo = COM_ELMO(a), .na_frente = ARMA_NA_FRENTE(a), .mexeu = 1};
    for (int i = CORPO; i <= ARMA; i++) b->parte[i] = EM(char *, a + f->parte[i]);
    if (u.corpo) {
        veste(&b->c, corpo, u.corpo, u.ciclo, u.quadro);
        if (u.elmo) veste(&b->h, b->parte[ELMO], u.elmo, u.ciclo, u.quadro);
        b->obj = u.obj, b->x = espelho ? -u.x : u.x, b->y = u.y, b->obj_atras = d > 4 && d < 12;
        if (u.obj) CICLO(u.obj) = d, QUADRO(u.obj) = 0, PRONTO(u.obj) = 0;
    }
    if (solto) { /* sobe e desce um pouco, para se ver que flutua */
        static const signed char SOBE_DESCE[8] = {0, 1, 2, 2, 1, 0, -1, -1};
        int l = d > 8 ? 16 - d : d, x = d > 8 ? -EMBAIXO[l][0] : EMBAIXO[l][0];
        b->obj = solto, b->x = espelho ? -x : x, b->y = EMBAIXO[l][1] - SOBE_DESCE[v->agora / 3 & 7];
        CICLO(solto) = FLUTUA, QUADRO(solto) = 0, PRONTO(solto) = 0;
    }
    char *escudo = b->parte[ESCUDO], *outra = escudo && (ca || segunda_arma(a + f->escudo_g1)) ? desenho(a + f->escudo_g1) : 0, *elmo = b->com_elmo && (!u.corpo || u.elmo) ? b->parte[ELMO] : 0;
    int atras2 = outra && comprimento(outra, d) > 0;
    if (outra) {
        veste(&b->e, a + f->escudo_g1, outra, atras2 ? d : dirs + d, q);
        escudo = a + f->escudo_g1;
    } else if (!b->com_arma || u.corpo) escudo = 0; /* conjurando, o motor esconde o escudo; o que nao tem desenho guardado continua assim */
    if (nova) veste(&b->a, arma, nova, atras ? d : dirs + d, q);
    else arma = 0;
    COM_ARMA(a) = COM_ELMO(a) = 1;
    EM(char *, a + f->parte[ESCUDO]) = escudo, EM(char *, a + f->parte[ELMO]) = elmo, EM(char *, a + f->parte[ARMA]) = arma;
    if (!desenhando) return; /* para medir, a ordem nao importa, e a altura do corpo se le na figura do corpo */
    /* a ordem certa, de tras para a frente: o que fica atras do corpo, corpo, elmo, armas na frente e o escudo, que esta na mao e cobre a cintura */
    char *l[4];
    int n = 0, na_mao = escudo && !outra, longe = na_mao && f == &V && d >= 8; /* no corpo antigo, de costas e do lado direito, o escudo fica atras do corpo */
    if (longe) l[n++] = escudo;
    if (arma && atras) l[n++] = arma;
    if (atras2) l[n++] = escudo;
    int antes = n;
    l[n++] = corpo;
    if (na_mao && !longe && d == 8) l[n++] = escudo; /* de costas o motor poe o escudo antes do elmo */
    if (elmo) l[n++] = elmo;
    if (arma && !atras) l[n++] = arma;
    if ((outra && !atras2) || (na_mao && !longe && d != 8)) l[n++] = escudo;
    if (arruma(f, a, d, l, n, corpo)) return;
    for (int i = antes; i > 0; i--) l[i] = l[i - 1]; /* cor propria e muita coisa atras: o corpo vai primeiro e o resto sai por cima dele */
    l[0] = corpo;
    if (!arruma(f, a, d, l, n, corpo)) tira(f, a, b); /* nem assim: fica como o motor faz, com a arma na mao */
}

static void tira(const struct forma *f, char *a, struct antes *b) {
    if (!b->mexeu) return;
    despe(&b->a), despe(&b->e), despe(&b->c), despe(&b->h);
    for (int i = CORPO; i <= ARMA; i++) EM(char *, a + f->parte[i]) = b->parte[i];
    COM_ARMA(a) = b->com_arma, COM_ELMO(a) = b->com_elmo, ARMA_NA_FRENTE(a) = b->na_frente;
    b->mexeu = 0, b->obj = 0;
}

typedef void desenha_t(char *, void *, void *, void *, void *, void *, unsigned, unsigned, void *, int, int, int, unsigned char, char *);
typedef uint64_t mede_t(char *, void *, void *, int);
static desenha_t *desenha_n, *desenha_v;
static mede_t *mede_n, *mede_v;
static void objeto(desenha_t *desenha, const struct forma *f, char *a, struct antes *b, void *v, void *m, int *p, unsigned u, unsigned w, void *c, int x, int y, int z, unsigned char h, char *s) {
    int r[4] = {0, 0, QUADRADO, QUADRADO}, meio[2] = {QUADRADO / 2, QUADRADO / 2}, onde[2] = {p[0] + b->x, p[1] + b->y}; /* sozinho, no lugar do corpo, com a moldura dele */
    int arma = COM_ARMA(a), elmo = COM_ELMO(a), cor = PALETA_PROPRIA(a);
    char *corpo = EM(char *, a + f->parte[CORPO]), *sombra = 0, *vazio;
    if (f == &V) { /* sem isto a sombra da pessoa sai outra vez, ao lado do objeto */
        uint64_t nome;
        memcpy(&nome, "UVVAZIO", 8);
        if (!(vazio = figura(nome, ""))) return;
        sombra = SOMBRA_V(a), SOMBRA_V(a) = vazio;
    }
    COM_ARMA(a) = COM_ELMO(a) = PALETA_PROPRIA(a) = 0, EM(char *, a + f->parte[CORPO]) = b->obj;
    desenha(a, v, m, r, onde, meio, u, w, c, x, y, z, h, s);
    COM_ARMA(a) = arma, COM_ELMO(a) = elmo, PALETA_PROPRIA(a) = cor, EM(char *, a + f->parte[CORPO]) = corpo;
    if (f == &V) SOMBRA_V(a) = sombra;
}
#define GANCHOS(F, desenha, mede) \
    static void desenha##_novo(char *a, void *v, void *m, void *r, void *p, void *q, unsigned u, unsigned w, void *c, int x, int y, int z, unsigned char h, char *s) { \
        struct antes b; \
        poe(&F, a, &b, 1); \
        if (b.obj && b.obj_atras) objeto(desenha, &F, a, &b, v, m, p, u, w, c, x, y, z, h, s); \
        desenha(a, v, m, r, p, q, u, w, c, x, y, z, h, s); \
        if (b.obj && !b.obj_atras) objeto(desenha, &F, a, &b, v, m, p, u, w, c, x, y, z, h, s); \
        tira(&F, a, &b); \
        if (s) repara(&F, a, s); \
    } \
    static uint64_t mede##_novo(char *a, void *r, void *p, int n) { \
        struct antes b; \
        poe(&F, a, &b, 0); \
        uint64_t x = mede(a, r, p, n); \
        tira(&F, a, &b); \
        return x; \
    }
GANCHOS(N, desenha_n, mede_n)
GANCHOS(V, desenha_v, mede_v)

typedef uint64_t usa_t(char *, char *), usa_ponto_t(char *);
typedef unsigned gasta_t(char *, short, short);
static usa_t *usa;
static usa_ponto_t *usa_ponto;
static gasta_t *gasta;
static void depois(char *s, short r) { if (r != FEITO && r != ERRO && ESPERA(s) > 0 && LIBERADO(s)) marca(s); } /* acabado o uso, o item pode ja nao existir */
static void mede_uso(char *s, const char *o_que, int seguido) { /* o tique do primeiro pedido e o do gasto */
    static char *quem;
    static unsigned quando;
    if (!diario) return;
    if (!seguido || s != quem || RELOGIO(s) - quando > 3) fprintf(diario, "%u %d %s\n", RELOGIO(s), EM(int, s + 0x48), o_que), fflush(diario);
    quem = s, quando = RELOGIO(s);
}
static void volta(char *s, short r) { /* como o motor respondeu, quando muda: diz por que um uso nao acabou */
    static char *quem;
    static short que;
    if (diario && (s != quem || r != que)) fprintf(diario, "%u %d volta %d espera %d livre %d\n", RELOGIO(s), EM(int, s + 0x48), r, ESPERA(s), LIBERADO(s)), fflush(diario);
    quem = s, que = r;
}
static uint64_t usa_novo(char *s, char *alvo) {
    mede_uso(s, "pede", 1);
    usando = s;
    uint64_t r = usa(s, alvo);
    usando = 0;
    return volta(s, r), depois(s, r), r;
}
static uint64_t usa_ponto_novo(char *s) {
    mede_uso(s, "pede", 1);
    usando = s;
    uint64_t r = usa_ponto(s);
    usando = 0;
    return volta(s, r), depois(s, r), r;
}
static unsigned gasta_novo(char *s, short lugar, short qual) {
    if (usando == s) mede_uso(s, "gasta", 0), marca(s);
    return gasta(s, lugar, qual);
}

/* ---------- o arremesso ---------- */
static int golpe_sorteado(const unsigned short *p, unsigned n) { /* p: os pesos do item (cima, reves, estocada, flecha, virote, bala); n: 0 a 99 */
    if (p[0] + p[1] + p[2] != 100 || p[3] || p[4] || p[5]) return ATIRA; /* arco, besta, funda, ou item sem pesos */
    return n < p[0] ? ATIRA : n < p[0] + p[1] ? REVES : ESTOCADA;
}
typedef void move_t(char *, short);
static move_t *move;
static void move_novo(char *s, short m) {
    static uint32_t sorte;
    short antes = MOVIMENTO(s);
    move(s, m);
    if (m != ATIRA || antes == ATIRA || MOVIMENTO(s) != ATIRA) return;
    char *a = FIGURAS(s), *i = NA_MAO(s);
    if (!a || !i) return;
    uintptr_t anima = EM(uintptr_t, EM(char *, a) + 0x170);
    const struct forma *f = anima == base + MOVE_N ? &N : anima == base + MOVE_V ? &V : 0;
    char *h = f ? ataque_do_item(i, ATAQUE(s)) : 0;
    if (!h || *h != 2) return;
    if (!sorte) sorte = (uint32_t)(getpid() * 2654435761u) | 1;
    sorte ^= sorte << 13, sorte ^= sorte >> 17, sorte ^= sorte << 5;
    int g = golpe_sorteado((unsigned short *)(h + 0x2c), sorte % 100);
    if (diario) fprintf(diario, "%u %d arremessa %d\n", RELOGIO(s), EM(int, s + 0x48), g), fflush(diario);
    if (g == ATIRA || cega) return;
    ((short (*)(char *, short))anima)(a, g);
    char *arma = EM(char *, a + f->parte[ARMA]);
    if (arma && !EM(void *, arma + RECURSO)) ((short (*)(char *, short))anima)(a, ATIRA); /* este corpo nao tem a arma neste golpe: ela sumiria da mao */
}

/* ---------- entrada ---------- */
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
    static const struct { int onde, n; unsigned char b[20]; void *novo, *velho; } G[] = { /* inicios que se copiam sem conserto: nenhum endereco relativo */
        {DESENHA, 15, {0xf3, 0x0f, 0x1e, 0xfa, 0x41, 0x57, 0x49, 0x89, 0xff, 0x41, 0x56, 0x41, 0x55, 0x41, 0x54}, (void *)desenha_n_novo, &desenha_n},
        {MEDE, 15, {0xf3, 0x0f, 0x1e, 0xfa, 0x41, 0x55, 0x41, 0x54, 0x49, 0x89, 0xf4, 0x55, 0x48, 0x89, 0xd5}, (void *)mede_n_novo, &mede_n},
        {DESENHA_V, 15, {0xf3, 0x0f, 0x1e, 0xfa, 0x41, 0x57, 0x41, 0x56, 0x41, 0x55, 0x49, 0x89, 0xfd, 0x41, 0x54}, (void *)desenha_v_novo, &desenha_v},
        {MEDE_V, 14, {0xf3, 0x0f, 0x1e, 0xfa, 0x41, 0x56, 0x41, 0x55, 0x41, 0x54, 0x49, 0x89, 0xf4, 0x55}, (void *)mede_v_novo, &mede_v},
        {USA, 17, {0xf3, 0x0f, 0x1e, 0xfa, 0x55, 0x48, 0x89, 0xe5, 0x41, 0x57, 0x41, 0x56, 0x41, 0x55, 0x41, 0x54, 0x53}, (void *)usa_novo, &usa},
        {USA_PONTO, 13, {0xf3, 0x0f, 0x1e, 0xfa, 0x55, 0x45, 0x31, 0xdb, 0x48, 0x89, 0xe5, 0x41, 0x57}, (void *)usa_ponto_novo, &usa_ponto},
        {GASTA, 13, {0xf3, 0x0f, 0x1e, 0xfa, 0x41, 0x57, 0x41, 0x56, 0x49, 0x89, 0xfe, 0x41, 0x55}, (void *)gasta_novo, &gasta},
        {MOVE, 15, {0xf3, 0x0f, 0x1e, 0xfa, 0x41, 0x57, 0x41, 0x56, 0x41, 0x55, 0x41, 0x54, 0x41, 0x89, 0xf4}, (void *)move_novo, &move}};
    enum { N = sizeof G / sizeof *G };
    int certo = 0;
    char nome[4096];
    dl_iterate_phdr(acha, &certo);
    if (!certo) return;
    for (int i = 0; i < N; i++)
        if (memcmp((void *)(base + G[i].onde), G[i].b, G[i].n)) return;
    if (getenv("UVGESTOS_LOG")) snprintf(nome, sizeof nome, "%s.%d", getenv("UVGESTOS_LOG"), getpid()), diario = fopen(nome, "a"), cega = !!getenv("UVGESTOS_CEGA");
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
    if (diario) fprintf(diario, "entrou\n"), fflush(diario);
}
