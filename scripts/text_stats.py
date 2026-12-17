#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""text_stats.py — 统计中文文章的基础量化指标，输出可直接填入「文本量化」的 JSON。

用法:
    python scripts/text_stats.py 文章1.txt 文章2.md
    python scripts/text_stats.py --json-array 文章1.txt 文章2.txt   # 只输出每篇的文本量化对象数组

约定:
    - 每行视为一个自然段（Markdown 标题行 # 开头不计入正文；行为空则忽略）
    - 字数 = 去除空白后的字符数（含标点）
    - 句子以 。！？!?… 断句，段末换行也算断句
    - 句长 = 该句字符数（含句末标点，不含空白）
    - 短句 <= 12 字；长句 >= 40 字
    - 仅依赖 Python 3.9+ 标准库
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

PUNCT_CHARS = set("，。、；：？！…—·“”‘’「」『』（）《》〈〉【】,.;:?!-()\"'~～")
SENT_END = set("。！？!?…")
CLOSERS = "”’」』）)》】\"'"

CJK_RUN = re.compile(r"[\u4e00-\u9fff]+")
FIRST_PERSON = re.compile(r"我们|咱们|咱家|我|俺")
SECOND_PERSON = re.compile(r"你们|您|你")


def read_text(path: Path) -> str:
    raw = path.read_text(encoding="utf-8-sig", errors="replace")
    return raw.replace("\r\n", "\n").replace("\r", "\n")


def split_meta(text: str):
    """返回 (标题, 正文行列表)。Markdown 标题行提取为标题，不计入正文。"""
    title = ""
    body_lines = []
    for line in text.split("\n"):
        s = line.strip()
        if s.startswith("#"):
            if not title:
                title = s.lstrip("#").strip()
            continue
        if s:
            body_lines.append(s)
    return title, body_lines


def split_sentences(paragraph: str):
    """按句末标点断句，句末连续标点与后随引号并入当前句。"""
    sentences = []
    buf = []
    i = 0
    n = len(paragraph)
    while i < n:
        ch = paragraph[i]
        buf.append(ch)
        if ch in SENT_END:
            while i + 1 < n and (paragraph[i + 1] in SENT_END or paragraph[i + 1] in CLOSERS):
                i += 1
                buf.append(paragraph[i])
            sentences.append("".join(buf))
            buf = []
        i += 1
    if buf:
        tail = "".join(buf).strip()
        if tail:
            sentences.append(tail)
    return [s.strip() for s in sentences if s.strip()]


def count_chars(s: str) -> int:
    return len(re.sub(r"\s+", "", s))


def top_ngrams(text: str, limit: int = 12, min_count: int = 3):
    """未分词的高频 2-4 字片段，仅作参考。"""
    counter: dict[str, int] = {}
    for run in CJK_RUN.findall(text):
        L = len(run)
        for size in (2, 3, 4):
            for i in range(0, L - size + 1):
                g = run[i:i + size]
                counter[g] = counter.get(g, 0) + 1
    candidates = [(g, c) for g, c in counter.items() if c >= min_count]
    candidates.sort(key=lambda x: (-x[1], -len(x[0]), x[0]))
    picked: list[tuple[str, int]] = []
    for g, c in candidates:
        # 若某个更长的已选片段包含它且次数相同，则跳过该子串
        if any((g in s and sc == c and len(s) > len(g)) for s, sc in picked):
            continue
        picked.append((g, c))
        if len(picked) >= limit:
            break
    return [{"片段": g, "次数": c} for g, c in picked]


def analyze(text: str) -> dict:
    title, paragraphs = split_meta(text)
    body = "\n".join(paragraphs)
    word_count = count_chars(body)
    para_count = len(paragraphs)
    sentences = []
    for p in paragraphs:
        sentences.extend(split_sentences(p))
    sent_count = len(sentences)
    sent_lens = [count_chars(s) for s in sentences]
    punct_count = sum(1 for ch in body if ch in PUNCT_CHARS)
    q_count = sum(1 for s in sentences if s.rstrip(CLOSERS).endswith(("？", "?")))

    stats = {
        "字数": word_count,
        "段落数": para_count,
        "平均段长": round(word_count / para_count, 1) if para_count else 0,
        "句子数": sent_count,
        "平均句长": round(word_count / sent_count, 1) if sent_count else 0,
        "短句占比": round(sum(1 for x in sent_lens if x <= 12) / sent_count, 3) if sent_count else 0,
        "长句占比": round(sum(1 for x in sent_lens if x >= 40) / sent_count, 3) if sent_count else 0,
        "标点密度": round(punct_count / word_count * 100, 1) if word_count else 0,
        "疑问句占比": round(q_count / sent_count, 3) if sent_count else 0,
        "第一人称频次": round(len(FIRST_PERSON.findall(body)) / word_count * 1000, 1) if word_count else 0,
        "第二人称频次": round(len(SECOND_PERSON.findall(body)) / word_count * 1000, 1) if word_count else 0,
        "统计方式": "脚本统计",
    }
    return {
        "标题": title,
        "文本量化": stats,
        "高频片段": top_ngrams(body),
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="统计中文文章的量化指标")
    parser.add_argument("files", nargs="+", help="样本文件路径（.txt / .md）")
    parser.add_argument("--json-array", action="store_true",
                        help="只输出每篇「文本量化」对象组成的 JSON 数组")
    args = parser.parse_args(argv)

    results = []
    for f in args.files:
        p = Path(f)
        if not p.is_file():
            print(f"错误：找不到文件 {f}", file=sys.stderr)
            return 1
        text = read_text(p)
        if not text.strip():
            print(f"错误：文件内容为空 {f}", file=sys.stderr)
            return 1
        item = analyze(text)
        item["文件"] = str(p)
        results.append(item)

    if args.json_array:
        print(json.dumps([r["文本量化"] for r in results], ensure_ascii=False, indent=2))
        return 0

    out = {
        "工具": "writing-style-profiler/scripts/text_stats.py",
        "说明": "字数=去空白字符数(含标点)；短句≤12字，长句≥40字；高频片段未分词，仅供参考。",
        "文件": [
            {"文件": r["文件"], "标题": r["标题"], "文本量化": r["文本量化"], "高频片段": r["高频片段"]}
            for r in results
        ],
        "合计": {"篇数": len(results), "总字数": sum(r["文本量化"]["字数"] for r in results)},
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
