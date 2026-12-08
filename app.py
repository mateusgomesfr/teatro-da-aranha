"""app.py — "O Teatro da Aranha": RPG textual na web (Flask + C via ctypes).

As estruturas de dados vivem em C (librpg.dll); o Python guarda só os ponteiros:
  inventário ... Lista simplesmente encadeada, 5 slots   (lista.c)
  histórico .... Pilha de decisões: "voltar no tempo"     (pilha.c)
  caixas ....... Pilha: enigma 1, no Backstage            (pilha.c)
  degraus ...... Fila:  enigma 2, na Escada sob o Palco   (fila.c)
O Python cuida apenas dos textos, das regras do jogo e da página.

Execução: build.bat, depois  python app.py  e abra http://localhost:5000
"""
import atexit
import ctypes
import os
import random

from flask import Flask, redirect, render_template, request

# ── Biblioteca C ─────────────────────────────────────────────────────────────
PASTA = os.path.dirname(os.path.abspath(__file__))
lib = ctypes.CDLL(os.path.join(PASTA, "librpg.dll" if os.name == "nt" else "librpg.so"))

PTR, INT, PTR_INT = ctypes.c_void_p, ctypes.c_int, ctypes.POINTER(ctypes.c_int)

# função C: (tipo de retorno, tipos dos argumentos)
ASSINATURAS = {
    "lista_criar":        (PTR, [INT]),
    "lista_inserir":      (INT, [PTR, INT]),
    "lista_remover":      (INT, [PTR, INT, PTR_INT]),
    "lista_obter":        (INT, [PTR, INT, PTR_INT]),
    "lista_contem":       (INT, [PTR, INT]),
    "lista_vazia":        (INT, [PTR]),
    "lista_cheia":        (INT, [PTR]),
    "lista_tamanho":      (INT, [PTR]),
    "lista_liberar":      (None, [PTR]),
    "pilha_criar":        (PTR, []),
    "pilha_push":         (INT, [PTR, INT]),
    "pilha_pop":          (INT, [PTR, PTR_INT]),
    "pilha_topo":         (INT, [PTR, PTR_INT]),
    "pilha_obter":        (INT, [PTR, INT, PTR_INT]),
    "pilha_vazia":        (INT, [PTR]),
    "pilha_tamanho":      (INT, [PTR]),
    "pilha_liberar":      (None, [PTR]),
    "fila_criar":         (PTR, []),
    "fila_enfileirar":    (INT, [PTR, INT]),
    "fila_desenfileirar": (INT, [PTR, PTR_INT]),
    "fila_obter":         (INT, [PTR, INT, PTR_INT]),
    "fila_vazia":         (INT, [PTR]),
    "fila_tamanho":       (INT, [PTR]),
    "fila_liberar":       (None, [PTR]),
}
for nome, (retorno, argumentos) in ASSINATURAS.items():
    getattr(lib, nome).restype = retorno
    getattr(lib, nome).argtypes = argumentos


def ler_estrutura(obter, tamanho, estrutura):
    """Lê todos os valores de uma estrutura C, posição por posição (1, 2, ...)."""
    valor = ctypes.c_int()
    valores = []
    for pos in range(1, tamanho(estrutura) + 1):
        obter(estrutura, pos, ctypes.byref(valor))   # o C escreve o valor no endereço passado
        valores.append(valor.value)
    return valores


# ── Itens, locais e textos ───────────────────────────────────────────────────
BOLO, EUFORIA, MELANCOLIA, ADMIRACAO, PARTITURA, PINGENTE, CARTA = range(1, 8)
CAPACIDADE = 5      # igual a CAPACIDADE_INVENTARIO em lista.h

NOMES = {
    BOLO: "Bolo de Frutas Vermelhas", EUFORIA: "Euforia", MELANCOLIA: "Melancolia",
    ADMIRACAO: "Admiração", PARTITURA: "Partitura Rasgada",
    PINGENTE: "Pingente de Coração Quebrado", CARTA: "Carta",
}
DESCOBERTAS = {
    BOLO:       "Numa cadeira da primeira fila, intocado, há um Bolo de Frutas Vermelhas.",
    EUFORIA:    "Entre as notas desafinadas, algo vibra no ar. Você captura a Euforia.",
    MELANCOLIA: "Num figurino esquecido, dobrada com cuidado, você encontra a Melancolia.",
    ADMIRACAO:  "Num espelho rachado, um olhar que não é o seu. Você guarda a Admiração.",
    PARTITURA:  "Presa num cenário velho, uma Partitura Rasgada. São as notas que a aranha tenta tocar.",
    PINGENTE:   "Você recolhe o Pingente de Coração Quebrado.",
    CARTA:      "Você recolhe a Carta.",
}
SENTIMENTOS = (EUFORIA, MELANCOLIA, ADMIRACAO)
RECOMPENSAS = (PINGENTE, BOLO, CARTA)

SALA, BACKSTAGE, ESCADA = 1, 2, 3
LOCAIS = {SALA: "Sala Principal", BACKSTAGE: "Backstage", ESCADA: "Escada sob o Palco"}
DESCRICOES = {
    SALA: (
        "Um teatro antigo. Fileiras de cadeiras vazias cercam o palco.\n"
        "Sobre o palco, uma aranha gigante de seis pernas, duas delas machucadas, "
        "toca piano alto demais e chora enquanto toca.\n"
        "A única luz vem de um candelabro de nove velas sobre o piano.\n"
        "Nas paredes, quatro quadros mostram apenas quatro tons de azul."
    ),
    BACKSTAGE: (
        "Atrás do palco: cordas, cenários velhos e figurinos empoeirados.\n"
        "Sobre uma bancada há três caixas de madeira, com os números 6, 4 e 9 pintados.\n"
        'Na parede, alguém escreveu: "Primeiro a luz, depois a música, por fim as cores."'
    ),
    ESCADA: (
        "Uma escada estreita desce para baixo do palco. O piano soa cada vez mais perto.\n"
        "Três degraus estão marcados, como se esperassem que algo seu fosse deixado neles.\n"
        'Gravado na pedra: "Primeiro se admira de longe, depois o coração dispara, '
        'por fim só resta a falta."'
    ),
}

CAIXAS = (6, 4, 9)                              # ordem em que estão na bancada
ORDEM_CAIXAS = (9, 6, 4)                        # da base ao topo: luz, música, cores
ORDEM_ESCADA = (ADMIRACAO, EUFORIA, MELANCOLIA) # do 1º ao 3º degrau

REACOES = {
    PINGENTE: "A aranha vê o Pingente de Coração Quebrado. Uma das pernas feridas escorrega das teclas.",
    BOLO:     "A aranha vê o Bolo de Frutas Vermelhas. Por um instante, as notas lembram uma canção de aniversário.",
    CARTA:    "A aranha vê a Carta. Ela reconhece a letra, e as lágrimas param de cair.",
}
ESCALADA = ("A raiva vira uma faísca.", "A raiva dá lugar a uma chama.", "A raiva vira um incêndio.")
VIDA_JOGADOR, VIDA_ARANHA = 30, 45

# Decisões guardadas na pilha do histórico. Cada uma vira um único int:
#   código = ação * 10 + valor   (valor = item ou local; ex.: 21 = pegou o Bolo)
MOVER, PEGAR, DEIXAR = 1, 2, 3


# ── Estado da partida ────────────────────────────────────────────────────────
jogo = {}


def novo_jogo():
    """Cria as estruturas em C e coloca o jogador na Sala Principal."""
    jogo.clear()
    jogo.update(
        inventario=lib.lista_criar(CAPACIDADE),
        historico=lib.pilha_criar(),
        caixas=lib.pilha_criar(),
        degraus=lib.fila_criar(),
        local=SALA,
        chao={SALA: [BOLO, EUFORIA], BACKSTAGE: [MELANCOLIA, ADMIRACAO, PARTITURA], ESCADA: []},
        caixas_ok=False,
        escada_ok=False,
        entregues=[],
        combate=None,
        fim=None,
        mensagens=["Você entra no teatro. A música da aranha enche a sala."],
    )


def liberar():
    """Devolve ao sistema toda a memória alocada pelo C."""
    if jogo:
        lib.lista_liberar(jogo["inventario"])
        lib.pilha_liberar(jogo["historico"])
        lib.pilha_liberar(jogo["caixas"])
        lib.fila_liberar(jogo["degraus"])
        jogo.clear()


def dizer(*linhas):
    """Acrescenta linhas à narração mostrada na página."""
    jogo["mensagens"].extend(linhas)


def guardar(item):
    """Insere o item no inventário (lista C). Se estiver cheio, o item fica no chão do local."""
    if lib.lista_inserir(jogo["inventario"], item):
        dizer(f"Você recebeu: {NOMES[item]}.")
    else:
        jogo["chao"][jogo["local"]].append(item)
        dizer(f"Seu inventário está cheio: {NOMES[item]} ficou no chão. "
              "Remova um item e explore o local para pegá-lo.")


# ── Ações do menu ────────────────────────────────────────────────────────────
def explorar():
    """Passa os itens do chão do local para o inventário, até ele encher."""
    chao = jogo["chao"][jogo["local"]]
    if not chao:
        dizer("Você procura com cuidado, mas não encontra mais nada aqui.")
    while chao:
        if lib.lista_cheia(jogo["inventario"]):
            dizer(f"Você encontra: {NOMES[chao[0]]}, mas seu inventário está cheio "
                  f"({CAPACIDADE}/{CAPACIDADE}). Remova um item antes.")
            return
        item = chao.pop(0)
        lib.lista_inserir(jogo["inventario"], item)
        registrar(PEGAR, item)
        dizer(DESCOBERTAS[item])


def ir_para(destino):
    """Registra o local de origem no histórico e leva o jogador ao destino."""
    if destino not in LOCAIS or destino == jogo["local"]:
        return
    registrar(MOVER, jogo["local"])
    jogo["local"] = destino


# ── Histórico de decisões (Pilha) ────────────────────────────────────────────
def registrar(acao, valor):
    """Empilha uma decisão (push) codificada como um único int."""
    lib.pilha_push(jogo["historico"], acao * 10 + valor)


def descrever(codigo):
    """Texto de uma decisão guardada na pilha."""
    acao, valor = divmod(codigo, 10)
    if acao == MOVER:
        return f"Saiu de {LOCAIS[valor]}"
    if acao == PEGAR:
        return f"Pegou {NOMES[valor]}"
    return f"Deixou {NOMES[valor]} no chão"


def voltar_no_tempo():
    """Desempilha a última decisão (pop) e restaura o estado anterior a ela."""
    codigo = ctypes.c_int()
    if not lib.pilha_pop(jogo["historico"], ctypes.byref(codigo)):
        dizer("Não há decisões para desfazer.")
        return
    acao, valor = divmod(codigo.value, 10)
    inventario, chao = jogo["inventario"], jogo["chao"][jogo["local"]]
    dizer(f"O tempo volta. Desfeito: {descrever(codigo.value)}.")

    if acao == MOVER:
        jogo["local"] = valor
    elif acao == PEGAR:
        pos = lib.lista_contem(inventario, valor)
        if pos:
            lib.lista_remover(inventario, pos, None)
            chao.append(valor)
            dizer(f"{NOMES[valor]} volta para onde estava.")
        else:
            dizer(f"{NOMES[valor]} já não está com você: isso não pode mais ser desfeito.")
    elif valor in chao:                     # DEIXAR: o item volta do chão para o inventário
        if lib.lista_inserir(inventario, valor):
            chao.remove(valor)
            dizer(f"{NOMES[valor]} volta para o seu inventário.")
        else:
            dizer(f"Seu inventário está cheio: {NOMES[valor]} continua no chão.")


def remover(pos):
    """Remove o item do slot pos (lista C) e decide para onde ele vai."""
    if lib.lista_vazia(jogo["inventario"]):
        dizer("Seu inventário está vazio.")
        return
    item = ctypes.c_int()
    if not lib.lista_remover(jogo["inventario"], pos, ctypes.byref(item)):
        dizer(f"Não há item no slot {pos}.")
        return
    item, local = item.value, jogo["local"]

    if item in SENTIMENTOS and local == ESCADA and not jogo["escada_ok"]:
        deixar_no_degrau(item)
    elif item in RECOMPENSAS and local == SALA and ritual_ativo():
        entregar(item)
    else:
        jogo["chao"][local].append(item)
        registrar(DEIXAR, item)
        dizer(f"Você deixa {NOMES[item]} no chão.")


# ── Enigma 1: caixas (Pilha) ─────────────────────────────────────────────────
def caixas_empilhadas():
    """Números das caixas na pilha, do topo para a base."""
    return ler_estrutura(lib.pilha_obter, lib.pilha_tamanho, jogo["caixas"])


def empilhar_caixa(numero):
    """Empilha uma caixa (push) e confere o topo com a caixa esperada naquela altura."""
    if jogo["local"] != BACKSTAGE or jogo["caixas_ok"] or numero not in CAIXAS or numero in caixas_empilhadas():
        return
    lib.pilha_push(jogo["caixas"], numero)

    topo = ctypes.c_int()
    lib.pilha_topo(jogo["caixas"], ctypes.byref(topo))
    altura = lib.pilha_tamanho(jogo["caixas"])
    if topo.value == ORDEM_CAIXAS[altura - 1]:
        dizer(f"Você põe a caixa {topo.value} em cima das outras. Ela se encaixa com um estalo suave.")
    else:
        dizer(f"Você põe a caixa {topo.value} em cima das outras. Ela range e balança: não parece ser o lugar dela.")

    if caixas_empilhadas() == list(reversed(ORDEM_CAIXAS)):
        jogo["caixas_ok"] = True
        dizer("Clique. As três tampas se abrem ao mesmo tempo.",
              "Dentro da caixa do meio há um Pingente de Coração Quebrado.")
        guardar(PINGENTE)
        avisar_ritual()


def retirar_caixa():
    """Tira a caixa do topo da pilha (pop) e a devolve à bancada."""
    caixa = ctypes.c_int()
    if jogo["local"] == BACKSTAGE and lib.pilha_pop(jogo["caixas"], ctypes.byref(caixa)):
        dizer(f"Você tira a caixa {caixa.value} de cima e a devolve à bancada.")


# ── Enigma 2: degraus da escada (Fila) ───────────────────────────────────────
def deixar_no_degrau(sentimento):
    """Coloca o sentimento no próximo degrau livre (enfileirar)."""
    lib.fila_enfileirar(jogo["degraus"], sentimento)
    ocupados = lib.fila_tamanho(jogo["degraus"])
    dizer(f"Você deixa {NOMES[sentimento]} no degrau {ocupados}.")
    if ocupados == len(ORDEM_ESCADA):
        conferir_escada()


def conferir_escada():
    """A escada lê os degraus na ordem em que foram ocupados (desenfileirar)."""
    lidos = []
    sentimento = ctypes.c_int()
    while not lib.fila_vazia(jogo["degraus"]):
        lib.fila_desenfileirar(jogo["degraus"], ctypes.byref(sentimento))
        lidos.append(sentimento.value)

    if tuple(lidos) == ORDEM_ESCADA:
        jogo["escada_ok"] = True
        dizer("Os três degraus se iluminam, um de cada vez, na ordem em que você os ocupou.",
              "Os sentimentos se desfazem em luz. No último degrau, surge uma Carta.")
        guardar(CARTA)
        avisar_ritual()
    else:
        dizer("Os degraus se iluminam um a um... e se apagam. A ordem não está certa.",
              "Os sentimentos voltam para você.")
        for item in lidos:
            guardar(item)


# ── Ritual e combate ─────────────────────────────────────────────────────────
def ritual_ativo():
    """O ritual começa quando os dois enigmas estão resolvidos."""
    return jogo["caixas_ok"] and jogo["escada_ok"] and len(jogo["entregues"]) < len(RECOMPENSAS)


def avisar_ritual():
    if ritual_ativo():
        dizer("Ao longe, o piano para por um instante... e recomeça, mais alto e mais furioso.",
              "Algo espera por você na Sala Principal.")


def entregar(item):
    """Cada recompensa descartada na Sala aumenta a raiva da aranha. A terceira inicia o combate."""
    jogo["entregues"].append(item)
    dizer(REACOES[item], ESCALADA[len(jogo["entregues"]) - 1])
    if len(jogo["entregues"]) == len(RECOMPENSAS):
        dizer("O piano silencia. Toda a raiva acumulada se transforma em ataque.",
              "A aranha salta do palco na sua direção!")
        jogo["combate"] = {"voce": VIDA_JOGADOR, "aranha": VIDA_ARANHA}


def atacar():
    """Um turno de combate: você ataca e, se a aranha sobreviver, ela revida."""
    combate = jogo["combate"]
    dano = random.randint(6, 12)
    combate["aranha"] = max(0, combate["aranha"] - dano)
    dizer(f"Você ataca a aranha: -{dano} de vida.")
    if combate["aranha"] == 0:
        jogo["fim"] = "Vitória"
        dizer("A aranha cambaleia. O último acorde se desfaz no ar.",
              "Sem raiva, ela se encolhe e some na escuridão sob as cadeiras.",
              "No centro do palco, onde estava o piano, agora há um baú com uma coroa.",
              "Você encontrou amor, saudade e coragem.")
        return

    dano = random.randint(3, 8)
    combate["voce"] = max(0, combate["voce"] - dano)
    dizer(f"A aranha ataca com as pernas: -{dano} de vida.")
    if combate["voce"] == 0:
        jogo["fim"] = "Derrota"
        dizer("Sua visão escurece ao som de um último acorde desafinado.",
              "A aranha volta ao piano e continua a tocar, e a chorar.")


def descricao_local():
    """Parágrafos do local atual, com os detalhes que mudam conforme o progresso."""
    local = jogo["local"]
    texto = [DESCRICOES[local]]
    if local == SALA and ritual_ativo():
        texto.append("A aranha percebeu você. Ela toca com mais raiva agora.\n"
                     'Uma voz ecoa pela sala: "Descarte suas recompensas."')
        for item in RECOMPENSAS:
            if item not in jogo["entregues"]:
                com_voce = lib.lista_contem(jogo["inventario"], item)
                texto.append(f"{NOMES[item]}: {'está com você' if com_voce else 'não está com você'}.")
    elif local == BACKSTAGE and jogo["caixas_ok"]:
        texto.append("As caixas estão abertas e vazias.")
    elif local == BACKSTAGE:
        bancada = [str(c) for c in CAIXAS if c not in caixas_empilhadas()]
        empilhadas = [str(c) for c in caixas_empilhadas()]
        if bancada:
            texto.append("Sobre a bancada: " + ", ".join(bancada) + ".")
        if empilhadas:
            texto.append("Empilhadas, de cima para baixo: " + ", ".join(empilhadas) + ".")
    elif local == ESCADA and jogo["escada_ok"]:
        texto.append("Os degraus brilham em silêncio.")
    elif local == ESCADA:
        ocupados = ler_estrutura(lib.fila_obter, lib.fila_tamanho, jogo["degraus"])
        if ocupados:
            texto.append("Nos degraus, do primeiro ao último: " + ", ".join(NOMES[i] for i in ocupados) + ".")
    return texto


# ── Web ──────────────────────────────────────────────────────────────────────
app = Flask(__name__)


@app.get("/")
def pagina():
    """Tela do jogo. ?tela=inventario e ?tela=historico abrem as telas de consulta."""
    local = jogo["local"]
    return render_template(
        "index.html",
        jogo=jogo,
        tela=request.args.get("tela", "jogo"),
        nome_local=LOCAIS[local],
        descricao=descricao_local(),
        destinos=[(numero, nome) for numero, nome in LOCAIS.items() if numero != local],
        caixas=caixas_empilhadas() if local == BACKSTAGE and not jogo["caixas_ok"] else None,
        bancada=[c for c in CAIXAS if c not in caixas_empilhadas()],
        inventario=[NOMES[i] for i in ler_estrutura(lib.lista_obter, lib.lista_tamanho, jogo["inventario"])],
        capacidade=CAPACIDADE,
        historico=[descrever(c) for c in ler_estrutura(lib.pilha_obter, lib.pilha_tamanho, jogo["historico"])],
        na_escada=local == ESCADA and not jogo["escada_ok"],
        no_ritual=local == SALA and ritual_ativo(),
        vida_max={"voce": VIDA_JOGADOR, "aranha": VIDA_ARANHA},
    )


@app.post("/acao")
def acao():
    nome = request.form.get("acao", "")
    valor = request.form.get("valor", "")
    valor = int(valor) if valor.isdigit() else 0

    if nome == "reiniciar":
        liberar()
        novo_jogo()
        return redirect("/")

    jogo["mensagens"] = []
    if jogo["fim"]:
        pass                                # fim de jogo: só "Jogar de novo"
    elif jogo["combate"]:
        if nome == "atacar":
            atacar()
    elif nome == "explorar":
        explorar()
    elif nome == "ir":
        ir_para(valor)
    elif nome == "voltar":
        voltar_no_tempo()
    elif nome == "remover":
        remover(valor)
    elif nome == "empilhar":
        empilhar_caixa(valor)
    elif nome == "retirar":
        retirar_caixa()
    return redirect("/")


novo_jogo()
atexit.register(liberar)

if __name__ == "__main__":
    app.run(debug=False)
