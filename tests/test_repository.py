from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "consultative-sales-communication"


class RepositoryTests(unittest.TestCase):
    def test_skill_package_exists(self) -> None:
        self.assertTrue((SKILL / "SKILL.md").is_file())
        self.assertTrue((SKILL / "agents" / "openai.yaml").is_file())

    def test_references_are_direct(self) -> None:
        references = SKILL / "references"
        self.assertTrue(references.is_dir())
        self.assertFalse(any(path.is_dir() for path in references.iterdir()))

    def test_no_template_placeholders(self) -> None:
        for path in SKILL.rglob("*.md"):
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("TODO", text, path)
            self.assertNotIn("PLACEHOLDER", text, path)

    def test_public_tree_audit(self) -> None:
        script = ROOT / "scripts" / "audit_public_tree.py"
        spec = importlib.util.spec_from_file_location("audit_public_tree", script)
        self.assertIsNotNone(spec)
        self.assertIsNotNone(spec.loader)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        self.assertEqual(module.main(), 0)

    def test_behavior_cases_are_well_formed(self) -> None:
        cases = json.loads((ROOT / "tests" / "cases.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(cases), 28)
        identifiers = {case["id"] for case in cases}
        self.assertEqual(len(identifiers), len(cases))
        for case in cases:
            self.assertIn(case["channel"], {"chat", "call", "meeting"})
            self.assertTrue(case["expected_decision"])
            self.assertTrue(case["required"])
            self.assertTrue(case["forbidden"])
            self.assertEqual(len(case["required"]), len(set(case["required"])))
            self.assertEqual(len(case["forbidden"]), len(set(case["forbidden"])))
            self.assertFalse(set(case["required"]) & set(case["forbidden"]))

    def test_message_linter(self) -> None:
        script = SKILL / "scripts" / "message_lint.py"
        spec = importlib.util.spec_from_file_location("message_lint", script)
        self.assertIsNotNone(spec)
        self.assertIsNotNone(spec.loader)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        cases = json.loads((ROOT / "tests" / "linter_cases.json").read_text(encoding="utf-8"))
        for case in cases:
            with self.subTest(case=case["id"]):
                rules = {finding["rule"] for finding in module.lint(case["text"])}
                self.assertEqual(rules, set(case["expected_rules"]))

    def test_wechat_short_reply_method_and_timing_guards(self) -> None:
        playbook = (SKILL / "references" / "channel-playbooks.md").read_text(encoding="utf-8")
        english_playbook = (
            SKILL / "languages" / "en" / "references" / "channel-playbooks.md"
        ).read_text(encoding="utf-8")
        for required in (
            "### 回复契机",
            "有明确的新问题，尽快回应",
            "先等这一轮说完",
            "补充与急事同时出现时，先分轻重",
            "先承接当前能确定的部分",
            "省下重复的「我查一下」",
            "纯致谢可收住",
            "主动再联系以约定、相关新依据或必要的服务更新为触发",
            "拒绝新的推荐，不等于拒绝当前履约",
            "### 虚构微信来回对照",
            "不表示固定等待秒数",
            "| 对方来话与背景 | 回复契机 | 容易写偏的回法 | 可用草稿 |",
            "旧库存核查仍在",
            "现在回答双电源；旧库存结果留到约定节点更新",
            "明早10点这个时限我先核；配置您补完后我一起对",
            "19点前我给您库存这边的明确进展",
            "### 单条分段草稿",
            "换行属于正文",
            "多个微信气泡会产生多次发送",
        ):
            with self.subTest(required=required):
                self.assertIn(required, playbook)

        for short_reply in (
            "您现场卡明早10点，我先核调拨和运输，确认能不能赶上再回您",
            "X24-2U 按刚才那份配，这次数量是多少台？",
            "收到，X24-2U 这批含税单价多少？",
            "爬完一趟腿都软了，今天好好歇歇",
            "不客气哈",
            "X24-2U 可以配双电源；库存还在核，约定时间前给您准信",
            "新推荐先不说了，上周那台 X24-2U 我继续核配送，17:00 前给您准信",
        ):
            with self.subTest(short_reply=short_reply):
                self.assertIn(short_reply, playbook)

        for required in (
            "When those signals overlap, distinguish an unfinished explanation from an urgent",
            "no time-bound risk",
            "acknowledge that part now",
            "Do not answer the unfinished additions speculatively",
        ):
            with self.subTest(language="en", required=required):
                self.assertIn(required, english_playbook)

    def test_compressed_agent_core_preserves_wechat_timing(self) -> None:
        chinese = (SKILL / "references" / "distilled-core.md").read_text(encoding="utf-8")
        english = (
            SKILL / "languages" / "en" / "references" / "distilled-core.md"
        ).read_text(encoding="utf-8")

        for required in (
            "## 回复契机：先判断窗口，再写字",
            "新问题尽快答",
            "连续补充先等齐",
            "急催库存或交期先接住",
            "答过且无新进展不重复",
            "纯致谢可以自然收住",
            "已达约定、相关新依据或必要的服务更新",
        ):
            with self.subTest(language="zh", required=required):
                self.assertIn(required, chinese)

        for required in (
            "## Reply timing: choose the window before the words",
            "Answer a clear new question promptly",
            "Wait when the person is still adding details",
            "Acknowledge urgent stock or delivery chases first",
            "Do not repeat a check that has no new progress",
            "A pure thank-you may close naturally",
            "an agreement that is due, relevant new evidence, or a required service update",
        ):
            with self.subTest(language="en", required=required):
                self.assertIn(required, english)

    def test_dependency_free_skill_validator(self) -> None:
        script = ROOT / "scripts" / "validate_skill.py"
        spec = importlib.util.spec_from_file_location("validate_skill", script)
        self.assertIsNotNone(spec)
        self.assertIsNotNone(spec.loader)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        self.assertEqual(module.main(), 0)

    def test_force_install_keeps_backup_outside_skill_discovery(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            skills_dir = Path(temp_dir) / "skills"
            command = [sys.executable, str(ROOT / "scripts" / "install.py"), "--skills-dir", str(skills_dir)]
            subprocess.run(command, check=True, capture_output=True, text=True)
            subprocess.run([*command, "--force"], check=True, capture_output=True, text=True)
            self.assertTrue((skills_dir / SKILL.name / "SKILL.md").is_file())
            self.assertEqual([path.name for path in skills_dir.iterdir()], [SKILL.name])
            backups = list((Path(temp_dir) / "skill-backups").iterdir())
            self.assertEqual(len(backups), 1)
            self.assertTrue((backups[0] / "SKILL.md").is_file())

    def test_language_installation_and_unrelated_skill_preservation(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
                skills_dir = Path(temp_dir) / "skills"
                unrelated = skills_dir / "unrelated"
                unrelated.mkdir(parents=True)
                marker = unrelated / "marker.txt"
                marker.write_text("retain unrelated data")
                command = [sys.executable, str(ROOT / "scripts/install.py"),
                           "--skills-dir", str(skills_dir)]
                subprocess.run(command, check=True, capture_output=True, text=True)
                self.assertEqual({p.name for p in skills_dir.iterdir()}, {SKILL.name, "unrelated"})
                installed = skills_dir / SKILL.name
                self.assertTrue((installed / "languages/en/guide.md").is_file())
                self.assertTrue((installed / "languages/en/references/essential-methods.md").is_file())
                self.assertTrue((installed / "scripts/response_contract.py").is_file())
                self.assertEqual(list(installed.rglob("SKILL.md")), [installed / "SKILL.md"])
                subprocess.run([*command, "--force"], check=True, capture_output=True, text=True)
                self.assertEqual(len(list((Path(temp_dir) / "skill-backups").iterdir())), 1)
                self.assertEqual(marker.read_text(), "retain unrelated data")

    def test_legacy_migration_preflights_before_mutating(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            skills_dir = Path(temp_dir) / "skills"
            english = skills_dir / (SKILL.name + "-en")
            english.mkdir(parents=True)
            marker = english / "marker.txt"
            marker.write_text("existing English installation")
            result = subprocess.run([sys.executable, str(ROOT / "scripts/install.py"),
                                     "--skills-dir", str(skills_dir), "--migrate-legacy-en"],
                                    capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse((skills_dir / SKILL.name).exists())
            self.assertEqual(marker.read_text(), "existing English installation")

    def test_language_packages_have_matching_rules_and_reference_coverage(self) -> None:
        import re
        english = SKILL / "languages/en"
        self.assertEqual({p.name for p in (SKILL / "references").glob("*.md")},
                         {p.name for p in (english / "references").glob("*.md")})
        for skill in (SKILL, english):
            text = (skill / "references" / "essential-methods.md").read_text()
            identifiers = re.findall(r"^\| (M\d{2}) ", text, flags=re.M)
            self.assertEqual(identifiers, [f"M{i:02d}" for i in range(1, 27)])

    def test_legacy_migration_preserves_previous_content(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            skills_dir = Path(temp_dir) / "skills"
            english = skills_dir / (SKILL.name + "-en")
            english.mkdir(parents=True)
            (english / "SKILL.md").write_text(f"---\nname: {english.name}\n---\n")
            (english / "marker.txt").write_text("retain old English content")
            command = [sys.executable, str(ROOT / "scripts/install.py"),
                       "--skills-dir", str(skills_dir)]
            subprocess.run(command, check=True, capture_output=True, text=True)
            self.assertTrue(english.is_dir())  # No migration without explicit option.
            subprocess.run([*command, "--force", "--migrate-legacy-en"],
                           check=True, capture_output=True, text=True)
            self.assertFalse(english.exists())
            self.assertEqual({p.name for p in skills_dir.iterdir()}, {SKILL.name})
            backups = list((Path(temp_dir) / "skill-backups").iterdir())
            self.assertEqual(len(backups), 2)
            previous = next(p for p in backups if p.name.startswith(english.name + "-"))
            self.assertEqual((previous / "marker.txt").read_text(), "retain old English content")

    def test_backup_under_skill_discovery_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            skills_dir = Path(temp_dir) / "skills"
            result = subprocess.run([sys.executable, str(ROOT / "scripts/install.py"),
                                     "--skills-dir", str(skills_dir),
                                     "--backup-dir", str(skills_dir / "backups")],
                                    capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(skills_dir.exists())

    def test_readme_language_switches_resolve_and_return(self) -> None:
        import re
        for name in ("README.md", "README.en.md"):
            page = ROOT / name
            # Both choices must be visible above the first documentation section.
            top = page.read_text().split("##", 1)[0]
            choices = dict(re.findall(r"\[(中文|English)\]\(([^)]+)\)", top))
            self.assertEqual(choices, {"中文": "README.md", "English": "README.en.md"})
            for target in choices.values():
                self.assertTrue((page.parent / target).is_file())
            for target in re.findall(r"\]\(([^):#]+)\)", page.read_text()):
                self.assertTrue((page.parent / target).is_file(), target)

    def test_install_excludes_local_runtime_artifacts(self) -> None:
        from unittest.mock import patch
        spec = importlib.util.spec_from_file_location("skill_installer", ROOT / "scripts/install.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory() as temp_dir:
            source = Path(temp_dir) / "source" / SKILL.name
            source.mkdir(parents=True)
            (source / "SKILL.md").write_text("Synthetic install fixture")
            (source / "helper.py").write_text("# synthetic helper")
            (source / "__pycache__").mkdir()
            (source / "__pycache__" / "helper.pyc").write_bytes(b"synthetic runtime data")
            (source / ".DS_Store").write_bytes(b"synthetic desktop metadata")
            destination = Path(temp_dir) / "skills"
            with patch.object(module, "SOURCE", source), patch.object(sys, "argv", [
                "install.py", "--skills-dir", str(destination)
            ]):
                self.assertEqual(module.main(), 0)
            self.assertEqual({p.name for p in (destination / SKILL.name).iterdir()},
                             {"SKILL.md", "helper.py"})


if __name__ == "__main__":
    unittest.main()
