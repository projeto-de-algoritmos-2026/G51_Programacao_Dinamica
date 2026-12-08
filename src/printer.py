"""
Utilitários de saída no terminal.

Todo o projeto usa apenas a biblioteca padrão. Este módulo concentra a
formatação (títulos, seções, tabelas DP e cores ANSI) para que os módulos
de algoritmo fiquem focados na lógica e na explicação.

As cores são opcionais: são desativadas automaticamente quando a saída não
é um terminal, quando a variável de ambiente NO_COLOR está definida ou
quando ``set_color(False)`` é chamado (opção ``--no-color`` do main.py).
Mesmo sem cores, as células destacadas continuam visíveis por marcadores
de texto, então a saída funciona em qualquer terminal e em arquivos.
"""

import os
import sys

WIDTH = 64

_RESET = "\033[0m"
_CODES = {
    "bold": "\033[1m",
    "dim": "\033[2m",
    "red": "\033[31m",
    "green": "\033[32m",
    "yellow": "\033[33m",
    "blue": "\033[34m",
    "magenta": "\033[35m",
    "cyan": "\033[36m",
}

_use_color = sys.stdout.isatty() and "NO_COLOR" not in os.environ
_step_mode = False


# ---------------------------------------------------------------------------
# Configuração
# ---------------------------------------------------------------------------

def set_color(enabled):
    """Liga ou desliga as cores ANSI."""
    global _use_color
    _use_color = bool(enabled)


def set_step_mode(enabled):
    """Liga ou desliga as pausas entre as fases de cada demonstração."""
    global _step_mode
    _step_mode = bool(enabled)


def color(text, *styles):
    """Aplica estilos ANSI ao texto, se as cores estiverem ativas."""
    if not _use_color or not styles:
        return str(text)
    prefix = "".join(_CODES[s] for s in styles)
    return f"{prefix}{text}{_RESET}"


# ---------------------------------------------------------------------------
# Blocos de texto
# ---------------------------------------------------------------------------

def banner(title, subtitle=None):
    """Cabeçalho principal, centralizado entre linhas duplas."""
    print()
    print(color("=" * WIDTH, "cyan"))
    print(color(title.center(WIDTH), "bold"))
    if subtitle:
        print(color(subtitle.center(WIDTH), "dim"))
    print(color("=" * WIDTH, "cyan"))


def section(title):
    """Separador de fase dentro de uma demonstração."""
    print()
    print(color(f"--- {title} " + "-" * max(0, WIDTH - len(title) - 5), "blue"))
    print()


def info(text=""):
    print(text)


def highlight(text):
    print(color(text, "yellow", "bold"))


def success(text):
    print(color(text, "green", "bold"))


def warning(text):
    print(color(text, "red", "bold"))


def note(text):
    """Comentário didático, em tom mais discreto."""
    print(color(f"  > {text}", "dim"))


def pause(message="Pressione ENTER para continuar..."):
    """Pausa apenas no modo passo a passo (útil durante a gravação)."""
    if _step_mode:
        try:
            input(color(f"\n  [{message}]", "dim"))
        except EOFError:
            pass


# ---------------------------------------------------------------------------
# Tabelas de Programação Dinâmica
# ---------------------------------------------------------------------------

def fmt_value(value):
    """Formata um valor da tabela DP (infinito aparece como ∞)."""
    if value is None:
        return "·"
    if value == float("inf"):
        return "∞"
    return str(value)


def _cell(text, width, style=None):
    """Formata uma célula com largura fixa e marcador textual opcional.

    current -> [x]   (célula sendo calculada agora)
    path    -> (x)   (célula que faz parte da solução reconstruída)
    """
    if style == "current":
        raw = f"[{text}]"
    elif style == "path":
        raw = f"({text})"
    else:
        raw = f" {text} "
    raw = raw.rjust(width)
    if style == "current":
        return color(raw, "yellow", "bold")
    if style == "path":
        return color(raw, "green", "bold")
    if style == "pending":
        return color(raw, "dim")
    return raw


def render_vector(values, current=None, path=(), label="dp", index_label="valor",
                  start=0):
    """Desenha um vetor DP como uma tabela de duas linhas.

    ``values`` pode conter ``None`` para posições ainda não calculadas.
    ``start`` é o índice real da primeira posição (para imprimir em blocos).
    """
    cells = [fmt_value(v) for v in values]
    width = max([len(str(start + len(values) - 1))] + [len(c) for c in cells]) + 2
    head_w = max(len(label), len(index_label)) + 1

    idx_line = index_label.ljust(head_w) + "|"
    val_line = label.ljust(head_w) + "|"
    for k, text in enumerate(cells):
        i = start + k
        idx_line += (str(i) + " ").rjust(width) + " "
        if i == current:
            style = "current"
        elif i in path:
            style = "path"
        elif values[k] is None:
            style = "pending"
        else:
            style = None
        val_line += _cell(text, width, style) + " "
    sep = "-" * head_w + "+" + "-" * (len(cells) * (width + 1))
    print("  " + color(idx_line, "dim"))
    print("  " + sep)
    print("  " + val_line)


def render_matrix(matrix, row_labels, col_labels, current=None, path=()):
    """Desenha uma matriz DP com rótulos nas linhas e colunas.

    ``matrix[i][j]`` pode ser ``None`` para células ainda não calculadas.
    ``current`` é uma tupla (i, j) destacada; ``path`` é um conjunto de
    tuplas destacadas como parte da solução.
    """
    path = set(path)
    texts = [[fmt_value(v) for v in row] for row in matrix]
    width = max(len(t) for row in texts for t in row) + 2
    width = max(width, 3)
    head_w = max(len(r) for r in row_labels) + 1

    header = " " * head_w + "|"
    for label in col_labels:
        header += color((label + " ").rjust(width), "magenta", "bold") + " "
    print("  " + header)
    print("  " + "-" * head_w + "+" + "-" * (len(col_labels) * (width + 1)))
    for i, row in enumerate(texts):
        line = color(row_labels[i].ljust(head_w), "magenta", "bold") + "|"
        for j, text in enumerate(row):
            if current == (i, j):
                style = "current"
            elif (i, j) in path:
                style = "path"
            elif matrix[i][j] is None:
                style = "pending"
            else:
                style = None
            line += _cell(text, width, style) + " "
        print("  " + line)
