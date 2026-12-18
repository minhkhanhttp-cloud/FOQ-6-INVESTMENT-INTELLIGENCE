import unittest

from scripts.benchmark_local_storage import benchmark


class LocalStorageBenchmarkTests(unittest.TestCase):
    def test_benchmark_uses_only_synthetic_bounded_batches(self):
        result = benchmark(row_count=101, batch_size=13)
        self.assertEqual(result["dataset"], "SYNTHETIC_ONLY")
        self.assertEqual(result["rows"], 101)
        self.assertEqual(result["batch_size"], 13)
        self.assertGreater(result["database_bytes_including_indexes"], 0)
        self.assertGreater(result["database_bytes_per_row"], 0)
        self.assertGreater(result["tracemalloc_peak_bytes"], 0)
        self.assertIn("no raw payloads", result["storage_mode"])

    def test_benchmark_rejects_non_positive_limits(self):
        for rows, batch_size in ((0, 1), (1, 0), (-1, 1), (1, -1)):
            with self.subTest(rows=rows, batch_size=batch_size):
                with self.assertRaises(ValueError):
                    benchmark(rows, batch_size)


if __name__ == "__main__":
    unittest.main()
