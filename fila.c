#include <stdio.h>
#include <stdlib.h>
#include "fila.h"

Fila* fila_criar(void) {
    Fila *fi = (Fila*) malloc(sizeof(Fila));
    if (fi == NULL) return NULL;
    fi->inicio = fi->fim = NULL;
    fi->tamanho = 0;
    return fi;
}

int fila_enfileirar(Fila *fi, int valor) {
    if (fi == NULL) return 0;
    ElemFila *novo = (ElemFila*) malloc(sizeof(ElemFila));
    if (novo == NULL) return 0;
    novo->valor = valor;
    novo->prox = NULL;

    if (fi->fim == NULL) fi->inicio = novo;
    else                 fi->fim->prox = novo;
    fi->fim = novo;
    fi->tamanho++;
    return 1;
}

int fila_desenfileirar(Fila *fi, int *saida) {
    if (fila_vazia(fi)) return 0;
    ElemFila *removido = fi->inicio;
    fi->inicio = removido->prox;
    if (fi->inicio == NULL) fi->fim = NULL;
    if (saida != NULL) *saida = removido->valor;
    free(removido);
    fi->tamanho--;
    return 1;
}

int fila_frente(Fila *fi, int *saida) {
    if (fila_vazia(fi)) return 0;
    if (saida != NULL) *saida = fi->inicio->valor;
    return 1;
}

int fila_obter(Fila *fi, int pos, int *saida) {
    if (fi == NULL || pos < 1 || pos > fi->tamanho) return 0;
    ElemFila *atual = fi->inicio;
    for (int i = 1; i < pos; i++)
        atual = atual->prox;
    if (saida != NULL) *saida = atual->valor;
    return 1;
}

int fila_vazia(Fila *fi) {
    return fi == NULL || fi->inicio == NULL;
}

int fila_tamanho(Fila *fi) {
    return fi != NULL ? fi->tamanho : 0;
}

void fila_imprimir(Fila *fi) {
    printf("Fila (inicio -> fim):");
    for (ElemFila *atual = fi->inicio; atual != NULL; atual = atual->prox)
        printf(" %d", atual->valor);
    printf("\n");
}

void fila_liberar(Fila *fi) {
    if (fi == NULL) return;
    while (fila_desenfileirar(fi, NULL))
        ;
    free(fi);
}
