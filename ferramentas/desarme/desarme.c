/* desarme.c - P275: quem acha armadilha por magia, item ou dom tenta desarmar a que ja foi revelada; Dissipar Magia desfaz a magica.
 *
 * Entra por LD_PRELOAD, ao lado da convidados.so (nao divide funcao com ela). So age no executavel do BuildID abaixo e so depois de conferir os
 * bytes que troca; em qualquer outro caso nao faz nada, e o jogo roda como sem ela. Compilar e testar: ferramentas/desarme.py
 *
 * O componente 1800 da as magias o efeito 265 (gravar variavel) com um destes nomes no recurso; aqui ele vira ordem, e a variavel nunca e gravada:
 *   UVDESARM  a armadilha MECANICA revelada mais perto do ponto: quem lancou recebe a acao RemoveTraps do proprio motor, contra o objeto certo. Dado, disparo na
 *             falha e experiencia uma vez so continuam do motor. A chance e a do livro, 1d100 contra a pericia (Player's Handbook, pericias de ladrao): 10 + 3 por nivel,
 *             no maximo 60 (numero nosso). O motor soma so 1d10 e compara com a dificuldade: 34 contra 70 falharia sempre.
 *             Pericia propria maior que essa (sacerdote de Mask, 28/12/2026): o d100 e contra ela e, se passar dela, ainda vale a conta do motor. Ninguem fica pior que sem ela.
 *   UVDISSIP  a armadilha MAGICA revelada mais perto do ponto se desliga, sem experiencia: 1d20, 11 ou mais, somada a diferenca de nivel (Player's Handbook, p. 267).
 * O tipo e o nivel de cada armadilha vem de override/uvarmad.txt (armadilhas.py --tabela). Sem a linha dela, ou com dificuldade 100, ninguem mexe.
 * UVDESARME_LOG=arquivo: anota cada decisao, e UVDESARME_DADO="90 10": os d100 seguidos, o ultimo se repete (so para a prova). */
#define _GNU_SOURCE
#include <elf.h>
#include <link.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/random.h>

static const unsigned char ID[20] = {0x42, 0x47, 0x82, 0x1a, 0x11, 0x69, 0x2c, 0xc5, 0xa3, 0xe5, 0xa2, 0xa5, 0x5b, 0x72, 0x12, 0x54, 0xf0, 0xb1, 0x04, 0xeb};
static uintptr_t base;
#define EM(t, d) (*(t *)((char *)(d)))
#define F(ret, desloc, ...) ((ret(*)(__VA_ARGS__))(base + (desloc)))

#define GRAVA 0x1b9870  /* CGameEffectSetGlobal::ApplyEffect */
#define DESARMA 0x4464a0 /* CGameSprite::RemoveTraps */
#define getshare F(unsigned char, 0x2d9fe0, int, char **, int)
#define novotipo F(void, 0x519c90, void *, unsigned char, unsigned char, unsigned char, unsigned char, unsigned char, unsigned char, unsigned char, int)
#define novaacao F(void, 0x4c5640, void *, short, const void *, int, int, int)
#define poeacao F(void, 0x175490, char *, const void *) /* CGameAIBase::AddAction: fim da fila */
#define fimtipo F(void, 0x51d8a0, void *)
#define fimacao F(void, 0x1751e0, void *)
#define A_DESARMA EM(short, base + 0xad227e)
#define A_FALA EM(short, base + 0xad2196) /* DisplayString(O:Object*,I:StrRef*) */
#define FEITO EM(short, base + 0xabf84c)
#define ERRO EM(short, base + 0xabf846)
#define ID_DE(o) EM(int, (o) + 0x48)
#define AREA(o) EM(char *, (o) + 0x18)
#define NOME(o) EM(char *, (o) + 0x30)
#define PERTO 120 /* do ponto escolhido ate a borda da armadilha */

struct no { struct no *prox, *ant; intptr_t dado; };
struct arm { char area[9], nome[33]; int magica, nivel; };
static struct arm *arms;
static int narm = -1, falas[5]; /* 0 nada perto, 1 e magica, 2 desfez, 3 resistiu, 4 ninguem desarma */
static struct { int quem, alvo, pericia, finge; } tent[8]; /* finge = a pericia que faz o motor chegar ao resultado do dado */

static void anota(const char *o, const char *nome, int a, int b) {
    const char *l = getenv("UVDESARME_LOG");
    FILE *f = l ? fopen(l, "a") : 0;
    if (!f) return;
    fprintf(f, "%s %s %d %d\n", o, nome, a, b);
    fclose(f);
}

static void le_tabela(void) {
    narm = 0;
    FILE *f = fopen("override/uvarmad.txt", "r");
    if (!f) return;
    char l[160];
    int cabe = 0;
    if (!fgets(l, sizeof l, f) || sscanf(l, "falas\t%d\t%d\t%d\t%d\t%d", falas, falas + 1, falas + 2, falas + 3, falas + 4) != 5) goto fim;
    while (fgets(l, sizeof l, f)) {
        struct arm a = {0};
        char t;
        if (sscanf(l, "%8[^\t]\t%32[^\t]\t%c\t%d", a.area, a.nome, &t, &a.nivel) != 4) continue;
        a.magica = t == 'g';
        if (narm == cabe) {
            struct arm *m = realloc(arms, (size_t)(cabe = cabe ? 2 * cabe : 1024) * sizeof a);
            if (!m) break;
            arms = m;
        }
        arms[narm++] = a;
    }
fim:
    fclose(f);
}

static const struct arm *ficha(char *o) {
    char area[9] = {0};
    if (!AREA(o) || !NOME(o)) return 0;
    memcpy(area, AREA(o) + 0x204, 8);
    for (int i = 0; i < narm; i++)
        if (!strcasecmp(arms[i].area, area) && !strcasecmp(arms[i].nome, NOME(o))) return &arms[i];
    return 0;
}

/* a marca de armada do objeto; a dificuldade de desarmar vem 2 bytes antes e a de revelada, 2 depois (chao, bau e porta: lido em RemoveTraps) */
static unsigned short *marca(char *o) {
    switch (EM(unsigned char, o + 8)) {
    case 0x41: return EM(int, o + 0x580) & 0x900 ? 0 : (unsigned short *)(o + 0x5c0);
    case 0x11: return (unsigned short *)(o + 0x964);
    case 0x21: return (unsigned short *)(o + 0x648);
    }
    return 0;
}

/* SetDrawPoly(0): sem isto a armadilha desfeita continuava pintada de vermelho no chao (foto de 26/12) */
static void apaga(char *o) {
    int t = EM(unsigned char, o + 8);
    F(void, t == 0x41 ? 0x22d1b0 : t == 0x11 ? 0x19c090 : 0x1a2b50, char *, short)(o, 0);
}

static int fora(int v, int a, int b) { return v < a ? a - v : v > b ? v - b : 0; }

static long distancia(char *o, int x, int y) {
    int e = EM(int, o + 0xc), t = EM(int, o + 0x10), d = e, b = t;
    unsigned char tipo = EM(unsigned char, o + 8);
    if (tipo == 0x41 || tipo == 0x11) { /* GetBounding do chao e do bau: esquerda, topo, direita, baixo. Pelo ponto do bau, em 4 de 286 a mira no meio dele pegava o vizinho (27/12) */
        struct { int e, t, d, b; } r = ((__typeof__(r)(*)(char *))EM(void *, EM(char *, o) + 0x180))(o);
        e = r.e, t = r.t, d = r.d, b = r.b;
    }
    long dx = fora(x, e, d), dy = fora(y, t, b);
    return dx * dx + dy * dy;
}

/* a mais perto do ponto, armada e revelada; magica = 1 ou 0, -1 = qualquer uma, mesmo sem ficha */
static char *procura(char *area, int x, int y, int magica) {
    static const int LISTAS[3] = {0xc30, 0xc68, 0xca0};
    char *melhor = 0;
    long menor = (long)PERTO * PERTO + 1;
    for (int k = 0; area && k < 3; k++)
        for (struct no *n = EM(struct no *, area + LISTAS[k] + 8); n; n = n->prox) {
            char *o = 0;
            if (getshare((int)n->dado, &o, 0) || !o || AREA(o) != area) continue;
            unsigned short *m = marca(o);
            if (!m || !m[0] || !m[1]) continue;
            if (magica >= 0) {
                const struct arm *a = ficha(o);
                if (!a || a->magica != magica || m[-1] >= 100) continue;
            }
            long d = distancia(o, x, y);
            if (d < menor) menor = d, melhor = o;
        }
    return melhor;
}

static void manda(char *s, short acao, int alvo, int numero) {
    _Alignas(16) char t[64] = {0}, a[512] = {0};
    novotipo(t, 0, 0, 0, 0, 0, 0, 0, alvo);
    novaacao(a, acao, t, numero, 0, 0);
    poeacao(s, a);
    fimacao(a);
    fimtipo(t);
}

static void fala(char *s, int qual) {
    if (falas[qual] > 0) manda(s, A_FALA, ID_DE(s), falas[qual]);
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
    if (!leu) leu = 1, fixo = getenv("UVDESARME_LOG") ? getenv("UVDESARME_DADO") : 0;
    if (!fixo) return dado(100);
    char *fim;
    int v = (int)strtol(fixo, &fim, 10);
    if (*fim) fixo = fim;
    return v;
}

/* a mesma escolha que o motor faz */
#define PERICIA(s) ((short *)((s) + (EM(int, (s) + 0x4e8c) ? 0x1120 : 0x1dc0) + 0x3a))
static void tenta(char *s, int x, int y, int nivel) {
    char *o = procura(AREA(s), x, y, 0);
    if (!o) {
        char *q = procura(AREA(s), x, y, -1);
        const struct arm *a = q ? ficha(q) : 0;
        anota("nada", q ? NOME(q) : "-", x, y);
        fala(s, !q ? 0 : a && a->magica && marca(q)[-1] < 100 ? 1 : 4);
        return;
    }
    int p = 10 + 3 * nivel, k = 0;
    for (int i = 0; i < 8; i++)
        if (!tent[i].quem || tent[i].quem == ID_DE(s)) { k = i; break; }
    if (p > 60) p = 60;
    int propria = *PERICIA(s), melhor = propria > p;
    if (melhor) p = propria;
    int d = d100(), dif = marca(o)[-1], quase = dif > 11 ? dif - 11 : 0; /* quase + 1d10 nunca chega a dificuldade; perto dela falha sem disparar, longe dispara */
    tent[k].quem = ID_DE(s), tent[k].alvo = ID_DE(o), tent[k].pericia = p, tent[k].finge = d <= p ? dif + 1 : melhor || p < quase ? p : quase;
    anota(d <= p ? "acerta" : "erra", NOME(o), p, d);
    manda(s, A_DESARMA, ID_DE(o), 0);
}

static void dissipa(char *s, int x, int y, int nivel) {
    char *o = procura(AREA(s), x, y, 1);
    if (!o) return; /* a magia fez o de sempre */
    int d = dado(20), certo = d == 20 || (d != 1 && d + nivel - ficha(o)->nivel >= 11);
    anota(certo ? "desfez" : "resistiu", NOME(o), d, nivel);
    if (certo) marca(o)[0] = 0, apaga(o);
    fala(s, certo ? 2 : 3);
}

static int (*grava_velha)(char *, char *);
static int grava_nova(char *e, char *s) {
    int qual = !memcmp(e + 0x30, "UVDESARM", 8) ? 1 : !memcmp(e + 0x30, "UVDISSIP", 8) ? 2 : 0;
    if (!qual) return grava_velha(e, s);
    if (narm < 0) le_tabela();
    if (narm && s && AREA(s)) (qual == 1 ? tenta : dissipa)(s, EM(int, e + 0x88), EM(int, e + 0x8c), EM(int, e + 0xc8));
    EM(int, e + 0x114) = 1; /* cumprido: sai da lista, como no original */
    return 1;
}

static short (*desarma_velha)(char *, char *);
static short desarma_nova(char *s, char *o) {
    int k = 0;
    while (k < 8 && !(tent[k].quem == ID_DE(s) && tent[k].alvo == ID_DE(o))) k++;
    if (k == 8) return desarma_velha(s, o);
    short *p = PERICIA(s), antes = *p;
    if (tent[k].pericia > antes || tent[k].finge > antes) *p = (short)tent[k].finge;
    short r = desarma_velha(s, o);
    *p = antes;
    if (r == FEITO || r == ERRO) { /* nos outros casos ainda esta andando ate ela */
        anota("fim", NOME(o), r, tent[k].pericia);
        tent[k].quem = 0;
    }
    return r;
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
    static const unsigned char G[13] = {0xf3, 0x0f, 0x1e, 0xfa, 0x41, 0x57, 0x66, 0x0f, 0xef, 0xc0, 0x49, 0x89, 0xf7}; /* ate mov r15,rsi */
    static const unsigned char R[17] = {0xf3, 0x0f, 0x1e, 0xfa, 0x55, 0x48, 0x89, 0xe5, 0x41, 0x57, 0x4c, 0x8d, 0x3d, 0x1f, 0xcf, 0xd0, 0xff}; /* ate lea r15,[GetObjectType] */
    int certo = 0;
    dl_iterate_phdr(acha, &certo);
    if (!certo || memcmp((void *)(base + GRAVA), G, 13) || memcmp((void *)(base + DESARMA), R, 17)) return;
    unsigned char *t = mmap(0, 4096, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    if (t == MAP_FAILED) return;
    memcpy(t, G, 13);
    salto(t + 13, (void *)(base + GRAVA + 13));
    uintptr_t r15 = base + 0x1533d0;
    memcpy(t + 64, R, 10);
    t[74] = 0x49, t[75] = 0xbf; /* movabs r15 */
    memcpy(t + 76, &r15, 8);
    salto(t + 84, (void *)(base + DESARMA + 17));
    mprotect(t, 4096, PROT_READ | PROT_EXEC);
    grava_velha = (void *)t, desarma_velha = (void *)(t + 64);
    if (troca(base + DESARMA, (void *)desarma_nova) && troca(base + GRAVA, (void *)grava_nova)) anota("entrou", "-", 0, 0);
}
