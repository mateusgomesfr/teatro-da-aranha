#ifndef PILHA_H
#define PILHA_H

typedef struct ElemPilha {
    int valor;
    struct ElemPilha *prox;
} ElemPilha;

typedef struct Pilha {
    ElemPilha *topo;
    int tamanho;
} Pilha;

Pilha* pilha_criar(void);

int pilha_push(Pilha *pi, int valor);

int pilha_pop(Pilha *pi, int *saida);

int pilha_topo(Pilha *pi, int *saida);

int pilha_obter(Pilha *pi, int pos, int *saida);

int pilha_vazia(Pilha *pi);

int pilha_tamanho(Pilha *pi);

void pilha_imprimir(Pilha *pi);

void pilha_liberar(Pilha *pi);

#endif
