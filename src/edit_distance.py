"""
LeetCode 72 - Edit Distance (Hard)

Problema
--------
Dadas duas palavras ``word1`` e ``word2``, retornar o menor número de
operações para transformar ``word1`` em ``word2``. As operações permitidas
são: inserir um caractere, remover um caractere e substituir um caractere.

Ideia de Programação Dinâmica
-----------------------------
    dp[i][j] = distância entre os i primeiros caracteres de word1
               e os j primeiros caracteres de word2

    dp[i][0] = i          (remover todos os i caracteres)
    dp[0][j] = j          (inserir todos os j caracteres)

    se word1[i-1] == word2[j-1]:
        dp[i][j] = dp[i-1][j-1]                       (manter)
    senão:
        dp[i][j] = 1 + min( dp[i-1][j-1],             (substituir)
                            dp[i-1][j],               (remover)
                            dp[i][j-1] )              (inserir)

Depois de preenchida a matriz, caminhamos de dp[n][m] de volta até dp[0][0]
para descobrir QUAIS operações formam a solução ótima.

Complexidade: O(n * m) de tempo e O(n * m) de espaço (a matriz completa é
mantida para permitir a reconstrução das operações).
"""

from src import printer

KEEP = "manter"
SUBSTITUTE = "substituir"
DELETE = "remover"
INSERT = "inserir"

SYMBOL = {KEEP: "=", SUBSTITUTE: "S", DELETE: "R", INSERT: "I"}

# Acima deste número de células, a demonstração não detalha célula a célula.
VERBOSE_LIMIT = 80


# ---------------------------------------------------------------------------
# Algoritmo
# ---------------------------------------------------------------------------

def build_table(word1, word2):
    """Constrói a matriz DP completa, de tamanho (n + 1) x (m + 1)."""
    n, m = len(word1), len(word2)
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        dp[i][0] = i
    for j in range(m + 1):
        dp[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            if word1[i - 1] == word2[j - 1]:
                dp[i][j] = dp[i - 1][j - 1]
            else:
                dp[i][j] = 1 + min(dp[i - 1][j - 1], dp[i - 1][j], dp[i][j - 1])
    return dp


def min_distance(word1, word2):
    """Solução direta (a mesma assinatura do LeetCode)."""
    return build_table(word1, word2)[len(word1)][len(word2)]


def reconstruct_operations(word1, word2, dp=None):
    """Caminha de dp[n][m] até dp[0][0] e devolve as operações em ordem.

    Cada operação é uma tupla (tipo, i, j, char_word1, char_word2), em que
    i e j são as coordenadas da célula de destino daquela operação.
    """
    if dp is None:
        dp = build_table(word1, word2)
    i, j = len(word1), len(word2)
    ops = []
    while i > 0 or j > 0:
        if i > 0 and j > 0 and word1[i - 1] == word2[j - 1] \
                and dp[i][j] == dp[i - 1][j - 1]:
            ops.append((KEEP, i, j, word1[i - 1], word2[j - 1]))
            i, j = i - 1, j - 1
        elif i > 0 and j > 0 and dp[i][j] == dp[i - 1][j - 1] + 1:
            ops.append((SUBSTITUTE, i, j, word1[i - 1], word2[j - 1]))
            i, j = i - 1, j - 1
        elif i > 0 and dp[i][j] == dp[i - 1][j] + 1:
            ops.append((DELETE, i, j, word1[i - 1], None))
            i -= 1
        else:
            ops.append((INSERT, i, j, None, word2[j - 1]))
            j -= 1
    ops.reverse()
    return ops


def path_cells(ops):
    """Conjunto de células (i, j) percorridas pela reconstrução."""
    return {(0, 0)} | {(i, j) for _, i, j, _, _ in ops}


def apply_operations(word1, ops):
    """Aplica as operações sobre word1, devolvendo cada estado intermediário.

    Retorna uma lista de (descrição, palavra_resultante) apenas para as
    operações que modificam a palavra (``manter`` não altera nada).
    """
    current = list(word1)
    k = 0
    history = []
    for kind, _, _, a, b in ops:
        if kind == KEEP:
            k += 1
        elif kind == SUBSTITUTE:
            current[k] = b
            k += 1
            history.append((f"substituir '{a}' por '{b}'", "".join(current)))
        elif kind == DELETE:
            del current[k]
            history.append((f"remover '{a}'", "".join(current)))
        else:
            current.insert(k, b)
            k += 1
            history.append((f"inserir '{b}'", "".join(current)))
    return history


def naive_call_count(word1, word2):
    """Número exato de chamadas da recursão sem memorização.

    calls(i, j) = 1                                   se i == 0 ou j == 0
                = 1 + calls(i-1, j-1)                 se os caracteres são iguais
                = 1 + calls(i-1, j-1) + calls(i-1, j) + calls(i, j-1)  caso contrário
    """
    n, m = len(word1), len(word2)
    calls = [[1] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            if word1[i - 1] == word2[j - 1]:
                calls[i][j] = 1 + calls[i - 1][j - 1]
            else:
                calls[i][j] = (1 + calls[i - 1][j - 1]
                               + calls[i - 1][j] + calls[i][j - 1])
    return calls[n][m]


# ---------------------------------------------------------------------------
# Demonstração didática
# ---------------------------------------------------------------------------

def _labels(word):
    return ["∅"] + list(word)


def _explain_cell(word1, word2, dp, i, j):
    a, b = word1[i - 1], word2[j - 1]
    head = f"    dp[{i}][{j}]  '{a}' x '{b}':"
    if a == b:
        return (head + printer.color(" iguais", "green")
                + f" -> copia a diagonal dp[{i-1}][{j-1}] = {dp[i][j]}")
    sub, rem, ins = dp[i - 1][j - 1], dp[i - 1][j], dp[i][j - 1]
    return (head + printer.color(" diferentes", "red")
            + f" -> 1 + min(S={sub}, R={rem}, I={ins}) = {dp[i][j]}")


def demonstrate(word1, word2):
    """Executa o algoritmo explicando cada etapa no terminal."""
    printer.banner("EDIT DISTANCE", "LeetCode 72 - Hard - Programação Dinâmica")

    n, m = len(word1), len(word2)
    dp = build_table(word1, word2)
    rows, cols = _labels(word1), _labels(word2)
    verbose = n * m <= VERBOSE_LIMIT

    printer.info()
    printer.info(f"  Palavra de origem (word1): '{word1}'  ({n} caracteres)")
    printer.info(f"  Palavra de destino (word2): '{word2}'  ({m} caracteres)")

    # 1. Modelagem -------------------------------------------------------
    printer.section("1. Modelagem do subproblema")
    printer.info("  dp[i][j] = operações para transformar os i primeiros")
    printer.info("             caracteres de word1 nos j primeiros de word2")
    printer.info()
    printer.highlight("  Se os caracteres são iguais:  dp[i][j] = dp[i-1][j-1]")
    printer.highlight("  Senão:  dp[i][j] = 1 + min( dp[i-1][j-1]  (S) substituir")
    printer.highlight("                              dp[i-1][j]    (R) remover")
    printer.highlight("                              dp[i][j-1] )  (I) inserir")
    printer.info()
    printer.note("Cada célula depende só da diagonal, de cima e da esquerda.")
    printer.pause()

    # 2. Casos base ------------------------------------------------------
    printer.section("2. Casos base (primeira linha e primeira coluna)")
    base = [[None] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        base[i][0] = i
    for j in range(m + 1):
        base[0][j] = j
    printer.render_matrix(base, rows, cols)
    printer.info()
    printer.note("Linha ∅: a partir da palavra vazia, só podemos inserir.")
    printer.note("Coluna ∅: para chegar à palavra vazia, só podemos remover.")
    printer.pause()

    # 3. Preenchimento ---------------------------------------------------
    printer.section("3. Preenchendo a matriz linha por linha")
    if n == 0 or m == 0:
        printer.note("Uma das palavras é vazia: os casos base já são a resposta.")
    elif verbose:
        partial = [row[:] for row in base]
        for i in range(1, n + 1):
            printer.info(printer.color(
                f"  Linha {i}: prefixo '{word1[:i]}'", "bold"))
            for j in range(1, m + 1):
                partial[i][j] = dp[i][j]
                printer.info(_explain_cell(word1, word2, dp, i, j))
            printer.info()
            printer.render_matrix(partial, rows, cols, current=(i, m))
            printer.info()
        printer.pause()
    else:
        printer.note(f"Entrada com mais de {VERBOSE_LIMIT} células: exibindo "
                     "apenas a matriz final.")
        printer.info()
        printer.render_matrix(dp, rows, cols, current=(n, m))
        printer.pause()

    # 4. Reconstrução ----------------------------------------------------
    printer.section("4. Reconstrução do caminho ótimo")
    ops = reconstruct_operations(word1, word2, dp)
    printer.render_matrix(dp, rows, cols, path=path_cells(ops))
    printer.info()
    printer.note("As células entre parênteses formam o caminho de dp[0][0] "
                 f"até dp[{n}][{m}].")
    printer.info()

    if ops:
        top = "  word1:    " + " ".join(a if a else "-" for _, _, _, a, _ in ops)
        bottom = "  word2:    " + " ".join(b if b else "-" for _, _, _, _, b in ops)
        marks = "  operação: " + " ".join(SYMBOL[k] for k, _, _, _, _ in ops)
        printer.info(top)
        printer.info(bottom)
        printer.info(printer.color(marks, "yellow", "bold"))
        printer.info()
        printer.note("Legenda: = manter | S substituir | R remover | I inserir")
        printer.info()

    history = apply_operations(word1, ops)
    printer.info(f"  Transformação passo a passo:")
    printer.info(f"    0. '{word1}'")
    for step, (desc, word) in enumerate(history, start=1):
        printer.info(f"    {step}. '{word}'".ljust(24)
                     + printer.color(f"({desc})", "dim"))
    printer.info()
    printer.success(f"  Resposta: {dp[n][m]} operação(ões)")
    printer.pause()

    # 5. Comparação ------------------------------------------------------
    printer.section("5. Por que Programação Dinâmica?")
    calls = naive_call_count(word1, word2)
    printer.info(f"  Recursão sem memorização: {calls:,} chamadas".replace(",", "."))
    printer.info(f"  Programação Dinâmica:    {(n + 1) * (m + 1)} células, "
                 "cada uma calculada uma única vez")
    printer.info()
    printer.info(f"  Complexidade: tempo O(n x m) = O({n} x {m}) | espaço O(n x m)")
    printer.info()
    return dp[n][m]
