"""
Testes do LeetCode 72 - Edit Distance.

Executar a partir da raiz do projeto:
    python -m unittest discover tests -v
"""

import io
import os
import random
import sys
import unittest
from contextlib import redirect_stdout
from functools import lru_cache

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src import printer  # noqa: E402
from src.edit_distance import (  # noqa: E402
    DELETE, INSERT, KEEP, SUBSTITUTE, apply_operations, build_table,
    demonstrate, min_distance, naive_call_count, reconstruct_operations,
)


def reference(word1, word2):
    """Recursão com cache, escrita de forma independente, como referência."""
    @lru_cache(maxsize=None)
    def go(i, j):
        if i == len(word1):
            return len(word2) - j
        if j == len(word2):
            return len(word1) - i
        if word1[i] == word2[j]:
            return go(i + 1, j + 1)
        return 1 + min(go(i + 1, j + 1), go(i + 1, j), go(i, j + 1))
    return go(0, 0)


class TestLeetCodeExamples(unittest.TestCase):
    def test_example_1(self):
        self.assertEqual(min_distance("horse", "ros"), 3)

    def test_example_2(self):
        self.assertEqual(min_distance("intention", "execution"), 5)


class TestEdgeCases(unittest.TestCase):
    def test_both_empty(self):
        self.assertEqual(min_distance("", ""), 0)

    def test_first_empty_means_only_insertions(self):
        self.assertEqual(min_distance("", "abc"), 3)

    def test_second_empty_means_only_deletions(self):
        self.assertEqual(min_distance("abcd", ""), 4)

    def test_identical_words(self):
        self.assertEqual(min_distance("algoritmo", "algoritmo"), 0)

    def test_single_substitution(self):
        self.assertEqual(min_distance("gato", "rato"), 1)

    def test_completely_different(self):
        self.assertEqual(min_distance("abc", "xyz"), 3)

    def test_reversed_word(self):
        self.assertEqual(min_distance("abcd", "dcba"), 4)

    def test_classic_kitten_sitting(self):
        self.assertEqual(min_distance("kitten", "sitting"), 3)

    def test_sunday_saturday(self):
        self.assertEqual(min_distance("sunday", "saturday"), 3)

    def test_symmetry(self):
        self.assertEqual(min_distance("horse", "ros"), min_distance("ros", "horse"))


class TestProperties(unittest.TestCase):
    def test_random_against_reference(self):
        rng = random.Random(72)
        for _ in range(300):
            a = "".join(rng.choice("abc") for _ in range(rng.randint(0, 8)))
            b = "".join(rng.choice("abc") for _ in range(rng.randint(0, 8)))
            with self.subTest(a=a, b=b):
                d = min_distance(a, b)
                self.assertEqual(d, reference(a, b))
                # Limites teóricos: |n - m| <= d <= max(n, m)
                self.assertGreaterEqual(d, abs(len(a) - len(b)))
                self.assertLessEqual(d, max(len(a), len(b)))

    def test_base_cases_of_table(self):
        dp = build_table("horse", "ros")
        self.assertEqual([row[0] for row in dp], [0, 1, 2, 3, 4, 5])
        self.assertEqual(dp[0], [0, 1, 2, 3])

    def test_full_table_horse_ros(self):
        self.assertEqual(build_table("horse", "ros"), [
            [0, 1, 2, 3],
            [1, 1, 2, 3],
            [2, 2, 1, 2],
            [3, 2, 2, 2],
            [4, 3, 3, 2],
            [5, 4, 4, 3],
        ])


class TestReconstruction(unittest.TestCase):
    def check(self, a, b):
        ops = reconstruct_operations(a, b)
        cost = sum(1 for kind, *_ in ops if kind != KEEP)
        self.assertEqual(cost, min_distance(a, b))
        history = apply_operations(a, ops)
        final = history[-1][1] if history else a
        self.assertEqual(final, b)

    def test_leetcode_examples_transform_correctly(self):
        self.check("horse", "ros")
        self.check("intention", "execution")

    def test_edge_cases_transform_correctly(self):
        for a, b in [("", ""), ("", "abc"), ("abc", ""), ("same", "same")]:
            with self.subTest(a=a, b=b):
                self.check(a, b)

    def test_random_transformations(self):
        rng = random.Random(2024)
        for _ in range(300):
            a = "".join(rng.choice("abcd") for _ in range(rng.randint(0, 9)))
            b = "".join(rng.choice("abcd") for _ in range(rng.randint(0, 9)))
            with self.subTest(a=a, b=b):
                self.check(a, b)

    def test_horse_ros_operations(self):
        kinds = [kind for kind, *_ in reconstruct_operations("horse", "ros")]
        self.assertEqual(kinds, [SUBSTITUTE, KEEP, DELETE, KEEP, DELETE])

    def test_insert_only(self):
        kinds = {kind for kind, *_ in reconstruct_operations("", "ab")}
        self.assertEqual(kinds, {INSERT})


class TestNaiveCallCount(unittest.TestCase):
    def count_calls(self, a, b):
        calls = 0

        def f(i, j):
            nonlocal calls
            calls += 1
            if i == 0 or j == 0:
                return
            if a[i - 1] == b[j - 1]:
                f(i - 1, j - 1)
            else:
                f(i - 1, j - 1)
                f(i - 1, j)
                f(i, j - 1)

        f(len(a), len(b))
        return calls

    def test_formula_matches_real_recursion(self):
        for a, b in [("horse", "ros"), ("abc", "xyz"), ("", "ab"), ("same", "same")]:
            with self.subTest(a=a, b=b):
                self.assertEqual(naive_call_count(a, b), self.count_calls(a, b))


class TestDemonstration(unittest.TestCase):
    def setUp(self):
        printer.set_color(False)

    def test_demo_output(self):
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            result = demonstrate("horse", "ros")
        output = buffer.getvalue()
        self.assertEqual(result, 3)
        self.assertIn("'rorse'", output)
        self.assertIn("Resposta: 3", output)

    def test_demo_with_empty_word(self):
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            result = demonstrate("", "abc")
        self.assertEqual(result, 3)


if __name__ == "__main__":
    unittest.main()
