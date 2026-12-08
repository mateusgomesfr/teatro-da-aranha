#include <stdio.h>
#include <stdlib.h>
#include "pilha.h"

Pilha* pilha_criar(void) {
    Pilha *pi = (Pilha*) malloc(sizeof(Pilha));
    if (pi == NULL) return NULL;
    pi->topo = NULL;
    pi->tamanho = 0;
    return pi;
}

int pilha_push(Pilha *pi, int valor) {
    if (pi == NULL) return 0;
    ElemPilha *novo = (ElemPilha*) malloc(sizeof(ElemPilha));
    if (novo == NULL) return 0;
    novo->valor = valor;
    novo->prox = pi->topo;
    pi->topo = novo;
    pi->tamanho++;
    return 1;
}

int pilha_pop(Pilha *pi, int *saida) {
    if (pilha_vazia(pi)) return 0;
    ElemPilha *removido = pi->topo;
    pi->topo = removido->prox;
    if (saida != NULL) *saida = removido->valor;
    free(removido);
    pi->tamanho--;
    return 1;
}

int pilha_topo(Pilha *pi, int *saida) {
    if (pilha_vazia(pi)) return 0;
    if (saida != NULL) *saida = pi->topo->valor;
    return 1;
}

int pilha_obter(Pilha *pi, int pos, int *saida) {
    if (pi == NULL || pos < 1 || pos > pi->tamanho) return 0;
    ElemPilha *atual = pi->topo;
    for (int i = 1; i < pos; i++)
        atual = atual->prox;
    if (saida != NULL) *saida = atual->valor;
    return 1;
}

int pilha_vazia(Pilha *pi) {
    return pi == NULL || pi->topo == NULL;
}

int pilha_tamanho(Pilha *pi) {
    return pi != NULL ? pi->tamanho : 0;
}

void pilha_imprimir(Pilha *pi) {
    printf("Pilha (topo -> base):");
    for (ElemPilha *atual = pi->topo; atual != NULL; atual = atual->prox)
        printf(" %d", atual->valor);
    printf("\n");
}

void pilha_liberar(Pilha *pi) {
    if (pi == NULL) return;
    while (pilha_pop(pi, NULL))
        ;
    free(pi);
}
