# SPDX-License-Identifier: MIT
# Copyright (c) 2026 zhaotingding
"""Run from the repository root with python -m unittest discover -s tests."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import install


class InstallTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve()
        self.codex = self.home / "custom-codex"
        self.codex.mkdir()
        self.rule = self.codex / "AGENTS.md"
        self.skills = self.codex / "skills"
        self.env = dict(os.environ, CODEX_HOME=str(self.codex), HOME=str(self.home),
                        USERPROFILE=str(self.home))

    def cli(self, *args, success=True):
        result = subprocess.run([sys.executable, "-B", "-X", "utf8", "install.py", *args],
                                env=self.env, capture_output=True, encoding="utf8")
        self.assertEqual(result.returncode, 0 if success else 1, result.stderr)
        return result.stdout if success else result.stderr

    def test_full_and_personal(self):
        original = "# 全局工作约定\r\n我的语言偏好\r\n".encode()
        self.rule.write_bytes(original)
        self.cli()
        self.cli("--apply", success=False)
        self.assertEqual(list(self.codex.iterdir()), [self.rule])
        self.cli("--apply", "--reviewed")
        self.assertEqual(next(self.codex.glob(".anttrail/*/AGENTS.before.md")).read_bytes(), original)
        installed = self.rule.read_bytes()
        self.assertTrue(installed.startswith(original))
        source = (install.REPO / install.GLOBAL).read_text(encoding="utf8")
        self.assertEqual(installed.count(source.encode()), 1)
        self.cli("--apply")
        self.assertEqual(installed, self.rule.read_bytes())
        self.cli("--check")
        self.rule.write_bytes(installed + b"new preference\n")
        self.cli("--uninstall")
        self.assertEqual(self.rule.read_bytes(), original + b"new preference\n")

    def test_clients_and_resources(self):
        for client in ("codex", "copilot", "workbuddy", "antigravity"):
            with self.subTest(client=client), patch.dict(os.environ, self.env):
                _, rule, skills = install.layout(client)
                self.cli("--client", client, "--apply")
                self.cli("--client", client, "--check")
                self.assertEqual({p.parent.name for p in skills.glob("*/SKILL.md")}, install.ALL)
                self.assertTrue((skills / "llm-api-integration/assets/examples/desktop_task.mjs").is_file())
                self.cli("--client", client, "--rollback")
                self.assertFalse(rule.exists())
                self.assertFalse(list(skills.iterdir()))

    def test_core_upgrade_rollback(self):
        self.cli("--core", "--apply")
        self.cli("--apply")
        self.cli("--check")
        self.cli("--rollback")
        self.cli("--core", "--check")
        self.cli("--check", success=False)
        self.cli("--uninstall")
        self.assertFalse(self.rule.exists())

    def test_specific_skills_and_untouched_files(self):
        self.rule.write_bytes(b"user rules")
        with patch.dict(os.environ, self.env):
            _, _, skills = install.layout("codex")
            own = skills / "html-tutorial/notes.md"
            own.parent.mkdir(parents=True)
            own.write_bytes(b"notes")
            self.cli("--skill", "html-tutorial", "--apply")
            self.assertEqual(self.rule.read_bytes(), b"user rules")
            self.assertEqual(len(list(skills.glob("*/SKILL.md"))), 1)
            self.cli("--uninstall")
            self.assertEqual(own.read_bytes(), b"notes")

    def test_refuse_conflict_before_writing(self):
        with patch.dict(os.environ, self.env):
            _, _, skills = install.layout("codex")
            own = skills / "server-training/SKILL.md"
            own.parent.mkdir(parents=True)
            own.write_bytes(b"private")
            self.cli("--apply", success=False)
            self.assertFalse(self.rule.exists())
            self.assertEqual(own.read_bytes(), b"private")
            self.assertEqual(len(list(skills.glob("*/SKILL.md"))), 1)

    def test_override_and_legacy_summary(self):
        override = self.codex / "AGENTS.override.md"
        override.write_bytes(b"active")
        self.cli("--apply", success=False)
        override.unlink()
        self.rule.write_text("# AntTrail 项目知识维护\n- 仅摘要", encoding="utf8")
        self.cli("--apply", "--reviewed", success=False)
        self.cli("--check", success=False)
        self.assertFalse((self.codex / ".anttrail").exists())

    def test_modified_managed_content(self):
        self.cli("--apply")
        original = self.rule.read_bytes()
        self.rule.write_bytes(original + original)
        self.cli("--check", success=False)
        self.rule.write_bytes(b"abbreviated")
        for action in ("--check", "--apply", "--uninstall", "--rollback"):
            self.cli(action, success=False)
            self.assertEqual(self.rule.read_bytes(), b"abbreviated")

    def test_preserve_modified_skill_during_uninstall(self):
        self.cli("--apply")
        with patch.dict(os.environ, self.env):
            _, _, skills = install.layout("codex")
        resource = skills / "server-cluster/references/hosts.md"
        resource.write_bytes(b"local settings")
        self.cli("--uninstall", success=False)
        self.assertEqual(resource.read_bytes(), b"local settings")
        self.assertTrue(self.rule.is_file())
