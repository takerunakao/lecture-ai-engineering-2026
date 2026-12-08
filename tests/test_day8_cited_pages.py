"""第8回宿題：出典に書いたページを検索で取得していたか。外部API不要。"""

import unittest

from app.gate import check_answer


CASES = [
    ("第2回・PDF p.52", {(2, 52)}, True),
    ("第2回・PDF p.99", {(2, 52)}, False),
    ("第2回 PDF p.51, p.52", {(2, 51), (2, 52)}, True),
    ("第2回・PDF p.51、p.99", {(2, 51)}, False),
    ("第2回・PDF p.51、第3回・PDF p.10", {(2, 51), (3, 10)}, True),
    ("第2回・PDF p.51、第3回・PDF p.10", {(2, 51), (2, 10)}, False),
    ("第2回・PDF p.51–53", {(2, 51), (2, 52), (2, 53)}, True),
    ("第2回・PDF p.51–53", {(2, 51), (2, 53)}, False),
    ("第2回・PDF p.53～51", {(2, 51), (2, 52), (2, 53)}, False),
    ("第2回・p.51, p.52", {(2, 51), (2, 52)}, False),
    ("資料に記載されています。", set(), False),
    ("第2回・PDF p.52、2つの手法を比較する。", {(2, 52)}, True),
    ("（第2回・PDF p.51, 52）", {(2, 51)}, False),
]


class Day8CitedPagesTests(unittest.TestCase):
    def test_all_cited_pages(self):
        for answer, retrieved, expected in CASES:
            with self.subTest(answer=answer, retrieved=retrieved):
                checks = check_answer(answer, ["search_materials"], [], 2, retrieved)
                self.assertIs(checks["cited_pages_retrieved"], expected)

    def test_format_and_retrieval_are_independent(self):
        checks = check_answer("第2回・PDF p.99", ["search_materials"], [], 2, {(2, 52)})
        for key in ("citation", "expected_lecture", "searched", "no_search_error"):
            self.assertTrue(checks[key])
        self.assertFalse(checks["cited_pages_retrieved"])
