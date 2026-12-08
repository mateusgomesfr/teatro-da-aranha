#ifndef FILA_H
#define FILA_H

typedef struct ElemFila {
    int valor;
    struct ElemFila *prox;
} ElemFila;

typedef struct Fila {
    ElemFila *inicio;
    ElemFila *fim;
    int tamanho;
} Fila;

Fila* fila_criar(void);

int fila_enfileirar(Fila *fi, int valor);

int fila_desenfileirar(Fila *fi, int *saida);

int fila_frente(Fila *fi, int *saida);

int fila_obter(Fila *fi, int pos, int *saida);

int fila_vazia(Fila *fi);

int fila_tamanho(Fila *fi);

void fila_imprimir(Fila *fi);

void fila_liberar(Fila *fi);

#endif
