# SPDX-License-Identifier: MIT
# Copyright (c) 2026 zhaotingding
"""从仓库根运行 python -m unittest discover -s tests。"""
import unittest

from examples.check_handoff import has_description


class DescriptionTests(unittest.TestCase):
    def test_indented_description(self):
        self.assertTrue(has_description("description:\n  核对小报时使用。\n"))
        self.assertTrue(has_description("description:\n  # 说明\n  核对小报时使用。\n"))
        self.assertFalse(has_description("description:\n  # 说明\nversion: 1\n"))
        self.assertFalse(has_description('description:\n  ""\n'))

    def test_explicit_block_indentation(self):
        for header in ("|2", "|2-", ">+2", ">2-"):
            with self.subTest(header=header):
                field = f"description: {header}\n"
                self.assertFalse(has_description(field + "version: 1\n"))
                self.assertTrue(has_description(field + "  核对小报时使用。\n"))
