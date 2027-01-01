/* virtude.c - P333: o que o heroi FAZ (matar inocente, roubar) entra na conta de virtude, ao lado do que ele DIZ (as conversas somam sozinhas, componente 2200).
 *
 * Entra por LD_PRELOAD, ao lado da convidados.so, da desarme.so e da pericias.so (nao divide funcao com elas). So age no executavel do BuildID abaixo e so depois de
 * conferir os bytes que troca; em qualquer outro caso nao faz nada. Compilar e testar: ferramentas/virtude.py. Regua e fontes: docs/ALINHAMENTO-POR-ESCOLHA.md
 *
 * A conta e a variavel global UVVIRT, criada pelo roteiro do componente 2200. Sem ela (componente fora) nada e somado.
 *   - morte: o motor ja desconta a reputacao pela reputati.2da (ou pelo peso da ficha, byte 0x7f). O mesmo desconto, em pontos inteiros, vai para a conta.
 *   - furto: carteira batida pelo botao e item roubado em loja, com sucesso: -1. E a coluna STEAL (-10) da reputati.2da, que o motor nunca le.
 *     A mao leve no meio da luta (pericias.so) nao conta: a vitima ja e inimiga.
 * QUEM CAI (P401, 01/01/2027): "He is ever after a fighter [...] bound by the rules for fighters" (Player's Handbook, 2a edicao, Paladin; o Ranger diz o mesmo). O motor tira os poderes e
 * deixa o caido preso a tabela de experiencia e as proibicoes de item do titulo que perdeu. Aqui ele sobe pela linha do guerreiro na xplevel.2da e o kit para de proibir item.
 * O nivel fica e a experiencia se ajusta a do guerreiro daquele nivel ("experience points are adjusted accordingly"; o patrulheiro "loses all the excess experience points"): nenhum nivel vem da queda.
 * Vale para quem tiver a marca de caido do proprio motor (heroi ou companheiro). A classe nao muda: o titulo ainda pode voltar. Especializacao de arma nao entra: o livro a nega ao paladino.
 * O perdao das conversas (demson, garren, mairyn) so devolve o titulo quando a experiencia ja paga o nivel na tabela dele; antes disso fica em UVVIRTP, e o roteiro do 2200 devolve quando pagar.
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

#define SOBE 0x2984a0    /* CRuleTables::GetNextLevel(tipo, numeros): o nivel que a experiencia paga */
#define PEDE 0x298950    /* CRuleTables::GetNextLevelXP(classe, nivel) */
#define REGISTRO 0x487ce0 /* CGameSprite::GetExperienceEntry(qual): "proximo nivel" na tela de registro */
#define PODE_USAR 0x2eb250 /* CInfGame::CheckItemUsable(quem, item, por que nao, ?) */
#define FICHA 0xcf9530   /* a vtable que todo CGameSprite traz no primeiro campo */
#define MARCAS 0x568     /* 0x200 paladino caido, 0x400 patrulheiro caido */
#define KIT 0x79c        /* duas metades: a alta, depois a baixa; 0 e 0x4000 = sem kit */
#define REPUTA 0x4304a0  /* CGameSprite::CheckReputation(quanto): a queda pela reputacao */
#define EXECUTA 0x45c650 /* CGameSprite::ExecuteAction(): RemovePaladinHood 281, RemoveRangerHood 282 e a volta, 283 e 284 */
#define ACAO 0x3f8       /* ficha: o numero da acao da vez */
#define FEITA 0xabf84c   /* CGameAIBase::ACTION_DONE */
#define NIVEL 0x78c      /* ficha: o nivel, sem dreno (CRE 0x234) */
#define XP 0x570         /* ficha: a experiencia guardada (CRE 0x18) */
#define XP_VALE 0x1180   /* ficha: a que vale depois dos efeitos (o Humano tem 110%) */
#define GRUPO 0x6600     /* CInfGame: os numeros dos seis; o primeiro e o Player1 */
#define GUERREIRO 2
#define PALADINO 6
#define PATRULHEIRO 12

static void anota(const char *o, int quanto, int ficou) {
    const char *arq = getenv("UVVIRTUDE_LOG");
    FILE *f = arq ? fopen(arq, "a") : 0;
    if (!f) return;
    fprintf(f, "%s %d %d\n", o, quanto, ficou);
    fclose(f);
}

static int *global(const char *qual) { /* 0 = ninguem a criou */
    char *nome = 0, *v; /* CString = um ponteiro */
    F(void, 0x5c8b70, char **, const char *)(&nome, qual);
    v = F(char *, 0x2be340, char *, char **)(JOGO + GLOBAIS, &nome);
    F(void, 0x5c89c0, char **)(&nome);
    return v ? &EM(int, v + 0x28) : 0;
}

static void soma(const char *o, int quanto) {
    int *v;
    if (!quanto) return;
    if ((v = global("UVVIRT"))) *v += quanto;
    anota(v ? o : "sem-conta", quanto, v ? *v : 0);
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

static int caido(char *s) { return EM(int, s + MARCAS) & 0x600; }

static int (*pede_velha)(char *, unsigned char, unsigned char);
static __thread int de_caido; /* dentro do registro de um caido */
static int pede_nova(char *regras, unsigned char classe, unsigned char nivel) {
    return pede_velha(regras, de_caido && (classe == PALADINO || classe == PATRULHEIRO) ? GUERREIRO : classe, nivel);
}

static void (*sobe_velha)(char *, char *, char *);
static void sobe_nova(char *regras, char *tipo, char *num) {
    sobe_velha(regras, tipo, num);
    static const int onde[] = {0x4b38, 0x4b50, 0x30}; /* os tres tipos dentro da ficha; na criacao o tipo e solto na pilha e nao e de ninguem */
    char *s = 0;
    for (int k = 0; k < 3 && !s; k++)
        if (EM(uintptr_t, tipo - onde[k]) == base + FICHA) s = tipo - onde[k];
    if (!s || !caido(s)) return;
    unsigned char c = F(unsigned char, 0x51cf60, char *)(tipo);
    if (c != PALADINO && c != PATRULHEIRO) return;
    int era = F(int, 0x15c3a0, char *, unsigned char, unsigned char)(num, c, c) & 255, n = era, pede;
    while (n < 50 && (pede = pede_velha(regras, GUERREIRO, n + 1)) > 0 && EM(unsigned, num + 0x60) >= (unsigned)pede) n++;
    if (n == era) return;
    F(void, 0x15c430, char *, unsigned char, unsigned char, unsigned char)(num, c, c, n);
    anota("caido-sobe", era, n);
}

static void *(*registro_velha)(void *, char *, int);
static void *registro_nova(void *ret, char *s, int qual) {
    de_caido = caido(s);
    void *r = registro_velha(ret, s, qual);
    de_caido = 0;
    return r;
}

static int (*pode_velha)(char *, char *, char *, unsigned *, int);
static int pode_nova(char *jogo, char *s, char *item, unsigned *porque, int x) {
    if (!s || !caido(s)) return pode_velha(jogo, s, item, porque, x);
    unsigned kit = EM(unsigned, s + KIT);
    EM(unsigned short, s + KIT) = 0, EM(unsigned short, s + KIT + 2) = 0x4000;
    int r = pode_velha(jogo, s, item, porque, x);
    EM(unsigned, s + KIT) = kit;
    return r;
}

static unsigned char titulo(char *s) { /* so paladino e patrulheiro puros tem tabela propria a perder */
    unsigned char c = F(unsigned char, 0x51cf60, char *)(s + 0x30);
    return c == PALADINO || c == PATRULHEIRO ? c : 0;
}

static void caiu(char *s) {
    int n = EM(unsigned char, s + NIVEL), k, *x;
    if (!titulo(s) || n < 1 || n >= 40) return;
    unsigned pede = pede_velha(JOGO, GUERREIRO, n + 1), vale = EM(unsigned, s + XP_VALE), tem = EM(unsigned, s + XP);
    if ((int)pede <= 1 || !vale || vale < pede) return;
    EM(unsigned, s + XP) = (unsigned long)tem * (pede - 1) / vale;
    EM(unsigned, s + XP_VALE) = pede - 1;
    anota("caiu", n, EM(int, s + XP));
    for (k = 0; k < 6; k++)
        if (EM(int, JOGO + GRUPO + 4 * k) == EM(int, s + 0x48) && (x = global("UVVIRTX"))) *x = vale - (pede - 1); /* o aviso e do roteiro */
}

static void (*reputa_velha)(char *, int);
static void reputa_nova(char *s, int quanto) {
    int era = caido(s);
    reputa_velha(s, quanto);
    if (!era && caido(s)) caiu(s);
}

static int espera(int qual) { /* o perdao fica guardado. 0 = sem onde guardar */
    int *p = global("UVVIRTP"), *e = global("UVVIRTE");
    if (!p || !e) return 0;
    if (*p != qual) *p = *e = qual;
    anota("espera", qual, *p);
    return 1;
}

static short (*executa_velha)(char *);
static short executa_nova(char *s) {
    int qual = EM(unsigned short, s + ACAO) - 282, era = caido(s), *livre; /* 1 paladino, 2 patrulheiro: a mesma conta da UVVIRTP */
    short feita = EM(short, base + FEITA), r;
    unsigned char c;
    int pedido = (qual == 1 || qual == 2) && (era & 0x100 << qual) && EM(int, JOGO + GRUPO) == EM(int, s + 0x48) && (c = titulo(s)) && !((livre = global("UVVIRTR")) && *livre); /* UVVIRTR: quem pede e o nosso roteiro, que ja fez a conta */
    if (pedido && EM(short, JOGO + REPUTACAO) >= 100 && EM(int, s + XP_VALE) < pede_velha(JOGO, c, EM(unsigned char, s + NIVEL)) && espera(qual)) {
        EM(int, s + 0x4c4) = 0, EM(short, s + 0x4ba) = feita; /* o que a funcao deixa ao terminar */
        return feita;
    }
    r = executa_velha(s);
    if (pedido && r == feita && (caido(s) & 0x100 << qual)) espera(qual); /* reputacao abaixo de 10: o motor sobe a reputacao do paladino e esquece o titulo */
    if (!era && caido(s)) caiu(s);
    return r;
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
    {SOBE, 14, {0xf3, 0x0f, 0x1e, 0xfa, 0x41, 0x55, 0x49, 0x89, 0xd5, 0x41, 0x54, 0x49, 0x89, 0xfc}, (void *)sobe_nova, &sobe_velha},
    {PEDE, 16, {0xf3, 0x0f, 0x1e, 0xfa, 0x41, 0x56, 0x41, 0x55, 0x41, 0x54, 0x55, 0x53, 0x48, 0x83, 0xc4, 0x80}, (void *)pede_nova, &pede_velha},
    {REGISTRO, 15, {0xf3, 0x0f, 0x1e, 0xfa, 0x41, 0x57, 0x41, 0x56, 0x41, 0x55, 0x41, 0x54, 0x49, 0x89, 0xfc}, (void *)registro_nova, &registro_velha},
    {PODE_USAR, 14, {0xf3, 0x0f, 0x1e, 0xfa, 0x55, 0x48, 0x89, 0xe5, 0x41, 0x57, 0x41, 0x56, 0x41, 0x55}, (void *)pode_nova, &pode_velha},
    {REPUTA, 14, {0xf3, 0x0f, 0x1e, 0xfa, 0x55, 0x48, 0x89, 0xe5, 0x41, 0x57, 0x41, 0x56, 0x41, 0x55}, (void *)reputa_nova, &reputa_velha},
    {EXECUTA, 14, {0xf3, 0x0f, 0x1e, 0xfa, 0x55, 0x48, 0x89, 0xe5, 0x41, 0x57, 0x41, 0x56, 0x41, 0x55}, (void *)executa_nova, &executa_velha},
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
