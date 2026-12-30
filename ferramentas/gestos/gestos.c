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
 * UVGESTOS_LOG=arquivo anota cada mudanca (so para a prova). */
#define _GNU_SOURCE
#include <elf.h>
#include <link.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <sys/mman.h>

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
/* CVidCell */
#define RECURSO 0x108
#define NOME 0x110
#define QUADRO(f) EM(short, (f) + 0x118)
#define CICLO(f) EM(unsigned short, (f) + 0x11a)
#define PRONTO(f) EM(void *, (f) + 0x128)
#define GUARDA 45 /* ticks: tres segundos de jogo depois da ultima pose de luta */

static FILE *diario;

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

struct guardado { uint64_t de, nome; char *fig; };
static struct guardado feito[4096];

static char *desenho(char *f) { /* a figura da arma na mao -> a do arquivo dela guardada, ou 0 */
    uint64_t de = EM(uint64_t, f + NOME);
    if (!de) return 0;
    unsigned h = (de * 0x9e3779b97f4a7c15ull) >> 52;
    for (int k = 0; k < 4096; k++, h = (h + 1) & 4095) {
        struct guardado *g = &feito[h];
        if (g->de == de) return g->fig;
        if (g->de) continue;
        char n[9] = {0};
        memcpy(n, &de, 8);
        size_t t = strlen(n);
        g->de = de;
        if (nlista < 0) le_lista();
        if (t < 7 || t > 8 || strcasecmp(n + t - 2, "G1")) return 0;
        char chave[8] = {0};
        memcpy(chave, n, t - 2);
        if (!nlista || !bsearch(chave, lista, nlista, 8, ordem)) return 0;
        n[t - 2] = 'G', n[t - 1] = 'D';
        for (size_t i = 0; i < t; i++) if (n[i] >= 'A' && n[i] <= 'Z') n[i] += 32; /* CResRef guarda minusculas ou maiusculas conforme veio; segue o original abaixo */
        if (((char *)&de)[0] >= 'A' && ((char *)&de)[0] <= 'Z') for (size_t i = 0; i < t; i++) if (n[i] >= 'a' && n[i] <= 'z') n[i] -= 32;
        memcpy(&g->nome, n, 8);
        char *c = calloc(1, 0x138);
        if (!c) return 0;
        figura_nova(c, g->nome);
        if (EM(void *, c + RECURSO)) g->fig = c;
        if (diario) fprintf(diario, "desenho %.8s %s\n", n, g->fig ? "ok" : "falta"), fflush(diario);
        return g->fig;
    }
    return 0;
}

static int segunda_arma(char *f) { /* CONJUNTO+LETRAS+O+G1; sem o O e escudo, que so vai para as costas de quem conjura */
    char c = ((char *)(f + NOME))[5];
    return c == 'O' || c == 'o';
}

/* ---------- em paz ou em luta, por personagem ---------- */
struct visto { char *a; unsigned luta; char paz; };
static struct visto vistos[2048];
static struct visto *de_quem(char *a) {
    unsigned h = ((uintptr_t)a >> 4) * 2654435761u >> 21;
    for (int k = 0; k < 8; k++) if (vistos[(h + k) & 2047].a == a) return &vistos[(h + k) & 2047];
    for (int k = 0; k < 8; k++) if (!vistos[(h + k) & 2047].a) { h += k; break; }
    struct visto *v = &vistos[h & 2047];
    *v = (struct visto){a, 0, 1};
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
    v->paz = paz;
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

struct antes { char *parte[5]; int com_arma, com_elmo, na_frente; struct troca a, e; int mexeu; };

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
    int ca, g = grupo(f, a, &ca);
    if (g < 0) return;
    if (!ca && g >= f->dano && g <= f->chao) return; /* dano, queda e chao: como o motor faz */
    if (!ca && !de_quem(a)->paz) return;
    char *arma = a + f->arma_g1, *corpo = EM(char *, a + f->parte[CORPO]), *nova = EM(void *, a + f->parte[ARMA]) ? desenho(arma) : 0;
    if (!nova) return;
    int d = DIRECAO(a), direita = d > ULTIMA_DIRECAO(a);
    if (d < 0 || d > 15) return;
    if (direita && (f == &N || ESPELHA)) d = 16 - d, direita = 0;
    int q = QUADRO(corpo), dirs = f == &N ? 9 : 16;
    if (d >= dirs) return;
    if (f == &N) { /* a fila do GD: os grupos do G1 e, em seguida, os do CA */
        for (int c = d; c < (ca ? 99 : 9 * g); c += 9) q += comprimento(arma, c);
        if (ca) for (int c = d; c < 9 * g; c += 9) q += comprimento(corpo, c);
    } else if (!(d & 1)) { /* o mesmo, contado no corpo: o mangual antigo tem outra conta de quadros */
        char *g1 = a + (direita ? f->g1e : f->g1);
        for (int c = d / 2; c < (ca ? 72 : 8 * g); c += 8) q += comprimento(g1, c);
        if (ca) for (int c = d / 2; c < 8 * g; c += 8) q += comprimento(corpo, c);
    } else if (corpo != a + f->w2 && corpo != a + f->w2e) return; /* direcao impar so tem quadro andando */
    int atras = comprimento(nova, d) > 0;
    *b = (struct antes){.com_arma = COM_ARMA(a), .com_elmo = COM_ELMO(a), .na_frente = ARMA_NA_FRENTE(a), .mexeu = 1};
    for (int i = CORPO; i <= ARMA; i++) b->parte[i] = EM(char *, a + f->parte[i]);
    char *escudo = b->parte[ESCUDO], *outra = escudo && (ca || segunda_arma(a + f->escudo_g1)) ? desenho(a + f->escudo_g1) : 0, *elmo = b->com_elmo ? b->parte[ELMO] : 0;
    int atras2 = outra && comprimento(outra, d) > 0;
    if (outra) {
        veste(&b->e, a + f->escudo_g1, outra, atras2 ? d : dirs + d, q);
        escudo = a + f->escudo_g1;
    } else if (!b->com_arma) escudo = 0; /* conjurando, o motor esconde o escudo; o que nao tem desenho guardado continua assim */
    veste(&b->a, arma, nova, atras ? d : dirs + d, q);
    COM_ARMA(a) = COM_ELMO(a) = 1;
    EM(char *, a + f->parte[ESCUDO]) = escudo, EM(char *, a + f->parte[ELMO]) = elmo, EM(char *, a + f->parte[ARMA]) = arma;
    if (!desenhando) return; /* para medir, a ordem nao importa, e a altura do corpo se le na figura do corpo */
    /* a ordem certa, de tras para a frente: o que fica atras do corpo, corpo, elmo, armas na frente e o escudo, que esta na mao e cobre a cintura */
    char *l[4];
    int n = 0, na_mao = escudo && !outra, longe = na_mao && f == &V && d >= 8; /* no corpo antigo, de costas e do lado direito, o escudo fica atras do corpo */
    if (longe) l[n++] = escudo;
    if (atras) l[n++] = arma;
    if (atras2) l[n++] = escudo;
    int antes = n;
    l[n++] = corpo;
    if (na_mao && !longe && d == 8) l[n++] = escudo; /* de costas o motor poe o escudo antes do elmo */
    if (elmo) l[n++] = elmo;
    if (!atras) l[n++] = arma;
    if ((outra && !atras2) || (na_mao && !longe && d != 8)) l[n++] = escudo;
    if (arruma(f, a, d, l, n, corpo)) return;
    for (int i = antes; i > 0; i--) l[i] = l[i - 1]; /* cor propria e muita coisa atras: o corpo vai primeiro e o resto sai por cima dele */
    l[0] = corpo;
    if (!arruma(f, a, d, l, n, corpo)) tira(f, a, b); /* nem assim: fica como o motor faz, com a arma na mao */
}

static void tira(const struct forma *f, char *a, struct antes *b) {
    if (!b->mexeu) return;
    despe(&b->a), despe(&b->e);
    for (int i = CORPO; i <= ARMA; i++) EM(char *, a + f->parte[i]) = b->parte[i];
    COM_ARMA(a) = b->com_arma, COM_ELMO(a) = b->com_elmo, ARMA_NA_FRENTE(a) = b->na_frente;
    b->mexeu = 0;
}

typedef void desenha_t(char *, void *, void *, void *, void *, void *, unsigned, unsigned, void *, int, int, int, unsigned char, char *);
typedef uint64_t mede_t(char *, void *, void *, int);
static desenha_t *desenha_n, *desenha_v;
static mede_t *mede_n, *mede_v;
#define GANCHOS(F, desenha, mede) \
    static void desenha##_novo(char *a, void *v, void *m, void *r, void *p, void *q, unsigned u, unsigned w, void *c, int x, int y, int z, unsigned char h, char *s) { \
        struct antes b; \
        poe(&F, a, &b, 1); \
        desenha(a, v, m, r, p, q, u, w, c, x, y, z, h, s); \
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
        {MEDE_V, 14, {0xf3, 0x0f, 0x1e, 0xfa, 0x41, 0x56, 0x41, 0x55, 0x41, 0x54, 0x49, 0x89, 0xf4, 0x55}, (void *)mede_v_novo, &mede_v}};
    enum { N = sizeof G / sizeof *G };
    int certo = 0;
    dl_iterate_phdr(acha, &certo);
    if (!certo) return;
    for (int i = 0; i < N; i++)
        if (memcmp((void *)(base + G[i].onde), G[i].b, G[i].n)) return;
    if (getenv("UVGESTOS_LOG")) diario = fopen(getenv("UVGESTOS_LOG"), "a");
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
