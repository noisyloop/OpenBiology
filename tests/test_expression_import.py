import unittest
from scripts.expression_import import parse_expression_csv


class CsvTests(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(parse_expression_csv("gene,value\nTP53,2.5\n"), {"TP53": 2.5})

    def test_invalid(self):
        for data in ("gene,value\nTP53,NaN", "gene,value\nTP53,-1",
                     "gene,value\nTP53,1\nTP53,2", "bad,header\nA,1"):
            with self.subTest(data=data), self.assertRaises(ValueError):
                parse_expression_csv(data)
