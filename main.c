#include <stdio.h>
#include "lista.h"
#include "pilha.h"
#include "fila.h"

int main(void) {
    int valor;

    printf("== Inventario ==\n");
    Lista *inventario = lista_criar(CAPACIDADE_INVENTARIO);
    for (int item = 1; item <= 6; item++)
        if (!lista_inserir(inventario, item))
            printf("Item %d recusado: inventario cheio\n", item);
    lista_imprimir(inventario);

    lista_remover(inventario, 3, &valor);
    printf("Removido do slot 3: item %d\n", valor);
    lista_imprimir(inventario);
    printf("O item 5 esta no slot %d\n", lista_contem(inventario, 5));
    lista_liberar(inventario);

    printf("\n== Caixas ==\n");
    Pilha *caixas = pilha_criar();
    pilha_push(caixas, 9);
    pilha_push(caixas, 6);
    pilha_push(caixas, 4);
    pilha_imprimir(caixas);

    pilha_topo(caixas, &valor);
    printf("Topo: %d\n", valor);
    while (pilha_pop(caixas, &valor))
        printf("Pop: %d\n", valor);
    printf("Pilha vazia: %s\n", pilha_vazia(caixas) ? "sim" : "nao");
    pilha_liberar(caixas);

    printf("\n== Degraus ==\n");
    Fila *degraus = fila_criar();
    fila_enfileirar(degraus, 4);
    fila_enfileirar(degraus, 2);
    fila_enfileirar(degraus, 3);
    fila_imprimir(degraus);

    fila_frente(degraus, &valor);
    printf("Frente: %d\n", valor);
    while (fila_desenfileirar(degraus, &valor))
        printf("Desenfileirado: %d\n", valor);
    printf("Fila vazia: %s\n", fila_vazia(degraus) ? "sim" : "nao");
    fila_liberar(degraus);

    return 0;
}
