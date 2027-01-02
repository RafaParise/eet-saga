/* olhos.c - P369: a cor dos olhos acesos dos seis, da Caelar, do Sarevok e dos outros do mundo que os tem no retrato (P415).
 *
 * O corpo de cor falsa e pintado por faixas (CVidPalette::RealizeRange); os numeros 2 e 3 ficam de fora: saem da paleta propria do corpo, sem a luz do cenario, e nascem
 * zerados (pretos). Aqui, quando nasce um dos corpos do olhos_dos_seis.py, o numero 3 recebe a cor dos olhos da pessoa e o 2,
 * o meio do olho, a mesma cor misturada meio a meio com branco (P415). O boneco da mochila usa a mesma paleta.
 * Corpo de qualquer outro numero: nada muda. Sem esta biblioteca o olho sai preto, e o jogo roda igual.
 * Entra por LD_PRELOAD, ao lado das outras. So age no executavel do BuildID abaixo e so depois de conferir os bytes que troca. */
#define _GNU_SOURCE
#include <elf.h>
#include <link.h>
#include <stdint.h>
#include <string.h>
#include <sys/mman.h>

static const unsigned char ID[20] = {0x42, 0x47, 0x82, 0x1a, 0x11, 0x69, 0x2c, 0xc5, 0xa3, 0xe5, 0xa2, 0xa5, 0x5b, 0x72, 0x12, 0x54, 0xf0, 0xb1, 0x04, 0xeb};
static uintptr_t base;
#define NASCE 0x3e9a10  /* CGameAnimationTypeCharacter::CGameAnimationTypeCharacter(numero do corpo, cores, direcao) */
#define PALETA 0x1328   /* no corpo: a CVidPalette dele; + 0x10 = as 256 cores (azul, verde, vermelho, 0) */
static const unsigned short CORPO[20] = {0x63E1, 0x60F1, 0x63F4, 0x60F2, 0x62F3, 0x61F5, 0x61F0, 0x61E0, 0x6280, 0x62A0, 0x63E0, 0x62C0, 0x6281, 0x62A1, 0x62C1, 0x6284, 0x62F1, 0x60E0, 0x61B0, 0x61A0}; /* os mesmos do olhos_dos_seis.py, e o teste confere */
static const unsigned char CORES[20][3] = { /* vermelho, verde, azul */
    {90, 190, 255}, {70, 255, 90}, {190, 100, 255}, {255, 200, 40}, {235, 245, 255}, {255, 40, 30}, {80, 205, 255}, {255, 170, 40}, {150, 225, 255}, {70, 215, 255}, {70, 215, 255}, {70, 225, 205}, {200, 240, 50}, {160, 245, 70}, {255, 70, 35}, {255, 165, 40}, {70, 225, 215}, {255, 95, 30}, {255, 60, 45}, {255, 230, 130}};

static void (*nasce_velho)(char *, unsigned short, unsigned char *, unsigned short);
static void nasce_novo(char *c, unsigned short n, unsigned char *cores, unsigned short dir) {
    nasce_velho(c, n, cores, dir);
    unsigned char *p = *(unsigned char **)(c + PALETA + 0x10);
    for (int i = 0; p && i < (int)(sizeof CORPO / sizeof *CORPO); i++)
        if (n == CORPO[i])
            for (int k = 0; k < 3; k++) p[14 - k] = CORES[i][k], p[10 - k] = n == 0x60E0 ? CORES[i][k] : (CORES[i][k] + 255) / 2; /* 0x60E0, o Guarda Fenix: o corpo ja e luz, e o meio claro sumia */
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

__attribute__((constructor)) static void entra(void) {
    static const unsigned char N[15] = {0xf3, 0x0f, 0x1e, 0xfa, 0x55, 0x48, 0x89, 0xe5, 0x41, 0x57, 0x41, 0x56, 0x41, 0x89, 0xf6}; /* ate mov r14d,esi */
    int certo = 0;
    dl_iterate_phdr(acha, &certo);
    if (!certo || memcmp((void *)(base + NASCE), N, 15)) return;
    unsigned char *t = mmap(0, 4096, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    if (t == MAP_FAILED) return;
    memcpy(t, N, 15);
    salto(t + 15, (void *)(base + NASCE + 15));
    mprotect(t, 4096, PROT_READ | PROT_EXEC);
    nasce_velho = (void *)t;
    void *pag = (void *)((base + NASCE) & ~4095ul);
    if (mprotect(pag, 8192, PROT_READ | PROT_WRITE | PROT_EXEC)) return;
    salto((unsigned char *)(base + NASCE), (void *)nasce_novo);
    mprotect(pag, 8192, PROT_READ | PROT_EXEC);
}
