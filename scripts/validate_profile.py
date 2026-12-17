#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""validate_profile.py — 校验「作者风格画像」JSON 是否符合 output-schema.md。

用法:
    python scripts/validate_profile.py 风格分析_xxx.json
    python scripts/validate_profile.py 风格分析_xxx.json --samples 文章1.txt 文章2.txt
        （加上 --samples 时，额外核对每条「原文例证」是否逐字出现在对应样本中）

退出码: 0 = 通过（允许有警告）；1 = 有错误或无法解析。仅依赖 Python 3.9+ 标准库。
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

SKILL_VERSION = "4.0.0"
TOP_KEYS = ["元信息", "作者风格概要", "跨文本恒定特征", "主题相关适应特征",
            "单篇详细分析", "风格变化分析", "综合模仿指南", "模仿速查卡"]
CONSTANT_GROUPS = {
    "思维特征": ["核心思维模式", "问题切入角度", "论证结构", "恒定思维模仿要点", "证据"],
    "表达意图": ["核心目的", "读者定位", "互动模式", "恒定意图模仿要点", "证据"],
    "结构框架": ["通用结构模式", "进展节奏", "首尾处理", "恒定结构模仿要点", "证据"],
    "语言风格": ["恒定句式特征", "核心词汇偏好", "标志性表达", "恒定语言模仿要点", "证据"],
}
NON_EMPTY_ARRAYS = {"required": True}
PLACEHOLDERS = [
    "与文章1相同", "其他文章分析", "关注点1", "特征词1", "特征词2", "修辞手法1", "修辞手法2",
    "标志性表达1", "核心意象1", "意象1", "意象2", "领域1", "领域2", "误区1", "误区2",
    "TODO", "待补充", "此处省略", "（略）", "同上", "占位",
]
GENERIC_REASONS = {"较正式", "正式", "中等", "适中", "一般", "较高", "较低", "高", "中", "低",
                   "很正式", "比较正式", "较口语", "口语化", "情感适中", "偏正式", "适中偏上"}
EVIDENCE_RE = re.compile(r"^文章([1-9][0-9]*)：「(.+)」$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
FRACTION_RE = re.compile(r"^([1-9][0-9]*)/([1-9][0-9]*)$")
ARTICLE_KEY_RE = re.compile(r"^文章[1-9][0-9]*$")


class Checker:
    def __init__(self):
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.evidence_refs: list[tuple[str, str]] = []  # (json路径, 例证字符串)

    def err(self, path: str, msg: str):
        self.errors.append(f"{path}: {msg}")

    def warn(self, path: str, msg: str):
        self.warnings.append(f"{path}: {msg}")


def is_int(v) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def is_num(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def check_keys(chk: Checker, obj, required, path, optional=()):
    """对象须为 dict；缺 required 报错；出现未定义键报错。"""
    if not isinstance(obj, dict):
        chk.err(path, f"应为对象，实际为 {type(obj).__name__}")
        return False
    missing = [k for k in required if k not in obj]
    extra = [k for k in obj if k not in required and k not in optional]
    if missing:
        chk.err(path, f"缺少字段 {missing}")
    if extra:
        chk.err(path, f"出现未定义字段 {extra}")
    return not missing


def check_text(chk: Checker, obj, key, path, min_len: int = 1, allow_empty: bool = False):
    p = f"{path}.{key}"
    if not isinstance(obj, dict) or key not in obj:
        return
    v = obj[key]
    if not isinstance(v, str):
        chk.err(p, f"应为字符串，实际为 {type(v).__name__}")
    elif not allow_empty and len(v.strip()) < min_len:
        chk.err(p, "为空或过短")


def check_str_list(chk: Checker, obj, key, path, min_items: int = 1, max_items: int | None = None):
    p = f"{path}.{key}"
    if not isinstance(obj, dict) or key not in obj:
        return
    v = obj[key]
    if not isinstance(v, list):
        chk.err(p, f"应为数组，实际为 {type(v).__name__}")
        return
    if len(v) < min_items:
        chk.err(p, f"数组至少 {min_items} 项，实际 {len(v)} 项")
    if max_items is not None and len(v) > max_items:
        chk.err(p, f"数组最多 {max_items} 项，实际 {len(v)} 项")
    for i, item in enumerate(v):
        if not isinstance(item, str) or not item.strip():
            chk.err(f"{p}[{i}]", "应为非空字符串")


def check_score(chk: Checker, obj, key, path):
    p = f"{path}.{key}"
    if not isinstance(obj, dict) or key not in obj:
        return
    v = obj[key]
    if not isinstance(v, dict):
        chk.err(p, '评分应为对象 {"score": 1-5 的整数, "依据": "..."}，不是字符串或数字')
        return
    check_keys(chk, v, ["score", "依据"], p)
    s = v.get("score")
    if not is_int(s) or not (1 <= s <= 5):
        chk.err(f"{p}.score", f"应为 1-5 的整数，实际为 {s!r}")
    r = v.get("依据")
    if isinstance(r, str) and r.strip() in GENERIC_REASONS:
        chk.err(f"{p}.依据", f"「{r.strip()}」过于笼统，需指向句长、标点、口语词等文本事实")
    elif not isinstance(r, str) or len(r.strip()) < 6:
        chk.err(f"{p}.依据", "依据缺失或过短（需一句指向文本事实的判定依据）")


def check_evidence(chk: Checker, obj, path, n_samples: int):
    p = f"{path}.证据"
    ev = obj.get("证据") if isinstance(obj, dict) else None
    if not isinstance(ev, dict):
        chk.err(p, "缺少证据对象")
        return
    check_keys(chk, ev, ["出现篇数", "原文例证"], p)
    frac = ev.get("出现篇数")
    if not isinstance(frac, str) or not FRACTION_RE.match(frac):
        chk.err(f"{p}.出现篇数", f'应为 "分子/分母" 格式（如 "4/5"），实际为 {frac!r}')
    else:
        k, d = (int(x) for x in frac.split("/"))
        if k > d:
            chk.err(f"{p}.出现篇数", f"分子 {k} 大于分母 {d}")
        if d > n_samples:
            chk.err(f"{p}.出现篇数", f"分母 {d} 超过样本数 {n_samples}")
        if n_samples == 1:
            if not (k == 1 and d == 1):
                chk.err(f"{p}.出现篇数", "单篇样本应写 1/1")
        else:
            if d < 2:
                chk.err(f"{p}.出现篇数", "多篇样本的分母至少为 2")
            elif k / d < 2 / 3 - 1e-9:
                chk.err(f"{p}.出现篇数", f"{frac} 未达恒定阈值 2/3（需 ≥ ⌈2n/3⌉ 篇）")
            if d < n_samples:
                chk.warn(f"{p}.出现篇数", f"分母 {d} 小于样本数 {n_samples}（仅选了部分样本判定，需在置信度说明写明）")
    refs = ev.get("原文例证")
    if not isinstance(refs, list):
        chk.err(f"{p}.原文例证", "应为数组")
        return
    if not (2 <= len(refs) <= 4):
        chk.err(f"{p}.原文例证", f"应为 2-4 条，实际 {len(refs)} 条")
    for i, ref in enumerate(refs):
        if not isinstance(ref, str) or not EVIDENCE_RE.match(ref):
            chk.err(f"{p}.原文例证[{i}]", '格式应为 文章N：「逐字原文」')
        else:
            m = EVIDENCE_RE.match(ref)
            idx = int(m.group(1))
            if not (1 <= idx <= n_samples):
                chk.err(f"{p}.原文例证[{i}]", f"引用的文章{idx} 不在样本范围内（共 {n_samples} 篇）")
            chk.evidence_refs.append((f"{p}.原文例证[{i}]", ref))


def check_meta(chk: Checker, meta) -> int:
    p = "元信息"
    if not check_keys(chk, meta, ["技能版本", "分析日期", "样本数量", "样本清单", "证据充分度", "置信度说明"], p):
        return 0
    if meta.get("技能版本") != SKILL_VERSION:
        chk.err(f"{p}.技能版本", f'应为 "{SKILL_VERSION}"，实际为 {meta.get("技能版本")!r}')
    d = meta.get("分析日期")
    if not isinstance(d, str) or not DATE_RE.match(d):
        chk.err(f"{p}.分析日期", f"应为 YYYY-MM-DD，实际为 {d!r}")
    n = meta.get("样本数量")
    if not is_int(n) or n < 1:
        chk.err(f"{p}.样本数量", f"应为 ≥1 的整数，实际为 {n!r}")
        n = 0
    lst = meta.get("样本清单")
    if not isinstance(lst, list) or not lst:
        chk.err(f"{p}.样本清单", "应为非空数组")
        return n
    if n and len(lst) != n:
        chk.err(f"{p}.样本清单", f"长度 {len(lst)} 与样本数量 {n} 不一致")
    seen = []
    for i, it in enumerate(lst):
        ip = f"{p}.样本清单[{i}]"
        if not check_keys(chk, it, ["编号", "标题或来源", "主题类型", "字数"], ip):
            continue
        code = it.get("编号")
        if not isinstance(code, str) or not ARTICLE_KEY_RE.match(code):
            chk.err(f"{ip}.编号", f"应形如 文章1，实际为 {code!r}")
        else:
            seen.append(code)
        check_text(chk, it, "标题或来源", ip)
        check_text(chk, it, "主题类型", ip)
        wc = it.get("字数")
        if not is_int(wc) or wc < 1:
            chk.err(f"{ip}.字数", f"应为正整数，实际为 {wc!r}")
    if n and seen != [f"文章{i}" for i in range(1, n + 1)]:
        chk.err(f"{p}.样本清单", f"编号应依次为 文章1…文章{n}，实际为 {seen}")
    if meta.get("证据充分度") not in ("高", "中", "低"):
        chk.err(f"{p}.证据充分度", f'应为 "高"/"中"/"低"，实际为 {meta.get("证据充分度")!r}')
    check_text(chk, meta, "置信度说明", p, min_len=6)
    # 充分度与样本数一致性
    if n == 1 and meta.get("证据充分度") != "低":
        chk.err(f"{p}.证据充分度", '单篇样本必须标 "低"')
    if n == 2 and meta.get("证据充分度") == "高":
        chk.err(f"{p}.证据充分度", '2 篇样本最高标 "中"')
    return n


def check_article(chk: Checker, art, path):
    if not check_keys(chk, art, ["宏观风格", "微观风格", "文本量化"], path):
        return
    # ---- 宏观风格
    mp = f"{path}.宏观风格"
    macro = art.get("宏观风格")
    if check_keys(chk, macro, ["思维模式", "价值取向", "表达意图", "风格定位", "整体架构"], mp):
        blocks = {
            "思维模式": ["思维结构", "思考方式", "观察视角"],
            "价值取向": ["核心关注", "评价标准", "立场倾向"],
            "表达意图": ["写作目的", "预期效果", "读者关系"],
            "风格定位": ["文体归属", "风格流派", "典范参照"],
            "整体架构": ["结构模式", "发展脉络", "主次安排"],
        }
        for blk, fields in blocks.items():
            bp = f"{mp}.{blk}"
            b = macro.get(blk)
            if not check_keys(chk, b, fields, bp):
                continue
            for f in fields:
                if f in ("核心关注",):
                    check_str_list(chk, b, f, bp, min_items=1, max_items=6)
                else:
                    check_text(chk, b, f, bp)
    # ---- 微观风格
    up = f"{path}.微观风格"
    micro = art.get("微观风格")
    req = ["language", "structure", "narrative", "emotion", "thinking", "uniqueness", "cultural", "rhythm"]
    if check_keys(chk, micro, req, up):
        lp = f"{up}.language"
        lang = micro.get("language")
        if check_keys(chk, lang, ["sentence_pattern", "word_choice", "rhetoric"], lp):
            check_str_list(chk, lang, "sentence_pattern", lp, 1, 6)
            check_str_list(chk, lang, "rhetoric", lp, 1, 6)
            wp = f"{lp}.word_choice"
            wc = lang.get("word_choice")
            if check_keys(chk, wc, ["formality_level", "preferred_words", "avoided_words"], wp):
                check_score(chk, wc, "formality_level", wp)
                check_str_list(chk, wc, "preferred_words", wp, 2, 12)
                check_str_list(chk, wc, "avoided_words", wp, 0, 8)
        sp = f"{up}.structure"
        if check_keys(chk, micro.get("structure"), ["paragraph_length", "transition_style", "hierarchy_pattern"], sp):
            for f in ("paragraph_length", "transition_style", "hierarchy_pattern"):
                check_text(chk, micro["structure"], f, sp)
        np_ = f"{up}.narrative"
        if check_keys(chk, micro.get("narrative"), ["perspective", "time_sequence", "narrator_attitude"], np_):
            for f in ("perspective", "time_sequence", "narrator_attitude"):
                check_text(chk, micro["narrative"], f, np_)
        ep = f"{up}.emotion"
        if check_keys(chk, micro.get("emotion"), ["intensity", "expression_style", "tone"], ep):
            check_score(chk, micro["emotion"], "intensity", ep)
            for f in ("expression_style", "tone"):
                check_text(chk, micro["emotion"], f, ep)
        tp = f"{up}.thinking"
        if check_keys(chk, micro.get("thinking"), ["logic_pattern", "depth", "rhythm"], tp):
            check_score(chk, micro["thinking"], "depth", tp)
            for f in ("logic_pattern", "rhythm"):
                check_text(chk, micro["thinking"], f, tp)
        unp = f"{up}.uniqueness"
        if check_keys(chk, micro.get("uniqueness"), ["signature_phrases", "imagery_system"], unp):
            check_str_list(chk, micro["uniqueness"], "signature_phrases", unp, 1, 10)
            check_str_list(chk, micro["uniqueness"], "imagery_system", unp, 0, 8)
        cp = f"{up}.cultural"
        if check_keys(chk, micro.get("cultural"), ["allusions", "knowledge_domains"], cp):
            check_str_list(chk, micro["cultural"], "allusions", cp, 0, 6)
            check_str_list(chk, micro["cultural"], "knowledge_domains", cp, 1, 6)
        rp = f"{up}.rhythm"
        if check_keys(chk, micro.get("rhythm"), ["syllable_pattern", "pause_pattern", "tempo"], rp):
            for f in ("syllable_pattern", "pause_pattern", "tempo"):
                check_text(chk, micro["rhythm"], f, rp)
    # ---- 文本量化
    qp = f"{path}.文本量化"
    q = art.get("文本量化")
    q_fields = ["字数", "段落数", "平均段长", "句子数", "平均句长", "短句占比", "长句占比",
                "标点密度", "疑问句占比", "第一人称频次", "第二人称频次", "统计方式"]
    if check_keys(chk, q, q_fields, qp):
        for f in ("字数", "段落数", "句子数"):
            if not is_int(q.get(f)) or q.get(f, 0) < 1:
                chk.err(f"{qp}.{f}", f"应为正整数，实际为 {q.get(f)!r}")
        for f in ("平均段长", "平均句长", "标点密度", "第一人称频次", "第二人称频次"):
            if not is_num(q.get(f)) or q.get(f, -1) < 0:
                chk.err(f"{qp}.{f}", f"应为非负数字（不带单位），实际为 {q.get(f)!r}")
        for f in ("短句占比", "长句占比", "疑问句占比"):
            if not is_num(q.get(f)) or not (0 <= q.get(f, -1) <= 1):
                chk.err(f"{qp}.{f}", f"应为 0-1 的小数，实际为 {q.get(f)!r}")
        if q.get("统计方式") not in ("脚本统计", "估算"):
            chk.err(f"{qp}.统计方式", f'应为 "脚本统计" 或 "估算"，实际为 {q.get("统计方式")!r}')


def scan_placeholders(chk: Checker, node, path="") -> None:
    if isinstance(node, dict):
        for k, v in node.items():
            scan_placeholders(chk, v, f"{path}.{k}" if path else str(k))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            scan_placeholders(chk, v, f"{path}[{i}]")
    elif isinstance(node, str):
        for token in PLACEHOLDERS:
            if token in node:
                chk.err(path, f"疑似占位/省略文字「{token}」")
                break
        if node.strip() in ("略", "无", "...", "……"):
            chk.warn(path, f"内容过简：{node!r}")


def validate(data, raw_text: str, samples: list[str] | None) -> Checker:
    chk = Checker()
    # 原始文本层面的注释检查
    for ln, line in enumerate(raw_text.splitlines(), 1):
        s = line.strip()
        if s.startswith("//") or s.startswith("/*"):
            chk.err(f"第 {ln} 行", "JSON 中不允许注释")
    if not isinstance(data, dict):
        chk.err("$", "顶层应为对象")
        return chk

    missing = [k for k in TOP_KEYS if k not in data]
    extra = [k for k in data if k not in TOP_KEYS]
    if missing:
        chk.err("$", f"缺少顶层块 {missing}")
    if extra:
        chk.err("$", f"出现未定义的顶层块 {extra}")
    if missing:
        return chk

    n = check_meta(chk, data.get("元信息"))
    summary = data.get("作者风格概要")
    if check_keys(chk, summary, ["风格核心定义", "风格稳定性", "风格适应性", "风格独特性"], "作者风格概要"):
        for f in ("风格核心定义", "风格稳定性", "风格适应性", "风格独特性"):
            check_text(chk, summary, f, "作者风格概要", min_len=4)

    const = data.get("跨文本恒定特征")
    if check_keys(chk, const, list(CONSTANT_GROUPS.keys()), "跨文本恒定特征"):
        for grp, fields in CONSTANT_GROUPS.items():
            gp = f"跨文本恒定特征.{grp}"
            g = const.get(grp)
            if check_keys(chk, g, fields, gp):
                for f in fields[:-1]:
                    check_text(chk, g, f, gp, min_len=4)
                check_evidence(chk, g, gp, n)

    adapt = data.get("主题相关适应特征")
    if not isinstance(adapt, dict) or not adapt:
        chk.err("主题相关适应特征", "应为非空对象（至少 1 个主题）")
    else:
        valid_codes = {f"文章{i}" for i in range(1, max(n, 1) + 1)}
        for topic, val in adapt.items():
            tpth = f"主题相关适应特征.{topic}"
            if topic in ("主题类型A", "主题类型B", "主题类型", "主题1"):
                chk.err(tpth, "主题键名应替换为真实主题名，不能保留占位名")
            if not check_keys(chk, val, ["涉及样本", "适应性思维特征", "适应性结构特征", "适应性语言特征", "适应性模仿要点"], tpth):
                continue
            samples_ref = val.get("涉及样本")
            if not isinstance(samples_ref, list) or not samples_ref:
                chk.err(f"{tpth}.涉及样本", "应为非空数组，如 [\"文章1\"]")
            else:
                for s in samples_ref:
                    if s not in valid_codes:
                        chk.err(f"{tpth}.涉及样本", f"{s!r} 不是有效的文章编号")
            for f in ("适应性思维特征", "适应性结构特征", "适应性语言特征", "适应性模仿要点"):
                check_text(chk, val, f, tpth, min_len=4)

    singles = data.get("单篇详细分析")
    if not isinstance(singles, dict) or not singles:
        chk.err("单篇详细分析", "应为非空对象")
    else:
        expected = {f"文章{i}" for i in range(1, max(n, 1) + 1)}
        if set(singles.keys()) != expected:
            chk.err("单篇详细分析", f"键应为 {sorted(expected)}，实际为 {sorted(singles.keys())}")
        name_to_count = {}
        lst = data.get("元信息", {}).get("样本清单", []) if isinstance(data.get("元信息"), dict) else []
        for it in lst if isinstance(lst, list) else []:
            if isinstance(it, dict) and isinstance(it.get("编号"), str) and is_int(it.get("字数")):
                name_to_count[it["编号"]] = it["字数"]
        for code, art in singles.items():
            ap = f"单篇详细分析.{code}"
            check_article(chk, art, ap)
            if isinstance(art, dict) and isinstance(art.get("文本量化"), dict):
                q = art["文本量化"]
                declared = name_to_count.get(code)
                actual = q.get("字数")
                if declared is not None and is_int(actual):
                    if q.get("统计方式") == "脚本统计" and declared != actual:
                        chk.err(f"{ap}.文本量化.字数", f"脚本统计下应与 样本清单.字数({declared}) 一致，实际 {actual}")
                    elif q.get("统计方式") == "估算" and abs(declared - actual) > max(30, 0.05 * max(declared, 1)):
                        chk.warn(f"{ap}.文本量化.字数", f"估算字数 {actual} 与样本清单 {declared} 相差较大，请统一")

    change = data.get("风格变化分析")
    if check_keys(chk, change, ["主题影响", "受众影响", "风格进化", "核心不变"], "风格变化分析"):
        for f in ("主题影响", "受众影响", "风格进化", "核心不变"):
            check_text(chk, change, f, "风格变化分析", min_len=4)

    guide = data.get("综合模仿指南")
    gp = "综合模仿指南"
    if check_keys(chk, guide, ["风格核心要素", "模仿优先级", "模仿步骤", "主题适配策略", "常见模仿误区"], gp):
        check_str_list(chk, guide, "风格核心要素", gp, 3, 5)
        pp = f"{gp}.模仿优先级"
        if check_keys(chk, guide.get("模仿优先级"), ["必备元素", "重要元素", "可选元素"], pp):
            for f in ("必备元素", "重要元素", "可选元素"):
                check_str_list(chk, guide["模仿优先级"], f, pp, 1, 8)
        stp = f"{gp}.模仿步骤"
        steps = guide.get("模仿步骤")
        if not isinstance(steps, list) or len(steps) != 6:
            chk.err(stp, f"应为恰好 6 项的数组，实际 {len(steps) if isinstance(steps, list) else type(steps).__name__}")
        else:
            for i, st in enumerate(steps, 1):
                sp_ = f"{stp}[{i - 1}]"
                if not check_keys(chk, st, ["步骤", "名称", "做法", "自检"], sp_):
                    continue
                if st.get("步骤") != i:
                    chk.err(f"{sp_}.步骤", f"应依次为 {i}，实际为 {st.get('步骤')!r}")
                for f in ("名称", "做法", "自检"):
                    check_text(chk, st, f, sp_, min_len=2)
        tp = f"{gp}.主题适配策略"
        if check_keys(chk, guide.get("主题适配策略"), ["新主题应用", "领域迁移", "风格保真度"], tp):
            for f in ("新主题应用", "领域迁移", "风格保真度"):
                check_text(chk, guide["主题适配策略"], f, tp, min_len=4)
        mp_ = f"{gp}.常见模仿误区"
        mistakes = guide.get("常见模仿误区")
        if not isinstance(mistakes, list) or not (2 <= len(mistakes) <= 5):
            chk.err(mp_, "应为 2-5 项的数组")
        else:
            for i, m in enumerate(mistakes):
                mp_i = f"{mp_}[{i}]"
                if check_keys(chk, m, ["误区", "规避方法"], mp_i):
                    check_text(chk, m, "误区", mp_i, min_len=4)
                    check_text(chk, m, "规避方法", mp_i, min_len=4)

    card = data.get("模仿速查卡")
    cp = "模仿速查卡"
    if check_keys(chk, card, ["必备元素", "标志性句式", "高频词类", "明确禁忌", "一句话口诀"], cp):
        for f in ("必备元素", "标志性句式", "高频词类", "明确禁忌"):
            check_str_list(chk, card, f, cp, 1, 8)
        kou = card.get("一句话口诀")
        if not isinstance(kou, str) or not (8 <= len(kou.strip()) <= 60):
            chk.err(f"{cp}.一句话口诀", "应为 8-60 字的一句话")

    scan_placeholders(chk, data)

    # 原文例证逐字核对
    if samples is not None and chk.evidence_refs:
        if len(samples) != n:
            chk.err("--samples", f"提供了 {len(samples)} 个样本文件，与 样本数量 {n} 不一致，跳过例证核对")
        else:
            norm = [re.sub(r"\s+", "", s) for s in samples]
            for pth, ref in chk.evidence_refs:
                m = EVIDENCE_RE.match(ref)
                idx = int(m.group(1)) - 1
                quote = re.sub(r"\s+", "", m.group(2))
                if quote not in norm[idx]:
                    chk.err(pth, f"例证未在 文章{idx + 1} 中逐字找到：{ref}")
    return chk


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="校验作者风格画像 JSON")
    parser.add_argument("json_file", help="待校验的 JSON 文件路径")
    parser.add_argument("--samples", nargs="*", default=None,
                        help="样本原文文件，按 文章1、文章2… 顺序提供，用于逐字核对原文例证")
    args = parser.parse_args(argv)

    path = Path(args.json_file)
    if not path.is_file():
        print(f"✗ 找不到文件：{args.json_file}")
        return 1
    raw = path.read_text(encoding="utf-8-sig")
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as e:
        print("✗ JSON 解析失败：")
        print(f"  第 {e.lineno} 行第 {e.colno} 列：{e.msg}")
        print("  常见原因：有 // 注释、尾随逗号、字符串里有未转义的引号或换行。")
        return 1

    samples = None
    if args.samples:
        samples = []
        for s in args.samples:
            sp = Path(s)
            if not sp.is_file():
                print(f"✗ 找不到样本文件：{s}")
                return 1
            samples.append(sp.read_text(encoding="utf-8-sig"))

    chk = validate(data, raw, samples)

    n = data.get("元信息", {}).get("样本数量") if isinstance(data, dict) and isinstance(data.get("元信息"), dict) else "?"
    print(f"校验对象：{path.name}（样本数：{n}）")
    if chk.warnings:
        print(f"\n⚠ 警告 {len(chk.warnings)} 条：")
        for w in chk.warnings:
            print(f"  - {w}")
    if chk.errors:
        print(f"\n✗ 错误 {len(chk.errors)} 条：")
        for e in chk.errors:
            print(f"  - {e}")
        print("\n结果：未通过。修正上述错误后重新校验。")
        return 1
    print("\n✅ 通过：结构、类型、阈值、占位符检查均无错误" + ("，原文例证已逐字核对" if samples else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
