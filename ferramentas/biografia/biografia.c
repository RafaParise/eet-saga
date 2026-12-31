/* biografia.c - P384: cada pessoa fica com a biografia dela.
 *
 * O defeito e do motor (lido no executavel em 31/12/2026, e visto nos saves do Rafael de junho e julho de 2025): a biografia escrita pelo jogador vai para o texto
 * 0xF0000D + LUGAR na equipe, e nao para um texto da pessoa. Quem grava nesses seis numeros apaga o de quem ja os usava:
 *   - so ABRIR a lista "Arquivo de personagem" (CScreenCreateChar::ResetPrerollPanel) carrega cada ficha da pasta e grava a biografia de todas no lugar 0: o primeiro da equipe
 *     fica com a do ultimo arquivo (a outra lista, GetImportableCharacters, grava pela ordem na lista, do lugar 0 ao 5);
 *   - quem entra no lugar de quem saiu e escreve a sua (CInfGame::ChangeBiography) apaga a de quem saiu.
 *   - quem e importado na criacao perde a dele: ao fechar a aparencia, CScreenCreateChar::CompleteCharacterSounds apaga o texto e poe o padrao da classe, SEMPRE (visto em 31/12/2026, equipe criada
 *     clicando); e no Black Pits a CharacterImport nem le o .bio (a marca da campanha, CInfGame+0x9688, manda pular).
 * Aqui, antes de cada uma dessas gravacoes e antes de alguem sair da equipe, quem usa um dos seis numeros passa a um numero so dele, com o mesmo texto. O texto antigo
 * fica onde estava: o save que ja o citava continua certo. Texto do jogo (numero comum) nao muda.
 * Entra por LD_PRELOAD, ao lado das outras. So age no executavel do BuildID abaixo e so depois de conferir os bytes que troca; senao o jogo roda como sem ela.
 * Compilar: ferramentas/biografia.py. Provar: ferramentas/provar_biografia.py. UVBIO_LOG=arquivo anota cada mudanca (so para a prova). */
#define _GNU_SOURCE
#include <elf.h>
#include <link.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/random.h>

typedef struct lua_State lua_State;
static const unsigned char ID[20] = {0x42, 0x47, 0x82, 0x1a, 0x11, 0x69, 0x2c, 0xc5, 0xa3, 0xe5, 0xa2, 0xa5, 0x5b, 0x72, 0x12, 0x54, 0xf0, 0xb1, 0x04, 0xeb};
static uintptr_t base;
#define EM(t, d) (*(t *)((char *)(d)))
#define F(ret, desloc, ...) ((ret(*)(__VA_ARGS__))(base + (desloc)))
#define LUA EM(lua_State *, base + 0xd23678)
#define CHITIN EM(char *, base + 0xd235a0) /* g_pBaldurChitin */
#define REDE EM(char *, base + 0xd235a8)   /* g_pChitin; + 0x2d1 = partida em rede: la os numeros por lugar viajam entre as maquinas, e ninguem mexe */
#define JOGO (CHITIN ? EM(char *, CHITIN + 0x10e0) : 0)
#define CRIAR EM(char *, CHITIN + 0x1108) /* a tela de criar personagem; + 0x770 = a ficha em criacao */
#define getshare F(unsigned char, 0x2d9fe0, int, char **, int)
#define getglobal F(void, 0x5d05c0, lua_State *, const char *)
#define gettable F(void, 0x5d0640, lua_State *, int)
#define settable F(void, 0x5d0d40, lua_State *, int)
#define pushnum F(void, 0x5d01e0, lua_State *, double)
#define tipo F(int, 0x5ceea0, lua_State *, int)
#define settop F(void, 0x5ce8c0, lua_State *, int)
#define BIO(s) EM(unsigned, (s) + 0x724) /* a fala 74 da ficha */
#define PRIMEIRO 0xF0000Du
#define IMPORTA 0x2fbf90 /* CInfGame::CharacterImport */
#define MUDA 0x3085f0    /* CInfGame::ChangeBiography */
#define COMPLETA 0x35bbf0 /* CScreenCreateChar::CompleteCharacterSounds */
#define FOSSOS 0x9688     /* em CInfGame: a campanha do Black Pits */
#define TIRA 0x2eca90    /* CInfGame::RemoveCharacterFromParty */

/* 0xF10000 a 0xFFFFFF, sorteado: a ficha exportada leva o numero dela para outra partida, e um numero em ordem cairia no texto de outra pessoa */
static unsigned livre(lua_State *L) { /* a tabela esta no topo */
    for (;;) {
        unsigned n;
        if (getrandom(&n, sizeof n, 0) != sizeof n) return 0;
        n = 0xF10000u + n % 0xF0000u;
        pushnum(L, n);
        gettable(L, -2);
        int vazio = tipo(L, -1) == 0;
        settop(L, -2);
        if (vazio) return n;
    }
}

static void cada_um_com_o_seu(void) {
    char *j = JOGO;
    lua_State *L = LUA;
    if (!j || !L || !REDE || EM(char, REDE + 0x2d1)) return;
    getglobal(L, "OverrideStrings"); /* os textos do jogador, os que vao no default.toh do save */
    if (tipo(L, -1) == 5)
        for (int i = 0; i < 13; i++) { /* os seis da equipe e os seis retratos (sao os mesmos, menos no meio de uma troca), e quem esta sendo criado agora */
            int id = i < 12 ? EM(int, j + (i < 6 ? 0x6600 + 4 * i : 0x6618 + 4 * (i - 6))) : CRIAR ? EM(int, CRIAR + 0x770) : -1;
            char *s = 0;
            if (id == -1 || getshare(id, &s, 0) || !s || EM(unsigned char, s + 8) != 0x31 || BIO(s) - PRIMEIRO > 5) continue;
            unsigned novo = livre(L), velho = BIO(s);
            if (!novo) break;
            pushnum(L, novo);
            pushnum(L, velho);
            gettable(L, -3);
            if (tipo(L, -1) != 4) { /* sem texto: nada a guardar */
                settop(L, -3);
                continue;
            }
            settable(L, -3);
            BIO(s) = novo;
            const char *l = getenv("UVBIO_LOG");
            FILE *f = l ? fopen(l, "a") : 0;
            if (f) fprintf(f, "%x %x\n", velho, novo), fclose(f);
        }
    settop(L, -2);
}

static int (*importa_velha)(char *, void *, unsigned char *, unsigned char);
static int importa_nova(char *j, void *nome, unsigned char *r, unsigned char lugar) {
    cada_um_com_o_seu();
    int fossos = EM(int, j + FOSSOS); /* la dentro a marca so serve para pular o .bio */
    EM(int, j + FOSSOS) = 0;
    int id = importa_velha(j, nome, r, lugar);
    EM(int, j + FOSSOS) = fossos;
    return id;
}

static void (*muda_velha)(char *, unsigned char, void *);
static void muda_nova(char *j, unsigned char lugar, void *texto) {
    cada_um_com_o_seu();
    muda_velha(j, lugar, texto);
    cada_um_com_o_seu();
}

static long (*tira_velha)(char *, int, int *, int);
static long tira_nova(char *j, int id, int *r, int x) {
    cada_um_com_o_seu();
    return tira_velha(j, id, r, x);
}

/* a biografia que a pessoa ja tem (do .bio) atravessa o fim da aparencia; quem nasce ali, sem texto, recebe o padrao, como sempre */
static void (*completa_velha)(char *, char *);
static void completa_nova(char *tela, char *s) {
    lua_State *L = LUA;
    unsigned minha = 0, n = BIO(s);
    if (L && REDE && !EM(char, REDE + 0x2d1) && (n - PRIMEIRO <= 5 || (n >= 0xF10000u && n <= 0xFFFFFFu))) {
        getglobal(L, "OverrideStrings");
        if (tipo(L, -1) == 5 && (minha = n - PRIMEIRO <= 5 ? livre(L) : n)) {
            pushnum(L, minha);
            pushnum(L, n);
            gettable(L, -3);
            if (tipo(L, -1) != 4) {
                settop(L, -3);
                minha = 0;
            } else
                settable(L, -3);
        }
        settop(L, -2);
    }
    if (minha) BIO(s) = 0xFFFFFFFFu; /* senao a funcao apaga o texto desse numero */
    completa_velha(tela, s);
    if (minha) BIO(s) = minha;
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
    static const unsigned char I[15] = {0xf3, 0x0f, 0x1e, 0xfa, 0x55, 0x48, 0x89, 0xe5, 0x41, 0x57, 0x41, 0x56, 0x49, 0x89, 0xd6}; /* ate mov r14,rdx */
    static const unsigned char M[13] = {0xf3, 0x0f, 0x1e, 0xfa, 0x41, 0x57, 0x41, 0x56, 0x41, 0x55, 0x41, 0x54, 0x55}; /* ate push rbp; ChangeBiography e RemoveCharacterFromParty comecam igual */
    static const unsigned char C[16] = {0xf3, 0x0f, 0x1e, 0xfa, 0x41, 0x57, 0x49, 0x89, 0xf7, 0x48, 0x8d, 0xb6, 0x50, 0x4b, 0x00, 0x00}; /* ate lea rsi,[rsi+0x4b50] */
    int certo = 0;
    dl_iterate_phdr(acha, &certo);
    if (!certo || memcmp((void *)(base + IMPORTA), I, 15) || memcmp((void *)(base + MUDA), M, 13) || memcmp((void *)(base + TIRA), M, 13) || memcmp((void *)(base + COMPLETA), C, 16)) return;
    unsigned char *t = mmap(0, 4096, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    if (t == MAP_FAILED) return;
    memcpy(t, I, 15);
    salto(t + 15, (void *)(base + IMPORTA + 15));
    memcpy(t + 64, M, 13);
    salto(t + 77, (void *)(base + MUDA + 13));
    memcpy(t + 128, M, 13);
    salto(t + 141, (void *)(base + TIRA + 13));
    memcpy(t + 192, C, 16);
    salto(t + 208, (void *)(base + COMPLETA + 16));
    mprotect(t, 4096, PROT_READ | PROT_EXEC);
    importa_velha = (void *)t, muda_velha = (void *)(t + 64), tira_velha = (void *)(t + 128), completa_velha = (void *)(t + 192);
    troca(base + IMPORTA, (void *)importa_nova);
    troca(base + MUDA, (void *)muda_nova);
    troca(base + TIRA, (void *)tira_nova);
    troca(base + COMPLETA, (void *)completa_nova);
}
