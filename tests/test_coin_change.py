"""
Testes do LeetCode 322 - Coin Change.

Executar a partir da raiz do projeto:
    python -m unittest discover tests -v
"""

import io
import os
import random
import sys
import unittest
from contextlib import redirect_stdout

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src import printer  # noqa: E402
from src.coin_change import (  # noqa: E402
    coin_change, demonstrate, greedy, naive_call_count, reconstruct,
    solve_with_trace,
)


def brute_force(coins, amount):
    """Busca exaustiva (recursiva, sem memoização) usada como referência."""
    if amount == 0:
        return 0
    best = -1
    for c in coins:
        if c <= amount:
            sub = brute_force(coins, amount - c)
            if sub != -1 and (best == -1 or sub + 1 < best):
                best = sub + 1
    return best


class TestLeetCodeExamples(unittest.TestCase):
    def test_example_1(self):
        self.assertEqual(coin_change([1, 2, 5], 11), 3)

    def test_example_2_impossible(self):
        self.assertEqual(coin_change([2], 3), -1)

    def test_example_3_zero_amount(self):
        self.assertEqual(coin_change([1], 0), 0)

    def test_large_leetcode_case(self):
        self.assertEqual(coin_change([186, 419, 83, 408], 6249), 20)


class TestEdgeCases(unittest.TestCase):
    def test_single_coin_exact_multiple(self):
        self.assertEqual(coin_change([7], 21), 3)

    def test_single_coin_not_multiple(self):
        self.assertEqual(coin_change([7], 22), -1)

    def test_coin_equal_to_amount(self):
        self.assertEqual(coin_change([3, 10], 10), 1)

    def test_all_coins_bigger_than_amount(self):
        self.assertEqual(coin_change([5, 10], 3), -1)

    def test_unsorted_and_duplicated_coins(self):
        self.assertEqual(coin_change([5, 1, 2, 5, 1], 11), 3)

    def test_empty_coin_list(self):
        self.assertEqual(coin_change([], 0), 0)
        self.assertEqual(coin_change([], 5), -1)

    def test_greedy_counterexample(self):
        # Guloso: 4 + 1 + 1 = 3 moedas. Ótimo: 3 + 3 = 2 moedas.
        self.assertEqual(coin_change([1, 3, 4], 6), 2)
        self.assertEqual(greedy([1, 3, 4], 6), [4, 1, 1])

    def test_greedy_fails_completely(self):
        # Guloso pega 5 e sobra 1, mas 3 + 3 = 6 funciona.
        self.assertIsNone(greedy([3, 5], 6))
        self.assertEqual(coin_change([3, 5], 6), 2)

    def test_invalid_input(self):
        with self.assertRaises(ValueError):
            coin_change([1, 2], -1)
        with self.assertRaises(ValueError):
            coin_change([0, 1], 5)
        with self.assertRaises(ValueError):
            coin_change([-2, 1], 5)


class TestAgainstBruteForce(unittest.TestCase):
    def test_random_small_cases(self):
        rng = random.Random(322)
        for _ in range(200):
            coins = rng.sample(range(1, 12), rng.randint(1, 4))
            amount = rng.randint(0, 20)
            with self.subTest(coins=coins, amount=amount):
                self.assertEqual(coin_change(coins, amount),
                                 brute_force(coins, amount))


class TestReconstruction(unittest.TestCase):
    def test_reconstructed_coins_are_valid_and_optimal(self):
        rng = random.Random(72)
        for _ in range(200):
            coins = rng.sample(range(1, 30), rng.randint(1, 5))
            amount = rng.randint(0, 150)
            trace = solve_with_trace(coins, amount)
            used = reconstruct(trace["last_coin"], amount)
            with self.subTest(coins=coins, amount=amount):
                if trace["answer"] == -1:
                    self.assertIsNone(used)
                else:
                    self.assertEqual(sum(used), amount)
                    self.assertEqual(len(used), trace["answer"])
                    self.assertTrue(all(c in coins for c in used))

    def test_example_1_uses_5_5_1(self):
        trace = solve_with_trace([1, 2, 5], 11)
        self.assertEqual(sorted(reconstruct(trace["last_coin"], 11)), [1, 5, 5])

    def test_trace_matches_direct_solution(self):
        trace = solve_with_trace([1, 2, 5], 11)
        self.assertEqual(trace["dp"], [0, 1, 1, 2, 2, 1, 2, 2, 3, 3, 2, 3])
        self.assertEqual(len(trace["steps"]), 12)


class TestNaiveCallCount(unittest.TestCase):
    def count_calls(self, coins, amount):
        calls = 0

        def f(v):
            nonlocal calls
            calls += 1
            for c in coins:
                if c <= v:
                    f(v - c)

        f(amount)
        return calls

    def test_formula_matches_real_recursion(self):
        for coins, amount in [([1, 2, 5], 11), ([1, 3, 4], 6), ([2], 3), ([1], 0)]:
            with self.subTest(coins=coins, amount=amount):
                self.assertEqual(naive_call_count(coins, amount),
                                 self.count_calls(coins, amount))


class TestDemonstration(unittest.TestCase):
    def setUp(self):
        printer.set_color(False)

    def run_demo(self, coins, amount):
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            result = demonstrate(coins, amount)
        return result, buffer.getvalue()

    def test_demo_returns_answer_and_explains(self):
        result, output = self.run_demo([1, 2, 5], 11)
        self.assertEqual(result, 3)
        self.assertIn("11 = 5 + 5 + 1", output)
        self.assertIn("dp[11] = 3", output)

    def test_demo_impossible_case(self):
        result, output = self.run_demo([2], 3)
        self.assertEqual(result, -1)
        self.assertIn("Resposta: -1", output)

    def test_demo_large_case_stays_short(self):
        result, output = self.run_demo([186, 419, 83, 408], 6249)
        self.assertEqual(result, 20)
        self.assertLess(len(output.splitlines()), 120)


if __name__ == "__main__":
    unittest.main()
