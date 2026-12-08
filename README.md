# O Teatro da Aranha — RPG Textual com Inventário e Histórico de Decisões

**Aluno:** Mateus Gomes de Freitas
**Disciplina:** Estrutura de Dados — Prova Prática 02

> *"Ache amor, saudade e coragem."*

RPG textual em que o jogador explora um teatro onde uma aranha gigante toca piano e chora. Ele resolve dois enigmas e enfrenta a aranha.

As estruturas de dados foram implementadas em **C**, com alocação dinâmica (`malloc`/`free`) e ponteiros. O jogo roda numa página web em **Python/Flask**, que chama as funções C pela biblioteca `librpg.dll` usando `ctypes`.

---

## Estruturas de dados

| ED | Arquivos | Uso no jogo |
|---|---|---|
| **Lista simplesmente encadeada** | `lista.h` / `lista.c` | **Inventário** com limite de 5 slots e remoção de qualquer posição |
| **Pilha** | `pilha.h` / `pilha.c` | **Histórico de decisões** ("voltar no tempo") e **enigma das caixas** |
| **Fila** | `fila.h` / `fila.c` | **Enigma da escada**: os degraus são lidos na ordem em que foram ocupados |

### Operações

| Operação | Lista | Pilha | Fila |
|---|---|---|---|
| Criação | `lista_criar` | `pilha_criar` | `fila_criar` |
| Inserção | `lista_inserir` | `pilha_push` | `fila_enfileirar` |
| Remoção | `lista_remover` (qualquer posição) | `pilha_pop` | `fila_desenfileirar` |
| Consulta | `lista_obter`, `lista_contem` | `pilha_topo`, `pilha_obter` | `fila_frente`, `fila_obter` |
| Verificação | `lista_vazia`, `lista_cheia` | `pilha_vazia` | `fila_vazia` |
| Liberação | `lista_liberar` | `pilha_liberar` | `fila_liberar` |

Todas as funções de remoção devolvem o valor removido por um ponteiro de saída (`int *saida`).

**Remover do meio da lista:** basta guardar o nó anterior e religar `anterior->prox = atual->prox`. Depois, o nó removido é liberado com `free`.

---

## Como jogar

O jogador começa na **Sala Principal** e pode ir ao **Backstage** e à **Escada sob o Palco**. As escolhas são: *Explorar* (pega os itens do local), *Ir para* outro local, *Acessar inventário* (onde se remove um item pelo número do slot) e *Histórico de decisões*.

- **Histórico de decisões (pilha):** três tipos de decisão são empilhados: ir a outro local, pegar um item e deixar um item no chão. Cada decisão é guardada como um único `int` (`ação * 10 + item ou local`). A tela do histórico lista as decisões do topo para a base. *Voltar à decisão anterior* faz `pop` e restaura o estado anterior: o item pego volta ao chão, o item deixado volta ao inventário ou o jogador volta ao local de onde saiu. Como a pilha é LIFO, as decisões são sempre desfeitas na ordem inversa em que foram tomadas.
- **Enigma 1, caixas (pilha):** no Backstage há três caixas (6, 4 e 9) e a dica *"Primeiro a luz, depois a música, por fim as cores."* A resposta está na Sala Principal. O jogador empilha as caixas e pode retirar a de cima se errar. Recompensa: *Pingente de Coração Quebrado*.
- **Enigma 2, escada (fila):** remover um sentimento do inventário na escada o coloca no próximo degrau. Com os três degraus ocupados, a escada os lê do primeiro ao último. Se a ordem estiver errada, os sentimentos voltam para o inventário. Recompensa: *Carta*.
- **Final:** com os dois enigmas resolvidos, a aranha pede *"Descarte suas recompensas."* Remova o Pingente, o Bolo e a Carta na Sala Principal. No último começa o combate, em que cada ataque é respondido pela aranha.

Se o inventário estiver cheio, a recompensa fica no chão do local; basta remover um item e explorar de novo. Itens removidos fora dos enigmas também ficam no chão.

---

## Organização dos arquivos

```
├── lista.h / lista.c     # lista encadeada (inventário)
├── pilha.h / pilha.c     # pilha (histórico e caixas)
├── fila.h  / fila.c      # fila (degraus da escada)
├── main.c                # Modalidade 1: demonstração das EDs no terminal
├── app.py                # Modalidade 2: jogo na web (Flask + ctypes)
├── templates/index.html  # telas do jogo (local, inventário, histórico, combate)
├── static/estilo.css     # visual em preto e branco
├── static/jogo.js        # transições e atalhos de teclado (1 a 9)
└── build.bat             # compilação
```

---

## Compilação

Requisitos: **gcc** (MinGW-w64, 64 bits) e **Python 3** (64 bits) com Flask. A DLL e o Python precisam ter a mesma arquitetura.

```bat
pip install flask
build.bat
```

No PowerShell, use `.\build.bat`. O script equivale a:

```bat
gcc -Wall -Wextra -shared -static-libgcc -o librpg.dll lista.c pilha.c fila.c
gcc -Wall -Wextra -o main.exe main.c lista.c pilha.c fila.c
```

- `-shared` gera uma biblioteca dinâmica (`.dll`) em vez de um executável.
- `-static-libgcc` embute o runtime do gcc na DLL, para o Python não precisar de outras DLLs do MinGW.

No Linux/macOS, gere `librpg.so` com `gcc -shared -fPIC -o librpg.so lista.c pilha.c fila.c`. O `app.py` escolhe o arquivo de acordo com o sistema.

## Execução

**Modalidade 1: demonstração em C (terminal)**

```bat
main.exe
```

Executa as operações de cada estrutura passo a passo e confere os resultados.

**Modalidade 2: jogo na web (CPython)**

```bat
python app.py
```

Depois, abra **http://localhost:5000** no navegador.

---

## Integração C/Python (`ctypes`)

1. As funções das estruturas são compiladas em `librpg.dll`. O `main.c` fica de fora, porque serve só para a demonstração no terminal.
2. O `app.py` carrega a biblioteca com `ctypes.CDLL` e declara `argtypes`/`restype` de cada função:

   ```python
   lib.lista_criar.restype    = ctypes.c_void_p      # Lista* vira um ponteiro opaco
   lib.lista_criar.argtypes   = [ctypes.c_int]
   lib.lista_remover.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.POINTER(ctypes.c_int)]
   ```

3. **O estado das estruturas fica no C.** O Python guarda apenas os ponteiros (`Lista*`, `Pilha*`, `Fila*`) e consulta o C para mostrar o inventário, as caixas, os degraus e o histórico de decisões. Os valores removidos voltam por parâmetro de saída (`ctypes.byref`).
4. A memória alocada pelo C é liberada pelas funções `*_liberar` ao reiniciar o jogo e ao encerrar o servidor.

| Tipo C | Tipo ctypes |
|---|---|
| `Lista*`, `Pilha*`, `Fila*` | `c_void_p` |
| `int` | `c_int` |
| `int*` (saída) | `POINTER(c_int)` + `byref(c_int())` |
