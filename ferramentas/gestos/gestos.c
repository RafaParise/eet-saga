/* gestos.c - P125: o que o personagem faz e carrega, visto no corpo dele. SO MEXE NO DESENHO: nenhuma regra, tempo, dado ou save passa por aqui.
 *
 * Entra por LD_PRELOAD, ao lado das outras (as funcoes que divide com elas estao em entra_tarde). So age no executavel do BuildID abaixo e so depois de conferir os bytes que troca.
 * Compilar, conferir e testar: ferramentas/gestos.py. O que o motor permite e o que se decidiu: docs/GESTOS.md
 *
 * Arma guardada. O motor (CGameAnimationTypeCharacter) tem quatro figuras por personagem, na ordem em que as desenha: corpo, elmo, escudo e arma. A arma esta sempre na
 *   mao, em paz ou em luta, e some enquanto se conjura. Aqui, em paz e ao conjurar, a figura da arma aponta para outro arquivo so durante o desenho: o CONJUNTO+LETRAS+GD do
 *   guardadas.py, com ela nas costas ou na cintura; o escudo vai as costas so ao conjurar. Como e a mesma figura, a cor do item e o brilho vem juntos. Depois do desenho tudo volta ao que era.
 *   Em luta = golpeando, atirando, levando dano ou com ordem de atacar, agora ou ha menos de GUARDA ticks do relogio do jogo (a pausa nao conta). A pose de guarda nao
 *   serve de sinal: o motor deixa a pessoa nela tambem em paz (29/12, visto em partida).
 * Varinha, pocao e pergaminho (P185, P186). Quem usa um deles, parado, toma por instantes a pose de um arquivo que o corpo ja tem (tiro de arco, de besta, conjurar) com o objeto na mao, do
 *   icone do item; a arma vai ao corpo. O uso e do motor, no tempo dele: aqui so se anota quem usou o que. Andar, golpear, levar dano ou conjurar vencem a pose na hora. Desenhos e
 *   lugares da mao: usadas.py (uvusar.txt, uvmaos.bin, UVUSnnnn).
 * Pergaminho que lanca magia (P357). O motor le o pergaminho e, em seguida, faz a pessoa conjurar. Conjuracao que comeca logo depois de um pergaminho e dele: ele flutua diante da pessoa,
 *   abaixo do brilho e aberto para quem olha a tela (ciclo FLUTUA do desenho), ate ela acabar; de costas o corpo o taparia, e ele fica ao lado. Magia da memoria nao tem pergaminho antes, e nao mostra nada.
 *   Cada magia diz o seu brilho, e dois deles descem ate o pe: nesses o pergaminho desce junto (DESCE).
 * Arremesso (P347). O motor joga toda arma com o golpe de cima (movimento 8), embora o reves e a estocada ja estejam carregados. Aqui, logo depois de ele comecar o movimento, as figuras passam ao
 *   golpe sorteado pelos tres pesos do ataque de longe do item (golpes_no_arremesso.tph). O movimento continua a ser o 8 para o motor: tempo, som e hora de soltar a arma nao mudam. O sorteio e daqui,
 *   e nao gasta numero do jogo.
 * Gestos de conjurar (P348 a P350). O motor sorteia um de quatro movimentos de conjurar e um de quatro de lancar, sem olhar a magia. Aqui, so no desenho, a familia (mago, sacerdote, druida) e a escola
 *   da magia em curso escolhem o gesto: uma lista de quadros do mesmo arquivo CA, na tabela GESTO. O relogio do gesto e o do jogo; o do motor corre por baixo, igual. O mago alterna o gesto novo da escola
 *   com um par dos originais; magia sem escola e poder de criatura ficam com o sorteio do motor.
 * Rastro do elemento (P346). O motor ja sabe soltar um rastro de faiscas atras de um projetil, numa de doze cores, mas so o liga pelo arquivo do projetil, que e o mesmo para a arma comum e a de fogo; e
 *   projetil com numero novo furaria a imunidade, que e por numero. Aqui se liga o rastro no proprio projetil em voo, pela cor do maior dano de elemento que ele leva de um item. Nada mais nele muda.
 *   As faiscas sao pontos de um pixel (30/12, em partida: ninguem ve). Por isso o rastro que se ve e outro, tambem do motor: a figura que ele solta no caminho a cada tantos passos (rastro_do_elemento.py).
 * Oficios (P352 a P355). O motor nao mexe o corpo de quem sopra, procura armadilha, acha ilusao, desarma, abre fechadura, furta, abre bau, canta, expulsa mortos-vivos ou danca. Aqui, so no desenho, cada um
 *   toma um gesto da tabela OFICIO. Os que o motor resolve num instante (furtar, desarmar, abrir) comecam quando a funcao dele responde que acabou: chance e tempo sao os dele. Os que duram (procurar, cantar)
 *   seguem a batida do proprio motor, uma por rodada, e so em quem esta parado. Andar, golpear, levar dano ou conjurar vencem o gesto na hora. O sopro se reconhece por uvsopro.txt (gestos.py, sopros).
 * UVGESTOS_LOG=arquivo anota cada mudanca em arquivo.PID (um por partida), e UVGESTOS_CEGA=1 anota sem mudar o desenho (so para a prova). */
#define _GNU_SOURCE
#include <elf.h>
#include <link.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <sys/mman.h>
#include <unistd.h>

static const unsigned char ID[20] = {0x42, 0x47, 0x82, 0x1a, 0x11, 0x69, 0x2c, 0xc5, 0xa3, 0xe5, 0xa2, 0xa5, 0x5b, 0x72, 0x12, 0x54, 0xf0, 0xb1, 0x04, 0xeb};
static uintptr_t base;
#define EM(t, d) (*(t *)((char *)(d)))
#define F(ret, desloc, ...) ((ret(*)(__VA_ARGS__))(base + (desloc)))

#define DESENHA 0x401650 /* CGameAnimationTypeCharacter::Render */
#define MEDE 0x3e2d30    /* CGameAnimationTypeCharacter::CalculateFxRect */
#define DESENHA_V 0x401de0 /* as mesmas duas em CGameAnimationTypeCharacterOld, os corpos do Baldur's Gate 1 */
#define MEDE_V 0x3e30d0
#define ESPELHA EM(int, base + 0xdcbb18) /* CGameAnimationType::MIRROR_BAM: 0 = o corpo antigo usa os arquivos E, do lado direito */
#define figura_nova F(void, 0x5ba4a0, char *, uint64_t)          /* CVidCell::CVidCell(CResRef) */
#define comprimento_do_motor F(short, 0x5babe0, char *, unsigned short) /* CVidCell::GetSequenceLength: so o byte de baixo */
#define RELOGIO(s) EM(unsigned, (s) + 0x3a4)
#define ACAO(s) EM(short, (s) + 0x3f8)
#define USA 0x441490       /* CGameSprite::UseItem */
#define USA_PONTO 0x442d40 /* CGameSprite::UseItemPoint */
#define GASTA 0x440670     /* CGameSprite::CheckIfUsedUp: na hora do uso, com o item ainda vivo */
#define MOVE 0x467aa0      /* CGameSprite::SetSequence */
#define MOVE_N 0x3e1060    /* CGameAnimationTypeCharacter::SetSequence */
#define MOVE_V 0x3de820    /* o mesmo em CGameAnimationTypeCharacterOld */
#define ataque_do_item F(char *, 0x232970, char *, int) /* CItem::GetAbility */
#define MOVIMENTO(s) EM(short, (s) + 0x46f8)
#define NA_MAO(s) EM(char *, (s) + 0xfc0 + 8 * EM(unsigned char, (s) + 0x10f8))
#define ATAQUE(s) EM(short, (s) + 0x10fa)
enum { ATIRA = 8, CIMA = 11, REVES = 12, ESTOCADA = 13 };
#define ESPERA(s) EM(short, (s) + 0x3ec)
#define ITEM(s) EM(char *, (s) + 0x4ad0)
#define LIBERADO(s) EM(int, (s) + 0x497c) /* 0 = a rodada ainda esta ocupada: o motor segura o uso, e a pose espera com ele */
#define FIGURAS(s) EM(char *, (s) + 0x3c28)
#define TEXTO_DA_ACAO(s) EM(char *, (s) + 0x458)   /* a acao em curso: o texto e o numero dela */
#define NUMERO_DA_ACAO(s) EM(int, (s) + 0x448)
#define nome_da_magia F(void, 0x160fb0, char *, int, char **)     /* CGameAIBase::DecodeSpell: 2103 -> SPWI103 */
#define nasce_texto F(void, 0x5c8b70, char **, const char *)      /* CString */
#define morre_texto F(void, 0x5c89c0, char **)
#define nasce_nome F(void, 0x5a9990, uint64_t *, const char *)    /* CResRef = texto */
#define acha_arquivo F(char *, 0x586730, uint64_t *, int, int)    /* dimmGetResObject; soltar nao faz nada neste executavel */
#define CLASSE(s) EM(unsigned char, (s) + 0x3b)
#define tipo_da_magia F(unsigned short, 0x2b9f50, char *) /* CSpell::GetCasterType: 1 mago, 2 sacerdote */
#define proibida_a F(unsigned, 0x2b9df0, char *)          /* CSpell::GetNotUsableBy: bit 30 clerigo e paladino, bit 31 druida e patrulheiro */
#define escola_da_magia F(unsigned char, 0x2ba1f0, char *) /* CSpell::GetSchool */
#define FEITO EM(short, base + 0xabf84c)
#define VOA 0x28c850       /* CProjectileBAM::AIUpdate, a cada passo do voo */
#define FAISCA(p) EM(int, (p) + 0x10c)       /* 0 = sem rastro */
#define COR_DA_FAISCA(p) EM(short, (p) + 0xc0)
#define FURTA 0x445340    /* CGameSprite::PickPockets(CGameSprite*) */
#define DESARMA 0x4464a0  /* CGameSprite::RemoveTraps(CGameAIBase*) */
#define ABRE 0x4481d0     /* CGameSprite::PickLock(CGameAIBase*) */
#define BAU 0x19be90      /* CGameContainer::OpenContainer(CAIObjectType *de quem abre). A CGameSprite::UseContainer() (0x41a8a0) existe e ninguem a chama: o compilador a copiou para dentro da ExecuteAction (30/12) */
#define FEITICO 0x438080  /* CGameSprite::Spell(CGameAIBase*) */
#define FEITICO_PONTO 0x43b0e0 /* CGameSprite::SpellPoint() */
#define FORCADO 0x555150  /* CGameAIBase::ForceSpell(CGameSprite*): tambem de armadilha e de area, que nao sao gente */
#define FORCADO_PONTO 0x557480 /* CGameAIBase::ForceSpellPoint() */
#define E_GENTE(s) (EM(unsigned char, (s) + 8) == EM(unsigned char, base + 0xac4c20)) /* CGameObject::TYPE_SPRITE */
#define PORTAS 0x41d9c0   /* CGameSprite::UseDoor() */
#define ESCONDER 0x444d10 /* CGameSprite::Hide() */
#define ARROMBAR 0x449590 /* CGameSprite::BashDoor(CGameAIBase*) */
#define DAR 0x456df0      /* CGameSprite::GiveItem(CGameSprite*): alguem entrega um item a outro, por roteiro */
#define APANHAR 0x41f870  /* CGameSprite::PickUpItem(): idem, do chao */
#define MODO(s) EM(unsigned char, (s) + 0x3a11)  /* 1 cancao, 2 armadilhas, 3 furtivo, 4 expulsar, 5 danca do xama: MODAL.IDS */
#define NUMEROS(s) ((s) + (EM(int, (s) + 0x4e8c) ? 0x1120 : 0x1dc0)) /* CDerivedStats em uso */
#define ARMADILHAS(s) EM(short, NUMEROS(s) + 0x3a)
#define ILUSOES(s) EM(int, NUMEROS(s) + 0x78)
#define GERAL(s) EM(unsigned char, (s) + 0x39)   /* GENERAL.IDS: 2 = animal */
#define PASSO 0x4b7440     /* CGameSprite::AIUpdate, a cada tique de cada personagem */
#define LUGAR(o) ((int *)((o) + 0xc))        /* x, y e altura de tudo que esta na area */
#define AREA(o) EM(void *, (o) + 0x18)
#define solta_figura F(int, 0x2c5130, char **, void *, int *, int, const int *, int, int, int) /* CVisualEffect::Load(nome, area, onde, de quem (-1 = de ninguem: fica parada), destino, altura, 1, 0) */
#define centro_do_quadro F(int, 0x5ba940, char *, int *)  /* CVidCell::GetCurrentCenterPoint */
#define tamanho_do_quadro F(int, 0x5baa90, char *, int *) /* CVidCell::GetCurrentFrameSize */
#define LEVA(p) EM(char *, (p) + 0x78)       /* a lista de efeitos: no = {proximo, anterior, efeito} */
#define ERRO EM(short, base + 0xabf846)
static const int ATACANDO[] = {0xad22b0, 0xad2208, 0xad2200, 0xad21f2, 0xad21b8}; /* Attack, GroupAttack, AttackNoSound, AttackOneRound, AttackReevaluate */

/* onde mora cada coisa em CGameAnimationTypeCharacter (N) e em CGameAnimationTypeCharacterOld (V): a figura em uso de cada parte e a de cada arquivo */
enum { VAZIA, CORPO, ELMO, ESCUDO, ARMA };
struct forma {
    int parte[5];                          /* pela ordem acima */
    int g1, g1e, w2, w2e, ca, cae;         /* figuras do corpo; 0 = esta forma nao tem */
    int arma_g1, escudo_g1, direcao, com_arma, com_elmo, na_frente, ultima;
    int por_grupo, dano, chao;             /* ciclos por movimento do G1; do dano ao chao o motor fica como e */
};
static const struct forma N = {{0, 0xd00, 0x1db0, 0x1888, 0x1360}, 0xd10, 0, 0, 0, 0xe48, 0, 0x1370, 0x1898, 0x240a, 0x240c, 0x2414, 0x241c, 0x2425, 9, 4, 6},
                          V = {{0, 0xcf8, 0x34e8, 0x2868, 0x1be8}, 0xd10, 0xe48, 0xf80, 0x10b8, 0x11f0, 0x1328, 0x1c00, 0x2880, 0x528a, 0x528c, 0x5294, 0x529c, 0x52a5, 8, 5, 7};
static int parado(const struct forma *f, int g) { /* de pe, sem andar nem cair. No corpo novo, 7 e 8 (G17 e G18) sao quem esta parado virando a cabeca: sem eles a busca de armadilha perdia uma batida em cada duas (30/12, P353) */
    return (g > 0 && g < f->dano) || (f == &N && (g == 7 || g == 8));
}
#define DIRECAO(a) EM(short, (a) + f->direcao)
#define COM_ARMA(a) EM(int, (a) + f->com_arma)
#define COM_ELMO(a) EM(int, (a) + f->com_elmo)
#define ARMA_NA_FRENTE(a) EM(int, (a) + f->na_frente)
#define ULTIMA_DIRECAO(a) EM(unsigned char, (a) + f->ultima) /* dai em diante e espelho, ou o arquivo E no corpo antigo */
#define PALETA_PROPRIA(a) EM(int, (a) + 0xba8)
#define SOMBRA_V(a) EM(char *, (a) + 0x43d0) /* o corpo antigo tem a sombra em figura a parte, desenhada sempre; o novo a traz no proprio corpo */
/* CVidCell */
#define RECURSO 0x108
#define NOME 0x110
#define QUADRO(f) EM(short, (f) + 0x118)
#define CICLO(f) EM(unsigned short, (f) + 0x11a)
#define PRONTO(f) EM(void *, (f) + 0x128)
static int comprimento(char *f, int ciclo) { /* o motor devolve um byte, e o GD tem ate 562 quadros por ciclo: 507 virava 251, e 256, dos corpos pequenos antigos, 0. O cajado da maga saia com o quadro de outra pose (30/12, p348/j) */
    comprimento_do_motor(f, ciclo); /* carrega o arquivo */
    char *r = EM(char *, f + RECURSO), *novo = r ? EM(char *, r + 0x70) : 0, *velho = r ? EM(char *, r + 0x68) : 0, *tabela = r ? EM(char *, r + 0x88) : 0;
    if (!tabela || (!novo && !velho)) return 0;
    int ciclos = novo ? EM(unsigned short, novo + 0xc) : EM(unsigned char, velho + 0xa);
    return ciclo >= 0 && ciclo < (ciclos ? ciclos : 256) ? EM(short, tabela + 4 * ciclo) : 0;
}
#define GUARDA 45 /* ticks: tres segundos de jogo depois da ultima pose de luta */

static FILE *diario;
static int cega; /* so para a prova: anota os tempos e nao desenha nada, para comparar */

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

/* o arquivo que troca o fim (duas letras) do nome de uma figura: a arma dela guardada (GD), o corpo e o elmo em outra pose (SA, SX, CA) */
struct outro { uint64_t de; char fim[4]; char *fig; };
static struct outro feito[8192];

static char *figura(uint64_t de, const char *fim) { /* 0 = nao ha */
    if (!de) return 0;
    uint32_t f4 = 0;
    memcpy(&f4, fim, strlen(fim));
    unsigned h = ((de ^ f4) * 0x9e3779b97f4a7c15ull) >> 51;
    for (int k = 0; k < 8192; k++, h = (h + 1) & 8191) {
        struct outro *g = &feito[h];
        if (g->de == de && !memcmp(g->fim, &f4, 4)) return g->fig;
        if (g->de) continue;
        char n[12] = {0};
        memcpy(n, &de, 8);
        size_t t = strlen(n);
        g->de = de;
        memcpy(g->fim, &f4, 4);
        if (*fim) {
            if (t < 6) return 0;
            if (!strcmp(fim, "GD")) {
                if (nlista < 0) le_lista();
                if (t < 7 || strcasecmp(n + t - 2, "G1")) return 0;
                char chave[8] = {0};
                memcpy(chave, n, t - 2);
                if (!nlista || !bsearch(chave, lista, nlista, 8, ordem)) return 0;
            }
            strcpy(n + t - 2, fim);
            if (strlen(n) > 8) return 0;
            if (n[0] >= 'a' && n[0] <= 'z') for (char *p = n + t - 2; *p; p++) *p |= 32; /* CResRef guarda minusculas ou maiusculas conforme veio: segue o original */
        }
        uint64_t nome;
        memcpy(&nome, n, 8);
        char *c = calloc(1, 0x138);
        if (!c) return 0;
        figura_nova(c, nome);
        if (EM(void *, c + RECURSO)) g->fig = c;
        if (diario) fprintf(diario, "desenho %.8s %s\n", n, g->fig ? "ok" : "falta"), fflush(diario);
        return g->fig;
    }
    return 0;
}
static char *desenho(char *f) { return figura(EM(uint64_t, f + NOME), "GD"); } /* a figura da arma na mao -> a dela guardada, ou 0 */

/* ---------- o que se usa com a mao ---------- */
enum { VARINHA, BEBER, LER };
struct item { char nome[8]; uint64_t obj; int gesto; };
struct maos { char corpo[8]; signed char xy[3][16][2]; };
static struct item *itens;
static struct maos *maos;
static int nitens = -1, nmaos;
static const char *const POSE[3] = {"SA", "SX", "CA"};
/* os quadros da pose, um por tique; o ultimo fica, e so com ele o objeto aparece: antes, a mao ainda nao chegou ao lugar dele. [corpo novo, corpo antigo]. O ultimo e o FICA do usadas.py, onde a mao foi medida */
static const unsigned char SOBE[2][3][6] = {{{2, 3, 4, 5, 6, 6}, {3, 4, 5, 6, 7, 8}, {10, 11, 30, 30, 30, 30}}, {{1, 2, 3, 5, 5, 5}, {3, 4, 5, 6, 6, 6}, {0, 0, 0, 0, 0, 0}}};
static const int SOBRA[3] = {10, 24, 10}; /* tiques que a pose dura depois do uso: a pocao sai na hora, e e so aqui que se ve beber */
#define LOGO 30   /* tiques entre o uso do pergaminho e a conjuracao que e dele */
#define MINIMO 24 /* o que esperou pela rodada sai na hora: a pose dura ao menos isto */
#define FLUTUA 16 /* o ciclo do pergaminho aberto, no usadas.py */
/* o meio dele, a partir do pe, por direcao de 0 (frente) a 8 (costas). O brilho do motor fica a mesma altura do chao em corpo alto e baixo (33 pontos; de costas, 50), medido em p357/c e p357/d */
static const signed char EMBAIXO[9][2] = {{0, -15}, {-12, -15}, {-22, -16}, {-29, -17}, {-31, -18}, {-30, -22}, {-27, -26}, {-22, -30}, {-18, -32}};
/* quanto ele desce a mais, pelo brilho da magia (palavra 0x22 dela, de 9 a 16). O anel do 9 e a nuvem do 13 chegam ao pe da pessoa e o tapavam; 10, 11, 12 e 14 param acima dele (01/01/2027, folhas de p355-p357) */
static const signed char DESCE[17] = {[9] = 28, [13] = 28};
static int desce(unsigned brilho) { return brilho < sizeof DESCE ? DESCE[brilho] : 0; }
#define RODADA 130 /* tiques depois do uso em que a conjuracao dele ja acabou de certeza: a mais longa leva 100 */
#define QUADRADO 40 /* o quadro do objeto, com o centro no meio */

static void le_usos(void) {
    nitens = 0;
    char l[64], n[16], o[16];
    int g;
    FILE *f = fopen("override/uvusar.txt", "r"), *m = fopen("override/uvmaos.bin", "rb");
    if (f && m) {
        while (fgets(l, sizeof l, f)) {
            if (sscanf(l, "%8s %8s %d", n, o, &g) != 3 || g < 0 || g > 2) continue;
            if (!(nitens & 255)) {
                void *p = realloc(itens, (nitens + 256) * sizeof *itens);
                if (!p) break;
                itens = p;
            }
            struct item *i = &itens[nitens++];
            memset(i, 0, sizeof *i);
            memcpy(i->nome, n, strlen(n)), i->gesto = g;
            if (*o != '-') memcpy(&i->obj, o, strlen(o));
        }
        fseek(m, 0, SEEK_END);
        long t = ftell(m);
        rewind(m);
        if (t > 0 && (maos = malloc(t))) nmaos = fread(maos, sizeof *maos, t / sizeof *maos, m);
        qsort(itens, nitens, sizeof *itens, ordem);
        qsort(maos, nmaos, sizeof *maos, ordem);
    }
    if (f) fclose(f);
    if (m) fclose(m);
}

static int segunda_arma(char *f) { /* CONJUNTO+LETRAS+O+G1; sem o O e escudo, que so vai para as costas de quem conjura */
    char c = ((char *)(f + NOME))[5];
    return c == 'O' || c == 'o';
}

/* ---------- os gestos de conjurar ---------- */
/* Cada lista: G:A-B = quadros A a B do grupo G do CA (8 = o arquivo SA, do arco; 9 = o SX, da besta: so o corpo, sem a arma), um por tique; /N = cada um dura N; G:A*N = parado N tiques; | = daqui em diante repete ate a magia sair. {conjurar, lancar} do corpo novo e do
 * antigo. O corpo antigo tem os quadros em outra conta e poucas poses (a mao na frente, a mao alta, curvado, inclinado): o gesto dele diz a mesma coisa com o que ha.
 * Mago: as maos giram, cruzam e apontam. Sacerdote: bracos ao alto ou mao que abencoa, parados. Druida: agachado, com a mao no chao, e o corpo que sobe. Conferir: test_gestos_de_conjurar.py */
struct gesto { const char *nome, *lista[2][2]; };
enum { MAGO, SACERDOTE, DRUIDA, ORIGINAL };
static const struct gesto GESTO[4][9] = {
    {{0, {{0, 0}, {0, 0}}},
     {"mago abjuracao", {{"0:14*5 0:13*14 | 0:14-13/14", "0:13 1:2 1:3*4"}, {"0:7*5 5:6*2 0:11*2 5:0*2 1:2*14 | 5:0*2 0:11*2 5:6*2 0:7*14 5:6*2 0:11*2 5:0*2 1:2*14", "1:2 1:3*4"}}},
     {"mago conjuracao", {{"1:1*5 0:9*6 | 1:1*24 0:9*6", "0:9 1:2 1:3*4"}, {"0:9*5 0:5*6 | 0:9*24 0:5*6", "0:5 1:1 5:3 1:3*4"}}},
     {"mago adivinhacao", {{"0:17*5 0:9*2 9:7*2 8:8*14 | 9:7*2 0:9*2 0:17*14 0:9*2 9:7*2 8:8*14", "8:8 8:4 1:3*4"}, {"0:11*5 0:3*6 | 0:11*24 0:3*6", "0:3 5:0 1:2 1:3*4"}}},
     {"mago encantamento", {{"1:3*5 8:4*14 | 1:3*14 8:4*14", "8:4 1:3*4"}, {"1:2*5 5:3*6 | 1:2*24 5:3*6", "5:3 1:3*4"}}},
     {"mago ilusao", {{"8:2*5 8:5*14 | 8:2*14 8:5*14", "8:5-4 1:3*4"}, {"0:11*5 5:0*2 5:3*14 | 5:0*2 0:11*14 5:0*2 5:3*14", "5:3 1:3*4"}}},
     {"mago evocacao", {{"0:8*5 9:7*2 8:7*2 8:5*6 | 8:7*2 9:7*2 0:8*24 9:7*2 8:7*2 8:5*6", "8:5-4 1:3*4"}, {"0:5*5 1:1*2 5:3*6 | 1:1*2 0:5*24 1:1*2 5:3*6", "5:3 1:3*4"}}},
     {"mago necromancia", {{"8:2*5 0:10*2 0:7*14 | 0:10*2 8:2*14 0:10*2 0:7*14", "0:7-8 1:2 1:3*4"}, {"1:1*5 5:1-0/2 1:2*6 | 5:0-1/2 1:1*24 5:1-0/2 1:2*6", "1:2 1:3*4"}}},
     {"mago transmutacao", {{"8:3*5 0:12*6 | 8:3*24 0:12*6", "0:12 1:2 1:3*4"}, {"0:3*5 5:0*2 1:2*14 | 5:0*2 0:3*14 5:0*2 1:2*14", "1:2 1:3*4"}}}},
    {{"sacerdote", {{"0:3*5 1:2*14 | 0:3*14 1:2*14", "1:2 0:8 0:5*4"}, {"9:0*5 0:11*2 5:6*2 0:7*14 | 5:6*2 0:11*2 9:0*14 0:11*2 5:6*2 0:7*14", "0:7 5:6 0:11 9:5*4"}}},
     {"sacerdote abjuracao", {{"0:5*5 0:4*2 9:7*14 | 0:4*2 0:5*14 0:4*2 9:7*14", "9:7 0:4 0:5*4"}, {"9:5*5 0:11*2 5:0*2 1:2*2 1:3*14 | 1:2*2 5:0*2 0:11*2 9:5*14 0:11*2 5:0*2 1:2*2 1:3*14", "1:3-2 5:0 0:11 9:5*4"}}},
     {"sacerdote conjuracao", {{"9:7*5 8:4*2 9:5*14 | 8:4*2 9:7*14 8:4*2 9:5*14", "9:5 0:11-10 0:5*4"}, {"1:1*5 0:3*14 | 1:1*14 0:3*14", "0:3-2 9:5*4"}}},
     {"sacerdote adivinhacao", {{"0:4*5 0:11*2 9:4*14 | 0:11*2 0:4*14 0:11*2 9:4*14", "9:4 0:11-10 0:5*4"}, {"9:0*5 9:5*14 | 9:0*14 9:5*14", "9:5 0:11 5:0 1:2 1:3*4"}}},
     {"sacerdote encantamento", {{"9:8*5 9:7*2 0:1*2 1:3*14 | 0:1*2 9:7*2 9:8*14 9:7*2 0:1*2 1:3*14", "1:3-2 0:8 0:5*4"}, {"1:1*5 9:0*14 | 1:1*14 9:0*14", "9:0 9:5*4"}}},
     {"sacerdote ilusao", {{"0:6*5 0:10-11/2 9:5*2 9:6*6 | 9:5*2 0:11-10/2 0:6*24 0:10-11/2 9:5*2 9:6*6", "9:6-5 0:11-10 0:5*4"}, {"9:0*5 0:3*14 | 9:0*14 0:3*14", "0:3-2 9:5*4"}}},
     {"sacerdote evocacao", {{"0:4*5 0:7*14 | 0:4*14 0:7*14", "0:7-6 0:5*4"}, {"9:5*5 0:0*14 | 9:5*14 0:0*14", "0:0 9:5*4"}}},
     {"sacerdote necromancia", {{"9:6*5 9:5*2 0:1*2 0:2*14 | 0:1*2 9:5*2 9:6*14 9:5*2 0:1*2 0:2*14", "0:2 0:5*4"}, {"0:7*5 0:5*2 0:3*14 | 0:5*2 0:7*14 0:5*2 0:3*14", "0:3-2 9:5*4"}}},
     {"sacerdote transmutacao", {{"2:0-28 | 2:0-28", "2:12-28"}, {"0:7*5 2:9*2 0:9*2 5:1*2 1:1*2 5:3*2 1:3*14 | 5:3*2 1:1*2 5:1*2 0:9*2 2:9*2 0:7*14 2:9*2 0:9*2 5:1*2 1:1*2 5:3*2 1:3*14", "1:3-2 5:0 0:11 9:5*4"}}}},
    {{"druida", {{"1:4*5 9:3*2 8:5*2 8:8*14 | 8:5*2 9:3*2 1:4*14 9:3*2 8:5*2 8:8*14", "8:8 1:5*4"}, {"8:2*5 8:1*14 | 8:2-1/14", "8:1 8:3*4"}}},
     {"druida abjuracao", {{"8:12*5 9:2*14 | 8:12*14 9:2*14", "9:2 1:5*4"}, {"8:2*5 8:1-0/2 1:2*2 5:0*2 0:11*2 9:0*14 | 0:11*2 5:0*2 1:2*2 8:0-1/2 8:2*14 8:1-0/2 1:2*2 5:0*2 0:11*2 9:0*14", "9:0 0:11 5:0 1:2 8:0-1 8:3*4"}}},
     {"druida conjuracao", {{"8:12*5 0:18*2 0:5*14 | 0:18*2 8:12*14 0:18*2 0:5*14", "0:5 1:0 1:8-7 1:5*4"}, {"8:3*5 8:1*14 | 8:3*14 8:1*14", "8:1 8:3*4"}}},
     {"druida adivinhacao", {{"8:0*5 8:10*2 8:9*14 | 8:10*2 8:0*14 8:10*2 8:9*14", "8:9 1:5*4"}, {"8:3*5 8:1-0/2 1:2*2 5:0*2 0:11*2 9:0*6 | 0:11*2 5:0*2 1:2*2 8:0-1/2 8:3*24 8:1-0/2 1:2*2 5:0*2 0:11*2 9:0*6", "9:0 0:11 5:0 1:2 8:0-1 8:3*4"}}},
     {"druida encantamento", {{"1:5*5 1:6*6 | 1:5*24 1:6*6", "1:6 1:5*4"}, {"8:3*5 8:2*14 | 8:3-2/14", "8:2 8:3*4"}}},
     {"druida ilusao", {{"8:0*5 0:0-1/2 0:2*6 | 0:1-0/2 8:0*24 0:0-1/2 0:2*6", "0:2 1:8-7 1:5*4"}, {"8:2*5 8:1-0/2 1:2*2 1:3*6 | 1:2*2 8:0-1/2 8:2*24 8:1-0/2 1:2*2 1:3*6", "1:3-2 8:0-1 8:3*4"}}},
     {"druida evocacao", {{"8:1*5 9:9*2 9:8*14 | 9:9*2 8:1*14 9:9*2 9:8*14", "9:8 1:5*4"}, {"8:0*5 8:1*6 | 8:0*24 8:1*6", "8:1 8:3*4"}}},
     {"druida necromancia", {{"1:4*5 9:3*2 0:2*2 0:3*14 | 0:2*2 9:3*2 1:4*14 9:3*2 0:2*2 0:3*14", "0:3 1:8-7 1:5*4"}, {"8:1*5 8:0*2 1:2*14 | 8:0*2 8:1*14 8:0*2 1:2*14", "1:2 8:0-1 8:3*4"}}},
     {"druida transmutacao", {{"1:4*5 9:11-12/2 8:1*14 | 9:12-11/2 1:4*14 9:11-12/2 8:1*14", "8:1 1:5*4"}, {"8:3*5 8:1-0/2 1:2*2 1:3*14 | 1:2*2 8:0-1/2 8:3*14 8:1-0/2 1:2*2 1:3*14", "1:3-2 8:0-1 8:3*4"}}}},
    /* os do motor, um par por escola: o sorteio dele ja usava estes mesmos pares. O grupo 2, de bracos ao alto, ficou com o sacerdote */
    {{0, {{0, 0}, {0, 0}}},
     {"original abjuracao", {{"6:0-19 | 6:0-19", "7:0-6"}, {"6:0-7 | 6:0-7", "7:0-7"}}},
     {"original conjuracao", {{"4:0-93 | 4:12-93", "1:0-9"}, {"2:0-10 | 2:0-10", "1:0-5"}}},
     {"original adivinhacao", {{"6:0-19 | 6:0-19", "1:0-9"}, {"6:0-7 | 6:0-7", "1:0-5"}}},
     {"original encantamento", {{"6:0-19 | 6:0-19", "5:0-7"}, {"4:0-6 | 4:0-6", "5:0-7"}}},
     {"original ilusao", {{"0:0-46 | 0:0-46", "7:0-6"}, {"0:0-33 | 0:0-33", "7:0-7"}}},
     {"original evocacao", {{"0:0-46 | 0:0-46", "3:0-19"}, {"0:0-33 | 0:0-33", "3:0-7"}}},
     {"original necromancia", {{"4:0-93 | 4:12-93", "5:0-7"}, {"2:0-10 | 2:0-10", "5:0-7"}}},
     {"original transmutacao", {{"4:0-93 | 4:12-93", "3:0-19"}, {"4:0-6 | 4:0-6", "3:0-7"}}}}};

/* Oficios: a lista toca uma vez, no relogio do jogo, a partir do comeco; a segunda fica vazia. Poses nossas: os livros nao descrevem nenhuma.
 * So aqui ha mais dois grupos, para quem se abaixa: 10 = o comeco da queda do corpo novo (G19, ciclos 81 em diante), em que ele esta de joelhos com a mao a frente nos quadros 2 e 3 e dai cai; 11 = a
 * estocada do corpo antigo (A5), que sem a arma na mao e alguem curvado de braco estendido. O antigo nao tem pose de joelhos em arquivo nenhum. */
enum { SOPRO, PROCURA, ILUSAO, DESARME, FECHADURA, FURTO, FURTO_ANIMAL, MEXE, PORTA, ESCONDE, ARROMBA, ENTREGA, CANTA, EXPULSA, DANCA, NENHUM };
static const struct gesto OFICIO[NENHUM] = {
    [SOPRO] = {"sopro", {{"0:3*2 0:4*2 9:11*2 9:12*22 9:11*2", 0}, {"8:1*4 1:2*1 1:3*23 1:2*2", 0}}},
    [PROCURA] = {"procura armadilha", {{"1:4*14 1:8*2 1:7*12 1:8*2 1:4*14", 0}, {"1:1*3 1:2*16 9:0*8 1:2*14", 0}}},
    [ILUSAO] = {"acha ilusao", {{"8:4*4 8:8*14 8:9*8 8:8*10 8:4*4", 0}, {"9:0*6 9:5*14 9:0*8 9:5*14", 0}}},
    [DESARME] = {"desarma", {{"8:0*2 8:2*5 8:3*4 8:2*5 8:3*4 8:2*5 8:3*4 8:2*5 8:0*2", 0}, {"5:3*4 0:3*4 5:3*5 0:3*4 5:3*5 0:3*4", 0}}},
    [FECHADURA] = {"abre fechadura", {{"1:1*2 0:10*6 0:12*4 0:14*6 0:12*4 0:10*6 0:12*4 1:1*2", 0}, {"0:0*6 1:1*4 0:0*6 1:1*4 0:0*6 1:1*4", 0}}},
    [FURTO] = {"furta", {{"1:1*2 1:4*3 1:3*9 1:4*3 0:8*5 1:1*2", 0}, {"1:1*3 1:2*3 0:3*9 1:1*5", 0}}},
    [FURTO_ANIMAL] = {"furta animal", {{"10:0*2 10:1*2 10:2*3 10:3*14 10:2*3 10:1*2 10:0*2", 0}, {"11:0*2 11:2*2 11:3*5 11:5*5 11:3*5 11:5*4 11:2*3 11:0*2", 0}}},
    [MEXE] = {"mexe no bau", {{"9:11*2 9:12*4 0:12*8 9:12*4 0:12*7", 0}, {"1:2*2 1:3*5 0:0*5 1:3*5 0:0*5", 0}}},
    [PORTA] = {"abre porta", {{"8:3*2 8:4*9 8:5*3", 0}, {"1:1*3 0:7*10 1:1*2", 0}}},
    [ESCONDE] = {"esconde-se", {{"8:9*3 8:10*3 8:11*20 8:10*3", 0}, {"1:1*8 8:0*18 1:1*4", 0}}},
    [ARROMBA] = {"arromba", {{"9:7*4 9:8*7 9:12*3 8:0*8 9:12*3", 0}, {"8:3*7 0:7*10 8:3*5", 0}}},
    [ENTREGA] = {"entrega", {{"1:1*3 0:8*3 0:7*12 0:8*3", 0}, {"5:0*3 0:3*4 9:0*12 0:3*3", 0}}},
    [CANTA] = {"canta", {{"0:8*12 0:7*4 0:5*18 0:4*8 0:3*8 0:1*4 0:8*12 0:7*4 0:5*18 0:4*8 0:1*4", 0}, {"0:0*14 0:3*10 0:7*20 0:3*10 0:0*16 0:7*20 0:3*10", 0}}},
    [EXPULSA] = {"expulsa mortos-vivos", {{"0:4*4 9:7*3 9:8*24 9:7*3 1:3*26 1:2*4", 0}, {"0:7*24 0:3*4 9:5*24 9:0*8", 0}}},
    [DANCA] = {"danca", {{"0:3*6 1:7*4 1:6*8 1:7*4 0:5*10 8:10*6 8:9*10 8:10*6 0:3*6 1:7*4 1:5*8 1:7*4 0:5*10 0:3*4", 0}, {"8:0*8 8:2*10 1:2*4 1:3*10 9:0*12 8:3*10 8:0*8 1:2*4 1:3*10 9:0*14", 0}}}};

static int quadro_do_gesto(const char *l, int t, int *g, int *q) { /* o grupo e o quadro da lista no tique t; devolve quantos tiques a lista tem. t < 0 = so contar */
    int total = 0, volta = 0;
    for (int passada = 0; passada < 2; passada++) {
        int n = 0;
        for (const char *c = l; *c;) {
            if (*c == ' ') { c++; continue; }
            if (*c == '|') { volta = n, c++; continue; }
            char *f;
            int gr = strtol(c, &f, 10), a = strtol(f + 1, &f, 10), b = a, dura = 1;
            if (*f == '-') b = strtol(f + 1, &f, 10);
            if (*f == '*' || *f == '/') dura = strtol(f + 1, &f, 10);
            int tem = (abs(b - a) + 1) * dura;
            if (passada && t < n + tem) return *g = gr, *q = a + (b < a ? -1 : 1) * ((t - n) / dura), total;
            n += tem, c = f;
        }
        total = n;
        if (t < 0) break;
        if (t >= n) t = volta + (t - volta) % (n - volta);
    }
    return total;
}

static int familia(int tipo, unsigned proibida, int classe) { /* -1 = o sorteio do motor. Quem conjura decide; a magia so desempata quem pode as duas */
    int so_druida = (proibida >> 30 & 3) == 1, druida = classe == 11 || classe == 12 || classe == 16 || classe == 21, padre = classe == 3 || classe == 6; /* druida, patrulheiro, guerreiro/druida, xama; clerigo, paladino */
    if (tipo == 1) return MAGO;
    if (tipo == 2) return druida || so_druida ? DRUIDA : SACERDOTE;
    return tipo != 4 ? -1 : druida ? DRUIDA : padre ? SACERDOTE : -1;
}

static const struct gesto *escolhe(int tipo, unsigned proibida, int classe, int escola, unsigned original) { /* 0 = o sorteio do motor */
    int f = familia(tipo, proibida, classe);
    if (f < 0) return 0;
    if (escola > 8) escola = 0;
    if (f == MAGO && original) f = ORIGINAL;
    return GESTO[f][escola].nome ? &GESTO[f][escola] : 0;
}

/* ---------- em paz ou em luta, por personagem ---------- */
struct visto { char *a; unsigned luta; char paz; unsigned agora, desde, ate; struct item *usa; char conjura, flutua; short acao; const struct gesto *gesto; unsigned comeco; signed char oficio; unsigned desde_o; char soprando; uint64_t feitico; unsigned lancou; signed char desce; }; /* agora: o relogio no ultimo desenho; desde e ate: do comeco ao fim do uso */
static struct visto vistos[2048];
static struct visto *de_quem(char *a) {
    unsigned h = ((uintptr_t)a >> 4) * 2654435761u >> 21;
    for (int k = 0; k < 8; k++) if (vistos[(h + k) & 2047].a == a) return &vistos[(h + k) & 2047];
    for (int k = 0; k < 8; k++) if (!vistos[(h + k) & 2047].a) { h += k; break; }
    struct visto *v = &vistos[h & 2047];
    *v = (struct visto){.a = a, .paz = 1, .oficio = NENHUM};
    return v;
}

/* ---------- os oficios ---------- */
static uint64_t *sopro;
static int nsopro = -1;
static int ordem_sopro(const void *a, const void *b) { return strncasecmp(a, b, 8); }
static int e_sopro(uint64_t nome) {
    if (nsopro < 0) {
        nsopro = 0;
        FILE *f = fopen("override/uvsopro.txt", "r");
        char l[32];
        while (f && fscanf(f, "%31s", l) == 1) {
            void *m = nsopro & 63 ? sopro : realloc(sopro, (nsopro + 64) * 8);
            if (!m) break;
            sopro = m, sopro[nsopro] = 0;
            memcpy(&sopro[nsopro++], l, strnlen(l, 8));
        }
        if (f) fclose(f);
        qsort(sopro, nsopro, 8, ordem_sopro);
    }
    return nsopro && bsearch(&nome, sopro, nsopro, 8, ordem_sopro);
}
static const struct gesto ENCHE = {"sopro", {{"0:1*2 0:2*3 0:3*6 0:4*8 | 0:4*8 0:3*4", "9:12*4"}, {"9:0*4 8:0*6 8:1*8 | 8:0*4 8:1*8", "1:3*4"}}}; /* o peito que se enche, enquanto dura o tempo de conjurar */
static const char *lista_do_oficio(int o, int antigo) { return OFICIO[o].lista[antigo][0]; }
static int oficio_do_modo(int modo, int armadilhas, int ilusoes, unsigned rodada) { /* quem procura armadilha tambem acha ilusao, na mesma batida: quem sabe os dois alterna os gestos */
    if (modo == 1) return CANTA;
    if (modo == 2) return ilusoes > 0 && (armadilhas <= 0 || rodada & 1) ? ILUSAO : PROCURA;
    return modo == 4 ? EXPULSA : modo == 5 ? DANCA : NENHUM;
}
static void comeca_oficio(char *s, int o) {
    struct visto *v = de_quem(FIGURAS(s));
    v->oficio = o, v->desde_o = RELOGIO(s);
    if (diario) fprintf(diario, "%u %d oficio %s\n", RELOGIO(s), EM(int, s + 0x48), OFICIO[o].nome), fflush(diario);
}

static int grupo(const struct forma *f, char *a, int *ca) { /* o movimento que o corpo mostra agora; -1 = golpe ou tiro. Grupos do G1: 0 anda, 1 e 3 em guarda, 2 parado; no corpo novo tambem 7 e 8, parado virando a cabeca */
    char *c = EM(char *, a + f->parte[CORPO]);
    int o = c ? c - a : 0;
    *ca = o && (o == f->ca || o == f->cae);
    if (o && (o == f->w2 || o == f->w2e)) return 0; /* o corpo antigo anda nas direcoes impares por outro arquivo */
    return o && (*ca || o == f->g1 || o == f->g1e) ? CICLO(c) / f->por_grupo : -1;
}

static void repara(const struct forma *f, char *a, char *s) { /* so depois do desenho: medida e desenho do mesmo quadro usam a mesma resposta */
    struct visto *v = de_quem(a);
    int ca, g = grupo(f, a, &ca);
    unsigned agora = RELOGIO(s);
    int luta = g < 0 || (!ca && g == f->dano);
    for (unsigned i = 0; i < sizeof ATACANDO / sizeof *ATACANDO; i++) luta |= ACAO(s) == EM(short, base + ATACANDO[i]);
    if (luta) v->luta = agora ? agora : 1;
    char paz = !v->luta || agora - v->luta > GUARDA;
    if (diario && paz != v->paz) fprintf(diario, "%u %d %s\n", agora, EM(int, s + 0x48), paz ? "guarda" : "saca"), fflush(diario);
    if (ca && !v->conjura) {
        v->flutua = v->usa && v->usa->gesto == LER && v->usa->obj && agora - v->ate <= LOGO;
        v->acao = ACAO(s);
        if (diario) fprintf(diario, "%u %d conjura%s, acao %d\n", agora, EM(int, s + 0x48), v->flutua ? " do pergaminho" : "", v->acao), fflush(diario);
    }
    if (v->flutua && (!ca || ACAO(s) != v->acao || agora - v->ate > RODADA)) { /* outra magia logo em seguida nao passa por fora da pose: quem diz que esta acabou e a acao */
        v->flutua = 0;
        if (diario) fprintf(diario, "%u %d some o pergaminho, acao %d\n", agora, EM(int, s + 0x48), ACAO(s)), fflush(diario);
    }
    if (diario && !ca && v->conjura) fprintf(diario, "%u %d acaba, %u tiques\n", agora, EM(int, s + 0x48), agora - v->comeco), fflush(diario);
    v->conjura = ca;
    v->paz = paz, v->agora = agora;
    if (v->oficio < NENHUM && (luta || (!g && !ca) || (ca && !v->soprando) || agora - v->desde_o >= (unsigned)quadro_do_gesto(lista_do_oficio(v->oficio, f == &V), -1, 0, 0))) v->oficio = NENHUM, v->soprando = 0;
    unsigned id = EM(unsigned, s + 0x48) % 100, fase = (agora % 100 + 100 - id) % 100; /* a batida do CheckModal: relogio % 100 == numero da pessoa % 100 */
    int o = MODO(s) && v->oficio == NENHUM && !luta && !ca && parado(f, g) ? oficio_do_modo(MODO(s), ARMADILHAS(s), ILUSOES(s), (agora - fase) / 100) : NENHUM;
    static unsigned dita; /* no diario, uma linha por batida: por que o oficio comecou ou nao */
    if (diario && MODO(s) && fase < 5 && dita != agora - fase + 1) dita = agora - fase + 1, fprintf(diario, "%u %u batida, modo %d oficio %d de antes %d luta %d grupo %d ca %d armadilhas %d\n", agora, EM(unsigned, s + 0x48), MODO(s), o, v->oficio, luta, g, ca, ARMADILHAS(s)), fflush(diario);
    if (o < NENHUM && fase < 5) comeca_oficio(s, o), v->desde_o = agora - fase;
}

static char *usando; /* quem esta dentro do UseItem agora */
static void marca(char *s) { /* o uso comecou, ou continua */
    char *i = ITEM(s), *a = FIGURAS(s);
    if (nitens < 0) le_usos();
    if (!i || !a || !nitens) return;
    struct item *u = bsearch(i + 0x10, itens, nitens, sizeof *itens, ordem);
    if (!u) return;
    struct visto *v = de_quem(a);
    unsigned agora = RELOGIO(s);
    if (v->usa != u || agora - v->ate > 30) {
        v->desde = agora;
        if (diario) fprintf(diario, "%u %d usa %.8s\n", agora, EM(int, s + 0x48), u->nome), fflush(diario);
    }
    v->usa = u, v->ate = agora;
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

struct antes { char *parte[5]; int com_arma, com_elmo, na_frente; struct troca a, e, c, h, s; int mexeu; char *obj; int x, y, obj_atras; };

/* a pose de quem usa um objeto: o que por no lugar do corpo e do elmo, e onde fica o objeto. 0 = nao esta usando nada */
struct pose { char *corpo, *elmo, *obj; int ciclo, quadro, ca, sa, x, y, g1, sem_arma; }; /* ca: o quadro e do CA; sa: e do SA; g1: e do G1; sem_arma: a arma guardada nao tem desenho para ele */
static int pose_da_lista(const struct forma *f, char *a, int d, int lado_e, int gg, int qq, struct pose *p) { /* um quadro qualquer de uma lista de gesto, num corpo que nao esta conjurando */
    char fim[6], *e = COM_ELMO(a) && EM(char *, a + f->parte[ELMO]) ? a + f->parte[ELMO] + (f->g1 - f->parte[CORPO]) : 0;
    snprintf(fim, sizeof fim, "%s%s", gg == 8 ? "SA" : gg == 9 ? "SX" : gg == 10 ? "G19" : gg == 11 ? "A5" : "CA", lado_e ? "E" : "");
    int ciclo = (f == &N ? d : d / 2) + (gg < 8 ? gg * f->por_grupo : gg == 10 ? 9 * f->por_grupo : 0);
    if (gg == 7 && f == &V && ciclo >= 62) return 0;
    *p = (struct pose){.corpo = figura(EM(uint64_t, a + f->ca + NOME), fim), .elmo = e ? figura(EM(uint64_t, e + NOME), gg == 10 ? "G1" : fim) : 0, .ciclo = ciclo, .quadro = qq, .ca = gg < 8, .sa = gg == 8, .g1 = gg == 10, .sem_arma = gg == 11};
    if (gg == 10 && !p->corpo) p->corpo = figura(EM(uint64_t, a + f->ca + NOME), "G1"); /* o elmo, e o corpo de alguns modelos, tem os onze grupos num arquivo so */
    int n = p->corpo ? comprimento(p->corpo, ciclo) : 0;
    if (n < 1) return p->corpo = 0, 0;
    if (qq >= n) p->quadro = n - 1;
    return 1;
}
static struct maos *maos_de(const struct forma *f, char *a) {
    char chave[8] = {0};
    memcpy(chave, a + f->ca + NOME, 8);
    size_t n = strnlen(chave, 8);
    if (n < 6 || !nmaos) return 0;
    chave[n - 2] = chave[n - 1] = 0;
    return bsearch(chave, maos, nmaos, sizeof *maos, ordem);
}
static int pose(const struct forma *f, char *a, int g, int d, int lado_e, struct pose *p) {
    struct visto *v = de_quem(a);
    if (!parado(f, g)) return 0;
    if (v->oficio < NENHUM) {
        const char *l = lista_do_oficio(v->oficio, f == &V);
        int t = v->agora - v->desde_o, gg, qq;
        if (t >= 0 && t < quadro_do_gesto(l, -1, 0, 0) && quadro_do_gesto(l, t, &gg, &qq) && pose_da_lista(f, a, d, lado_e, gg, qq, p)) return 1;
    }
    if (!v->usa) return 0;
    int passou = v->agora - v->ate, t = v->agora - v->desde, q = v->usa->gesto;
    if ((passou > SOBRA[q] && t > MINIMO) || passou < -30) return 0;
    uint64_t nome = EM(uint64_t, a + f->ca + NOME);
    struct maos *m = maos_de(f, a);
    if (!m) return 0;
    char fim[4];
    snprintf(fim, sizeof fim, "%s%s", POSE[q], lado_e ? "E" : "");
    char *elmo = COM_ELMO(a) && EM(char *, a + f->parte[ELMO]) ? a + f->parte[ELMO] + (f->g1 - f->parte[CORPO]) : 0;
    *p = (struct pose){figura(nome, fim), elmo ? figura(EM(uint64_t, elmo + NOME), fim) : 0, v->usa->obj ? figura(v->usa->obj, "") : 0, f == &N ? d : d / 2,
                       SOBE[f == &V][q][t < 0 ? 0 : t > 5 ? 5 : t], q == LER, q == VARINHA, m->xy[q][d][0], m->xy[q][d][1], 0, 0};
    if (p->quadro != SOBE[f == &V][q][5]) p->obj = 0;
    return !!p->corpo;
}

/* as vagas, na ordem em que o motor as desenha, por direcao: [frente] = a arma sai por ultimo (o motor le ARMA_NA_FRENTE so de lado) */
static const unsigned char *vagas(const struct forma *f, int d, int frente) {
    static const unsigned char RESTO[4] = {CORPO, ELMO, ESCUDO, ARMA}, LADO[4] = {ARMA, CORPO, ELMO, ESCUDO}, COSTAS_N[4] = {ARMA, CORPO, ESCUDO, ELMO},
                               COSTAS_V[4] = {ESCUDO, ARMA, CORPO, ELMO}, DIREITA[4] = {ESCUDO, CORPO, ELMO, ARMA};
    if (d < 3) return RESTO;
    if (d < 8) return frente ? RESTO : LADO;
    if (f == &N) return COSTAS_N;
    return d > 8 && !frente ? DIREITA : COSTAS_V; /* do lado direito o motor le ARMA_NA_FRENTE ao contrario */
}

static int arruma(const struct forma *f, char *a, int d, char **l, int n, char *corpo) { /* poe as n figuras de l nas vagas sem mudar a ordem. 0 = nao cabe */
    for (int frente = 0; frente < 2; frente++) {
        const unsigned char *v = vagas(f, d, frente);
        for (int justo = 1; justo >= !!PALETA_PROPRIA(a); justo--) /* de preferencia o corpo na vaga dele; com cor propria, so nela */
            for (int m = 1; m < 16; m++) {
                if (__builtin_popcount(m) != n) continue;
                char *p[5] = {0};
                for (int i = 0, k = 0; i < 4; i++) if (m >> i & 1) p[v[i]] = l[k++];
                if (justo ? p[CORPO] != corpo : !p[CORPO]) continue; /* a vaga do corpo e a unica que o motor nao deixa vazia */
                for (int i = CORPO; i <= ARMA; i++) EM(char *, a + f->parte[i]) = p[i];
                if (d > 2 && d != 8) ARMA_NA_FRENTE(a) = frente;
                return 1;
            }
    }
    return 0;
}

static uint32_t sorteia(void) { /* so nosso: nao gasta numero do jogo */
    static uint32_t sorte;
    if (!sorte) sorte = (uint32_t)(getpid() * 2654435761u) | 1;
    return sorte ^= sorte << 13, sorte ^= sorte >> 17, sorte ^= sorte << 5;
}
static unsigned vez_da_escola(int escola) { /* 0 = o gesto novo, 1 = o original. Alterna por escola, comecando pelo novo: por sorteio, uma maga passou sete escolas seguidas so com os originais (30/12, p348/e) */
    static unsigned char vez[16];
    return vez[escola & 15]++ & 1;
}
static uint64_t nome_do_feitico(char *s) { /* a magia da acao em curso, lida como o motor faz; 0 = a acao nao e de magia */
    char *texto = TEXTO_DA_ACAO(s), *lido = 0;
    uint64_t nome = 0;
    if (texto && *texto) nasce_nome(&nome, texto);
    else if (NUMERO_DA_ACAO(s) > 999) {
        nasce_texto(&lido, "");
        nome_da_magia(s, NUMERO_DA_ACAO(s), &lido);
        if (lido && *lido) nasce_nome(&nome, lido);
        morre_texto(&lido);
    }
    return nome;
}
static void lembra(char *s) { /* o feitico instantaneo acaba antes de o corpo se mexer: a ordem do movimento chega por mensagem, com a acao ja apagada (30/12, p352/d, o sopro do discipulo) */
    if (!E_GENTE(s) || !FIGURAS(s)) return;
    struct visto *v = de_quem(FIGURAS(s));
    v->feitico = nome_do_feitico(s), v->lancou = RELOGIO(s);
}
static void escolhe_gesto(char *s) { /* quando o movimento comeca. A magia so existe dentro do Spell do motor (29/12, diario de p348/a): aqui ela sai da acao */
    struct visto *v = de_quem(FIGURAS(s));
    struct { char *arquivo; uint64_t nome; } g = {0, nome_do_feitico(s)}; /* o CSpell */
    v->comeco = RELOGIO(s), v->gesto = 0, v->oficio = NENHUM, v->soprando = 0, v->desce = 0;
    if (!g.nome && !ACAO(s) && v->comeco - v->lancou <= 5) g.nome = v->feitico;
    if (g.nome && e_sopro(g.nome)) { /* o tempo de conjurar e o do motor: enchendo o peito, se houver; o sopro sai no lancamento */
        v->gesto = &ENCHE;
        if (MOVIMENTO(s) == 2) comeca_oficio(s, SOPRO), v->soprando = 1;
    } else if (g.nome && (g.arquivo = acha_arquivo(&g.nome, 0x3ee, 0))) {
        int tipo = tipo_da_magia((char *)&g), escola = escola_da_magia((char *)&g);
        v->gesto = escolhe(tipo, proibida_a((char *)&g), CLASSE(s), escola, tipo == 1 ? vez_da_escola(escola) : 0);
        char *b = EM(char *, g.arquivo + 0x62); /* os bytes da magia, ja na memoria: as funcoes de cima os pediram */
        if (b) v->desce = desce(EM(unsigned short, b + 0x22));
    }
    if (diario) fprintf(diario, "%u %d gesto %d %.8s classe %d: %s\n", RELOGIO(s), EM(int, s + 0x48), ACAO(s), g.nome ? (char *)&g.nome : "-", CLASSE(s), v->gesto ? v->gesto->nome : "do motor"), fflush(diario);
}
static int ate_o_fim(int q, int n) { return n > 0 && q >= n ? n - 1 : q; } /* durante um gesto o quadro do motor passa do fim do movimento; na fila do GD isso ja e o movimento vizinho (01/01/2027, P355) */
static void tira(const struct forma *, char *, struct antes *);
static void poe(const struct forma *f, char *a, struct antes *b, int desenhando) {
    memset(b, 0, sizeof *b);
    if (cega) return;
    int ca, g = grupo(f, a, &ca);
    if (g < 0) return;
    if (!ca && g >= f->dano && g <= f->chao) return; /* dano, queda e chao: como o motor faz */
    int d = DIRECAO(a), direita = d > ULTIMA_DIRECAO(a), espelho = direita;
    struct pose u = {0};
    if (!ca && d >= 0 && d < 16) {
        int e = direita && f == &V && !ESPELHA;
        if (f == &N || !(d & 1)) pose(f, a, g, direita && !e ? 16 - d : d, e, &u);
    }
    if (!ca && !u.corpo && !de_quem(a)->paz) return;
    char *arma = a + f->arma_g1, *corpo = EM(char *, a + f->parte[CORPO]), *nova = EM(void *, a + f->parte[ARMA]) ? desenho(arma) : 0;
    struct visto *v = de_quem(a);
    if (u.sem_arma) nova = 0;
    char *solto = ca && v->conjura && v->flutua ? figura(v->usa->obj, "") : 0;
    const struct gesto *gesto = ca && corpo ? v->gesto : 0;
    if (!nova && !u.corpo && !solto && !gesto) return;
    if (d < 0 || d > 15) return;
    if (direita && (f == &N || ESPELHA)) d = 16 - d, direita = 0;
    int q = ate_o_fim(QUADRO(corpo), comprimento(corpo, CICLO(corpo))), dirs = f == &N ? 9 : 16;
    if (d >= dirs) return;
    if (direita && f == &V) espelho = 0;
    int ciclo = 0;
    if (gesto) { /* na conjuracao anda pelo relogio; no lancamento, que dura o que o motor sorteou, cabe inteiro nele */
        int sopra = v->soprando && v->oficio == SOPRO;
        const char *l = sopra ? lista_do_oficio(SOPRO, f == &V) : gesto->lista[f == &V][g & 1];
        int t = v->agora - v->comeco, gg = 0, qq = 0, n = comprimento(corpo, CICLO(corpo));
        if (sopra) t = v->agora - v->desde_o; /* o sopro segue depois do lancamento, no mesmo relogio */
        else if (g & 1) t = n > 0 ? q * quadro_do_gesto(l, -1, 0, 0) / n : 0;
        quadro_do_gesto(l, t < 0 ? 0 : t, &gg, &qq);
        if (gg > 7) { /* a pose de outro arquivo do mesmo corpo, como a de quem usa varinha ou pocao: a arma guardada ja tem desenho para ela */
            char fim[4], *e = COM_ELMO(a) && EM(char *, a + f->parte[ELMO]) ? a + f->parte[ELMO] + (f->g1 - f->parte[CORPO]) : 0;
            snprintf(fim, sizeof fim, "S%c%s", gg == 8 ? 'A' : 'X', direita ? "E" : "");
            u = (struct pose){.corpo = f == &N || !(d & 1) ? figura(EM(uint64_t, a + f->ca + NOME), fim) : 0, .elmo = e ? figura(EM(uint64_t, e + NOME), fim) : 0, .ciclo = f == &N ? d : d / 2, .quadro = qq, .sa = gg == 8};
            if (u.corpo && qq >= (n = comprimento(u.corpo, u.ciclo))) u.quadro = n - 1;
            gesto = 0; /* sem a pose, fica o quadro do motor */
        }
        ciclo = gg * f->por_grupo + CICLO(corpo) % f->por_grupo;
        n = gg > 7 ? 0 : gg < 7 || f == &N ? comprimento(corpo, ciclo) : ciclo < 62 ? comprimento(corpo, ciclo) : 0; /* dois corpos antigos param no ciclo 62 */
        if (n > 0) g = gg, q = qq < n ? qq : n - 1;
        else gesto = 0;
        if (!gesto && !nova && !solto && !u.corpo) return;
    }
    int quadro = q, ca_do_motor = ca;
    if (u.corpo) { /* o fim da fila do GD: SA e depois SX; o que se le com o CA conta como conjurar */
        q = u.quadro;
        if (nova && u.ca) {
            char *g1 = f == &N ? arma : a + (direita ? f->g1e : f->g1);
            for (int c = u.ciclo % f->por_grupo; c < (f == &N ? 99 : 72); c += f->por_grupo) q += comprimento(g1, c);
            for (int c = u.ciclo % f->por_grupo; c < u.ciclo; c += f->por_grupo) q += comprimento(u.corpo, c);
        } else if (nova && u.g1) {
            for (int c = u.ciclo % f->por_grupo; c < u.ciclo; c += f->por_grupo) q += comprimento(arma, c);
        } else if (nova) {
            int n = comprimento(nova, d) + comprimento(nova, dirs + d), k = comprimento(u.corpo, u.ciclo);
            q += n - (u.sa ? 2 : 1) * k;
        }
        ca = 1;
    } else if (!nova) {
    } else if (f == &N) { /* a fila do GD: os grupos do G1 e, em seguida, os do CA */
        for (int c = d; c < (ca ? 99 : 9 * g); c += 9) q += comprimento(arma, c);
        if (ca) for (int c = d; c < 9 * g; c += 9) q += comprimento(corpo, c);
    } else if (!(d & 1)) { /* o mesmo, contado no corpo: o mangual antigo tem outra conta de quadros */
        char *g1 = a + (direita ? f->g1e : f->g1);
        for (int c = d / 2; c < (ca ? 72 : 8 * g); c += 8) q += comprimento(g1, c);
        if (ca) for (int c = d / 2; c < 8 * g; c += 8) q += comprimento(corpo, c);
    } else if (corpo != a + f->w2 && corpo != a + f->w2e) return; /* direcao impar so tem quadro andando */
    int atras = nova && comprimento(nova, d) > 0;
    *b = (struct antes){.com_arma = COM_ARMA(a), .com_elmo = COM_ELMO(a), .na_frente = ARMA_NA_FRENTE(a), .mexeu = 1};
    for (int i = CORPO; i <= ARMA; i++) b->parte[i] = EM(char *, a + f->parte[i]);
    if (u.corpo) {
        veste(&b->c, corpo, u.corpo, u.ciclo, u.quadro);
        if (u.elmo) veste(&b->h, b->parte[ELMO], u.elmo, u.ciclo, u.quadro);
        b->obj = u.obj, b->x = espelho ? -u.x : u.x, b->y = u.y, b->obj_atras = u.obj && d > 4 && d < 12;
        if (u.obj) CICLO(u.obj) = d, QUADRO(u.obj) = 0, PRONTO(u.obj) = 0;
        if (v->gesto && f == &V && ca_do_motor && SOMBRA_V(a)) veste(&b->s, SOMBRA_V(a), SOMBRA_V(a), CICLO(SOMBRA_V(a)) % f->por_grupo, 0); /* a sombra so existe para o CA: a de quem esta de pe */
    }
    if (gesto) { /* o mesmo arquivo, em outro ciclo e quadro: corpo, elmo e, no corpo antigo, a sombra */
        veste(&b->c, corpo, corpo, ciclo, quadro);
        if (b->com_elmo && b->parte[ELMO]) veste(&b->h, b->parte[ELMO], b->parte[ELMO], ciclo, quadro);
        if (f == &V && SOMBRA_V(a)) veste(&b->s, SOMBRA_V(a), SOMBRA_V(a), ciclo, quadro);
    }
    if (solto) { /* sobe e desce um pouco, para se ver que flutua */
        static const signed char SOBE_DESCE[8] = {0, 1, 2, 2, 1, 0, -1, -1};
        int l = d > 8 ? 16 - d : d, x = d > 8 ? -EMBAIXO[l][0] : EMBAIXO[l][0];
        b->obj = solto, b->x = espelho ? -x : x, b->y = EMBAIXO[l][1] + v->desce - SOBE_DESCE[v->agora / 3 & 7];
        CICLO(solto) = FLUTUA, QUADRO(solto) = 0, PRONTO(solto) = 0;
    }
    char *escudo = b->parte[ESCUDO], *outra = escudo && !u.sem_arma && (ca || segunda_arma(a + f->escudo_g1)) ? desenho(a + f->escudo_g1) : 0, *elmo = b->com_elmo && (!u.corpo || u.elmo) ? b->parte[ELMO] : 0;
    int atras2 = outra && comprimento(outra, d) > 0;
    if (outra) {
        veste(&b->e, a + f->escudo_g1, outra, atras2 ? d : dirs + d, q);
        escudo = a + f->escudo_g1;
    } else if (!b->com_arma || u.corpo) escudo = 0; /* conjurando, o motor esconde o escudo; o que nao tem desenho guardado continua assim */
    if (nova) veste(&b->a, arma, nova, atras ? d : dirs + d, q);
    else arma = 0;
    COM_ARMA(a) = COM_ELMO(a) = 1;
    EM(char *, a + f->parte[ESCUDO]) = escudo, EM(char *, a + f->parte[ELMO]) = elmo, EM(char *, a + f->parte[ARMA]) = arma;
    if (!desenhando) return; /* para medir, a ordem nao importa, e a altura do corpo se le na figura do corpo */
    /* a ordem certa, de tras para a frente: o que fica atras do corpo, corpo, elmo, armas na frente e o escudo, que esta na mao e cobre a cintura */
    char *l[4];
    int n = 0, na_mao = escudo && !outra, longe = na_mao && f == &V && d >= 8; /* no corpo antigo, de costas e do lado direito, o escudo fica atras do corpo */
    if (longe) l[n++] = escudo;
    if (arma && atras) l[n++] = arma;
    if (atras2) l[n++] = escudo;
    int antes = n;
    l[n++] = corpo;
    if (na_mao && !longe && d == 8) l[n++] = escudo; /* de costas o motor poe o escudo antes do elmo */
    if (elmo) l[n++] = elmo;
    if (arma && !atras) l[n++] = arma;
    if ((outra && !atras2) || (na_mao && !longe && d != 8)) l[n++] = escudo;
    if (arruma(f, a, d, l, n, corpo)) return;
    for (int i = antes; i > 0; i--) l[i] = l[i - 1]; /* cor propria e muita coisa atras: o corpo vai primeiro e o resto sai por cima dele */
    l[0] = corpo;
    if (!arruma(f, a, d, l, n, corpo)) tira(f, a, b); /* nem assim: fica como o motor faz, com a arma na mao */
}

static void tira(const struct forma *f, char *a, struct antes *b) {
    if (!b->mexeu) return;
    despe(&b->a), despe(&b->e), despe(&b->c), despe(&b->h), despe(&b->s);
    for (int i = CORPO; i <= ARMA; i++) EM(char *, a + f->parte[i]) = b->parte[i];
    COM_ARMA(a) = b->com_arma, COM_ELMO(a) = b->com_elmo, ARMA_NA_FRENTE(a) = b->na_frente;
    b->mexeu = 0, b->obj = 0;
}

typedef void desenha_t(char *, void *, void *, void *, void *, void *, unsigned, unsigned, void *, int, int, int, unsigned char, char *);
typedef uint64_t mede_t(char *, void *, void *, int);
static desenha_t *desenha_n, *desenha_v;
static mede_t *mede_n, *mede_v;
static void objeto(desenha_t *desenha, const struct forma *f, char *a, struct antes *b, void *v, void *m, int *p, unsigned u, unsigned w, void *c, int x, int y, int z, unsigned char h, char *s) {
    int r[4] = {0, 0, QUADRADO, QUADRADO}, meio[2] = {QUADRADO / 2, QUADRADO / 2}, onde[2] = {p[0] + b->x, p[1] + b->y}; /* sozinho, no lugar do corpo, com a moldura dele */
    int arma = COM_ARMA(a), elmo = COM_ELMO(a), cor = PALETA_PROPRIA(a);
    char *corpo = EM(char *, a + f->parte[CORPO]), *sombra = 0, *vazio;
    if (f == &V) { /* sem isto a sombra da pessoa sai outra vez, ao lado do objeto */
        uint64_t nome;
        memcpy(&nome, "UVVAZIO", 8);
        if (!(vazio = figura(nome, ""))) return;
        sombra = SOMBRA_V(a), SOMBRA_V(a) = vazio;
    }
    COM_ARMA(a) = COM_ELMO(a) = PALETA_PROPRIA(a) = 0, EM(char *, a + f->parte[CORPO]) = b->obj;
    desenha(a, v, m, r, onde, meio, u, w, c, x, y, z, h, s);
    COM_ARMA(a) = arma, COM_ELMO(a) = elmo, PALETA_PROPRIA(a) = cor, EM(char *, a + f->parte[CORPO]) = corpo;
    if (f == &V) SOMBRA_V(a) = sombra;
}
#define GANCHOS(F, desenha, mede) \
    static void desenha##_novo(char *a, void *v, void *m, void *r, void *p, void *q, unsigned u, unsigned w, void *c, int x, int y, int z, unsigned char h, char *s) { \
        struct antes b; \
        poe(&F, a, &b, 1); \
        if (b.obj && b.obj_atras) objeto(desenha, &F, a, &b, v, m, p, u, w, c, x, y, z, h, s); \
        desenha(a, v, m, r, p, q, u, w, c, x, y, z, h, s); \
        if (b.obj && !b.obj_atras) objeto(desenha, &F, a, &b, v, m, p, u, w, c, x, y, z, h, s); \
        tira(&F, a, &b); \
        if (s) repara(&F, a, s); \
    } \
    static uint64_t mede##_novo(char *a, void *r, void *p, int n) { \
        struct antes b; \
        poe(&F, a, &b, 0); \
        uint64_t x = mede(a, r, p, n); \
        tira(&F, a, &b); \
        return x; \
    }
GANCHOS(N, desenha_n, mede_n)
GANCHOS(V, desenha_v, mede_v)

typedef uint64_t usa_t(char *, char *), usa_ponto_t(char *);
typedef unsigned gasta_t(char *, short, short);
static usa_t *usa;
static usa_ponto_t *usa_ponto;
static gasta_t *gasta;
static void depois(char *s, short r) { if (r != FEITO && r != ERRO && ESPERA(s) > 0 && LIBERADO(s)) marca(s); } /* acabado o uso, o item pode ja nao existir */
static void mede_uso(char *s, const char *o_que, int seguido) { /* o tique do primeiro pedido e o do gasto */
    static char *quem;
    static unsigned quando;
    if (!diario) return;
    if (!seguido || s != quem || RELOGIO(s) - quando > 3) fprintf(diario, "%u %d %s\n", RELOGIO(s), EM(int, s + 0x48), o_que), fflush(diario);
    quem = s, quando = RELOGIO(s);
}
static void volta(char *s, short r) { /* como o motor respondeu, quando muda: diz por que um uso nao acabou */
    static char *quem;
    static short que;
    if (diario && (s != quem || r != que)) fprintf(diario, "%u %d volta %d espera %d livre %d\n", RELOGIO(s), EM(int, s + 0x48), r, ESPERA(s), LIBERADO(s)), fflush(diario);
    quem = s, que = r;
}
static uint64_t usa_novo(char *s, char *alvo) {
    mede_uso(s, "pede", 1);
    usando = s;
    uint64_t r = usa(s, alvo);
    usando = 0;
    return volta(s, r), depois(s, r), r;
}
static uint64_t usa_ponto_novo(char *s) {
    mede_uso(s, "pede", 1);
    usando = s;
    uint64_t r = usa_ponto(s);
    usando = 0;
    return volta(s, r), depois(s, r), r;
}
static unsigned gasta_novo(char *s, short lugar, short qual) {
    if (usando == s) mede_uso(s, "gasta", 0), marca(s);
    return gasta(s, lugar, qual);
}

/* ---------- o arremesso ---------- */
static int golpe_sorteado(const unsigned short *p, unsigned n) { /* p: os pesos do item (cima, reves, estocada, flecha, virote, bala); n: 0 a 99 */
    if (p[0] + p[1] + p[2] != 100 || p[3] || p[4] || p[5]) return ATIRA; /* arco, besta, funda, ou item sem pesos */
    return n < p[0] ? ATIRA : n < p[0] + p[1] ? REVES : ESTOCADA;
}
typedef short alvo_t(char *, char *), sozinho_t(char *);
static alvo_t *furta, *desarma, *abre, *arromba, *da;
static sozinho_t *porta, *esconde, *apanha;
static void (*bau)(char *, char *);
static void volta(char *, short);
static short acabou(char *s, short r, int o) { return volta(s, r), r == FEITO && FIGURAS(s) ? comeca_oficio(s, o), r : r; }
uintptr_t uv_veio_de; /* a virtude.c so conta o furto que veio do botao, e sabe disso por quem a chamou; com esta biblioteca no meio, quem chama e ela: passa adiante quem foi (30/12) */
static short furta_novo(char *s, char *alvo) { /* o alvo pode sumir com o furto: pergunta-se antes */
    int o = alvo && GERAL(alvo) == 2 ? FURTO_ANIMAL : FURTO;
    uv_veio_de = (uintptr_t)__builtin_return_address(0);
    short r = furta(s, alvo);
    uv_veio_de = 0;
    return acabou(s, r, o);
}
static short desarma_novo(char *s, char *alvo) { return acabou(s, desarma(s, alvo), DESARME); }
static short abre_novo(char *s, char *alvo) { return acabou(s, abre(s, alvo), FECHADURA); }
static void bau_novo(char *b, char *tipo) { /* as duas que a chamam dao o tipo que mora em sprite+0x30 */
    char *s = tipo - 0x30;
    bau(b, tipo);
    if (FIGURAS(s)) comeca_oficio(s, MEXE);
}
static short porta_novo(char *s) { return acabou(s, porta(s), PORTA); }
static short apanha_novo(char *s) { return acabou(s, apanha(s), MEXE); }
static short arromba_novo(char *s, char *alvo) { return acabou(s, arromba(s, alvo), ARROMBA); }
static short da_novo(char *s, char *alvo) { return acabou(s, da(s, alvo), ENTREGA); }
static short esconde_novo(char *s) { return acabou(s, esconde(s), ESCONDE); }

static alvo_t *feitico, *feitico_ponto, *forcado, *forcado_ponto;
static short feitico_novo(char *s, char *alvo) { return lembra(s), feitico(s, alvo); }
static short feitico_ponto_novo(char *s, char *nada) { return lembra(s), feitico_ponto(s, nada); }
static short forcado_novo(char *s, char *alvo) { return lembra(s), forcado(s, alvo); }
static short forcado_ponto_novo(char *s, char *nada) { return lembra(s), forcado_ponto(s, nada); }

typedef void move_t(char *, short);
static move_t *move;
static void move_novo(char *s, short m) {
    short antes = MOVIMENTO(s);
    move(s, m);
    if ((m == 3 || (m == 2 && antes != 3)) && antes != m && MOVIMENTO(s) == m && FIGURAS(s)) escolhe_gesto(s);
    else if (m == 2 && antes == 3 && MOVIMENTO(s) == 2 && FIGURAS(s) && de_quem(FIGURAS(s))->gesto == &ENCHE) comeca_oficio(s, SOPRO), de_quem(FIGURAS(s))->soprando = 1;
    /* 3 = conjurar, 2 = lancar: o que vem depois do 3 e o mesmo gesto */
    if (m != ATIRA || antes == ATIRA || MOVIMENTO(s) != ATIRA) return;
    char *a = FIGURAS(s), *i = NA_MAO(s);
    if (!a || !i) return;
    uintptr_t anima = EM(uintptr_t, EM(char *, a) + 0x170);
    const struct forma *f = anima == base + MOVE_N ? &N : anima == base + MOVE_V ? &V : 0;
    char *h = f ? ataque_do_item(i, ATAQUE(s)) : 0;
    if (!h || *h != 2) return;
    int g = golpe_sorteado((unsigned short *)(h + 0x2c), sorteia() % 100);
    if (diario) fprintf(diario, "%u %d arremessa %d\n", RELOGIO(s), EM(int, s + 0x48), g), fflush(diario);
    if (g == ATIRA || cega) return;
    ((short (*)(char *, short))anima)(a, g);
    char *arma = EM(char *, a + f->parte[ARMA]);
    if (arma && !EM(void *, arma + RECURSO)) ((short (*)(char *, short))anima)(a, ATIRA); /* este corpo nao tem a arma neste golpe: ela sumiria da mao */
}

/* ---------- o rastro do elemento ---------- */
static int cor_do_elemento(unsigned dano) { /* a metade alta do tipo do efeito 12 -> a cor da faisca (as do SPARKL* do jogo); 0 = dano comum */
    switch (dano) {
        case 1: return 5;            /* acido: verde */
        case 2: case 0x400: return 9; /* frio, frio magico: gelo */
        case 4: return 2;            /* raio: azul */
        case 8: case 0x200: return 12; /* fogo, fogo magico: laranja */
        case 0x20: return 4;         /* veneno: amarelo */
        case 0x40: return 6;         /* magia: roxo */
    }
    return 0;
}
static int cor_do_rastro(char *no, int *de) { /* o elemento de maior dano medio (em dobro, para nao ter fracao) entre os efeitos que vieram de um item */
    int cor = 0, maior = 0;
    for (int n = 0; no && n < 64; no = EM(char *, no), n++) {
        char *e = EM(char *, no + 0x10);
        if (!e || EM(int, e + 0x90) != 2 || (EM(int, e + 0x10) != 12 && EM(int, e + 0x10) != 25)) continue;
        int veneno = EM(int, e + 0x10) == 25; /* o 25 fere aos poucos: conta como o menor dos danos */
        int c = veneno ? 4 : cor_do_elemento(EM(unsigned, e + 0x20) >> 16), d = veneno ? 0 : 2 * EM(int, e + 0x1c) + EM(int, e + 0x38) * (EM(int, e + 0x3c) + 1);
        if (c && d >= maior) cor = c, maior = d;
    }
    return *de = maior, cor;
}
static const char RASTRO[13][3] = {[2] = "RA", [4] = "VE", [5] = "AC", [6] = "MA", [9] = "FR", [12] = "FG"}; /* as figuras do rastro_do_elemento.py */
static int figuras; /* o jogo tem as figuras? sem elas ficam so as faiscas */
struct ponta { char *dono; unsigned quando, conta; int x, y, cor; }; /* onde o rastro parou, por projetil ou por personagem */
static struct ponta *ponta_de(char *dono) { /* 128 rastros ao mesmo tempo; dois donos na mesma casa so perdem um pedaco do rastro */
    static struct ponta p[128];
    struct ponta *q = &p[((uintptr_t)dono >> 4) * 2654435761u >> 25 & 127];
    if (q->dono != dono) *q = (struct ponta){.dono = dono};
    return q;
}
static void deixa(struct ponta *q, void *area, int x, int y, int alto, int cor) { /* do ultimo lugar ate aqui, uma figura a cada PASSADA pontos; tres figuras por elemento, uma depois da outra */
    enum { PASSADA = 12, TETO = 6 };
    int dx = x - q->x, dy = y - q->y, longe = abs(dx) > abs(dy) ? abs(dx) : abs(dy), n = longe / PASSADA;
    if (!area || !RASTRO[cor][0] || (q->conta && !n)) return;
    if (!q->conta || longe > 200) n = 1, dx = dy = 0, q->x = x, q->y = y; /* comeco, ou salto de lugar: so uma, aqui */
    if (n > TETO) n = TETO;
    for (int k = 1; k <= n; k++) {
        char nome[9] = {'U', 'V', 'R', 'S', RASTRO[cor][0], RASTRO[cor][1], 'A' + q->conta++ % 3, 0}, *texto = 0;
        int onde[2] = {q->x + dx * k / n, q->y + dy * k / n};
        nasce_texto(&texto, nome);
        solta_figura(&texto, area, onde, -1, onde, alto, 1, 0);
        morre_texto(&texto);
    }
    q->x = x, q->y = y;
}
typedef void voa_t(char *);
static voa_t *voa;
static void voa_novo(char *p) {
    static char *ultimo;
    if (!FAISCA(p) && LEVA(p)) {
        int d, c = cor_do_rastro(LEVA(p), &d);
        if (diario && ((c && !cega) || p != ultimo)) { /* com cor so passa aqui uma vez por projetil (a FAISCA liga abaixo); o endereco do anterior volta a ser usado, e so por ele o de gelo nao entrou no diario (30/12) */
            for (char *no = LEVA(p); no; no = EM(char *, no)) if (EM(char *, no + 0x10)) {
                char *e = EM(char *, no + 0x10);
                if (EM(int, e + 0x10) == 12) fprintf(diario, "- voa: dano %d +%dd%d tipo %x origem %d %.8s\n", EM(int, e + 0x1c), EM(int, e + 0x38), EM(int, e + 0x3c), EM(unsigned, e + 0x20) >> 16, EM(int, e + 0x90), e + 0x94);
            }
            fprintf(diario, "- rastro %d\n", c), fflush(diario);
        }
        ultimo = p;
        if (c && !cega) {
            COR_DA_FAISCA(p) = c, FAISCA(p) = 1;
            if (figuras) *ponta_de(p) = (struct ponta){.dono = p, .cor = c}; /* o endereco pode ser o de um projetil que ja acabou */
        }
    }
    struct ponta *q = figuras && FAISCA(p) ? ponta_de(p) : 0;
    if (q && q->cor && q->cor == COR_DA_FAISCA(p)) deixa(q, AREA(p), LUGAR(p)[0], LUGAR(p)[1], LUGAR(p)[2], q->cor);
    voa(p);
}

/* o mesmo rastro no golpe de perto: sai da ponta da arma que esta na mao */
static int cor_da_arma(char *i, char *h) { /* o elemento de maior dano do ataque de perto, lido no arquivo do item */
    char *r = EM(char *, i + 8), *item = r ? EM(char *, r + 0x62) : 0;
    if (!item || EM(int, item) != 0x204d5449) return 0; /* "ITM " */
    char *e = item + EM(unsigned, item + 0x6a) + 48 * EM(unsigned short, h + 0x20);
    int cor = 0, maior = -1;
    for (int n = EM(unsigned short, h + 0x1e); n > 0 && n < 64; n--, e += 48) {
        int op = EM(unsigned short, e), c = op == 25 ? 4 : op == 12 ? cor_do_elemento(EM(unsigned short, e + 10)) : 0;
        int d = op == 25 ? 0 : 2 * EM(int, e + 4) + EM(int, e + 0x1c) * (EM(int, e + 0x20) + 1);
        if (c && d > maior) cor = c, maior = d;
    }
    return cor;
}
static void golpe_no_ar(char *s) {
    char *a = FIGURAS(s), *i = NA_MAO(s);
    short m = MOVIMENTO(s);
    if ((m && m != CIMA && m != REVES && m != ESTOCADA) || !a || !i || !AREA(s)) return;
    uintptr_t anima = EM(uintptr_t, EM(char *, a) + 0x170);
    const struct forma *f = anima == base + MOVE_N ? &N : anima == base + MOVE_V ? &V : 0;
    char *arma = f ? EM(char *, a + f->parte[ARMA]) : 0, *h = arma && EM(void *, arma + RECURSO) ? ataque_do_item(i, ATAQUE(s)) : 0;
    int ca, c, meio[2] = {0}, lado[2] = {0};
    if (!h || *h != 1 || grupo(f, a, &ca) >= 0 || !(c = cor_da_arma(i, h))) return;
    centro_do_quadro(arma, meio), tamanho_do_quadro(arma, lado);
    if (lado[0] < 6 && lado[1] < 6) return;
    int x = 0, y = 0, longe = -1, d = DIRECAO(a);
    for (int k = 0; k < 4; k++) { /* a ponta e o canto da figura mais longe do peito: a mao fica no canto oposto */
        int cx = (k & 1 ? lado[0] : 0) - meio[0], cy = (k & 2 ? lado[1] : 0) - meio[1], l = cx * cx + (cy + 35) * (cy + 35);
        if (l > longe) longe = l, x = cx, y = cy;
    }
    if (d > ULTIMA_DIRECAO(a) && (f == &N || ESPELHA)) x = -x;
    struct ponta *q = ponta_de(s);
    if (RELOGIO(s) - q->quando > 3) {
        q->conta = 0;
        if (diario) fprintf(diario, "%u %d golpe %d rastro %d ponta %d %d\n", RELOGIO(s), EM(int, s + 0x48), m, c, x, y), fflush(diario);
    }
    q->quando = RELOGIO(s);
    deixa(q, AREA(s), LUGAR(s)[0] + x, LUGAR(s)[1] + y, LUGAR(s)[2], c);
}
static voa_t *passo;
static void entra_tarde(void);
static void passo_novo(char *s) {
    static int entrou;
    if (!entrou) entrou = 1, entra_tarde();
    if (figuras && !cega) golpe_no_ar(s); /* antes: depois do passo a pessoa pode ja nao existir */
    passo(s);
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

/* As funcoes dos oficios e dos feiticos, que outras bibliotecas nossas tambem trocam: virtude.c (furto), desarme.c (armadilha), pericias.c (esconder-se). Elas so entram se acharem os bytes do motor; por
 *   isso esta espera o primeiro tique do jogo, com todas ja no lugar, e chama a que estiver la. Uma que nao se reconheca fica sem gesto, e as outras seguem. */
static void entra_tarde(void) {
    static const struct { int onde, n; unsigned char b[20]; void *novo, *velho; } G[] = {
        {FURTA, 14, {0xf3, 0x0f, 0x1e, 0xfa, 0x55, 0x48, 0x89, 0xe5, 0x41, 0x57, 0x41, 0x56, 0x41, 0x55}, (void *)furta_novo, &furta},
        {DESARMA, 17, {0xf3, 0x0f, 0x1e, 0xfa, 0x55, 0x48, 0x89, 0xe5, 0x41, 0x57, 0x4c, 0x8d, 0x3d, 0x1f, 0xcf, 0xd0, 0xff}, (void *)desarma_novo, &desarma},
        {ABRE, 14, {0xf3, 0x0f, 0x1e, 0xfa, 0x55, 0x48, 0x89, 0xe5, 0x41, 0x57, 0x41, 0x56, 0x41, 0x55}, (void *)abre_novo, &abre},
        {BAU, 14, {0xf3, 0x0f, 0x1e, 0xfa, 0x41, 0x57, 0x41, 0x56, 0x41, 0x55, 0x41, 0x54, 0x55, 0x53}, (void *)bau_novo, &bau},
        {FEITICO, 19, {0xf3, 0x0f, 0x1e, 0xfa, 0x55, 0x48, 0x89, 0xe5, 0x41, 0x57, 0x41, 0x56, 0x4c, 0x8d, 0xbd, 0x88, 0xfe, 0xff, 0xff}, (void *)feitico_novo, &feitico},
        {FEITICO_PONTO, 19, {0xf3, 0x0f, 0x1e, 0xfa, 0x55, 0x48, 0x89, 0xe5, 0x41, 0x57, 0x41, 0x56, 0x4c, 0x8d, 0xbd, 0x68, 0xfe, 0xff, 0xff}, (void *)feitico_ponto_novo, &feitico_ponto},
        {FORCADO, 14, {0xf3, 0x0f, 0x1e, 0xfa, 0x55, 0x48, 0x89, 0xe5, 0x41, 0x57, 0x41, 0x56, 0x41, 0x55}, (void *)forcado_novo, &forcado},
        {FORCADO_PONTO, 15, {0xf3, 0x0f, 0x1e, 0xfa, 0x55, 0x48, 0x89, 0xe5, 0x41, 0x57, 0x49, 0x89, 0xff, 0x41, 0x56}, (void *)forcado_ponto_novo, &forcado_ponto},
        {ARROMBAR, 14, {0xf3, 0x0f, 0x1e, 0xfa, 0x55, 0x48, 0x89, 0xe5, 0x41, 0x57, 0x41, 0x56, 0x41, 0x55}, (void *)arromba_novo, &arromba},
        {DAR, 16, {0xf3, 0x0f, 0x1e, 0xfa, 0x41, 0x56, 0x41, 0x55, 0x41, 0x54, 0x55, 0x53, 0x48, 0x83, 0xec, 0x10}, (void *)da_novo, &da},
        {APANHAR, 13, {0xf3, 0x0f, 0x1e, 0xfa, 0x55, 0xbe, 0x0a, 0x00, 0x00, 0x00, 0x48, 0x89, 0xe5}, (void *)apanha_novo, &apanha},
        {PORTAS, 14, {0xf3, 0x0f, 0x1e, 0xfa, 0x55, 0x48, 0x89, 0xe5, 0x41, 0x57, 0x41, 0x56, 0x41, 0x55}, (void *)porta_novo, &porta},
        {ESCONDER, 14, {0xf3, 0x0f, 0x1e, 0xfa, 0x55, 0x48, 0x89, 0xe5, 0x41, 0x57, 0x41, 0x56, 0x41, 0x55}, (void *)esconde_novo, &esconde}};
    enum { N = sizeof G / sizeof *G };
    unsigned char *t = mmap(0, 4096, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    if (t == MAP_FAILED) return;
    int pode[N];
    for (int i = 0; i < N; i++) {
        unsigned char *f = (unsigned char *)(base + G[i].onde), *c = t + 64 * i;
        int n = G[i].n, outra = f[0] == 0x49 && f[1] == 0xbb && f[10] == 0x41 && f[11] == 0xff && f[12] == 0xe3; /* o salto() de outra biblioteca */
        pode[i] = outra || !memcmp(f, G[i].b, n);
        if (outra) memcpy(G[i].velho, f + 2, 8);
        else if (pode[i]) {
            memcpy(c, f, n);
            if (G[i].onde == DESARMA) { /* o unico com endereco relativo: lea r15, [rip - 0x2f30e1] vira movabs r15, o mesmo endereco */
                uintptr_t r15 = base + 0x1533d0;
                n = 20, c[10] = 0x49, c[11] = 0xbf;
                memcpy(c + 12, &r15, 8);
            }
            salto(c + n, f + G[i].n);
            *(void **)G[i].velho = c;
        }
        if (diario) fprintf(diario, "funcao %x %s\n", G[i].onde, outra ? "encadeada" : pode[i] ? "do motor" : "desconhecida: sem gesto"), fflush(diario);
    }
    mprotect(t, 4096, PROT_READ | PROT_EXEC);
    for (int i = 0; i < N; i++) if (pode[i]) troca(base + G[i].onde, G[i].novo);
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
        {DESENHA, 15, {0xf3, 0x0f, 0x1e, 0xfa, 0x41, 0x57, 0x49, 0x89, 0xff, 0x41, 0x56, 0x41, 0x55, 0x41, 0x54}, (void *)desenha_n_novo, &desenha_n},
        {MEDE, 15, {0xf3, 0x0f, 0x1e, 0xfa, 0x41, 0x55, 0x41, 0x54, 0x49, 0x89, 0xf4, 0x55, 0x48, 0x89, 0xd5}, (void *)mede_n_novo, &mede_n},
        {DESENHA_V, 15, {0xf3, 0x0f, 0x1e, 0xfa, 0x41, 0x57, 0x41, 0x56, 0x41, 0x55, 0x49, 0x89, 0xfd, 0x41, 0x54}, (void *)desenha_v_novo, &desenha_v},
        {MEDE_V, 14, {0xf3, 0x0f, 0x1e, 0xfa, 0x41, 0x56, 0x41, 0x55, 0x41, 0x54, 0x49, 0x89, 0xf4, 0x55}, (void *)mede_v_novo, &mede_v},
        {USA, 17, {0xf3, 0x0f, 0x1e, 0xfa, 0x55, 0x48, 0x89, 0xe5, 0x41, 0x57, 0x41, 0x56, 0x41, 0x55, 0x41, 0x54, 0x53}, (void *)usa_novo, &usa},
        {USA_PONTO, 13, {0xf3, 0x0f, 0x1e, 0xfa, 0x55, 0x45, 0x31, 0xdb, 0x48, 0x89, 0xe5, 0x41, 0x57}, (void *)usa_ponto_novo, &usa_ponto},
        {GASTA, 13, {0xf3, 0x0f, 0x1e, 0xfa, 0x41, 0x57, 0x41, 0x56, 0x49, 0x89, 0xfe, 0x41, 0x55}, (void *)gasta_novo, &gasta},
        {MOVE, 15, {0xf3, 0x0f, 0x1e, 0xfa, 0x41, 0x57, 0x41, 0x56, 0x41, 0x55, 0x41, 0x54, 0x41, 0x89, 0xf4}, (void *)move_novo, &move},
        {VOA, 14, {0xf3, 0x0f, 0x1e, 0xfa, 0x55, 0x48, 0x89, 0xe5, 0x41, 0x57, 0x41, 0x56, 0x41, 0x55}, (void *)voa_novo, &voa},
        {PASSO, 14, {0xf3, 0x0f, 0x1e, 0xfa, 0x41, 0x57, 0x41, 0x56, 0x41, 0x55, 0x41, 0x54, 0x55, 0x53}, (void *)passo_novo, &passo}};
    enum { N = sizeof G / sizeof *G };
    int certo = 0;
    char nome[4096];
    dl_iterate_phdr(acha, &certo);
    if (!certo) return;
    for (int i = 0; i < N; i++)
        if (memcmp((void *)(base + G[i].onde), G[i].b, G[i].n)) return;
    figuras = !access("override/uvrsfga.vvc", R_OK);
    if (getenv("UVGESTOS_LOG")) snprintf(nome, sizeof nome, "%s.%d", getenv("UVGESTOS_LOG"), getpid()), diario = fopen(nome, "a"), cega = !!getenv("UVGESTOS_CEGA");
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
