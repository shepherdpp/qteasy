# coding=utf-8
# ======================================
# File:     test_commit_gate_step1_docs.py
# Author:   Jackie PENG
# Contact:  jackie.pengzhao@gmail.com
# Created:  2026-11-10
# Desc:
#   提交门闸第一步的文档契约。只读本计划列出的 Markdown，
#   不断言运行时槽值，也不扫描仓库其余文件或 compile 生成物。
# ======================================

import unittest
from pathlib import Path
from typing import List, Tuple


ROOT = Path(__file__).resolve().parents[1]
HEADING = "## §2.1 填槽互斥"
HYBRID = "knowledge/domain/qteasy-ai-hybrid-planner.md"
CHECKLIST = "knowledge/runlog/qteasy-ai-commit-gate-step1-2026-11.md"

# 九句只允许出现在 Hybrid Planner §2.1。比对前把换行收成一个空格。
NINE: Tuple[str, ...] = (
    "有模型时，填槽只由受协议约束的模型输出解释。启发式不参与解析，只提供模板：协议、合法值、作家可引用的字段、降级句子的骨架。",
    "没有模型时，启发式接手同一件填槽。口语允许误差。",
    "宪法在解释之前，两种模式都做：不安全请求、同一句里两件以上高风险、实盘不自动执行。",
    "解释之后做共用校验：类型、合法边、必填、权重长度、交易所后缀和单一别名。这两段都不因有模型而关掉。",
    "有模型时关掉的，是填槽之前认定标的、频率、权重、基准的那次抽取。交易所后缀和单一别名留在共用校验。",
    "模型输出缺字段、类型不对或格式不合法时，槽保持未完成并澄清。退回启发式由第二步废除。",
    "菜谱在投影之前的预写到第三步才收。第二步还不删除这份预写。",
    "合法且填满只承诺调用形式能跑。数据足够时应当跑完。不保证已经理解对用户意图。",
    "同一句里两件以上高风险仍是澄清，不依次执行。",
)

# 不能作为还在生效的规则出现。允许的形式只有废除句加「现在改走填槽互斥」。
RETIRED: Tuple[str, ...] = (
    "抽槽 prompt（规则优先）",
    "没有 Provider，或输出非法、类型不对，退回启发式",
    "退回现有启发式",
    "接受不全",
)
ABOLISH_MARKS: Tuple[str, ...] = (
    "此句由第二步废除",
    "退回启发式由第二步废除",
)
NOW_EXCLUSIVE = "现在改走填槽互斥"
# 废除说明必须紧跟旧句，不能只出现在同一大段的别处。
RETIRED_WINDOW = 30

# 旧句扫描与九句排他的范围。对照清单另测，不把引用旧句当成现行规范。
SCAN_FILES: Tuple[str, ...] = (
    HYBRID,
    "knowledge/decisions/qteasy-ai-0.4-slot-from-graph.md",
    "knowledge/domain/qteasy-ai-0.4-l1-catalog.md",
    ".cursor/plans/qteasy_ai_0.4_tutorial_hp.plan.md",
    "knowledge/decisions/qteasy-ai-agent-runtime-spine.md",
    "knowledge/domain/qteasy-ai-human-card.md",
    ".cursor/plans/qteasy_ai_top_level_design.plan.md",
    "knowledge/decisions/qteasy-ai-heuristic-vs-llm-ceiling.md",
    ".cursor/plans/qteasy_ai_skills_layer_0a1b2c3d.plan.md",
    ".cursor/rules/20-domain-qteasy-ai-hybrid-planner.mdc",
    ".cursor/rules/20-domain-qteasy-ai-agent-runtime.mdc",
    ".cursor/rules/20-domain-qteasy-ai-human-card.mdc",
    "knowledge/runlog/qteasy-ai-commit-gate-2026-11.md",
    "knowledge/runlog/qteasy-ai-commit-gate-closeout-2026-11.md",
)
NO_SECOND_COPY: Tuple[str, ...] = (
    "knowledge/decisions/qteasy-ai-agent-runtime-spine.md",
    ".cursor/plans/qteasy_ai_top_level_design.plan.md",
    "knowledge/decisions/qteasy-ai-0.4-slot-from-graph.md",
    "knowledge/domain/qteasy-ai-0.4-l1-catalog.md",
    ".cursor/plans/qteasy_ai_0.4_tutorial_hp.plan.md",
)
POINTER_FILES: Tuple[str, ...] = (
    "knowledge/decisions/qteasy-ai-agent-runtime-spine.md",
    "knowledge/decisions/qteasy-ai-0.4-slot-from-graph.md",
    "knowledge/domain/qteasy-ai-0.4-l1-catalog.md",
    ".cursor/plans/qteasy_ai_0.4_tutorial_hp.plan.md",
)
DEFERRED: Tuple[Tuple[str, str], ...] = (
    ("运行时仍先抽取", "第二步"),
    ("菜谱预写仍在", "第三步"),
    ("开放图漏检", "第四步"),
    ("卡片改写基准", "第五步"),
)


def collapse_ws(text: str) -> str:
    """把换行和连续空白收成一个空格，便于子串比对。"""
    return " ".join(text.split())


def read_rel(rel: str) -> str:
    """读取仓库内的相对路径。文件必须存在。"""
    path = ROOT / rel
    return path.read_text(encoding="utf-8")


def paragraphs(text: str) -> List[str]:
    """按空行分段，段内空白折叠。"""
    blocks: List[List[str]] = []
    current: List[str] = []
    for line in text.splitlines():
        if line.strip() == "":
            if current:
                blocks.append(current)
                current = []
        else:
            current.append(line)
    if current:
        blocks.append(current)
    return [collapse_ws("\n".join(block)) for block in blocks]


def section_fill_exclusive(text: str) -> str:
    """取出 §2.1 填槽互斥，直到下一个同级标题。"""
    lines = text.splitlines()
    start = None
    for index, line in enumerate(lines):
        if line.strip() == HEADING:
            start = index
            break
    if start is None:
        raise AssertionError("missing heading: " + HEADING)
    end = len(lines)
    for index in range(start + 1, len(lines)):
        if lines[index].startswith("## "):
            end = index
            break
    return "\n".join(lines[start:end])


def section_between(text: str, start_heading: str, end_prefix: str) -> str:
    """取出从 start_heading 到下一个以 end_prefix 开头的标题之前的正文。"""
    lines = text.splitlines()
    start = None
    for index, line in enumerate(lines):
        if line.strip() == start_heading:
            start = index
            break
    if start is None:
        raise AssertionError("missing heading: " + start_heading)
    end = len(lines)
    for index in range(start + 1, len(lines)):
        if lines[index].startswith(end_prefix):
            end = index
            break
    return "\n".join(lines[start:end])


class TestCommitGateStep1Docs(unittest.TestCase):
    """第一步文档对齐：谁解释、谁校验，只在列出的文件里核对。"""

    def test_nine_sentences_only_in_section_21(self) -> None:
        """九句在 §2.1，且不在该节以外，也不在其余设计正文里再写一套。"""
        print("\n[填槽互斥九句] 只应出现在 Hybrid Planner §2.1")
        hybrid = read_rel(HYBRID)
        section = collapse_ws(section_fill_exclusive(hybrid))
        print(" section head:", section[:180])
        for sentence in NINE:
            print(" in §2.1:", sentence[:36], sentence in section)
            self.assertIn(sentence, section)
        before, _, after = hybrid.partition(HEADING)
        # after 从标题后的正文开始。去掉本节，拼回下一个 ## 标题。
        if "\n## " in after:
            outside = before + "\n## " + after.split("\n## ", 1)[1]
        else:
            outside = before
        outside_flat = collapse_ws(outside)
        for sentence in NINE:
            print(" outside §2.1:", sentence[:24], sentence in outside_flat)
            self.assertNotIn(sentence, outside_flat)
        for rel in NO_SECOND_COPY:
            flat = collapse_ws(read_rel(rel))
            for sentence in NINE:
                self.assertNotIn(sentence, flat, rel)

    def test_retired_sentences_are_not_current_rules(self) -> None:
        """旧句每次出现，紧随其后都必须写明由第二步废除，并且现在改走填槽互斥。"""
        print("\n[废除句] 旧规范不能再当现行规则")
        for rel in SCAN_FILES:
            flat = collapse_ws(read_rel(rel))
            for phrase in RETIRED:
                start = flat.find(phrase)
                while start != -1:
                    end = start + len(phrase)
                    window = flat[end:end + RETIRED_WINDOW]
                    print(" retired in", rel, ":", phrase)
                    print(" following:", window)
                    marked = any(mark in window for mark in ABOLISH_MARKS)
                    self.assertTrue(marked, rel + " keeps a current rule: " + phrase)
                    self.assertIn(NOW_EXCLUSIVE, window, rel)
                    start = flat.find(phrase, end)

    def test_classification_rules_stay_before_section_21(self) -> None:
        """H′ 三条分类规则留在 §2.1 之前，不被填槽互斥替换。"""
        print("\n[分类互斥] Mode-D 跳过 gold_lock，conflicts.json 引擎停用")
        hybrid = read_rel(HYBRID)
        self.assertIn(HEADING, hybrid)
        before = hybrid.split(HEADING, 1)[0]
        flat = collapse_ws(before)
        print(" before §2.1 has Mode-D:", "Mode-D" in flat, "gold_lock:", "gold_lock" in flat)
        self.assertIn("**宪法**", before)
        self.assertIn("**Mode-R**", before)
        self.assertIn("**Mode-D**", before)
        self.assertIn("gold_lock", before)
        self.assertIn("跳过", before)
        self.assertIn("conflicts.json", before)
        self.assertIn("停用", before)

    def test_recipe_prewrite_and_flags_stay(self) -> None:
        """问句抽槽仍在菜谱，并标明第三步才收。flags 不是要关掉的那次抽取。"""
        print("\n[预写与 flags] 菜谱预写留到第三步；flags 不是标的抽取")
        hybrid = read_rel(HYBRID)
        prewrite = [item for item in paragraphs(hybrid) if "问句抽槽仍在菜谱" in item]
        print(" prewrite paragraphs:", len(prewrite))
        self.assertTrue(prewrite)
        for item in prewrite:
            print(" prewrite:", item[:240])
            self.assertIn("到第三步才收", item)
        flags = [item for item in paragraphs(hybrid) if "由规则或抽槽填" in item]
        print(" flags paragraphs:", len(flags))
        self.assertTrue(flags)
        for item in flags:
            print(" flags:", item[:240])
            self.assertIn("这不是这次要关掉的", item)
            self.assertIn("标的", item)
            self.assertIn("频率", item)
            self.assertIn("权重", item)
            self.assertIn("基准", item)

    def test_pointer_files_do_not_restate_the_procedure(self) -> None:
        """脊柱、决定、L1、教程计划只留指针，并写明废除或第三步才收。"""
        print("\n[指针] 其余正文指向填槽互斥，不复述九句")
        for rel in POINTER_FILES:
            flat = collapse_ws(read_rel(rel))
            print(" pointer", rel, "填槽互斥:", "填槽互斥" in flat)
            self.assertIn("填槽互斥", flat)
            deferred = (
                "第二步废除" in flat
                or "第三步才收" in flat
                or "到第三步才收" in flat
            )
            self.assertTrue(deferred, rel)

    def test_top_level_alpha_states_both_facts(self) -> None:
        """§8.2 现行 α 同一段同时写解释者切换，以及合法图不保证意图。"""
        print("\n[顶层 §8.2] 解释者整段切换，且不保证意图")
        text = read_rel(".cursor/plans/qteasy_ai_top_level_design.plan.md")
        section = section_between(text, "### 8.2 工作台北极星（输入分层）", "### ")
        matched = [item for item in paragraphs(section) if "0.1 / 现行 α" in item]
        print(" alpha paragraphs:", len(matched))
        self.assertEqual(len(matched), 1)
        paragraph = matched[0]
        print(" alpha:", paragraph[:300])
        self.assertIn("解释者按有无模型整段切换", paragraph)
        self.assertIn("不保证已经理解对用户意图", paragraph)

    def test_human_card_numbers_point_at_exclusive_fill(self) -> None:
        """人读卡 §2 只改数字来源；§3 的 json_wins 不动。"""
        print("\n[人读卡] 数字来自已提交输入和运行记录，不写成已经投影")
        text = read_rel("knowledge/domain/qteasy-ai-human-card.md")
        section = section_between(text, "## 2. Mode-R vs LLM", "## ")
        flat = collapse_ws(section)
        print(" §2:", flat[:240])
        self.assertIn("数字只从已提交的步骤输入和运行记录来", flat)
        self.assertIn("填槽互斥", flat)
        self.assertNotIn("已经这样投影", flat)
        self.assertNotIn("已经按此投影", flat)
        later = text.split("## 3. 禁止反解析", 1)[1]
        print(" json_wins still in §3:", "json_wins" in later)
        self.assertIn("json_wins", later)

    def test_ask_ceiling_does_not_authorize_a_second_pen(self) -> None:
        """Ask 词表决定只增加不授权第二支笔，原有词表规则仍在。"""
        print("\n[Ask 词表] 不授权有模型时再走填槽启发式")
        text = read_rel("knowledge/decisions/qteasy-ai-heuristic-vs-llm-ceiling.md")
        flat = collapse_ws(text)
        print(" ceiling has ask_plain_language:", "ask_plain_language" in flat)
        self.assertIn("不授权有模型时再走一支填槽启发式", flat)
        self.assertIn("ask_plain_language", flat)
        self.assertIn("无 Provider", flat)

    def test_skills_layer_validator_is_shared_check(self) -> None:
        """RuleValidator 是解释之后的共用校验，阶段 B 仍不开 LLM 填槽。"""
        print("\n[技能层] 参数归一留在共用校验，不是第二支笔")
        text = read_rel(".cursor/plans/qteasy_ai_skills_layer_0a1b2c3d.plan.md")
        flat = collapse_ws(text)
        print(" validator:", "RuleValidator 是解释之后的共用校验" in flat)
        self.assertIn("RuleValidator 是解释之后的共用校验", flat)
        self.assertIn("参数归一留在这道校验里", flat)
        self.assertIn("后缀和别名", flat)
        self.assertIn("不是模型失败后的第二支笔", flat)
        self.assertIn("不开 LLM 填槽", flat)
        self.assertIn("填槽互斥", flat)

    def test_stubs_point_at_exclusive_fill(self) -> None:
        """三份短 stub 指向填槽互斥，不搬九句。"""
        print("\n[stub] 只留填槽互斥指针")
        stubs = (
            ".cursor/rules/20-domain-qteasy-ai-hybrid-planner.mdc",
            ".cursor/rules/20-domain-qteasy-ai-agent-runtime.mdc",
            ".cursor/rules/20-domain-qteasy-ai-human-card.mdc",
        )
        for rel in stubs:
            flat = collapse_ws(read_rel(rel))
            print(" stub", rel, "填槽互斥:", "填槽互斥" in flat)
            self.assertIn("填槽互斥", flat)
            for sentence in NINE:
                self.assertNotIn(sentence, flat, rel)

    def test_commit_gate_runlog_points_at_current_norm(self) -> None:
        """2026-11-09 记录文首指向 §2.1 和对照清单，历史结果仍在。"""
        print("\n[门闸记录] 两支笔提议不是第一步之后的设计规范")
        text = read_rel("knowledge/runlog/qteasy-ai-commit-gate-2026-11.md")
        flat = collapse_ws(text)
        print(" points at checklist:", CHECKLIST.split("/")[-1] in flat)
        self.assertIn("填槽互斥", flat)
        self.assertIn("qteasy-ai-commit-gate-step1-2026-11", flat)
        self.assertIn("启发式和模型只提议", flat)

    def test_closeout_marks_step1_docs_only(self) -> None:
        """收口记录写明第一步只完成文档对齐，第二步未开始。"""
        print("\n[收口] 第一步文档对齐完成，第二步未开始")
        text = read_rel("knowledge/runlog/qteasy-ai-commit-gate-closeout-2026-11.md")
        flat = collapse_ws(text)
        print(" closeout:", "第一步只完成文档对齐" in flat, "第二步未开始" in flat)
        self.assertIn("第一步只完成文档对齐", flat)
        self.assertIn("第二步未开始", flat)
        self.assertNotIn("第一步及以后都未开始", flat)

    def test_checklist_defers_later_steps(self) -> None:
        """对照清单把运行时抽取和菜谱预写标成后续步骤，不标成已完成。"""
        print("\n[对照清单] 第二步、第三步仍未完成")
        text = read_rel(CHECKLIST)
        for label, step in DEFERRED:
            matched = [line for line in text.splitlines() if label in line]
            print(" ", label, matched)
            self.assertTrue(matched, label)
            for line in matched:
                self.assertIn(step, line)
                self.assertNotIn("已完成", line)


if __name__ == "__main__":
    unittest.main()
