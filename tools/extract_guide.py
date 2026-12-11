"""从指导书 PDF 提取原文，按实验切块。

策略：
- 代码块在 PDF 中以 python / html / text / bat 围栏行或“参考骨架（…）：”引导，
  进入代码模式后保留换行，遇到“检查点/说明/3.x”等正文再退出。
- 其余文本按行合并成段落；编号项、“标签：值”短行单独成列表项。
"""

import json
import os
import re

import pymupdf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PDF_CANDIDATES = [
    os.path.join(ROOT, "生物医学数据库实验指导书 - 2026.pdf"),
    r"E:\生物医学数据库实验指导书 - 2026.pdf",
]
PDF = next((p for p in PDF_CANDIDATES if os.path.exists(p)), PDF_CANDIDATES[0])
OUT = os.path.join(ROOT, "docs", "_guide_text.json")

SECTIONS = [
    ("lab5", "实验五", 1, 7),
    ("lab6", "实验六", 8, 11),
    ("lab7", "实验七", 12, 16),
    ("lab8", "实验八", 17, 21),
]

LANGS = ("python", "html", "text", "bat", "sql", "bash")
BULLET_CHARS = "\uf0b7•·"

H2 = re.compile(r"^[一二三四五六七八九十]+、")
H3 = re.compile(r"^\d+\.\d+\s")
H1 = re.compile(r"^实验[五六七八]")

PROSE_START = re.compile(
    r"^("
    r"检查点|本实验|说明[：:]|注意[：:]|关于|"
    r"[一二三四五六七八九十]+、|\d+\.\d+\s|实验[五六七八]|"
    r"参考骨架|参考命令|参考代码|常见问题排查|"
    r"部署方案说明|实现要求|每完成"
    r")"
)

CODE_LEAD = ("参考骨架", "参考命令", "参考代码")


def clean(text):
    for ch in BULLET_CHARS:
        text = text.replace(ch, "")
    return text.strip()


def split_inline_markers(text):
    """PDF 有时把“检查点 / 常见问题排查 / 表头”并进上一句，这里拆成独立行。"""
    parts = re.split(r"(?=检查点\d)|(?=常见问题排查)|(?=现象可能原因)", text)
    return [p.strip() for p in parts if p.strip()]


def page_lines(page):
    out = []
    for block in page.get_text("dict").get("blocks", []):
        if block.get("type") != 0:
            continue
        for line in block.get("lines", []):
            text = "".join(s.get("text", "") for s in line.get("spans", [])).strip()
            if text:
                out.extend(split_inline_markers(text))
    return out


def split_lang_prefix(line):
    for lang in LANGS:
        if line.startswith(lang) and len(line) > len(lang) and line[len(lang)] in "/│├└#<":
            return lang, line[len(lang):]
    return None, line


def is_item(line):
    if len(line) > 200:
        return False
    idx = line.find("：")
    if 0 <= idx <= 8 and "。" not in line[:idx] and line[-1:] not in "。？":
        return True
    return False


def build_blocks(lines):
    blocks = []
    buf = []
    code_lines = []
    in_code = False
    pending_code = False

    def flush_para():
        if buf:
            blocks.append({"kind": "p", "text": "".join(buf).strip()})
            buf.clear()

    def flush_code():
        nonlocal in_code
        if code_lines:
            blocks.append({"kind": "code", "text": "\n".join(code_lines)})
            code_lines.clear()
        in_code = False

    for raw in lines:
        line = clean(raw)
        if not line:
            continue

        # 上一行的续行（括号补充说明）
        if line.startswith("（") and blocks and not buf and blocks[-1]["kind"] == "li":
            blocks[-1]["text"] += line
            continue

        # 目录树：整棵树被压成一行
        if "biomed_web/" in line and "├" in line:
            flush_para()
            flush_code()
            blocks.append({"kind": "tree_placeholder", "text": "tree"})
            continue

        lang, rest = split_lang_prefix(line)
        if line in LANGS or lang:
            flush_para()
            in_code = True
            if rest and rest != line:
                code_lines.append(rest)
            continue

        if line.startswith(CODE_LEAD) and line.endswith("："):
            flush_para()
            blocks.append({"kind": "p", "text": line})
            pending_code = True
            continue

        if pending_code and not PROSE_START.match(line):
            in_code = True
            pending_code = False

        if in_code:
            if PROSE_START.match(line):
                flush_code()
            else:
                code_lines.append(line)
                continue

        if H1.match(line) and len(line) < 60:
            flush_para()
            blocks.append({"kind": "h1", "text": re.sub(r"^(实验[五六七八])", r"\1　", line)})
            continue
        if H2.match(line) and len(line) < 40:
            flush_para()
            blocks.append({"kind": "h2", "text": line})
            continue
        if H3.match(line) and len(line) < 70:
            flush_para()
            blocks.append({"kind": "h3", "text": line})
            continue

        if re.fullmatch(r"\d+\.", line):
            flush_para()
            buf.append(line + " ")
            continue

        if re.match(r"^\d+\.\s", line) or is_item(line):
            flush_para()
            blocks.append({"kind": "li", "text": line})
            continue

        buf.append(line)

    flush_para()
    flush_code()
    return blocks


def post_fix(blocks):
    out = []
    for b in blocks:
        if (
            out
            and b["kind"] == "p"
            and out[-1]["kind"] in ("p", "li")
            and out[-1]["text"][-1:] not in "。！？：；"
            and not PROSE_START.match(b["text"])
        ):
            out[-1]["text"] += b["text"]
            continue
        out.append(b)

    fixed = []
    i = 0
    while i < len(out):
        b = out[i]
        text = b["text"]
        if b["kind"] == "p" and re.fullmatch(r"\d+\.", text.strip()) and i + 1 < len(out):
            fixed.append({"kind": "li", "text": text.strip() + " " + out[i + 1]["text"]})
            i += 2
            continue
        if b["kind"] in ("p", "li") and text.startswith("检查点"):
            b["kind"] = "callout"
        fixed.append(b)
        i += 1
    return fixed


def replace_problem_spots(blocks):
    """PDF 里表格会被压平，换成占位符；并丢掉表格残留的碎片。"""
    out = []
    skipping = False
    faq_index = 0
    for b in blocks:
        text = b["text"]
        if text.startswith("常见问题排查"):
            faq_index += 1
            out.append({"kind": "h3", "text": "常见问题排查"})
            out.append({"kind": "table_placeholder", "text": "faq%d" % faq_index})
            skipping = True
            continue
        if skipping:
            # 表格碎片直到下一个真正的正文块（检查点 / 二级标题 / 非“排查”小标题）才结束
            if b["kind"] == "h2" or text.startswith("检查点"):
                skipping = False
            elif b["kind"] == "h3" and "排查" not in text:
                skipping = False
            else:
                continue
        out.append(b)
    return out


def main():
    doc = pymupdf.open(PDF)
    data = {}
    for key, title, start, end in SECTIONS:
        lines = []
        for i in range(start - 1, end):
            lines.extend(page_lines(doc[i]))
        blocks = build_blocks(lines)
        blocks = post_fix(blocks)
        blocks = replace_problem_spots(blocks)
        data[key] = {"title": title, "blocks": blocks}

    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=1)

    for key in data:
        kinds = {}
        for b in data[key]["blocks"]:
            kinds[b["kind"]] = kinds.get(b["kind"], 0) + 1
        print(key, len(data[key]["blocks"]), kinds)


if __name__ == "__main__":
    main()
