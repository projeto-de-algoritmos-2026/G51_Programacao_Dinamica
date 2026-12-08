"""
Projeto de Programação Dinâmica - Projeto de Algoritmos (UnB)

Uso:
    python main.py              menu interativo
    python main.py --step       pausa entre as fases (bom para apresentar)
    python main.py --demo       executa todos os exemplos sem interação
    python main.py --no-color   desativa as cores ANSI
"""

import sys

from src import printer
from src.coin_change import demonstrate as demo_coin_change
from src.edit_distance import demonstrate as demo_edit_distance

COIN_EXAMPLES = [
    ("LeetCode - Exemplo 1", [1, 2, 5], 11),
    ("LeetCode - Exemplo 2 (impossível)", [2], 3),
    ("LeetCode - Exemplo 3 (valor zero)", [1], 0),
    ("Contraexemplo do guloso", [1, 3, 4], 6),
    ("Caso grande do LeetCode", [186, 419, 83, 408], 6249),
]

EDIT_EXAMPLES = [
    ("LeetCode - Exemplo 1", "horse", "ros"),
    ("LeetCode - Exemplo 2", "intention", "execution"),
    ("Palavra vazia", "", "abc"),
    ("Palavras do dia a dia", "sunday", "saturday"),
]


# ---------------------------------------------------------------------------
# Entrada do usuário
# ---------------------------------------------------------------------------

def ask(prompt):
    try:
        return input(prompt)
    except EOFError:
        print()
        sys.exit(0)


def wait_enter():
    ask(printer.color("\n  Pressione ENTER para voltar ao menu...", "dim"))


def read_coins():
    while True:
        raw = ask("  Moedas separadas por espaço (ex: 1 2 5): ").replace(",", " ")
        try:
            coins = [int(x) for x in raw.split()]
        except ValueError:
            printer.warning("  Digite apenas números inteiros.")
            continue
        if not coins or any(c <= 0 for c in coins):
            printer.warning("  Informe ao menos uma moeda, todas positivas.")
            continue
        return coins


def read_amount():
    while True:
        raw = ask("  Valor alvo (ex: 11): ").strip()
        if raw.isdigit():
            return int(raw)
        printer.warning("  Digite um inteiro maior ou igual a zero.")


def read_word(prompt):
    while True:
        word = ask(prompt).strip()
        if word.isalpha() or word == "":
            return word.lower()
        printer.warning("  Use apenas letras (ou deixe vazio para a palavra vazia).")


# ---------------------------------------------------------------------------
# Menus
# ---------------------------------------------------------------------------

def main_menu():
    printer.banner("DYNAMIC PROGRAMMING PROJECT",
                   "Projeto de Algoritmos - Universidade de Brasília")
    print()
    print("  1 - Coin Change (LeetCode 322 - Medium)")
    print()
    print("  2 - Edit Distance (LeetCode 72 - Hard)")
    print()
    print("  0 - Sair")
    print()
    return ask("  Escolha uma opção: ").strip()


def example_menu(title, examples, describe):
    printer.banner(title, "Escolha um exemplo")
    print()
    for idx, example in enumerate(examples, start=1):
        print(f"  {idx} - {example[0]:<34} {describe(example)}")
    print()
    print("  P - Entrada personalizada")
    print("  0 - Voltar")
    print()
    choice = ask("  Escolha uma opção: ").strip().upper()
    if choice == "0":
        return None
    if choice == "P":
        return "custom"
    if choice.isdigit() and 1 <= int(choice) <= len(examples):
        return examples[int(choice) - 1]
    printer.warning("  Opção inválida.")
    return None


def run_coin_change():
    choice = example_menu("COIN CHANGE", COIN_EXAMPLES,
                          lambda e: f"moedas={e[1]}, valor={e[2]}")
    if choice is None:
        return
    if choice == "custom":
        coins, amount = read_coins(), read_amount()
    else:
        _, coins, amount = choice
    demo_coin_change(coins, amount)
    wait_enter()


def run_edit_distance():
    choice = example_menu("EDIT DISTANCE", EDIT_EXAMPLES,
                          lambda e: f"'{e[1]}' -> '{e[2]}'")
    if choice is None:
        return
    if choice == "custom":
        word1 = read_word("  Palavra de origem: ")
        word2 = read_word("  Palavra de destino: ")
    else:
        _, word1, word2 = choice
    demo_edit_distance(word1, word2)
    wait_enter()


def run_all_examples():
    for _, coins, amount in COIN_EXAMPLES:
        demo_coin_change(coins, amount)
    for _, word1, word2 in EDIT_EXAMPLES:
        demo_edit_distance(word1, word2)


def prepare_terminal():
    """Garante UTF-8 (para ∞ e ∅) e cores ANSI também no Windows."""
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    if sys.platform == "win32":
        import os
        os.system("")  # ativa o processamento de sequências ANSI no console


def main(argv):
    prepare_terminal()
    if "--no-color" in argv:
        printer.set_color(False)
    if "--step" in argv:
        printer.set_step_mode(True)
    if "--demo" in argv:
        run_all_examples()
        return

    actions = {"1": run_coin_change, "2": run_edit_distance}
    while True:
        option = main_menu()
        if option == "0":
            print("\n  Até a próxima!\n")
            return
        action = actions.get(option)
        if action:
            action()
        else:
            printer.warning("  Opção inválida, tente novamente.")


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except KeyboardInterrupt:
        print("\n\n  Execução interrompida.\n")
