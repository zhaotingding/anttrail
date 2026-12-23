# SPDX-License-Identifier: MIT
# Copyright (c) 2026 zhaotingding
"""Install AntTrail from an identified Git revision. No network access or package dependencies."""
import argparse
import io
import json
import os
import stat
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from uuid import uuid4

REPO = Path(__file__).resolve().parent
CORE = {"project-knowledge-maintenance", "code-development"}
ALL = CORE | {"html-tutorial", "llm-api-integration", "server-cluster", "server-training"}
BEGIN = "<!-- anttrail:begin -->"
END = "<!-- anttrail:end -->"
GLOBAL = "global/AGENTS.md"
EXTRA = "clients/workbuddy-project.md"


def release(names, full_rules, client):
    # Read only committed resources, including each skill's references, examples and assets.
    def git(*args):
        return subprocess.check_output(["git", "-C", str(REPO), *args])

    if Path(git("rev-parse", "--show-toplevel").decode().strip()).resolve() != REPO:
        raise ValueError("请使用独立的 AntTrail Git 检出目录。")
    version = git("rev-parse", "HEAD").decode().strip()
    paths = ["skills/" + name for name in sorted(names)]
    if full_rules:
        paths.append(GLOBAL)
        if client == "workbuddy":
            paths.append(EXTRA)
    archive = git("archive", "--format=zip", version, "--", *paths)
    with zipfile.ZipFile(io.BytesIO(archive)) as z:
        files = {f.filename: z.read(f).decode("utf-8") for f in z.infolist() if not f.is_dir()}
    for name in names:
        if not files.get(f"skills/{name}/SKILL.md"):
            raise ValueError(f"缺少技能正文：{name}")
    if full_rules and not files.get(GLOBAL):
        raise ValueError("缺少全局约定。")
    return {"version": version, "files": files}


def layout(client):
    home = Path.home()
    base, entry = {
        "codex": (Path(os.environ.get("CODEX_HOME") or home / ".codex"), "AGENTS.md"),
        "copilot": (home / ".copilot", "copilot-instructions.md"),
        "workbuddy": (home / ".workbuddy", "rules/shared-global.md"),
        "antigravity": (home / ".gemini", "AGENTS.md"),
    }[client]
    base = base.expanduser().absolute()
    skills = base / "skills"
    if client == "antigravity":
        skills = base / "config/skills"
    if client == "codex" and os.name != "nt":
        skills = home / ".agents/skills"
    return base, base / entry, skills


def checked(path):
    # Do not change a shared original via a redirected parent, symbolic link or hard link.
    if path.resolve() != path or path.is_symlink():
        raise ValueError(f"路径指向共享位置，请先核实原件：{path}")
    if path.is_file() and path.stat().st_nlink > 1:
        raise ValueError(f"文件有硬链接，请先核实原件：{path}")
    return path


def read(path):
    return path.read_bytes().decode("utf-8") if path.exists() else None


def write(path, text):
    if text is None:
        path.unlink()
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        tmp = Path(f.name)
        f.write(text.encode("utf-8"))
    try:
        if path.exists():
            tmp.chmod(stat.S_IMODE(path.stat().st_mode))
        tmp.replace(path)
    finally:
        if tmp.exists():
            tmp.unlink()


def section(text):
    return "\n\n" + BEGIN + "\n" + text + "\n" + END + "\n"


def run(args):
    base, rule, skills = layout(args.client)
    store = checked(base / ".anttrail")
    state = checked(store / "current.json")
    old = json.loads(read(state)) if state.exists() else {"files": {}}
    previous = old["files"]
    if old.get("target", str(skills)) != str(skills):
        raise ValueError("技能目录已变化，请核对原安装位置。")
    if args.rollback or args.uninstall:
        if not previous:
            raise ValueError("没有可恢复的受管安装。")
        target = {"files": {}}
        if args.rollback and old.get("previous"):
            backup = old["previous"]
            if len(backup) != 32 or any(c not in "0123456789abcdef" for c in backup):
                raise ValueError("无效的备份标识。")
            target = json.loads(read(checked(store / backup / "current.json")))
    else:
        names = set(args.skill) if args.skill else CORE if args.core else ALL
        target = release(names, not args.skill, args.client)
        if not args.check:
            removed = {k.split("/")[1] for k in previous if k.startswith("skills/")} - names
            if removed or (GLOBAL in previous and args.skill):
                raise ValueError("本次选择会缩减已安装范围。请沿用原范围升级，或先卸载再切换。")
    desired = target["files"]
    print(f"客户端 {args.client} | 版本 {target.get('version', '卸载')} | 技能目录 {skills}")
    if args.client == "codex" and GLOBAL in desired:
        override = base / "AGENTS.override.md"
        if override.is_file() and read(override).strip():
            raise ValueError(f"全局约定会被更高优先级的入口遮蔽：{override}")

    def location(key):
        if key == GLOBAL:
            return rule
        if key == EXTRA and args.client == "workbuddy":
            return base / "rules/task-knowledge.md"
        parts = key.split("/")
        if len(parts) < 3 or parts[0] != "skills" or parts[1] not in ALL or any(
            p in ("", ".", "..") or "\\" in p or ":" in p for p in parts
        ):
            raise ValueError(f"无效的技能路径：{key}")
        return skills.joinpath(*parts[1:])

    selected = sorted(k.split("/")[1] for k in desired if k.endswith("/SKILL.md"))
    if args.client in ("codex", "copilot", "antigravity"):
        alternate = Path.home() / ".agents/skills"
        if alternate == skills:
            alternate = base / "skills"
        for name in selected:
            if (alternate / name / "SKILL.md").is_file():
                raise ValueError(f"另一个技能入口已有同名项，请先核实：{alternate / name}")
    print("技能：" + ", ".join(selected))
    print("全局约定：" + (str(rule) if GLOBAL in desired else "未选择"))
    changes = {}
    shared = set(old.get("external", []))
    created = set(old.get("directories", []))
    missing = []
    needs_review = False
    for key in sorted(desired if args.check else previous.keys() | desired.keys()):
        path = location(key)
        if not args.check:
            checked(path)
        current = read(path)
        before, after = previous.get(key), desired.get(key)
        if args.check:
            if current is None or (current.count(after) != 1 if key == GLOBAL else current != after):
                missing.append(str(path))
            continue
        if key == GLOBAL:
            if before is not None:
                if not current or current.count(section(before)) != 1:
                    raise ValueError(f"受管全局正文已被改动，保留现场：{path}")
                user = current.replace(section(before), "", 1)
                after = current.replace(section(before), section(after), 1) if after else user
                if not after and not old["had_rule"]:
                    after = None
            else:
                user = current or ""
                # A common heading by itself can belong to the user's own rules.
                legacy = "# 全局工作约定" in user and "project-knowledge-maintenance" in user
                if legacy or any(x in user for x in (BEGIN, END, "# AntTrail 项目知识维护", "@[AntTrail")):
                    raise ValueError(f"已有完整或改编的 AntTrail 规则，需先核对，禁止重复叠加：{path}")
                after = user + section(after)
            needs_review = bool(user.strip()) and before != desired.get(key) and key in desired
        elif key in shared or (before is None and current is not None):
            if after is None:
                continue
            if current != after:
                raise ValueError(f"已有同名文件且内容不同，保留原件：{path}")
            shared.add(key)
            continue
        elif current != before:
            raise ValueError(f"受管资源有本地修改或丢失，保留现场：{path}")
        if current != after:
            changes[path] = (current, after)
            if key.startswith("skills/") and after is not None:
                parent = path.parent
                while parent != skills and not parent.exists():
                    created.add(parent.relative_to(skills).as_posix())
                    parent = parent.parent

    if args.check:
        if missing:
            raise ValueError("以下文件缺失或与上游不符：\n" + "\n".join(missing))
        print(f"内容一致：{len(desired)} 个源文件。客户端发现与行为需另验。")
        return
    print(f"计划变更 {len(changes)} 个文件。")
    if needs_review:
        print("存在个人约定，请逐条核对冲突，原文将保留在受管段之外。")
    if not (args.apply or args.rollback or args.uninstall):
        return
    if needs_review and not args.reviewed:
        raise ValueError("请先审阅已有规则，无冲突后加 --reviewed。")
    if not changes and previous == desired and target.get("version") == old.get("version"):
        print("已是当前版本。")
        return

    # Back up the previous state and the actual user file before touching any entry.
    backup = store / uuid4().hex
    backup.mkdir(parents=True, mode=0o700)
    if previous:
        write(backup / "current.json", read(state))
    if rule in changes and rule.exists():
        write(backup / "AGENTS.before.md", read(rule))
    if not (args.rollback or args.uninstall):
        target.update(previous=backup.name if previous else None, target=str(skills),
                      had_rule=old["had_rule"] if GLOBAL in previous else rule.exists(),
                      external=sorted(shared), directories=sorted(created))
    print(f"本机备份：{backup}")
    done = []
    try:
        for path, (current, after) in changes.items():
            if read(path) != current:
                raise ValueError(f"文件已变化，停止写入：{path}")
            write(path, after)
            done.append(path)
            if read(path) != after:
                raise ValueError(f"回读不一致：{path}")
        write(state, json.dumps(target, ensure_ascii=False) if desired else None)
    except Exception:
        for path in reversed(done):
            write(path, changes[path][0])
        raise
    # Only remove empty directories created by this installer, never user additions.
    if args.uninstall or args.rollback:
        for name in sorted(created - set(target.get("directories", [])), reverse=True):
            folder = location("skills/" + name + "/SKILL.md").parent
            if folder.is_dir() and not any(folder.iterdir()):
                checked(folder).rmdir()
    print("文件变更已回读。请在目标客户端另开会话验证。")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--client", choices=("codex", "copilot", "workbuddy", "antigravity"), default="codex")
    scope = parser.add_mutually_exclusive_group()
    scope.add_argument("--core", action="store_true")
    scope.add_argument("--skill", choices=sorted(ALL), action="append")
    op = parser.add_mutually_exclusive_group()
    for flag in ("apply", "check", "rollback", "uninstall"):
        op.add_argument("--" + flag, action="store_true")
    parser.add_argument("--reviewed", action="store_true", help="Personal rules have been checked for conflicts")
    options = parser.parse_args()
    if (options.rollback or options.uninstall) and (options.core or options.skill):
        parser.error("回退和卸载按受管安装范围执行，勿指定技能。")
    try:
        run(options)
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        sys.exit(f"AntTrail: {exc}")
