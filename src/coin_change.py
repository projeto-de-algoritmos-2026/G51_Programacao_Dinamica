"""
LeetCode 322 - Coin Change (Medium)

Problema
--------
Dado um conjunto de moedas ``coins`` (com quantidade ilimitada de cada uma)
e um valor ``amount``, retornar o menor número de moedas cuja soma é
exatamente ``amount``. Se for impossível, retornar -1.

Ideia de Programação Dinâmica
-----------------------------
    dp[v] = menor número de moedas que formam o valor v

    dp[0] = 0
    dp[v] = min( dp[v - c] + 1 )   para toda moeda c <= v

A tabela é preenchida de baixo para cima (bottom-up): quando calculamos
dp[v], todos os valores menores já estão prontos. Guardamos também qual
moeda gerou o melhor resultado em cada posição, o que permite reconstruir
quais moedas foram usadas, e não apenas quantas.

Complexidade: O(amount * n) de tempo e O(amount) de espaço, onde n é o
número de tipos de moeda.
"""

from src import printer

INF = float("inf")

# Acima destes limites a demonstração mostra apenas o resumo, para que a
# saída continue legível no terminal.
VERBOSE_LIMIT = 30
VECTOR_CHUNK = 12


# ---------------------------------------------------------------------------
# Algoritmo
# ---------------------------------------------------------------------------

def _validate(coins, amount):
    if amount < 0:
        raise ValueError("O valor alvo não pode ser negativo.")
    if any(c <= 0 for c in coins):
        raise ValueError("Todas as moedas devem ser inteiros positivos.")


def coin_change(coins, amount):
    """Solução direta (a mesma assinatura do LeetCode). Retorna -1 se impossível."""
    _validate(coins, amount)
    dp = [0] + [INF] * amount
    for v in range(1, amount + 1):
        for c in coins:
            if c <= v and dp[v - c] + 1 < dp[v]:
                dp[v] = dp[v - c] + 1
    return -1 if dp[amount] == INF else dp[amount]


def solve_with_trace(coins, amount):
    """Resolve o problema guardando cada decisão para fins de visualização.

    Retorna um dicionário com:
        dp        -> vetor final
        last_coin -> moeda escolhida em cada posição (None se inalcançável)
        steps     -> para cada valor v >= 1, a lista de candidatos avaliados
                     no formato (moeda, dp[v - moeda] ou None se não cabe)
        answer    -> resposta no formato do LeetCode
    """
    _validate(coins, amount)
    ordered = sorted(set(coins))
    dp = [0] + [INF] * amount
    last_coin = [None] * (amount + 1)
    steps = [[]]

    for v in range(1, amount + 1):
        candidates = []
        for c in ordered:
            if c > v:
                candidates.append((c, None))
                continue
            candidates.append((c, dp[v - c]))
            # "<=" faz o empate favorecer a maior moeda (exibição mais natural)
            if dp[v - c] != INF and dp[v - c] + 1 <= dp[v]:
                dp[v] = dp[v - c] + 1
                last_coin[v] = c
        steps.append(candidates)

    answer = -1 if dp[amount] == INF else dp[amount]
    return {"dp": dp, "last_coin": last_coin, "steps": steps,
            "answer": answer, "coins": ordered}


def reconstruct(last_coin, amount):
    """Segue as escolhas salvas de ``amount`` até 0.

    Retorna a lista de moedas usadas, ou None se o valor é inalcançável.
    """
    if amount == 0:
        return []
    if last_coin[amount] is None:
        return None
    used = []
    v = amount
    while v > 0:
        used.append(last_coin[v])
        v -= last_coin[v]
    return used


def greedy(coins, amount):
    """Estratégia gulosa: sempre pega a maior moeda que cabe.

    Serve como contraexemplo: nem sempre encontra a solução ótima (e às
    vezes nem encontra solução). Retorna a lista de moedas ou None.
    """
    used = []
    remaining = amount
    for c in sorted(set(coins), reverse=True):
        while c <= remaining:
            used.append(c)
            remaining -= c
    return used if remaining == 0 else None


def naive_call_count(coins, amount):
    """Número exato de chamadas que a recursão sem memorização faria.

    A recursão ingênua f(v) chama f(v - c) para cada moeda c <= v, então:
        calls(0) = 1
        calls(v) = 1 + soma de calls(v - c)
    Curiosamente, calculamos esse número com... programação dinâmica.
    """
    ordered = sorted(set(coins))
    calls = [1] * (amount + 1)
    for v in range(1, amount + 1):
        calls[v] = 1 + sum(calls[v - c] for c in ordered if c <= v)
    return calls[amount]


# ---------------------------------------------------------------------------
# Demonstração didática
# ---------------------------------------------------------------------------

def _format_sum(used):
    """5 + 5 + 1 para poucas moedas; 5x419 + 8x408 para muitas."""
    if len(used) <= 6:
        return " + ".join(str(c) for c in used)
    counts = {}
    for c in used:
        counts[c] = counts.get(c, 0) + 1
    return " + ".join(f"{k}x{c}" for c, k in sorted(counts.items(), reverse=True))


def _print_vector(values, current=None, path=()):
    """Imprime o vetor em blocos para caber na largura do terminal."""
    for start in range(0, len(values), VECTOR_CHUNK):
        chunk = values[start:start + VECTOR_CHUNK]
        printer.render_vector(chunk, current=current, path=path, start=start)
        if start + VECTOR_CHUNK < len(values):
            print()


def demonstrate(coins, amount):
    """Executa o algoritmo explicando cada etapa no terminal."""
    printer.banner("COIN CHANGE", "LeetCode 322 - Medium - Programação Dinâmica")

    trace = solve_with_trace(coins, amount)
    dp = trace["dp"]
    last_coin = trace["last_coin"]
    ordered = trace["coins"]
    verbose = amount <= VERBOSE_LIMIT

    printer.info()
    printer.info(f"  Moedas disponíveis: {ordered}")
    printer.info(f"  Valor alvo:         {amount}")

    # 1. Modelagem -------------------------------------------------------
    printer.section("1. Modelagem do subproblema")
    printer.info("  dp[v] = menor número de moedas que somam exatamente v")
    printer.info()
    printer.highlight("  dp[0] = 0")
    printer.highlight("  dp[v] = min( dp[v - c] + 1 )  para cada moeda c <= v")
    printer.info()
    printer.note("Para formar v, a última moeda usada foi alguma moeda c.")
    printer.note("O que sobra (v - c) já foi resolvido de forma ótima antes.")
    printer.pause()

    # 2. Caso base -------------------------------------------------------
    printer.section("2. Caso base")
    initial = [0] + [None] * amount
    _print_vector(initial if verbose else initial[:VECTOR_CHUNK], current=0)
    printer.info()
    printer.note("Valor 0 não precisa de moedas. O resto ainda é desconhecido (·).")
    printer.pause()

    # 3. Preenchimento ---------------------------------------------------
    printer.section("3. Preenchendo a tabela de baixo para cima")
    if verbose:
        for v in range(1, amount + 1):
            printer.info(printer.color(f"  Valor {v}:", "bold"))
            for c, prev in trace["steps"][v]:
                if prev is None:
                    printer.info(printer.color(
                        f"    moeda {c:>3} -> não cabe ({c} > {v})", "dim"))
                elif prev == INF:
                    printer.info(f"    moeda {c:>3} -> dp[{v - c}] + 1 = ∞"
                                 f"   ({v - c} é inalcançável)")
                else:
                    mark = "  <- melhor" if last_coin[v] == c else ""
                    printer.info(f"    moeda {c:>3} -> dp[{v - c}] + 1 = "
                                 f"{prev} + 1 = {prev + 1}"
                                 + printer.color(mark, "green"))
            if dp[v] == INF:
                printer.warning(f"    => dp[{v}] = ∞ (nenhuma combinação forma {v})")
            else:
                printer.success(f"    => dp[{v}] = {dp[v]}  "
                                f"(última moeda: {last_coin[v]})")
            partial = dp[:v + 1] + [None] * (amount - v)
            _print_vector(partial, current=v)
            printer.info()
        printer.pause()
    else:
        printer.note(f"Valor alvo maior que {VERBOSE_LIMIT}: exibindo apenas as "
                     f"últimas {VECTOR_CHUNK} posições da tabela final.")
        printer.info()
        tail_start = max(0, amount + 1 - VECTOR_CHUNK)
        printer.render_vector(dp[tail_start:], current=amount, start=tail_start)
        printer.pause()

    # 4. Reconstrução ----------------------------------------------------
    printer.section("4. Reconstrução da solução")
    used = reconstruct(last_coin, amount)
    if used is None:
        printer.warning(f"  dp[{amount}] = ∞  ->  não existe combinação. Resposta: -1")
    else:
        path = [amount]
        v = amount
        while v > 0:
            c = last_coin[v]
            printer.info(f"  Em {v:>4}, a melhor última moeda foi {c:>3}  "
                         f"->  restam {v - c}")
            v -= c
            path.append(v)
        printer.info()
        if verbose:
            _print_vector(dp, path=set(path))
            printer.info()
        if amount == 0:
            printer.success("  Resposta: 0 moedas (o valor alvo já é zero)")
        else:
            printer.success(f"  Resposta: {len(used)} moeda(s)   "
                            f"{amount} = {_format_sum(used)}")
    printer.pause()

    # 5. Comparação ------------------------------------------------------
    printer.section("5. Por que Programação Dinâmica?")
    calls = naive_call_count(ordered, amount)
    subproblems = amount + 1
    printer.info(f"  Recursão sem memorização: {calls:,} chamadas".replace(",", "."))
    printer.info(f"  Programação Dinâmica:    {subproblems} subproblemas, "
                 f"{amount * len(ordered)} transições")
    printer.info()

    greedy_used = greedy(ordered, amount)
    if used is None:
        printer.note("Nenhuma estratégia encontra solução, mas só a DP *prova* que")
        printer.note("ela não existe: todos os subproblemas foram examinados.")
    elif greedy_used is None:
        printer.warning("  Estratégia gulosa: falha! Pegando sempre a maior moeda, "
                        "não chega ao valor.")
    elif len(greedy_used) > len(used):
        printer.warning(f"  Estratégia gulosa: {len(greedy_used)} moedas "
                        f"({_format_sum(greedy_used)})  ->  NÃO é ótima!")
        printer.info(f"  Programação Dinâmica: {len(used)} moedas "
                     f"({_format_sum(used)})")
    else:
        printer.note("Aqui o guloso coincidiu com a DP, mas isso não é garantido.")
        printer.note("Teste moedas [1, 3, 4] e valor 6: guloso usa 3, a DP usa 2.")
    printer.info()
    printer.info(f"  Complexidade: tempo O(amount x n) = O({amount} x {len(ordered)})"
                 f" | espaço O(amount)")
    printer.info()
    return trace["answer"]
