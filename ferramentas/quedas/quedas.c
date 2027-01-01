/* quedas.c - P82: quedas do proprio motor, uma por conserto. Vale em todo jogo cujo executavel ela conhece, sem componente.
 *
 * Conversa com quem acabou de sair do mapa (queda 20270101-132442). Clicar em quem anda para casa no instante em que ele cruza a saida: a mensagem que abre a conversa chega depois de
 * ele ja nao ter mapa, e CGameDialogEntry::Display le o mapa dele sem perguntar. O motor ja trata o caso vizinho (a pessoa deixou de existir: CGameDialogSprite::AsynchronousUpdate)
 * encerrando a conversa com CScreenWorld::EndDialog(mundo, 0, 1). Aqui se faz o mesmo: a conversa nao abre, e a pessoa segue para casa.
 *
 * Entra por LD_PRELOAD, ao lado das outras. So age no executavel do BuildID abaixo e so depois de conferir os bytes que troca. Compilar: ferramentas/quedas.py.
 * UVQUEDAS=nao desliga (o controle da prova); UVQUEDAS_LOG=arquivo anota cada queda evitada. Prova: provar_volta_no_caminho.py --pelo-nome, com e sem. */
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
#define ABRE 0x563dd0 /* CGameDialogSprite::EnterDialog(entrada, pessoa, int, int, int); quem chama nao olha o retorno, e o motor devolve 0 quando nao abre */
#define AREA(o) EM(char *, (o) + 0x18)
#define MUNDO EM(char *, EM(char *, base + 0xd235a0) + 0x1160)
#define encerra ((void (*)(char *, unsigned char, unsigned char))(base + 0x3940d0)) /* CScreenWorld::EndDialog */

static void anota(const char *o) {
    const char *l = getenv("UVQUEDAS_LOG");
    FILE *f = l ? fopen(l, "a") : 0;
    if (!f) return;
    fprintf(f, "%s\n", o);
    fclose(f);
}

static int (*abre_velho)(char *, unsigned, char *, int, int, int);
static int abre_novo(char *d, unsigned entrada, char *s, int a, int b, int c) {
    if (s && AREA(s)) return abre_velho(d, entrada, s, a, b, c);
    anota("conversa com quem saiu do mapa");
    encerra(MUNDO, 0, 1);
    return 0;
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
    static const unsigned char A[16] = {0xf3, 0x0f, 0x1e, 0xfa, 0x41, 0x57, 0x41, 0x56, 0x45, 0x89, 0xc6, 0x41, 0x55, 0x41, 0x89, 0xcd}; /* ate mov r13d,ecx: nenhum endereco relativo */
    const char *nao = getenv("UVQUEDAS");
    int certo = 0;
    dl_iterate_phdr(acha, &certo);
    if (!certo || (nao && !strcmp(nao, "nao")) || memcmp((void *)(base + ABRE), A, 16)) return;
    unsigned char *t = mmap(0, 4096, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    if (t == MAP_FAILED) return;
    memcpy(t, A, 16);
    salto(t + 16, (void *)(base + ABRE + 16));
    mprotect(t, 4096, PROT_READ | PROT_EXEC);
    abre_velho = (void *)t;
    if (troca(base + ABRE, (void *)abre_novo)) anota("entrou");
}
