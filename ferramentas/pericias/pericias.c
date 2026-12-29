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
 * UtilRandInt (0x5a7b80) fica intacta: a prova do nucleo engancha ali. UVPERICIAS_LOG=arquivo anota cada decisao; UVPERICIAS_DADO="90 10": os d100 seguidos (so para a prova). */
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
#define DESTREZA(s) EM(short, ATRIB(s) + 0x56)
#define INVISIVEL(s) (EM(int, ATRIB(s)) & 0x10)
#define MODO(s) EM(unsigned char, (s) + 0x3a11) /* 2 busca, 3 furtividade */
#define RELOGIO(s) EM(unsigned, (s) + 0x3a4)
#define ACAO(s) EM(short, (s) + 0x3f8)
/* Attack, GroupAttack, AttackNoSound, AttackOneRound, AttackReevaluate, Spell, SpellPoint, ForceSpell, ForceSpellPoint, UseItem, UseItemPoint, ProtectPoint, ProtectObject */
static const int LUTANDO[] = {0xad22b0, 0xad2208, 0xad2200, 0xad21f2, 0xad21b8, 0xad2278, 0xad2206, 0xad21e2, 0xad21e0, 0xad2274, 0xad2202, 0xad2280, 0xad2216};

static struct furtivo { int quem, x, y, andou, gasto; unsigned visto; } furt[64]; /* gasto = ja deu o golpe desta vez */
static int sem_claridade;

static void anota(const char *o, char *s, int a, int b) {
    const char *l = getenv("UVPERICIAS_LOG");
    FILE *f = l ? fopen(l, "a") : 0;
    if (!f) return;
    fprintf(f, "%s %d %d %d\n", o, s ? ID_DE(s) : 0, a, b);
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

static int (*esconde_velho)(char *);
static int esconde_novo(char *s) {
    short antes = SILENCIO(s);
    int p = SOMBRAS(s);
    struct furtivo *f = ficha(s, 1);
    f->x = EM(int, s + 0xc), f->y = EM(int, s + 0x10), f->andou = f->gasto = 0, f->visto = RELOGIO(s);
    SILENCIO(s) = (short)p;
    int r = esconde_velho(s);
    SILENCIO(s) = antes;
    anota("esconde", s, p, MODO(s) == 3); /* a invisibilidade chega depois, por mensagem */
    return r;
}

static void (*confere_velho)(char *);
static void confere_novo(char *s) {
    if (MODO(s) != 3) {
        confere_velho(s);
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
    char nome[9], res[16] = {0};
    snprintf(nome, sizeof nome, "UVSURPR%d", perde_destreza(DESTREZA(v)));
    novonome(res, nome);
    lanca(s, res, v, 0, 0xffffffffu, 0, 1, 0);
}

static unsigned char (*golpe_velho)(char *, char *, void *, int, int *, int);
static unsigned char golpe_novo(char *s, char *v, void *arma, int hab, int *r, int mao) {
    if (s && v) surpreende(s, v);
    return golpe_velho(s, v, arma, hab, r, mao);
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
        {GOLPE, 16, {0xf3, 0x0f, 0x1e, 0xfa, 0x55, 0x48, 0x89, 0xe5, 0x41, 0x57, 0x41, 0x56, 0x4c, 0x8d, 0x7d, 0xa0}, (void *)golpe_novo, &golpe_velho}};
    enum { N = sizeof G / sizeof *G };
    int certo = 0;
    dl_iterate_phdr(acha, &certo);
    if (!certo) return;
    for (int i = 0; i < N; i++)
        if (memcmp((void *)(base + G[i].onde), G[i].b, G[i].n)) return;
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
    anota("entrou", 0, N, 0);
}
