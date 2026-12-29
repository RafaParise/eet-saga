/* gestos.c - P125: o que o personagem faz e carrega, visto no corpo dele. SO MEXE NO DESENHO: nenhuma regra, tempo, dado ou save passa por aqui.
 *
 * Entra por LD_PRELOAD, ao lado das outras (nao divide funcao com nenhuma). So age no executavel do BuildID abaixo e so depois de conferir os bytes que troca.
 * Compilar, conferir e testar: ferramentas/gestos.py. O que o motor permite e o que se decidiu: docs/GESTOS.md
 *
 * Arma guardada. O motor (CGameAnimationTypeCharacter) tem quatro figuras por personagem, na ordem em que as desenha: corpo, elmo, escudo e arma. A arma esta sempre na
 *   mao, em paz ou em luta, e some enquanto se conjura. Aqui, em paz e ao conjurar, a figura da arma aponta para outro arquivo so durante o desenho: o CONJUNTO+LETRAS+GD do
 *   guardadas.py, com ela nas costas ou na cintura. Como e a mesma figura, a cor do item e o brilho vem juntos. Depois do desenho tudo volta ao que era.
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
#define figura_nova F(void, 0x5ba4a0, char *, uint64_t)          /* CVidCell::CVidCell(CResRef) */
#define comprimento F(short, 0x5babe0, char *, unsigned short)   /* CVidCell::GetSequenceLength */
#define RELOGIO(s) EM(unsigned, (s) + 0x3a4)
#define ACAO(s) EM(short, (s) + 0x3f8)
static const int ATACANDO[] = {0xad22b0, 0xad2208, 0xad2200, 0xad21f2, 0xad21b8}; /* Attack, GroupAttack, AttackNoSound, AttackOneRound, AttackReevaluate */

/* CGameAnimationTypeCharacter: a figura em uso de cada parte, e onde mora a de cada arquivo */
#define CORPO 0xd00
#define ARMA 0x1360
#define ESCUDO 0x1888
#define ELMO 0x1db0
#define CORPO_G1 0xd10
#define CORPO_CA 0xe48
#define ARMA_G1 0x1370
#define ESCUDO_G1 0x1898
#define DIRECAO(a) EM(short, (a) + 0x240a)
#define COM_ARMA(a) EM(int, (a) + 0x240c)
#define COM_ELMO(a) EM(int, (a) + 0x2414)
#define ARMA_NA_FRENTE(a) EM(int, (a) + 0x241c)
#define ULTIMA_DIRECAO(a) EM(unsigned char, (a) + 0x2425) /* dai em diante e espelho */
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

enum { DANO = 4, QUEDA, CHAO }; /* grupos do G1; 0 anda, 1 e 3 em guarda, 2 parado */
static int grupo(char *a, int *ca) { /* o movimento que o corpo mostra agora; -1 = golpe ou tiro */
    char *c = EM(char *, a + CORPO);
    *ca = c == a + CORPO_CA;
    return c && (*ca || c == a + CORPO_G1) ? CICLO(c) / 9 : -1;
}

static void repara(char *a, char *s) { /* so depois do desenho: medida e desenho do mesmo quadro usam a mesma resposta */
    struct visto *v = de_quem(a);
    int ca, g = grupo(a, &ca);
    unsigned agora = RELOGIO(s);
    int luta = g < 0 || (!ca && g == DANO);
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

struct antes { char *corpo, *arma, *escudo, *elmo; int com_arma, com_elmo, na_frente; struct troca a, e; int mexeu; };

static void poe(char *a, struct antes *b, int desenhando) {
    memset(b, 0, sizeof *b);
    int ca, g = grupo(a, &ca);
    if (g < 0) return;
    if (!ca && g >= DANO && g <= CHAO) return; /* dano, queda e chao: como o motor faz */
    if (!ca && !de_quem(a)->paz) return;
    char *f = a + ARMA_G1, *corpo = EM(char *, a + CORPO), *nova = EM(void *, a + ARMA) ? desenho(f) : 0;
    if (!nova) return;
    int d = DIRECAO(a);
    if (d > ULTIMA_DIRECAO(a)) d = 16 - d;
    if (d < 0 || d > 8) return;
    int q = QUADRO(corpo), alem = ca ? 99 : 9 * g;
    for (int c = d; c < alem; c += 9) q += comprimento(f, c); /* a fila do GD: os grupos do G1 e, em seguida, os do CA */
    if (ca) for (int c = d; c < 9 * g; c += 9) q += comprimento(corpo, c);
    int atras = comprimento(nova, d) > 0;
    *b = (struct antes){corpo, EM(char *, a + ARMA), EM(char *, a + ESCUDO), EM(char *, a + ELMO), COM_ARMA(a), COM_ELMO(a), ARMA_NA_FRENTE(a), .mexeu = 1};
    char *escudo = b->escudo, *outra = escudo ? desenho(a + ESCUDO_G1) : 0;
    int atras2 = outra && comprimento(outra, d) > 0;
    if (outra) {
        veste(&b->e, a + ESCUDO_G1, outra, atras2 ? d : 9 + d, q);
        escudo = a + ESCUDO_G1;
    } else if (!b->com_arma) escudo = 0; /* conjurando, o motor esconde o escudo */
    char *elmo = b->com_elmo ? b->elmo : 0;
    veste(&b->a, f, nova, atras ? d : 9 + d, q);
    COM_ARMA(a) = COM_ELMO(a) = 1;
    EM(char *, a + ESCUDO) = escudo, EM(char *, a + ELMO) = elmo, EM(char *, a + ARMA) = f;
    if (!desenhando) return; /* para medir, a ordem nao importa, e a altura do corpo se le na figura do corpo */
    /* a ordem certa, de tras para a frente: o que fica atras do corpo, corpo, elmo, armas na frente e o escudo, que esta na mao e cobre a cintura */
    char *l[5] = {0};
    int n = 0;
    if (atras) l[n++] = f;
    if (atras2) l[n++] = escudo;
    int c = n;
    l[n++] = corpo;
    if (d == 8 && escudo && !outra) l[n++] = escudo; /* de costas o motor poe o escudo antes do elmo */
    if (elmo) l[n++] = elmo;
    if (!atras) l[n++] = f;
    if (escudo && !atras2 && (outra || d != 8)) l[n++] = escudo;
    /* as vagas, na ordem em que o motor as desenha: de costas arma, corpo, escudo, elmo; no resto corpo, elmo, escudo, arma, e de lado a arma pode ser a primeira */
    static const int COSTAS[4] = {ARMA, CORPO, ESCUDO, ELMO}, PRIMEIRO[4] = {ARMA, CORPO, ELMO, ESCUDO}, RESTO[4] = {CORPO, ELMO, ESCUDO, ARMA};
    const int *vaga = d == 8 ? COSTAS : d >= 3 && c == 1 ? PRIMEIRO : RESTO;
    int pula = vaga[0] == ARMA && c == 0 && n < 4; /* nada atras: o corpo fica na vaga dele e a primeira vai vazia */
    if (PALETA_PROPRIA(a) && vaga[c + pula] != CORPO) { /* a cor propria e so da vaga do corpo: ele nao muda de lugar, e o que ficaria atras sai na frente */
        for (int i = c; i > 0; i--) l[i] = l[i - 1];
        l[0] = corpo, vaga = RESTO, pula = 0;
    }
    for (int i = 0; i < 4; i++) EM(char *, a + vaga[i]) = i < pula ? 0 : l[i - pula];
    if (d >= 3 && d <= 7) ARMA_NA_FRENTE(a) = vaga == RESTO;
}

static void tira(char *a, struct antes *b) {
    if (!b->mexeu) return;
    despe(&b->a), despe(&b->e);
    EM(char *, a + CORPO) = b->corpo, EM(char *, a + ARMA) = b->arma, EM(char *, a + ESCUDO) = b->escudo, EM(char *, a + ELMO) = b->elmo;
    COM_ARMA(a) = b->com_arma, COM_ELMO(a) = b->com_elmo, ARMA_NA_FRENTE(a) = b->na_frente;
}

typedef void desenha_t(char *, void *, void *, void *, void *, void *, unsigned, unsigned, void *, int, int, int, unsigned char, char *);
static desenha_t *desenha_velho;
static void desenha_novo(char *a, void *v, void *m, void *r, void *p, void *q, unsigned u, unsigned w, void *c, int x, int y, int z, unsigned char h, char *s) {
    struct antes b;
    poe(a, &b, 1);
    desenha_velho(a, v, m, r, p, q, u, w, c, x, y, z, h, s);
    tira(a, &b);
    if (s) repara(a, s);
}

static uint64_t (*mede_velho)(char *, void *, void *, int);
static uint64_t mede_novo(char *a, void *r, void *p, int n) {
    struct antes b;
    poe(a, &b, 0);
    uint64_t x = mede_velho(a, r, p, n);
    tira(a, &b);
    return x;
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
        {DESENHA, 15, {0xf3, 0x0f, 0x1e, 0xfa, 0x41, 0x57, 0x49, 0x89, 0xff, 0x41, 0x56, 0x41, 0x55, 0x41, 0x54}, (void *)desenha_novo, &desenha_velho},
        {MEDE, 15, {0xf3, 0x0f, 0x1e, 0xfa, 0x41, 0x55, 0x41, 0x54, 0x49, 0x89, 0xf4, 0x55, 0x48, 0x89, 0xd5}, (void *)mede_novo, &mede_velho}};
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
