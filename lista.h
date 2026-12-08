#ifndef LISTA_H
#define LISTA_H

#define CAPACIDADE_INVENTARIO 5

typedef struct No {
    int valor;
    struct No *prox;
} No;

typedef struct Lista {
    No *inicio;
    int tamanho;
    int capacidade;
} Lista;

Lista* lista_criar(int capacidade);

int lista_inserir(Lista *li, int valor);

int lista_remover(Lista *li, int pos, int *saida);

int lista_obter(Lista *li, int pos, int *saida);

int lista_contem(Lista *li, int valor);

int lista_vazia(Lista *li);

int lista_cheia(Lista *li);

int lista_tamanho(Lista *li);

void lista_imprimir(Lista *li);

void lista_liberar(Lista *li);

#endif
