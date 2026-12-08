#include <stdio.h>
#include <stdlib.h>
#include "lista.h"

Lista* lista_criar(int capacidade) {
    Lista *li = (Lista*) malloc(sizeof(Lista));
    if (li == NULL) return NULL;
    li->inicio = NULL;
    li->tamanho = 0;
    li->capacidade = capacidade;
    return li;
}

int lista_inserir(Lista *li, int valor) {
    if (li == NULL || lista_cheia(li)) return 0;

    No *novo = (No*) malloc(sizeof(No));
    if (novo == NULL) return 0;
    novo->valor = valor;
    novo->prox = NULL;

    if (li->inicio == NULL) {
        li->inicio = novo;
    } else {
        No *atual = li->inicio;
        while (atual->prox != NULL)
            atual = atual->prox;
        atual->prox = novo;
    }
    li->tamanho++;
    return 1;
}

int lista_remover(Lista *li, int pos, int *saida) {
    if (li == NULL || pos < 1 || pos > li->tamanho) return 0;

    No *anterior = NULL;
    No *atual = li->inicio;
    for (int i = 1; i < pos; i++) {
        anterior = atual;
        atual = atual->prox;
    }

    if (anterior == NULL) li->inicio = atual->prox;
    else                  anterior->prox = atual->prox;

    if (saida != NULL) *saida = atual->valor;
    free(atual);
    li->tamanho--;
    return 1;
}

int lista_obter(Lista *li, int pos, int *saida) {
    if (li == NULL || pos < 1 || pos > li->tamanho) return 0;
    No *atual = li->inicio;
    for (int i = 1; i < pos; i++)
        atual = atual->prox;
    if (saida != NULL) *saida = atual->valor;
    return 1;
}

int lista_contem(Lista *li, int valor) {
    if (li == NULL) return 0;
    int pos = 1;
    for (No *atual = li->inicio; atual != NULL; atual = atual->prox, pos++)
        if (atual->valor == valor) return pos;
    return 0;
}

int lista_vazia(Lista *li) {
    return li == NULL || li->inicio == NULL;
}

int lista_cheia(Lista *li) {
    return li != NULL && li->tamanho >= li->capacidade;
}

int lista_tamanho(Lista *li) {
    return li != NULL ? li->tamanho : 0;
}

void lista_imprimir(Lista *li) {
    printf("Lista (%d/%d):", lista_tamanho(li), li->capacidade);
    for (No *atual = li->inicio; atual != NULL; atual = atual->prox)
        printf(" %d", atual->valor);
    printf("\n");
}

void lista_liberar(Lista *li) {
    if (li == NULL) return;
    No *aux;
    while (li->inicio != NULL) {
        aux = li->inicio;
        li->inicio = li->inicio->prox;
        free(aux);
    }
    free(li);
}
