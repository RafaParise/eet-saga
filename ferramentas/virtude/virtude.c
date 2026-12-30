/* virtude.c - P333: o que o heroi FAZ (matar inocente, roubar) entra na conta de virtude, ao lado do que ele DIZ (as conversas somam sozinhas, componente 2200).
 *
 * Entra por LD_PRELOAD, ao lado da convidados.so, da desarme.so e da pericias.so (nao divide funcao com elas). So age no executavel do BuildID abaixo e so depois de
 * conferir os bytes que troca; em qualquer outro caso nao faz nada. Compilar e testar: ferramentas/virtude.py. Regua e fontes: docs/ALINHAMENTO-POR-ESCOLHA.md
 *
 * A conta e a variavel global UVVIRT, criada pelo roteiro do componente 2200. Sem ela (componente fora) nada e somado.
 *   - morte: o motor ja desconta a reputacao pela reputati.2da (ou pelo peso da ficha, byte 0x7f). O mesmo desconto, em pontos inteiros, vai para a conta.
 *   - furto: carteira batida pelo botao e item roubado em loja, com sucesso: -1. E a coluna STEAL (-10) da reputati.2da, que o motor nunca le.
 *     A mao leve no meio da luta (pericias.so) nao conta: a vitima ja e inimiga.
 * Doacao ao templo nao entra: bondade nao se compra (mod Virtue v19). UVVIRTUDE_LOG=arquivo anota cada passo. */
#define _GNU_SOURCE
#include <elf.h>
#include <link.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>

static const unsigned char ID[20] = {0x42, 0x47, 0x82, 0x1a, 0x11, 0x69, 0x2c, 0xc5, 0xa3, 0xe5, 0xa2, 0xa5, 0x5b, 0x72, 0x12, 0x54, 0xf0, 0xb1, 0x04, 0xeb};
static uintptr_t base;
#define EM(t, d) (*(t *)((char *)(d)))
#define F(ret, desloc, ...) ((ret(*)(__VA_ARGS__))(base + (desloc)))
#define JOGO (*(char **)(*(char **)(base + 0xd235a0) + 0x10e0)) /* g_pBaldurChitin->m_pObjectGame */
#define GLOBAIS 0x9248                                         /* CInfGame: as variaveis GLOBAL */
#define REPUTACAO 0x6692                                       /* CInfGame: reputacao em decimos */

#define MUDA 0x3060b0    /* CInfGame::ChangeReputation(coluna): morte e doacao */
#define AJUSTA 0x303f20  /* CInfGame::ReputationAdjustment(decimos, absoluto) */
#define TIRA 0x2bb030    /* CStore::RemoveItem(indice, quantos) */
#define PUNGA 0x445340   /* CGameSprite::PickPockets(vitima) */
#define AVISA 0x422900   /* CGameSprite::FeedBack(qual, ...) */
#define MORTE_1 0x45553b /* voltas das tres chamadas de ApplyTriggers */
#define MORTE_2 0x455609
#define MORTE_FICHA 0x454fe7
#define DA_LOJA 0x38ae94 /* volta do RemoveItem em OnStealItemButtonClick, depois do dado */
#define DO_BOTAO 0x45e34f /* volta do PickPockets em ExecuteAction */
#define FURTOU 0x23      /* STRREF_FEEDBACK_PICKPOCKETSUCCEEDED */

static void anota(const char *o, int quanto, int ficou) {
    const char *arq = getenv("UVVIRTUDE_LOG");
    FILE *f = arq ? fopen(arq, "a") : 0;
    if (!f) return;
    fprintf(f, "%s %d %d\n", o, quanto, ficou);
    fclose(f);
}

static void soma(const char *o, int quanto) {
    char *nome = 0, *v; /* CString = um ponteiro */
    if (!quanto) return;
    F(void, 0x5c8b70, char **, const char *)(&nome, "UVVIRT");
    v = F(char *, 0x2be340, char *, char **)(JOGO + GLOBAIS, &nome);
    F(void, 0x5c89c0, char **)(&nome);
    if (v) EM(int, v + 0x28) += quanto;
    anota(v ? o : "sem-conta", quanto, v ? EM(int, v + 0x28) : 0);
}

#define VOLTA ((uintptr_t)__builtin_return_address(0) - base)

static void (*muda_velha)(char *, short);
static void muda_nova(char *jogo, short coluna) {
    uintptr_t de = VOLTA;
    short era = EM(short, jogo + REPUTACAO);
    muda_velha(jogo, coluna);
    if (de == MORTE_1 || de == MORTE_2) soma("morte", (EM(short, jogo + REPUTACAO) - era) / 10);
}

static void (*ajusta_velha)(char *, short, int);
static void ajusta_nova(char *jogo, short decimos, int absoluto) {
    uintptr_t de = VOLTA;
    short era = EM(short, jogo + REPUTACAO);
    ajusta_velha(jogo, decimos, absoluto);
    if (de == MORTE_FICHA) soma("morte", (EM(short, jogo + REPUTACAO) - era) / 10);
}

static long (*tira_velha)(char *, int, int);
static long tira_nova(char *loja, int qual, int quantos) {
    uintptr_t de = VOLTA;
    long r = tira_velha(loja, qual, quantos);
    if (de == DA_LOJA) soma("loja", -1);
    return r;
}

extern __attribute__((weak)) uintptr_t uv_veio_de; /* da gestos.c, que troca o mesmo furto por cima desta: quem o chamou de verdade. Sem ela, nao existe */
static int botao;
static short (*punga_velha)(char *, char *);
static short punga_nova(char *s, char *v) {
    botao = (&uv_veio_de && uv_veio_de ? uv_veio_de - base : VOLTA) == DO_BOTAO;
    short r = punga_velha(s, v);
    botao = 0;
    return r;
}

static long (*avisa_velha)(char *, unsigned, int, int, int, unsigned, int, void *);
static long avisa_nova(char *s, unsigned qual, int a, int b, int c, unsigned d, int e, void *t) {
    if (botao && qual == FURTOU) botao = 0, soma("carteira", -1);
    return avisa_velha(s, qual, a, b, c, d, e, t);
}

static void salto(unsigned char *p, const void *alvo) { /* 13 bytes: movabs r11, alvo; jmp r11 */
    uintptr_t a = (uintptr_t)alvo;
    p[0] = 0x49, p[1] = 0xbb;
    memcpy(p + 2, &a, 8);
    p[10] = 0x41, p[11] = 0xff, p[12] = 0xe3;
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

/* os primeiros bytes de cada funcao, em instrucoes inteiras e sem endereco relativo: podem mudar de lugar. ferramentas/virtude.py confere contra o executavel */
static struct { uintptr_t onde; int n; unsigned char b[16]; void *nova, *velha; } G[] = {
    {MUDA, 15, {0xf3, 0x0f, 0x1e, 0xfa, 0x53, 0x0f, 0xbf, 0xd6, 0x48, 0x89, 0xfb, 0x48, 0x83, 0xec, 0x10}, (void *)muda_nova, &muda_velha},
    {AJUSTA, 13, {0xf3, 0x0f, 0x1e, 0xfa, 0x41, 0x57, 0x41, 0x56, 0x41, 0x55, 0x41, 0x54, 0x55}, (void *)ajusta_nova, &ajusta_velha},
    {TIRA, 14, {0xf3, 0x0f, 0x1e, 0xfa, 0x53, 0x48, 0x81, 0xc7, 0xa0, 0x00, 0x00, 0x00, 0x89, 0xd3}, (void *)tira_nova, &tira_velha},
    {PUNGA, 14, {0xf3, 0x0f, 0x1e, 0xfa, 0x55, 0x48, 0x89, 0xe5, 0x41, 0x57, 0x41, 0x56, 0x41, 0x55}, (void *)punga_nova, &punga_velha},
    {AVISA, 15, {0xf3, 0x0f, 0x1e, 0xfa, 0x55, 0x48, 0x89, 0xe5, 0x41, 0x57, 0x41, 0x56, 0x45, 0x89, 0xc6}, (void *)avisa_nova, &avisa_velha},
};

__attribute__((constructor)) static void entra(void) {
    int certo = 0, n = sizeof G / sizeof *G, k;
    dl_iterate_phdr(acha, &certo);
    if (!certo) return;
    for (k = 0; k < n; k++)
        if (memcmp((void *)(base + G[k].onde), G[k].b, G[k].n)) return;
    unsigned char *t = mmap(0, 4096, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    if (t == MAP_FAILED) return;
    for (k = 0; k < n; k++) {
        memcpy(t + 64 * k, G[k].b, G[k].n);
        salto(t + 64 * k + G[k].n, (void *)(base + G[k].onde + G[k].n));
        *(void **)G[k].velha = t + 64 * k;
    }
    mprotect(t, 4096, PROT_READ | PROT_EXEC);
    for (k = 0; k < n; k++) {
        uintptr_t pag = (base + G[k].onde) & ~4095ul;
        if (mprotect((void *)pag, 8192, PROT_READ | PROT_WRITE | PROT_EXEC)) return;
        salto((unsigned char *)(base + G[k].onde), G[k].nova);
        mprotect((void *)pag, 8192, PROT_READ | PROT_EXEC);
    }
    anota("entrou", 0, 0);
}
