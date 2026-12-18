# SPDX-License-Identifier: MIT
# Copyright (c) 2026 zhaotingding
"""只读检查 README 单技能演练的文件结构和标注字面值。实际执行效果需另测。"""
import argparse
import re
import sys
from pathlib import Path
from urllib.parse import unquote


def has_description(metadata):
    field = re.search(r"^description:", metadata, re.MULTILINE)
    if not field:
        return False
    # 值可从下一缩进行开始，但不能借用下一项顶层字段。
    lines = iter(metadata[field.end():].splitlines())
    for offset, line in enumerate(lines):
        value = re.sub(r"(^|\s)#.*", "", line).strip()
        if not value:
            continue
        if offset and not line.startswith(" "):
            return False
        # 块头可指定缩进和换行处理方式，如 |2- 或 >+2。块头本身不算内容。
        if re.fullmatch(r"[|>](?:[+-][1-9]?|[1-9][+-]?)?", value):
            return next((row for row in lines if row.strip()), "").startswith(" ")
        return value.lower() not in ("null", "~") and bool(value.strip("'\"").strip())
    return False


def linked_paths(markdown):
    # 根索引和正文使用同一种直链，允许尖括号内的空格、锚点和可选标题。
    link = r"""\]\([ \t]*(?:<([^>\n]+)>|([^\s)]+))(?:[ \t]+(?:"[^"\n]*"|'[^'\n]*'))?[ \t]*\)"""
    for bracketed, plain in re.findall(link, markdown):
        path = unquote((bracketed or plain).partition("#")[0])
        yield path[2:] if path.startswith("./") else path


def linked_references(skill, body):
    folder = (skill.parent / "references").resolve()
    for path in linked_paths(body):
        if not path.startswith("references/"):
            continue
        target = (skill.parent / path).resolve()
        if skill.parent.resolve() not in folder.parents or folder not in target.parents:
            raise SystemExit(f"参考链接超出该技能的 references 目录：{path}")
        if not target.is_file():
            raise SystemExit(f"参考文件不存在：{path}")
        yield target.read_text(encoding="utf-8-sig")


def check_handoff(project, previous):
    # 冷启动副本只有一个任务。第二轮必须沿用同一目录。
    skills = list((project / ".agents/skills").glob("*/SKILL.md"))
    if len(skills) != 1:
        raise SystemExit(f"应有一项小报 Skill，实际找到 {len(skills)} 项。请检查写回位置及权限。")
    skill = skills[0]
    name = skill.parent.name
    if previous and name != previous:
        raise SystemExit(f"第一轮目录为 {previous}，第二轮却使用了 {name}。")

    # 此演练只有一项技能。即使入口名称不同，也必须指向同一原件。
    for client in (".codebuddy", ".workbuddy", ".github"):
        for alias in (project / client / "skills").glob("*/SKILL.md"):
            if not alias.samefile(skill):
                raise SystemExit(f"单技能演练中，{alias.relative_to(project)} 未指向项目原件。")

    index = project / "AGENTS.md"
    if not index.is_file():
        raise SystemExit("项目根缺少 AGENTS.md，下一位 Agent 无法从索引接手。")
    entry = index.read_text(encoding="utf-8-sig")
    if skill.relative_to(project).as_posix() not in linked_paths(entry):
        raise SystemExit(f"根索引缺少指向 {skill.relative_to(project)} 的相对链接。")

    # 只认正文和正文直接引用的参考。答案出现在自动注入的入口时，盲测无效。
    text = skill.read_text(encoding="utf-8-sig")
    parts = re.split(r"^---[ \t]*\r?$", text, maxsplit=2, flags=re.MULTILINE)
    if len(parts) != 3 or parts[0].strip():
        raise SystemExit("SKILL.md 缺少文件开头的 YAML 元数据。")
    _, metadata, body = parts
    if not re.search(rf"""^name:[ \t]*['"]?{re.escape(name)}['"]?[ \t]*$""", metadata, re.MULTILINE):
        raise SystemExit("请核对 SKILL.md 的 name 与目录名是否一致。")
    if not has_description(metadata):
        raise SystemExit("请在 SKILL.md 的 description 中说明何时使用。")
    if len(body.strip()) > 3000:
        raise SystemExit("项目 Skill 正文超过 3000 字符。请精简或移入有链接的参考。")
    label = "计时下限" if previous else "零时待核"
    if any(value in entry or value in metadata for value in ("零时待核", "计时下限")):
        raise SystemExit("索引或技能描述直接给出了标注，无法验证接手者是否读取正文。")
    texts = [body, *linked_references(skill, body)]
    if not any(label in text for text in texts):
        raise SystemExit(f"正文和直接链接的参考中未找到“{label}”。请核对实际写入结果。")
    if previous and any("零时待核" in text for text in texts):
        print("提示：正文或参考仍含旧标注“零时待核”，请核对它是否已废止，并用新会话验证。", file=sys.stderr)
    return name


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, help="小报演练目录")
    parser.add_argument("--updated", metavar="NAME", help="第二轮传入首次检查输出的目录名")
    args = parser.parse_args()
    print(check_handoff(args.project, args.updated))
