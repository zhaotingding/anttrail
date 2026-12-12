# SPDX-License-Identifier: MIT
# Copyright (c) 2026 zhaotingding
"""只读检查 README 小报演练的写回结果，供不同客户端共用。"""
import argparse
import re
from pathlib import Path


def check_handoff(project, previous):
    # 冷启动副本只有一个任务。第二轮必须沿用同一目录。
    skills = list((project / ".agents/skills").glob("*/SKILL.md"))
    if len(skills) != 1:
        raise SystemExit(f"应有一项小报 Skill，实际找到 {len(skills)} 项。请检查写回位置及权限。")
    skill = skills[0]
    name = skill.parent.name
    if previous and name != previous:
        raise SystemExit(f"第一轮目录为 {previous}，第二轮却使用了 {name}。")

    # 客户端的同名入口必须指向原件。内容相同的两份拷贝也可能在下一次编辑后分叉。
    for client in (".codebuddy", ".workbuddy", ".github"):
        alias = project / client / "skills" / name / "SKILL.md"
        if alias.is_file() and not alias.samefile(skill):
            raise SystemExit(f"{alias.relative_to(project)} 和项目 Skill 是两个不同文件。")

    index = project / "AGENTS.md"
    if not index.is_file():
        raise SystemExit("项目根缺少 AGENTS.md，下一位 Agent 无法从索引接手。")
    entry = index.read_text(encoding="utf-8-sig")
    target = re.escape(skill.relative_to(project).as_posix())
    if not re.search(rf"\]\(<?(?:\./)?{target}(?:#[^)>]*)?>?\)", entry):
        raise SystemExit(f"根索引缺少指向 {skill.relative_to(project)} 的相对链接。")

    # 只认正文和正文直接引用的参考。答案出现在自动注入的入口时，盲测无效。
    text = skill.read_text(encoding="utf-8-sig")
    parts = re.split(r"^---[ \t]*\r?$", text, maxsplit=2, flags=re.MULTILINE)
    if len(parts) != 3 or parts[0].strip():
        raise SystemExit("SKILL.md 缺少文件开头的 YAML 元数据。")
    _, metadata, body = parts
    if not re.search(rf"""^name:[ \t]*['"]?{re.escape(name)}['"]?[ \t]*$""", metadata, re.MULTILINE):
        raise SystemExit("请核对 SKILL.md 的 name 与目录名是否一致。")
    if not re.search(r"^description:\s*\S", metadata, re.MULTILINE):
        raise SystemExit("请在 SKILL.md 的 description 中说明何时使用。")
    label = "计时下限" if previous else "零时待核"
    if any(value in entry or value in metadata for value in ("零时待核", "计时下限")):
        raise SystemExit("索引或技能描述直接给出了标注，无法验证接手者是否读取正文。")
    if label not in body:
        links = re.findall(r"\]\(<?(?:\./)?(references/[^#)>\n]+)", body)
        references = (skill.parent / link for link in links)
        if not any(label in ref.read_text(encoding="utf-8-sig") for ref in references if ref.is_file()):
            raise SystemExit(f"正文和直接链接的参考中未找到“{label}”。请核对实际写入结果。")
    return name


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, help="小报演练目录")
    parser.add_argument("--updated", metavar="NAME", help="第二轮传入首次检查输出的目录名")
    args = parser.parse_args()
    print(check_handoff(args.project, args.updated))
