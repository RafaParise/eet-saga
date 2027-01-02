/* convidados.c - P228/P231: ficha, inventario e magias do 7o e do 8o da equipe (convidados na lista de familiares do motor).
 *
 * O motor so tem 6 vagas de retrato (CInfGame+0x6618) e as telas so abrem quem esta numa delas. Aqui o convidado ocupa uma vaga so
 * enquanto uma das quatro telas esta aberta; a troca se desfaz ao sair dela e, sempre, antes de salvar. Dois ao mesmo tempo so
 * enquanto um entrega item ao outro.
 * Entra por LD_PRELOAD. So age no executavel cujo BuildID e o de baixo (os enderecos sao dele) e so depois de conferir os bytes que troca;
 * em qualquer outro caso nao faz nada, e o jogo roda como sem ela. Compilar e testar: ferramentas/convidados.py
 *
 * Lua: uvConvidados() -> { {id=, retrato=, dica=, vida=, vidaMax=, sel=}, ... };  uvConvSeleciona(id, junta);  uvConvTela(id): a proxima
 * tela das quatro abre nele;  uvConvEstado() -> vaga trocada ou -1, e as seis vagas;  uvConvAcao(id) -> numero da acao em curso.
 * uvConvVaga(id) -> a vaga (0 a 5) em que ele esta agora, para as funcoes de retrato do jogo (clique, item largado, magia no retrato), ou -1;
 * uvConvDevolve(): logo depois delas; no mundo devolve tudo, numa das quatro telas, e na loja, fica so quem ela mostra. Quem usa: mods/univo_eet/lib/convidados.menu.
 * P227: uvConvLugar() -> 7 ou 8, o lugar livre para um convidado, ou 0 (ja ha dois, ou ninguem espera na tela "quem sai?");
 * uvConvAceita() -> tira dessa espera quem ia entrar numa equipe cheia e devolve o nome dele nos roteiros (o Lua faz o resto), ou nil.
 * uvConvEscolha() -> poe os convidados na lista da tela "quem sai?", para poderem ser dispensados por ela;
 * uvConvChega() -> true uma vez, quando um convidado saiu e quem esperava lugar deve entrar no dele. Perguntar so depois do "Pronto": com gente a
 * espera o motor reabre a tela no mesmo quadro, e o Lua nunca a ve fechada (partida de 26/12, 15h22).
 * uvConvEntra() -> o nome do convidado que deve entrar na vaga que um da equipe deixou, ou nil; nil tambem em cena, conversa ou tela de escolha (volta
 * depois). uvConvEntra(true): o mesmo, e da a vaga por preenchida.
 * Sair (LeaveParty: a tela, a conversa ou o roteiro) faz com o convidado tudo o que faz com um da equipe: conversa de despedida, roteiros, itens da historia.
 * E, sem o Lua: para as condicoes InParty, IsValidForPartyDialogue e InPartyAllowDead, convidado conta como da equipe. */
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
#define ATIVA (CHITIN ? EM(char *, CHITIN + 0x208) : 0) /* a tela aberta */
#define MUNDO EM(char *, CHITIN + 0x1160)
#define SELECT 0x58f0f0
#define SAVE 0x311820
#define SAI 0x457ba0 /* CGameSprite::LeaveParty */
#define MORRE 0x463400 /* CGameSprite::OnDeath */
#define MOSTRA 0x171c77 /* CGameAIBase::ExecuteAction, a ordem UnhideGUI: carrega a tela do mundo e chama UnhideInterface (0x3990b0) */
#define DORME 0x385300 /* CScreenStore::RestParty, o quarto da estalagem */
#define ROTEIRO 0x160b78 /* CGameAIBase::ProcessPendingTriggers, so com o roteiro automatico desligado: "ele esta numa vaga?" */
#define COND 0x161ca0 /* CGameAIBase::EvaluateStatusTrigger; a negacao (!InParty) e feita por quem a chama */
#define GANHA 0x265d31 /* CMessageAddItem::Run, "quem ganha esta na lista de familiares?": se sim, o motor manda uma copia ao protagonista */

/* CInfGame */
#define JOGO (CHITIN ? EM(char *, CHITIN + 0x10e0) : 0)
#define VAGA(j, i) EM(int, (j) + 0x6618 + 4 * (i))
#define QUANTOS(j) EM(short, (j) + 0x6630)
/* quem entrou com a equipe cheia espera aqui a tela "quem sai?" (CGameSprite::JoinParty > AddCharacterToOverflow) */
#define ESPERA(j) ((j) + 0x6670)
#define ESPERA_N(j) EM(int, (j) + 0x6680)
#define ESPERA_CONTA(j) EM(short, (j) + 0x6690)
/* a tela "quem sai?" na CScreenWorld: ate 10 pessoas, quantas (-1 = fechada) e se esta aberta */
#define ESCOLHA(m) ((int *)((m) + 0xa18))
#define ESCOLHA_N(m) EM(int, (m) + 0xa40)
/* CGameSave: o que a pessoa pode clicar. -1 = jogo normal; cena, cena leve, conversa, morte e a tela "quem sai?" tem valor proprio (SetInputMode) */
#define MODO(j) EM(int, (j) + 0x7978)
#define MIRA(j) EM(short, (j) + 0x4030) /* o que o proximo clique escolhe: 1 = um lugar, 2 = uma criatura */
#define AREA_ATIVA(j) EM(char *, (j) + 0x6598 + 8 * EM(unsigned char, (j) + 0x6590))
#define SOB_MOUSE(area) EM(int, (area) + 0x244) /* -1 = nada */
struct no { struct no *prox, *ant; intptr_t dado; };
#define MARCADOS(j) EM(struct no *, (j) + 0x66c0)
#define FAMILIARES(j) EM(struct no *, (j) + 0x6730)
#define GLOBAIS(j) EM(struct no *, (j) + 0x6640) /* a lista comeca em 0x6638 (MakeGlobal) */
/* CGameSprite: a CRE comeca em 0x558 */
#define CLASSE(s) EM(unsigned char, (s) + 0x3b) /* do tipo vivo (CAIObjectType em 0x30); o byte 0x273 da copia da CRE o motor nao usa */
#define RETRATO(s) ((s) + 0x558 + 0x34)
#define VIDA(s) EM(short, (s) + 0x558 + 0x24)
#define VIDAMAX(s) EM(short, (s) + 0x558 + 0x26)
#define NOME(s) EM(char *, (s) + 0x30) /* o nome dele nos roteiros: o CString do tipo vivo (na copia da CRE vem vazio) */
#define ACAO(s) EM(short, (s) + 0x3f8)
#define AREA(s) EM(char *, (s) + 0x18)
#define DA_EQUIPE(area) EM(unsigned char, (area) + 0x201) /* quantos da equipe ha nela; o convidado nao entra na conta */
/* CScreenWorld: quantas vezes a interface estava escondida quando uma conversa ou uma pausa a mostrou. Quem fecha conversa, bau ou tela, e quem despausa, tira 1 e esconde */
#define DIVIDA(m) EM(unsigned char, (m) + 0xb08)
#define SELECIONADO(tela) EM(int, (tela) + 0x48)

/* CGameSprite::ProcessAI escreve "membro da equipe" nestas tres copias da alianca de quem estiver numa vaga; devolver a vaga devolve as tres */
static const int ALIANCAS[3] = {0x38, 0x4b40, 0x4b58};
static struct { int dentro, antigo; unsigned char alianca[3]; } emp[2]; /* emprestimos: quem entrou e quem estava (-1 = a vaga era livre) */
static int nemp, pedido = -1;

/* o nome nos roteiros. O do tipo vivo (0x30) fica vazio, com a classe em 0, desde que a pessoa vira convidada ate o proximo save, e sem ele ninguem subia
 * para a vaga (partida de 26/12, 16h26). As outras duas copias do tipo comecam 8 bytes antes da alianca delas */
static char *nome_de(char *s) {
    for (int i = 0; s && i < 3; i++) {
        char *n = EM(char *, s + ALIANCAS[i] - 8);
        if (n && n[0]) return n;
    }
    return 0;
}

static char *sprite(int id) {
    char *s = 0;
    return id != -1 && !getshare(id, &s, 0) ? s : 0;
}

/* a classe (0x0b do tipo) ou o sexo (0x16): do tipo vivo, ou da primeira copia preenchida. Quem acabou de entrar na lista tem o tipo vivo e a copia do meio em 0 ate o
 * proximo save; a ultima guarda a verdade (partida de 30/12, 06h24: Minsc 12 e 1, dragao-fada recem-chamado contado como convidado) */
static int do_tipo(char *s, int desl) {
    for (int i = 0; i < 3; i++)
        if (EM(unsigned char, s + ALIANCAS[i] + 3)) return EM(unsigned char, s + ALIANCAS[i] - 8 + desl);
    return EM(unsigned char, s + 0x30 + desl);
}

/* o sprite do convidado, ou 0: esta na lista de familiares, tem retrato e nao tem classe de bicho nem sexo de familiar. O coelho, o gato e o furao do mago tem
 * retrato e classe de ladrao ou bardo: sem o sexo, um deles tomava a vaga de quem a equipe dispensava (partidas de 27/12, 02h33 e 02h42).
 * Quem acabou de entrar pela tela "quem sai?" passa um tempo com a classe viva em 0 (visto em partida, 26/12): 0 nas tres copias tambem vale */
static char *convidado(int id) {
    char *j = JOGO;
    if (!j) return 0;
    for (struct no *n = FAMILIARES(j); n; n = n->prox)
        if ((int)n->dado == id) {
            char *s = sprite(id);
            return s && do_tipo(s, 0x0b) <= 21 && do_tipo(s, 0x16) != 4 && RETRATO(s)[0] ? s : 0;
        }
    return 0;
}

static int vaga_de(int id) {
    char *j = JOGO;
    for (int i = 0; j && i < 6 && i < QUANTOS(j); i++)
        if (VAGA(j, i) == id) return i;
    return -1;
}

/* desfaz o emprestimo k. A vaga e procurada agora: arrastar um retrato troca a ordem da equipe no meio. tela: a aberta, se o dono dela muda de numero */
static void solta(int k, char *tela) {
    char *j = JOGO, *s = sprite(emp[k].dentro);
    int v = vaga_de(emp[k].dentro);
    if (j && v < 0) fprintf(stderr, "UVCONV vaga: %d saiu delas durante a troca\n", emp[k].dentro);
    else if (j && emp[k].antigo != -1) VAGA(j, v) = emp[k].antigo;
    else if (j) { /* a vaga era livre: fecha o buraco */
        if (tela && SELECIONADO(tela) > v) SELECIONADO(tela)--;
        for (; v < 5; v++) VAGA(j, v) = VAGA(j, v + 1);
        VAGA(j, 5) = -1;
        QUANTOS(j)--;
    }
    for (int i = 0; s && i < 3; i++) EM(unsigned char, s + ALIANCAS[i]) = emp[k].alianca[i];
    if (!k) emp[0] = emp[1];
    nemp--;
}

static void devolve(void) {
    while (nemp) solta(nemp - 1, 0);
}

/* v: a vaga, ou -1 para escolher; evita: a de quem esta na tela, que nao sai dela no meio de uma entrega de item. Devolve a vaga ou -1 */
static int poe(int id, int v, int evita) {
    char *j = JOGO;
    if (vaga_de(id) >= 0) return vaga_de(id);
    if (!j || !convidado(id) || nemp > 1 || QUANTOS(j) < 1 || QUANTOS(j) > 6) return -1;
    if (QUANTOS(j) < 6) v = QUANTOS(j)++, VAGA(j, v) = -1;
    else if (v < 0)
        for (v = 5; v == evita || (nemp && VAGA(j, v) == emp[0].dentro);) v--;
    emp[nemp].dentro = id;
    emp[nemp].antigo = VAGA(j, v);
    for (int i = 0; i < 3; i++) emp[nemp].alianca[i] = EM(unsigned char, sprite(id) + ALIANCAS[i]);
    nemp++;
    VAGA(j, v) = id;
    return v;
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
    for (struct no *p = FAMILIARES(j), *q; p && n < 8; p = q) {
        int id = (int)p->dado, marcado = 0;
        q = p->prox;
        if (!nemp && vaga_de(id) >= 0) { /* ganhou uma vaga de verdade: nao e mais convidado */
            F(int, 0x2ef760, char *, int)(j, id);
            continue;
        }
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

/* com magia, pocao ou item na mira, o clique no retrato nao olha a vaga: age em quem esta sob o mouse, e isso o motor so escreve em elemento do tipo portrait.
 * A figura do convidado nao e um, e o clique virava selecao (partida de 01/01/2027: o pergaminho levantava um dos seis e nao a convidada). Dura so o clique */
static char *na_mira;
static int sob_antes;
static void marca_mira(char *j, char *s, int id) {
    char *a = AREA_ATIVA(j);
    if (na_mira || (MIRA(j) != 1 && MIRA(j) != 2) || !a || AREA(s) != a) return;
    na_mira = a, sob_antes = SOB_MOUSE(a), SOB_MOUSE(a) = id;
}

static void tira_mira(char *j) {
    if (na_mira && j && AREA_ATIVA(j) == na_mira) SOB_MOUSE(na_mira) = sob_antes;
    na_mira = 0;
}

static uintptr_t das_quatro(char *tela);
static int l_divida(lua_State *L);
static int loja(char *tela);
static int l_vaga(lua_State *L) {
    char *t = ATIVA;
    int v = -1;
    if (t && (das_quatro(t) || loja(t))) v = poe(id_de(L), -1, SELECIONADO(t));
    else if (t && t == MUNDO && JOGO) {
        char *j = JOGO;
        int id = id_de(L);
        v = poe(id, -1, MIRA(j) && MARCADOS(j) ? vaga_de((int)MARCADOS(j)->dado) : -1); /* quem lanca a magia nao cede a vaga no meio dela */
        if (v >= 0) marca_mira(j, sprite(id), id);
    }
    pushnum(L, v);
    return 1;
}

static int l_devolve(lua_State *L) {
    (void)L;
    char *t = ATIVA;
    tira_mira(JOGO);
    if (t && (das_quatro(t) || loja(t))) { /* fica so quem a tela mostra; o resto sai com ela */
        for (int k = nemp; k--;)
            if (vaga_de(emp[k].dentro) != SELECIONADO(t)) solta(k, t);
    } else devolve();
    return 0;
}

static int l_lugar(lua_State *L) {
    char *j = JOGO;
    int n = 0;
    if (j)
        for (struct no *p = FAMILIARES(j); p; p = p->prox) n += convidado((int)p->dado) != 0;
    pushnum(L, j && ESPERA_N(j) > 0 && n < 2 ? 7 + n : 0);
    return 1;
}

static int l_aceita(lua_State *L) {
    char *j = JOGO, *s, nome[33] = "", *n;
    if (!j || ESPERA_N(j) < 1) return 0;
    if (!(s = sprite((int)*EM(intptr_t *, ESPERA(j) + 8)))) return 0;
    if ((n = NOME(s))) strncpy(nome, n, 32);
    if (!nome[0]) return 0; /* sem nome nenhum roteiro o alcanca: fica a escolha do jogo */
    F(void, 0x5c2430, char *, int, int)(ESPERA(j), 0, 1);
    if (ESPERA_CONTA(j) > 0) ESPERA_CONTA(j)--;
    pushstr(L, nome);
    return 1;
}

static int l_escolha(lua_State *L) {
    (void)L;
    char *j = JOGO, *m = CHITIN ? MUNDO : 0;
    for (struct no *p = j && m ? FAMILIARES(j) : 0; p; p = p->prox) {
        int id = (int)p->dado, n = ESCOLHA_N(m), *e = ESCOLHA(m), ja = 0;
        if (n < 0 || n > 9 || !convidado(id)) continue;
        for (int i = 0; i < n; i++) ja |= e[i] == id;
        if (ja) continue;
        int onde = n - ESPERA_N(j); /* antes de quem espera lugar */
        if (onde < 0) onde = 0;
        memmove(e + onde + 1, e + onde, (n - onde) * sizeof *e);
        e[onde] = id;
        ESCOLHA_N(m)++;
    }
    return 0;
}

static int saiu; /* um da equipe deixou a vaga dele */
static int l_sobe(lua_State *L) {
    char *j = JOGO, *quem = 0;
    int n = 0;
    /* com 6 ainda, `saiu` fica: o motor so esvazia a vaga um instante depois do LeaveParty (partida de 26/12, 15h36) */
    if (!saiu || !j || nemp || MODO(j) != -1 || QUANTOS(j) > 5 || ESPERA_N(j) > 0) return 0;
    for (struct no *p = FAMILIARES(j); p; p = p->prox) {
        char *s = convidado((int)p->dado);
        if (s && nome_de(s) && !n++) quem = nome_de(s);
    }
    if (!quem) return 0;
    if (tipo(L, 1) > 0) saiu = n > 1 && QUANTOS(j) < 5; /* sairam dois: o outro convidado sobe na vez seguinte */
    pushstr(L, quem);
    return 1;
}

static int abriu; /* um convidado saiu com gente a espera de lugar */
static int l_chega(lua_State *L) {
    char *j = JOGO;
    pushbool(L, abriu && j && ESPERA_N(j) > 0);
    abriu = 0;
    return 1;
}

static int l_estado(lua_State *L) {
    char *j = JOGO;
    pushnum(L, nemp ? vaga_de(emp[nemp - 1].dentro) : -1);
    for (int i = 0; i < 6; i++) pushnum(L, j ? VAGA(j, i) : -1);
    pushnum(L, j ? QUANTOS(j) : 0);
    return 8;
}

/* quem esta na lista de familiares e por que conta ou nao como convidado: so para a prova */
static int l_diag(lua_State *L) {
    char *j = JOGO, t[512] = "";
    int n = j ? snprintf(t, 100, "modo %x saiu %d emprestimos %d equipe %d espera %d ", MODO(j), saiu, nemp, QUANTOS(j), ESPERA_N(j)) : 0;
    for (struct no *p = j ? FAMILIARES(j) : 0; p && n < 440; p = p->prox) {
        char *s = sprite((int)p->dado);
        n += snprintf(t + n, sizeof t - n, "[%d classe %d retrato %.8s nome %.12s] ", (int)p->dado, s ? CLASSE(s) : -1, s ? RETRATO(s) : "?", nome_de(s) ? nome_de(s) : "-");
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
        {"uvConvidados", l_lista}, {"uvConvSeleciona", l_seleciona}, {"uvConvTela", l_tela}, {"uvConvEstado", l_estado}, {"uvConvAcao", l_acao}, {"uvConvDivida", l_divida}, {"uvConvVaga", l_vaga}, {"uvConvLugar", l_lugar}, {"uvConvAceita", l_aceita}, {"uvConvEscolha", l_escolha}, {"uvConvChega", l_chega}, {"uvConvEntra", l_sobe}, {"uvConvDevolve", l_devolve}, {"uvConvDiag", l_diag}};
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

/* CScreenStore: compra, venda, identificacao e templo servem a pessoa do retrato, como as quatro; mas ela nunca ABRE num convidado, so passa a ele pelo clique */
#define CLIQUE_LOJA 0x38a800 /* CScreenStore::OnPortraitLClick */
static int loja(char *tela) {
    return EM(uintptr_t, tela) - 0x10 - base == 0xcf8648;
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
        if (pedido == -1 && !nemp && m && !m->prox && convidado((int)m->dado)) pedido = (int)m->dado; /* so ele marcado: a tela abre nele */
        if (pedido != -1) devolve(), v = poe(pedido, -1, -1);
        /* de uma das quatro para outra: fica quem a pessoa escolheu */
        if (v >= 0) SELECIONADO(tela) = v;
    }
    pedido = -1;
    F(void, SELECT + 13, char *, char *)(chitin, tela);
    if (v >= 0) F(void, clique, char *, unsigned)(tela, v); /* a mochila e a ficha so trocam de dono pelo retrato */
}

static long (*save_velho)(void *, long, long, long, long);
static long save_novo(void *j, long a, long b, long c, long d) {
    int n = nemp, id[2], v[2];
    for (int i = 0; i < n; i++) id[i] = emp[i].dentro, v[i] = vaga_de(id[i]);
    devolve();
    long r = save_velho(j, a, b, c, d);
    for (int i = 0; i < n; i++) poe(id[i], v[i], -1);
    return r;
}

/* o motor disse que nao: a mesma pergunta com cada convidado numa vaga, so enquanto ela dura */
static int (*cond_velha)(void *, const unsigned short *);
static int cond_nova(void *quem, const unsigned short *c) {
    int r = cond_velha(quem, c);
    char *j = JOGO;
    if (r || !j || (*c != 0x4043 && *c != 0x40a8 && *c != 0x40d3)) return r;
    for (struct no *p = FAMILIARES(j); p && !r; p = p->prox) {
        int id = (int)p->dado, n = nemp;
        if (vaga_de(id) >= 0 || poe(id, -1, -1) < 0) continue;
        r = cond_velha(quem, c);
        if (nemp > n) solta(nemp - 1, 0);
    }
    return r;
}

/* o motor, com quem e so familiar, pula a conversa de despedida, os roteiros e os itens da historia. Com uma vaga emprestada ele faz tudo;
 * depois a vaga volta ao dono, e quem esperava lugar continua a esperar (entra como convidado, uvConvChega) */
static short (*sai_velha)(char *);
static short sai_nova(char *s) {
    char *j = JOGO, *area = AREA(s);
    int id = EM(int, s + 0x48);
    if (!j || !convidado(id)) {
        if (vaga_de(id) >= 0) saiu = 1;
        return sai_velha(s);
    }
    devolve();
    int v = poe(id, -1, -1);
    if (v < 0) return sai_velha(s);
    int antigo = emp[0].antigo, espera = ESPERA_N(j);
    nemp = 0;
    F(int, 0x2ef760, char *, int)(j, id); /* RemoveCharacterFromFamiliars */
    /* MakeGlobal ja o pos na lista de quem anda fora da equipe, e a saida poe de novo: sem isto o save o grava em DOBRO (visto nos saves de 26/12) */
    for (struct no *q = GLOBAIS(j); q; q = q->prox)
        if ((int)q->dado == id) {
            F(void, 0x5c5630, char *, struct no *)(j + 0x6638, q); /* CPtrList::RemoveAt */
            break;
        }
    if (antigo != -1) ESPERA_N(j) = 0;
    unsigned char n = area ? DA_EQUIPE(area) : 0;
    short r = sai_velha(s);
    if (area) DA_EQUIPE(area) = n;
    if (antigo != -1) {
        int q = QUANTOS(j);
        for (int i = q; i > v; i--) VAGA(j, i) = VAGA(j, i - 1);
        VAGA(j, v) = antigo;
        QUANTOS(j)++;
        F(void, 0x2e5900, char *, unsigned char, int)(j, q, 1); /* EnablePortrait: a saida apagou o ultimo */
        ESPERA_N(j) = espera;
        abriu = espera > 0;
    }
    return r;
}

/* CGameSprite::OnDeath tira da lista de familiares quem morre e o poe neutro: o convidado deixava de ser da equipe, e ressuscitado ficava parado. Com o
 * segundo argumento em 1 (o que a prisao magica ja usa) ela faz o resto e nao mexe na lista: morto, ele continua convidado, como um dos seis (univo-core, 26/12) */
static void (*morre_velha)(char *, int);
static void morre_nova(char *s, int fica) {
    morre_velha(s, fica || convidado(EM(int, s + 0x48)) ? 1 : 0);
}

/* o quarto da estalagem faz dormir as seis vagas e a lista de familiares: quem cedeu a vaga ao convidado da tela nao esta em nenhuma das duas e passava a
 * noite em claro. Devolve antes, e a tela volta a quem e da vaga */
static void (*dorme_velha)(char *);
static void dorme_nova(char *tela) {
    char *j = JOGO;
    if (nemp && j) {
        devolve();
        if (SELECIONADO(tela) >= QUANTOS(j)) SELECIONADO(tela) = 0;
        F(void, CLIQUE_LOJA, char *, unsigned)(tela, SELECIONADO(tela));
    }
    dorme_velha(tela);
}

/* UnhideGUI mostrava a interface e deixava a DIVIDA: a conversa seguinte, ou a despausa, escondia tudo de novo, e sem ela nao se salva nem se abre nada (volta do
 * Icewind Dale, partidas de 26/12). A ordem do roteiro e "mostre": a divida acaba nela */
static void mostra_nova(void) {
    char *m = MUNDO;
    if (!m) return;
    DIVIDA(m) = 0;
    F(void, 0x3990b0, char *)(m);
}

static int l_divida(lua_State *L) {
    char *m = MUNDO;
    pushnum(L, m ? DIVIDA(m) : -1), pushbool(L, F(unsigned char, 0x4df9a0, void)());
    return 2;
}

/* o botao do roteiro automatico (CInfGame + 0x9524) so parava quem esta numa vaga: com ele desligado o convidado seguia lutando sozinho (partida de 26/12,
 * 21h58). Convidado conta como da equipe */
static int obedece(char *j, int id) {
    return F(short, 0x2e4d70, char *, int)(j, id) != -1 || convidado(id); /* GetCharacterPortraitNum */
}

/* item dado (GiveItem, GiveItemCreate) a quem esta na lista de familiares vai a ele E ao protagonista: no familiar tanto faz, no convidado saia em dobro
 * (partida de 30/12, 05h59: entregas-eet/sondar_item_ao_convidado.py). So o familiar de verdade manda a copia */
static int manda_copia(int id) {
    char *j = JOGO;
    for (struct no *n = j ? FAMILIARES(j) : 0; n; n = n->prox)
        if ((int)n->dado == id) return !convidado(id);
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
    static const unsigned char S[13] = {0xf3, 0x0f, 0x1e, 0xfa, 0x48, 0x85, 0xf6, 0x0f, 0x84, 0x23, 0x01, 0x00, 0x00}; /* endbr64; test rsi,rsi; je */
    static const unsigned char G[13] = {0xf3, 0x0f, 0x1e, 0xfa, 0x55, 0x48, 0x89, 0xe5, 0x41, 0x57, 0x4c, 0x8d, 0x3d}; /* ...; lea r15,[rip+x] */
    int certo = 0;
    dl_iterate_phdr(acha, &certo);
    if (!certo) return;
    static const unsigned char C[16] = {0xf3, 0x0f, 0x1e, 0xfa, 0x55, 0x48, 0x89, 0xe5, 0x41, 0x57, 0x41, 0x56, 0x4c, 0x8d, 0x75, 0x88}; /* ate lea r14,[rbp-0x78] */
    if (memcmp((void *)(base + COND), C, 16)) return;
    if (memcmp((void *)(base + SELECT), S, 13) || memcmp((void *)(base + SAVE), G, 13)) return;
    static const unsigned char L[14] = {0xf3, 0x0f, 0x1e, 0xfa, 0x41, 0x57, 0x41, 0x56, 0x41, 0xbe, 0xff, 0xff, 0xff, 0xff}; /* ate mov r14d,-1 */
    if (memcmp((void *)(base + SAI), L, 14)) return;
    static const unsigned char M[15] = {0xf3, 0x0f, 0x1e, 0xfa, 0x53, 0x80, 0xbf, 0x18, 0x49, 0x00, 0x00, 0x00, 0x48, 0x89, 0xfb}; /* ate mov rbx,rdi; o je seguinte usa a flag do cmpb, e o salto nao mexe nela */
    if (memcmp((void *)(base + MORRE), M, 15)) return;
    static const unsigned char R[18] = {0x8b, 0x73, 0x48, 0xe8, 0xf0, 0x41, 0x18, 0x00, 0x66, 0x83, 0xf8, 0xff, 0x0f, 0x84, 0x62, 0xfe, 0xff, 0xff}; /* mov esi,[rbx+0x48]; call; cmp ax,-1; je */
    if (memcmp((void *)(base + ROTEIRO), R, 18)) return;
    static const unsigned char Q[13] = {0xf3, 0x0f, 0x1e, 0xfa, 0x41, 0x57, 0x41, 0x56, 0x49, 0x89, 0xfe, 0x41, 0x55}; /* ate push r13 */
    if (memcmp((void *)(base + DORME), Q, 13)) return;
    static const unsigned char U[24] = {0x48, 0x8b, 0x05, 0x22, 0x19, 0xbb, 0x00, 0x48, 0x8b, 0xb8, 0x60, 0x11, 0x00, 0x00, 0xe8, 0x26, 0x74, 0x22, 0x00, 0xe9, 0xa1, 0xc5, 0xff, 0xff}; /* mov rax,[chitin]; mov rdi,[rax+0x1160]; call; jmp 0x16e230 */
    if (memcmp((void *)(base + MOSTRA), U, 24)) return;
    static const unsigned char I[14] = {0x48, 0x8b, 0xb8, 0xe0, 0x10, 0x00, 0x00, 0x48, 0x81, 0xc7, 0x28, 0x67, 0x00, 0x00}; /* mov rdi,[rax+0x10e0]; add rdi,0x6728 */
    static const unsigned char J[9] = {0x48, 0x85, 0xc0, 0x0f, 0x84, 0xa3, 0x00, 0x00, 0x00}; /* depois do call: test rax,rax; je 0x265df0 */
    if (memcmp((void *)(base + GANHA), I, 14) || memcmp((void *)(base + GANHA + 19), J, 9)) return;
    unsigned char *t = mmap(0, 4096, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    if (t == MAP_FAILED) return;
    uintptr_t r15 = base + 0xa7f7a1;
    memcpy(t, G, 10);
    t[10] = 0x49, t[11] = 0xbf; /* movabs r15 */
    memcpy(t + 12, &r15, 8);
    salto(t + 20, (void *)(base + SAVE + 17));
    memcpy(t + 64, C, 16);
    salto(t + 80, (void *)(base + COND + 16));
    memcpy(t + 128, L, 14);
    salto(t + 142, (void *)(base + SAI + 14));
    memcpy(t + 192, M, 15);
    salto(t + 207, (void *)(base + MORRE + 15));
    memcpy(t + 320, Q, 13);
    salto(t + 333, (void *)(base + DORME + 13));
    dorme_velha = (void *)(t + 320);
    uintptr_t u = (uintptr_t)mostra_nova;
    t[384] = 0x48, t[385] = 0xb8; /* movabs rax; call rax */
    memcpy(t + 386, &u, 8);
    t[394] = 0xff, t[395] = 0xd0;
    salto(t + 396, (void *)(base + 0x16e230));
    uintptr_t o = (uintptr_t)obedece;
    memcpy(t + 256, R, 3);
    t[259] = 0x48, t[260] = 0xb8; /* movabs rax; call rax; test eax,eax; je + 13 */
    memcpy(t + 261, &o, 8);
    memcpy(t + 269, (const unsigned char[6]){0xff, 0xd0, 0x85, 0xc0, 0x74, 13}, 6);
    salto(t + 275, (void *)(base + ROTEIRO + 18)); /* parado, como um dos seis */
    salto(t + 288, (void *)(base + 0x1609ec)); /* o roteiro segue */
    uintptr_t g = (uintptr_t)manda_copia;
    memcpy(t + 448, (const unsigned char[5]){0x8b, 0x7b, 0x08, 0x48, 0xb8}, 5); /* mov edi,[rbx+8]; movabs rax; call rax; test eax,eax; je + 13 */
    memcpy(t + 453, &g, 8);
    memcpy(t + 461, (const unsigned char[6]){0xff, 0xd0, 0x85, 0xc0, 0x74, 13}, 6);
    salto(t + 467, (void *)(base + 0x265d4d)); /* familiar: a copia ao protagonista */
    salto(t + 480, (void *)(base + 0x265df0)); /* so a quem ganhou */
    mprotect(t, 4096, PROT_READ | PROT_EXEC);
    save_velho = (void *)t, cond_velha = (void *)(t + 64), sai_velha = (void *)(t + 128), morre_velha = (void *)(t + 192);
    if (troca(base + GANHA, t + 448) && troca(base + MOSTRA, t + 384) && troca(base + DORME, (void *)dorme_nova) && troca(base + ROTEIRO, t + 256) && troca(base + MORRE, (void *)morre_nova) && troca(base + SAI, (void *)sai_nova) && troca(base + COND, (void *)cond_nova) && troca(base + SAVE, (void *)save_novo) && troca(base + SELECT, (void *)select_novo)) fprintf(stderr, "UVCONV pronta\n");
}
