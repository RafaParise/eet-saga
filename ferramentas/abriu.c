/* abriu.c - P168: anota que arquivos do override o jogo abriu, para saber por quais componentes cada prova passou (cobertura_componentes.py)
   Uso: LD_PRELOAD=abriu.so UVABRIU=PASTA <prova>. So age no processo BaldursGateII; cada nome sai uma vez, em PASTA/PID.txt. Nao muda nada do que o jogo le. */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <errno.h>
#include <fcntl.h>
#include <pthread.h>
#include <stdarg.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <unistd.h>
#undef fopen
#undef open
#undef openat
#define CASAS (1 << 20)
static uint64_t *vistos;
static int saida = -1, pronto;
static pthread_mutex_t tranca = PTHREAD_MUTEX_INITIALIZER;

static void anota(const char *c) {
    if (!c || pronto < 0) return;
    const char *o = strcasestr(c, "/override/");
    if (o) o += 10; else if (!strncasecmp(c, "override/", 9)) o = c + 9; else return;
    if (!*o) return;
    pthread_mutex_lock(&tranca);
    if (!pronto) {
        const char *pasta = getenv("UVABRIU"); char nome[4096];
        pronto = -1;
        if (pasta && strcmp(program_invocation_short_name, "BaldursGateII") == 0 && (vistos = calloc(CASAS, 8))) {
            int (*abre)(const char *, int, ...) = dlsym(RTLD_NEXT, "open");
            snprintf(nome, sizeof nome, "%s/%d.txt", pasta, getpid());
            if (abre && (saida = abre(nome, O_WRONLY | O_CREAT | O_APPEND | O_CLOEXEC, 0644)) >= 0) pronto = 1;
        }
    }
    if (pronto > 0) {
        uint64_t h = 1469598103934665603ULL; char linha[300]; int n = 0;
        for (const char *q = o; *q && n < 290; q++) { char k = *q >= 'A' && *q <= 'Z' ? *q + 32 : *q; linha[n++] = k; h = (h ^ (unsigned char)k) * 1099511628211ULL; }
        linha[n++] = '\n'; if (!h) h = 1;
        size_t i = h % CASAS, k = 0;
        while (vistos[i] && vistos[i] != h && k++ < 4096) i = (i + 1) % CASAS;
        if (vistos[i] != h) { vistos[i] = h; if (write(saida, linha, n) < 0) pronto = -1; }
    }
    pthread_mutex_unlock(&tranca);
}

#define FOPEN(NOME) FILE *NOME(const char *c, const char *m) { static FILE *(*de)(const char *, const char *); if (!de) de = dlsym(RTLD_NEXT, #NOME); FILE *f = de(c, m); if (f) anota(c); return f; }
FOPEN(fopen)
FOPEN(fopen64)
#define MODO mode_t m = 0; if (fl & (O_CREAT | O_TMPFILE)) { va_list a; va_start(a, fl); m = va_arg(a, mode_t); va_end(a); }
#define OPEN(NOME) int NOME(const char *c, int fl, ...) { static int (*de)(const char *, int, ...); if (!de) de = dlsym(RTLD_NEXT, #NOME); MODO int f = de(c, fl, m); if (f >= 0) anota(c); return f; }
OPEN(open)
OPEN(open64)
#define OPENAT(NOME) int NOME(int d, const char *c, int fl, ...) { static int (*de)(int, const char *, int, ...); if (!de) de = dlsym(RTLD_NEXT, #NOME); MODO int f = de(d, c, fl, m); if (f >= 0) anota(c); return f; }
OPENAT(openat)
OPENAT(openat64)
