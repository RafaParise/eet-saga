/* convidados.c - P228/P231: ficha, inventario e magias do 7o e do 8o da equipe (convidados na lista de familiares do motor).
 *
 * O motor so tem 6 vagas de retrato (CInfGame+0x6618) e as telas so abrem quem esta numa delas. Aqui o convidado ocupa UMA vaga so
 * enquanto uma das quatro telas esta aberta; a troca se desfaz ao sair dela e, sempre, antes de salvar.
 * Entra por LD_PRELOAD. So age no executavel cujo BuildID e o de baixo (os enderecos sao dele) e so depois de conferir os bytes que troca;
 * em qualquer outro caso nao faz nada, e o jogo roda como sem ela. Compilar e testar: ferramentas/convidados.py
 *
 * Lua: uvConvidados() -> { {id=, retrato=, dica=, vida=, vidaMax=, sel=}, ... };  uvConvSeleciona(id, junta);  uvConvTela(id): a proxima
 * tela das quatro abre nele;  uvConvEstado() -> vaga trocada ou -1, e as seis vagas;  uvConvAcao(id) -> numero da acao em curso. */
#define _GNU_SOURCE
#include <elf.h>
#include <link.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <sys/mman.h>

typedef struct lua_State lua_State;
static const unsigned char ID[20] = {0x42, 0x47, 0x82, 0x1a, 0x11, 0x69, 0x2c, 0xc5, 0xa3, 0xe5, 0xa2, 0xa5, 0x5b, 0x72, 0x12, 0x54, 0xf0, 0xb1, 0x04, 0xeb};
static uintptr_t base;
#define EM(t, d) (*(t *)((char *)(d)))
#define F(ret, desloc, ...) ((ret(*)(__VA_ARGS__))(base + (desloc)))

/* enderecos do executavel 4247821a (nm -C) */
#define LUA EM(lua_State *, base + 0xd23678)
#define CHITIN EM(char *, base + 0xd235a0) /* g_pBaldurChitin */
#define getglobal F(void, 0x5d05c0, lua_State *, const char *)
#define setglobal F(void, 0x5d0cc0, lua_State *, const char *)
#define pushc F(void, 0x5d0490, lua_State *, int (*)(lua_State *), int)
#define pushnum F(void, 0x5d01e0, lua_State *, double)
#define pushstr F(const char *, 0x5d02d0, lua_State *, const char *)
#define pushbool F(void, 0x5d0540, lua_State *, int)
#define tonum F(double, 0x5cf670, lua_State *, int, int *)
#define tipo F(int, 0x5ceea0, lua_State *, int)
#define settop F(void, 0x5ce8c0, lua_State *, int)
#define novatab F(void, 0x5d0a80, lua_State *, int, int)
#define setfield F(void, 0x5d0e00, lua_State *, int, const char *)
#define rawseti F(void, 0x5d1010, lua_State *, int, int)
#define getshare F(unsigned char, 0x2d9fe0, int, char **, int)
#define seleciona F(void, 0x2e1190, char *, int, unsigned char)
#define desmarca F(void, 0x2e10c0, char *)
#define barra F(void, 0x2e1480, char *)
#define dica F(void *, 0x466f10, char **, char *) /* devolve CString por ponteiro oculto */
#define fimstr F(void, 0x5c89c0, char **)
#define SELECT 0x58f0f0
#define SAVE 0x311820

/* CInfGame */
#define JOGO (CHITIN ? EM(char *, CHITIN + 0x10e0) : 0)
#define VAGA(j, i) EM(int, (j) + 0x6618 + 4 * (i))
#define QUANTOS(j) EM(short, (j) + 0x6630)
struct no { struct no *prox, *ant; intptr_t dado; };
#define MARCADOS(j) EM(struct no *, (j) + 0x66c0)
#define FAMILIARES(j) EM(struct no *, (j) + 0x6730)
/* CGameSprite: a CRE comeca em 0x558 */
#define CLASSE(s) EM(unsigned char, (s) + 0x3b) /* do tipo vivo (CAIObjectType em 0x30); o byte 0x273 da copia da CRE o motor nao usa */
#define RETRATO(s) ((s) + 0x558 + 0x34)
#define VIDA(s) EM(short, (s) + 0x558 + 0x24)
#define VIDAMAX(s) EM(short, (s) + 0x558 + 0x26)
#define ACAO(s) EM(short, (s) + 0x3f8)
#define SELECIONADO(tela) EM(int, (tela) + 0x48)

/* CGameSprite::ProcessAI escreve "membro da equipe" nestas tres copias da alianca de quem estiver numa vaga; devolver a vaga devolve as tres */
static const int ALIANCAS[3] = {0x38, 0x4b40, 0x4b58};
static unsigned char alianca[3];
static int vaga = -1, antigo = -1, dentro = -1, quantos, pedido = -1;

static char *sprite(int id) {
    char *s = 0;
    return id != -1 && !getshare(id, &s, 0) ? s : 0;
}

/* o sprite do convidado, ou 0: esta na lista de familiares, tem classe de personagem e retrato (o gato do mago nao tem) */
static char *convidado(int id) {
    char *j = JOGO;
    if (!j) return 0;
    for (struct no *n = FAMILIARES(j); n; n = n->prox)
        if ((int)n->dado == id) {
            char *s = sprite(id);
            return s && CLASSE(s) >= 1 && CLASSE(s) <= 21 && RETRATO(s)[0] ? s : 0;
        }
    return 0;
}

static void devolve(void) {
    char *j = JOGO;
    if (vaga < 0) return;
    if (j) {
        if (VAGA(j, vaga) != dentro) fprintf(stderr, "UVCONV vaga %d mudou de dono durante a troca: %d\n", vaga, VAGA(j, vaga));
        VAGA(j, vaga) = antigo;
        QUANTOS(j) = quantos;
        char *s = sprite(dentro);
        for (int i = 0; s && i < 3; i++) EM(unsigned char, s + ALIANCAS[i]) = alianca[i];
    }
    vaga = antigo = dentro = -1;
}

static int poe(int id) {
    char *j = JOGO;
    devolve();
    if (!j || !convidado(id)) return -1;
    for (int i = 0; i < 6; i++)
        if (VAGA(j, i) == id) return i; /* ja e da equipe */
    quantos = QUANTOS(j);
    if (quantos < 1 || quantos > 6) return -1;
    vaga = quantos < 6 ? quantos : 5;
    antigo = VAGA(j, vaga);
    dentro = id;
    for (int i = 0; i < 3; i++) alianca[i] = EM(unsigned char, sprite(id) + ALIANCAS[i]);
    VAGA(j, vaga) = id;
    QUANTOS(j) = vaga + 1;
    return vaga;
}

static int id_de(lua_State *L) {
    int certo = 0;
    double v = tonum(L, 1, &certo);
    return certo ? (int)v : -1;
}

static int l_lista(lua_State *L) {
    char *j = JOGO;
    int n = 0;
    novatab(L, 0, 0);
    if (!j) return 1;
    for (struct no *p = FAMILIARES(j); p && n < 8; p = p->prox) {
        int id = (int)p->dado, marcado = 0;
        char *s = convidado(id), r[9] = {0}, *t = 0;
        if (!s) continue;
        for (struct no *m = MARCADOS(j); m; m = m->prox) marcado |= (int)m->dado == id;
        memcpy(r, RETRATO(s), 8);
        novatab(L, 0, 6);
        pushnum(L, id), setfield(L, -2, "id");
        pushstr(L, r), setfield(L, -2, "retrato");
        dica(&t, s);
        pushstr(L, t ? t : ""), setfield(L, -2, "dica");
        fimstr(&t);
        pushnum(L, VIDA(s)), setfield(L, -2, "vida");
        pushnum(L, VIDAMAX(s)), setfield(L, -2, "vidaMax");
        pushbool(L, marcado), setfield(L, -2, "sel");
        rawseti(L, -2, ++n);
    }
    return 1;
}

static int l_seleciona(lua_State *L) {
    int id = id_de(L), junta = F(int, 0x5cfa10, lua_State *, int)(L, 2);
    char *j = JOGO;
    if (convidado(id)) {
        if (!junta) desmarca(j);
        seleciona(j, id, 1);
        barra(j);
    }
    return 0;
}

static int l_tela(lua_State *L) {
    int id = id_de(L);
    pedido = convidado(id) ? id : -1;
    pushbool(L, pedido != -1);
    return 1;
}

static int l_estado(lua_State *L) {
    char *j = JOGO;
    pushnum(L, vaga);
    for (int i = 0; i < 6; i++) pushnum(L, j ? VAGA(j, i) : -1);
    pushnum(L, j ? QUANTOS(j) : 0);
    return 8;
}

/* quem esta na lista de familiares e por que conta ou nao como convidado: so para a prova */
static int l_diag(lua_State *L) {
    char *j = JOGO, t[512] = "";
    int n = 0;
    for (struct no *p = j ? FAMILIARES(j) : 0; p && n < 440; p = p->prox) {
        char *s = sprite((int)p->dado);
        n += snprintf(t + n, sizeof t - n, "[%d classe %d retrato %.8s] ", (int)p->dado, s ? CLASSE(s) : -1, s ? RETRATO(s) : "?");
    }
    pushstr(L, t);
    return 1;
}

static int l_acao(lua_State *L) {
    char *s = sprite(id_de(L));
    pushnum(L, s ? ACAO(s) : -1);
    return 1;
}

static void registra(void) {
    static const struct { const char *nome; int (*f)(lua_State *); } T[] = {
        {"uvConvidados", l_lista}, {"uvConvSeleciona", l_seleciona}, {"uvConvTela", l_tela}, {"uvConvEstado", l_estado}, {"uvConvAcao", l_acao}, {"uvConvDiag", l_diag}};
    lua_State *L = LUA;
    if (!L) return;
    getglobal(L, "uvConvEstado"); /* a interface recarregada comeca sem elas */
    int falta = tipo(L, -1) == 0;
    settop(L, -2);
    for (unsigned i = 0; falta && i < sizeof T / sizeof *T; i++) pushc(L, T[i].f, 0), setglobal(L, T[i].nome);
}

/* a funcao "clicaram num retrato" da tela, ou 0 se nao for uma das quatro (pela vtable: Inventory, Character, WizSpell, PriestSpell) */
static uintptr_t das_quatro(char *tela) {
    static const uintptr_t T[4][2] = {{0xcf6c90, 0x367c10}, {0xcf5f90, 0x32c890}, {0xcf88d8, 0x38f6a0}, {0xcf7e98, 0x37e980}};
    uintptr_t t = EM(uintptr_t, tela) - 0x10 - base;
    for (int i = 0; i < 4; i++)
        if (t == T[i][0]) return T[i][1];
    return 0;
}

static void select_novo(char *chitin, char *tela) {
    if (!tela) return;
    registra();
    char *j = JOGO;
    uintptr_t clique = das_quatro(tela);
    int v = -1;
    if (!clique) devolve();
    else if (j) {
        struct no *m = MARCADOS(j);
        if (pedido == -1 && vaga < 0 && m && !m->prox && convidado((int)m->dado)) pedido = (int)m->dado; /* so ele marcado: a tela abre nele */
        v = pedido != -1 ? poe(pedido) : -1; /* de uma das quatro para outra: fica quem a pessoa escolheu */
        if (v >= 0) SELECIONADO(tela) = v;
    }
    pedido = -1;
    F(void, SELECT + 13, char *, char *)(chitin, tela);
    if (v >= 0) F(void, clique, char *, unsigned)(tela, v); /* a mochila e a ficha so trocam de dono pelo retrato */
}

static long (*save_velho)(void *, long, long, long, long);
static long save_novo(void *j, long a, long b, long c, long d) {
    int id = dentro, tinha = vaga >= 0;
    devolve();
    long r = save_velho(j, a, b, c, d);
    if (tinha) poe(id);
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
    static const unsigned char S[13] = {0xf3, 0x0f, 0x1e, 0xfa, 0x48, 0x85, 0xf6, 0x0f, 0x84, 0x23, 0x01, 0x00, 0x00}; /* endbr64; test rsi,rsi; je */
    static const unsigned char G[13] = {0xf3, 0x0f, 0x1e, 0xfa, 0x55, 0x48, 0x89, 0xe5, 0x41, 0x57, 0x4c, 0x8d, 0x3d}; /* ...; lea r15,[rip+x] */
    int certo = 0;
    dl_iterate_phdr(acha, &certo);
    if (!certo) return;
    if (memcmp((void *)(base + SELECT), S, 13) || memcmp((void *)(base + SAVE), G, 13)) return;
    unsigned char *t = mmap(0, 4096, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    if (t == MAP_FAILED) return;
    uintptr_t r15 = base + 0xa7f7a1;
    memcpy(t, G, 10);
    t[10] = 0x49, t[11] = 0xbf; /* movabs r15 */
    memcpy(t + 12, &r15, 8);
    salto(t + 20, (void *)(base + SAVE + 17));
    mprotect(t, 4096, PROT_READ | PROT_EXEC);
    save_velho = (void *)t;
    if (troca(base + SAVE, (void *)save_novo) && troca(base + SELECT, (void *)select_novo)) fprintf(stderr, "UVCONV pronta\n");
}
