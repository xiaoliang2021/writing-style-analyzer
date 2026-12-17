# 输出规范：字段清单、JSON Schema 与合法性硬规则

> 本文件是 `writing-style-profiler` v4.0 输出「作者风格画像 JSON」的唯一结构依据。
> 对应机器校验脚本：`scripts/validate_profile.py`。示例：`examples/sample-output.json`。

---

## 一、设计约定

1. **JSON 是唯一真源**：摘要与速查卡都从 JSON 派生，内容必须一致。
2. **8 个顶层块，不多不少**：`元信息`、`作者风格概要`、`跨文本恒定特征`、`主题相关适应特征`、`单篇详细分析`、`风格变化分析`、`综合模仿指南`、`模仿速查卡`。
3. **键名冻结**：中文键名照抄本文档；原有英文键名（`language`、`sentence_pattern`、`word_choice`、`formality_level`、`preferred_words`、`avoided_words`、`rhetoric`、`structure`、`paragraph_length`、`transition_style`、`hierarchy_pattern`、`narrative`、`perspective`、`time_sequence`、`narrator_attitude`、`emotion`、`intensity`、`expression_style`、`tone`、`thinking`、`logic_pattern`、`depth`、`rhythm`、`uniqueness`、`signature_phrases`、`imagery_system`、`cultural`、`allusions`、`knowledge_domains`、`syllable_pattern`、`pause_pattern`、`tempo`）保持英文原样，不得翻译或改写。
4. **评分统一为对象**：`formality_level`、`intensity`、`depth` 写成 `{"score": 3, "依据": "……"}`，`score` 为 1-5 的整数。
5. **字符串不许空**：除注明「可为空数组」的字段外，所有字符串非空、所有数组至少 1 项。
6. **日期** `YYYY-MM-DD`；编码 UTF-8；不加任何注释、占位文字、省略号。

**允许为空数组的字段（仅这 3 个）**：`微观风格.cultural.allusions`、`微观风格.uniqueness.imagery_system`、`微观风格.language.word_choice.avoided_words`。

---

## 二、结构速览

```text
{
  元信息: { 技能版本, 分析日期, 样本数量, 样本清单[ {编号, 标题或来源, 主题类型, 字数} ], 证据充分度, 置信度说明 }
  作者风格概要: { 风格核心定义, 风格稳定性, 风格适应性, 风格独特性 }
  跨文本恒定特征: {
    思维特征:     { 核心思维模式, 问题切入角度, 论证结构, 恒定思维模仿要点, 证据{出现篇数, 原文例证[]} }
    表达意图:     { 核心目的, 读者定位, 互动模式, 恒定意图模仿要点, 证据{...} }
    结构框架:     { 通用结构模式, 进展节奏, 首尾处理, 恒定结构模仿要点, 证据{...} }
    语言风格:     { 恒定句式特征, 核心词汇偏好, 标志性表达, 恒定语言模仿要点, 证据{...} }
  }
  主题相关适应特征: {
    <主题名>: { 涉及样本[], 适应性思维特征, 适应性结构特征, 适应性语言特征, 适应性模仿要点 }
  }
  单篇详细分析: {
    文章1: {
      宏观风格: { 思维模式{思维结构,思考方式,观察视角}, 价值取向{核心关注[],评价标准,立场倾向},
                 表达意图{写作目的,预期效果,读者关系}, 风格定位{文体归属,风格流派,典范参照},
                 整体架构{结构模式,发展脉络,主次安排} }
      微观风格: { language{sentence_pattern[], word_choice{formality_level{score,依据}, preferred_words[], avoided_words[]}, rhetoric[]},
                 structure{paragraph_length, transition_style, hierarchy_pattern},
                 narrative{perspective, time_sequence, narrator_attitude},
                 emotion{intensity{score,依据}, expression_style, tone},
                 thinking{logic_pattern, depth{score,依据}, rhythm},
                 uniqueness{signature_phrases[], imagery_system[]},
                 cultural{allusions[], knowledge_domains[]},
                 rhythm{syllable_pattern, pause_pattern, tempo} }
      文本量化: { 字数, 段落数, 平均段长, 句子数, 平均句长, 短句占比, 长句占比, 标点密度, 疑问句占比, 第一人称频次, 第二人称频次, 统计方式 }
    }
    文章2: { ……与文章1完全相同的字段，逐项填真实内容…… }
  }
  风格变化分析: { 主题影响, 受众影响, 风格进化, 核心不变 }
  综合模仿指南: {
    风格核心要素[3-5],
    模仿优先级{ 必备元素[], 重要元素[], 可选元素[] },
    模仿步骤[6]: { 步骤, 名称, 做法, 自检 }
    主题适配策略{ 新主题应用, 领域迁移, 风格保真度 }
    常见模仿误区[2-5]: { 误区, 规避方法 }
  }
  模仿速查卡: { 必备元素[], 标志性句式[], 高频词类[], 明确禁忌[], 一句话口诀 }
}
```

---

## 三、逐字段写作要求

### 3.1 `元信息`

| 字段 | 类型 | 要求 |
| --- | --- | --- |
| 技能版本 | string | 固定 `"4.0.0"` |
| 分析日期 | string | `YYYY-MM-DD`，取执行当天 |
| 样本数量 | integer | 等于 `样本清单` 长度，等于 `单篇详细分析` 的键数 |
| 样本清单 | array | 每项 `{编号: "文章1", 标题或来源, 主题类型, 字数}`；`字数` 为整数，与 `文本量化.字数` 一致（估算时取整） |
| 证据充分度 | string | `高` / `中` / `低`，评级规则见 `analysis-framework.md` 第六节 |
| 置信度说明 | string | 2-4 句：样本数、主题覆盖、是否只用了部分样本做恒定判定、单篇样本时说明局限 |

### 3.2 `作者风格概要`

每个字段 1-3 句，合起来是一段能让人「认出这位作者」的画像：

- `风格核心定义`：一句话说清风格本质（如「用短句和身边例子，把职场道理讲成大白话的劝说型随笔」）。
- `风格稳定性`：跨篇一致的程度的评估，点明哪些维度最稳定。
- `风格适应性`：作者随主题调整风格的方式（或「样本主题单一，尚看不出调整」）。
- `风格独特性`：与同类作者的区分点（没有样本外对照时，写“相对同题材常见写法的差异”）。

### 3.3 `跨文本恒定特征`

每组 4 个文字字段 + `证据`，全部按 `analysis-framework.md` 第六节判定：

- `证据.出现篇数`：`"分子/分母"` 格式，如 `"4/5"`；分母是参与判定的样本数。
- `证据.原文例证`：2-4 条，每条 `文章N：「逐字原文」`，原文 6-40 字。

模仿要点（`恒定*模仿要点`）必须写成可执行动作，不写“学习其风格”。

### 3.4 `主题相关适应特征`

键名用真实主题名（如 `职场成长`、`消费观察`），不用 `主题类型A` 这类占位名。每个主题：

- `涉及样本`：1-3 个文章编号，如 `["文章1", "文章3"]`，必须是 `单篇详细分析` 里存在的键。
- 其余 4 个字段各 1-3 句，写清「这类主题下作者怎么调」，并用一句原文例证嵌在描述里。

主题只有一类时，只放一个对象，并在 `风格变化分析.主题影响` 里说明「样本主题单一，适应性特征仅作初步归纳」。

### 3.5 `单篇详细分析`

- 键名为 `文章1`…`文章N`，与 `样本清单.编号` 一一对应。
- 每个字段都必须写**这一篇的**真实内容，不得沿用其他篇的文字；哪怕两篇表现相同，也要各自写出各自的例证。
- 字段怎么写见 `analysis-framework.md` 第四、五节；`文本量化` 口径见第九节。
- `统计方式` 只能是 `脚本统计` 或 `估算`。

### 3.6 `风格变化分析`

| 字段 | 要求 |
| --- | --- |
| 主题影响 | 主题变化时风格哪些部分跟着变、哪些不变，举例说明 |
| 受众影响 | 目标读者 / 发布平台变化带来的语气与结构差异；看不出来就如实写 |
| 风格进化 | 按时间顺序能看出的演变；样本无时间信息时写「样本未标注写作时间，无法判断风格演变」 |
| 核心不变 | 在各种变化中保持稳定的 2-4 个核心特征 |

### 3.7 `综合模仿指南`

- `风格核心要素`：3-5 条，最能代表作者的元素，按键重要度排序。
- `模仿优先级`：三档各 1-5 条；`必备元素` 必须来自 `跨文本恒定特征`。
- `模仿步骤`：恰好 6 项，`步骤` 依次为 1-6，`名称` 沿用六步框架（掌握核心思维模式 → 建立主题适配的结构框架 → 按作者习惯展开内容 → 应用特征性语言元素 → 根据主题调整适应性元素 → 最终检查与风格校准），`做法` 与 `自检` 必须结合作者具体特征写实，不照抄通用话术。
- `主题适配策略`：三个字段各 1-3 句，写清新主题怎么套、跨领域怎么迁移、保真度优先保什么。
- `常见模仿误区`：2-5 项，`误区` 写具体表现，`规避方法` 写可执行的纠偏动作。

### 3.8 `模仿速查卡`

五部分都要有内容，是作者风格最浓缩的可执行版：

- `必备元素`：3-6 条，缺了就不像的元素。
- `标志性句式`：2-5 条句式模板或原句改写模板（用「××」占位）。
- `高频词类`：2-5 条（如「口语连接词：说白了、其实、说到底」）。
- `明确禁忌`：2-5 条作者不会做的事（如「不写'首先/其次/最后'」「不用感叹号连用」）。
- `一句话口诀`：一句 15-30 字的口诀，概括怎么写出这位作者的味道。

---

## 四、JSON Schema（draft 2020-12）

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://github.com/xiaoliang2021/writing-style-profiler/",
  "title": "作者风格画像",
  "type": "object",
  "additionalProperties": false,
  "required": ["元信息", "作者风格概要", "跨文本恒定特征", "主题相关适应特征", "单篇详细分析", "风格变化分析", "综合模仿指南", "模仿速查卡"],
  "properties": {
    "元信息": {
      "type": "object",
      "additionalProperties": false,
      "required": ["技能版本", "分析日期", "样本数量", "样本清单", "证据充分度", "置信度说明"],
      "properties": {
        "技能版本": { "const": "4.0.0" },
        "分析日期": { "type": "string", "pattern": "^\\d{4}-\\d{2}-\\d{2}$" },
        "样本数量": { "type": "integer", "minimum": 1 },
        "样本清单": {
          "type": "array",
          "minItems": 1,
          "items": {
            "type": "object",
            "additionalProperties": false,
            "required": ["编号", "标题或来源", "主题类型", "字数"],
            "properties": {
              "编号": { "type": "string", "pattern": "^文章[1-9][0-9]*$" },
              "标题或来源": { "$ref": "#/$defs/text" },
              "主题类型": { "$ref": "#/$defs/text" },
              "字数": { "type": "integer", "minimum": 1 }
            }
          }
        },
        "证据充分度": { "enum": ["高", "中", "低"] },
        "置信度说明": { "$ref": "#/$defs/text" }
      }
    },
    "作者风格概要": {
      "type": "object",
      "additionalProperties": false,
      "required": ["风格核心定义", "风格稳定性", "风格适应性", "风格独特性"],
      "properties": {
        "风格核心定义": { "$ref": "#/$defs/text" },
        "风格稳定性": { "$ref": "#/$defs/text" },
        "风格适应性": { "$ref": "#/$defs/text" },
        "风格独特性": { "$ref": "#/$defs/text" }
      }
    },
    "跨文本恒定特征": {
      "type": "object",
      "additionalProperties": false,
      "required": ["思维特征", "表达意图", "结构框架", "语言风格"],
      "properties": {
        "思维特征": {
          "type": "object", "additionalProperties": false,
          "required": ["核心思维模式", "问题切入角度", "论证结构", "恒定思维模仿要点", "证据"],
          "properties": {
            "核心思维模式": { "$ref": "#/$defs/text" },
            "问题切入角度": { "$ref": "#/$defs/text" },
            "论证结构": { "$ref": "#/$defs/text" },
            "恒定思维模仿要点": { "$ref": "#/$defs/text" },
            "证据": { "$ref": "#/$defs/evidence" }
          }
        },
        "表达意图": {
          "type": "object", "additionalProperties": false,
          "required": ["核心目的", "读者定位", "互动模式", "恒定意图模仿要点", "证据"],
          "properties": {
            "核心目的": { "$ref": "#/$defs/text" },
            "读者定位": { "$ref": "#/$defs/text" },
            "互动模式": { "$ref": "#/$defs/text" },
            "恒定意图模仿要点": { "$ref": "#/$defs/text" },
            "证据": { "$ref": "#/$defs/evidence" }
          }
        },
        "结构框架": {
          "type": "object", "additionalProperties": false,
          "required": ["通用结构模式", "进展节奏", "首尾处理", "恒定结构模仿要点", "证据"],
          "properties": {
            "通用结构模式": { "$ref": "#/$defs/text" },
            "进展节奏": { "$ref": "#/$defs/text" },
            "首尾处理": { "$ref": "#/$defs/text" },
            "恒定结构模仿要点": { "$ref": "#/$defs/text" },
            "证据": { "$ref": "#/$defs/evidence" }
          }
        },
        "语言风格": {
          "type": "object", "additionalProperties": false,
          "required": ["恒定句式特征", "核心词汇偏好", "标志性表达", "恒定语言模仿要点", "证据"],
          "properties": {
            "恒定句式特征": { "$ref": "#/$defs/text" },
            "核心词汇偏好": { "$ref": "#/$defs/text" },
            "标志性表达": { "$ref": "#/$defs/text" },
            "恒定语言模仿要点": { "$ref": "#/$defs/text" },
            "证据": { "$ref": "#/$defs/evidence" }
          }
        }
      }
    },
    "主题相关适应特征": {
      "type": "object",
      "minProperties": 1,
      "additionalProperties": false,
      "patternProperties": {
        "^.+$": {
          "type": "object", "additionalProperties": false,
          "required": ["涉及样本", "适应性思维特征", "适应性结构特征", "适应性语言特征", "适应性模仿要点"],
          "properties": {
            "涉及样本": { "type": "array", "minItems": 1, "items": { "type": "string", "pattern": "^文章[1-9][0-9]*$" } },
            "适应性思维特征": { "$ref": "#/$defs/text" },
            "适应性结构特征": { "$ref": "#/$defs/text" },
            "适应性语言特征": { "$ref": "#/$defs/text" },
            "适应性模仿要点": { "$ref": "#/$defs/text" }
          }
        }
      }
    },
    "单篇详细分析": {
      "type": "object",
      "minProperties": 1,
      "additionalProperties": false,
      "patternProperties": { "^文章[1-9][0-9]*$": { "$ref": "#/$defs/article" } }
    },
    "风格变化分析": {
      "type": "object", "additionalProperties": false,
      "required": ["主题影响", "受众影响", "风格进化", "核心不变"],
      "properties": {
        "主题影响": { "$ref": "#/$defs/text" },
        "受众影响": { "$ref": "#/$defs/text" },
        "风格进化": { "$ref": "#/$defs/text" },
        "核心不变": { "$ref": "#/$defs/text" }
      }
    },
    "综合模仿指南": {
      "type": "object", "additionalProperties": false,
      "required": ["风格核心要素", "模仿优先级", "模仿步骤", "主题适配策略", "常见模仿误区"],
      "properties": {
        "风格核心要素": { "type": "array", "minItems": 3, "maxItems": 5, "items": { "$ref": "#/$defs/text" } },
        "模仿优先级": {
          "type": "object", "additionalProperties": false,
          "required": ["必备元素", "重要元素", "可选元素"],
          "properties": {
            "必备元素": { "$ref": "#/$defs/list" },
            "重要元素": { "$ref": "#/$defs/list" },
            "可选元素": { "$ref": "#/$defs/list" }
          }
        },
        "模仿步骤": {
          "type": "array", "minItems": 6, "maxItems": 6,
          "items": {
            "type": "object", "additionalProperties": false,
            "required": ["步骤", "名称", "做法", "自检"],
            "properties": {
              "步骤": { "type": "integer", "minimum": 1, "maximum": 6 },
              "名称": { "$ref": "#/$defs/text" },
              "做法": { "$ref": "#/$defs/text" },
              "自检": { "$ref": "#/$defs/text" }
            }
          }
        },
        "主题适配策略": {
          "type": "object", "additionalProperties": false,
          "required": ["新主题应用", "领域迁移", "风格保真度"],
          "properties": {
            "新主题应用": { "$ref": "#/$defs/text" },
            "领域迁移": { "$ref": "#/$defs/text" },
            "风格保真度": { "$ref": "#/$defs/text" }
          }
        },
        "常见模仿误区": {
          "type": "array", "minItems": 2, "maxItems": 5,
          "items": {
            "type": "object", "additionalProperties": false,
            "required": ["误区", "规避方法"],
            "properties": {
              "误区": { "$ref": "#/$defs/text" },
              "规避方法": { "$ref": "#/$defs/text" }
            }
          }
        }
      }
    },
    "模仿速查卡": {
      "type": "object", "additionalProperties": false,
      "required": ["必备元素", "标志性句式", "高频词类", "明确禁忌", "一句话口诀"],
      "properties": {
        "必备元素": { "$ref": "#/$defs/list" },
        "标志性句式": { "$ref": "#/$defs/list" },
        "高频词类": { "$ref": "#/$defs/list" },
        "明确禁忌": { "$ref": "#/$defs/list" },
        "一句话口诀": { "$ref": "#/$defs/text" }
      }
    }
  },
  "$defs": {
    "text": { "type": "string", "minLength": 1 },
    "list": { "type": "array", "minItems": 1, "items": { "$ref": "#/$defs/text" } },
    "evidence": {
      "type": "object", "additionalProperties": false,
      "required": ["出现篇数", "原文例证"],
      "properties": {
        "出现篇数": { "type": "string", "pattern": "^[1-9][0-9]*/[1-9][0-9]*$" },
        "原文例证": { "type": "array", "minItems": 2, "maxItems": 4, "items": { "$ref": "#/$defs/text" } }
      }
    },
    "score": {
      "type": "object", "additionalProperties": false,
      "required": ["score", "依据"],
      "properties": {
        "score": { "type": "integer", "minimum": 1, "maximum": 5 },
        "依据": { "$ref": "#/$defs/text" }
      }
    },
    "article": {
      "type": "object", "additionalProperties": false,
      "required": ["宏观风格", "微观风格", "文本量化"],
      "properties": {
        "宏观风格": {
          "type": "object", "additionalProperties": false,
          "required": ["思维模式", "价值取向", "表达意图", "风格定位", "整体架构"],
          "properties": {
            "思维模式": {
              "type": "object", "additionalProperties": false,
              "required": ["思维结构", "思考方式", "观察视角"],
              "properties": { "思维结构": { "$ref": "#/$defs/text" }, "思考方式": { "$ref": "#/$defs/text" }, "观察视角": { "$ref": "#/$defs/text" } }
            },
            "价值取向": {
              "type": "object", "additionalProperties": false,
              "required": ["核心关注", "评价标准", "立场倾向"],
              "properties": { "核心关注": { "$ref": "#/$defs/list" }, "评价标准": { "$ref": "#/$defs/text" }, "立场倾向": { "$ref": "#/$defs/text" } }
            },
            "表达意图": {
              "type": "object", "additionalProperties": false,
              "required": ["写作目的", "预期效果", "读者关系"],
              "properties": { "写作目的": { "$ref": "#/$defs/text" }, "预期效果": { "$ref": "#/$defs/text" }, "读者关系": { "$ref": "#/$defs/text" } }
            },
            "风格定位": {
              "type": "object", "additionalProperties": false,
              "required": ["文体归属", "风格流派", "典范参照"],
              "properties": { "文体归属": { "$ref": "#/$defs/text" }, "风格流派": { "$ref": "#/$defs/text" }, "典范参照": { "$ref": "#/$defs/text" } }
            },
            "整体架构": {
              "type": "object", "additionalProperties": false,
              "required": ["结构模式", "发展脉络", "主次安排"],
              "properties": { "结构模式": { "$ref": "#/$defs/text" }, "发展脉络": { "$ref": "#/$defs/text" }, "主次安排": { "$ref": "#/$defs/text" } }
            }
          }
        },
        "微观风格": {
          "type": "object", "additionalProperties": false,
          "required": ["language", "structure", "narrative", "emotion", "thinking", "uniqueness", "cultural", "rhythm"],
          "properties": {
            "language": {
              "type": "object", "additionalProperties": false,
              "required": ["sentence_pattern", "word_choice", "rhetoric"],
              "properties": {
                "sentence_pattern": { "$ref": "#/$defs/list" },
                "word_choice": {
                  "type": "object", "additionalProperties": false,
                  "required": ["formality_level", "preferred_words", "avoided_words"],
                  "properties": {
                    "formality_level": { "$ref": "#/$defs/score" },
                    "preferred_words": { "$ref": "#/$defs/list" },
                    "avoided_words": { "type": "array", "items": { "$ref": "#/$defs/text" } }
                  }
                },
                "rhetoric": { "$ref": "#/$defs/list" }
              }
            },
            "structure": {
              "type": "object", "additionalProperties": false,
              "required": ["paragraph_length", "transition_style", "hierarchy_pattern"],
              "properties": { "paragraph_length": { "$ref": "#/$defs/text" }, "transition_style": { "$ref": "#/$defs/text" }, "hierarchy_pattern": { "$ref": "#/$defs/text" } }
            },
            "narrative": {
              "type": "object", "additionalProperties": false,
              "required": ["perspective", "time_sequence", "narrator_attitude"],
              "properties": { "perspective": { "$ref": "#/$defs/text" }, "time_sequence": { "$ref": "#/$defs/text" }, "narrator_attitude": { "$ref": "#/$defs/text" } }
            },
            "emotion": {
              "type": "object", "additionalProperties": false,
              "required": ["intensity", "expression_style", "tone"],
              "properties": { "intensity": { "$ref": "#/$defs/score" }, "expression_style": { "$ref": "#/$defs/text" }, "tone": { "$ref": "#/$defs/text" } }
            },
            "thinking": {
              "type": "object", "additionalProperties": false,
              "required": ["logic_pattern", "depth", "rhythm"],
              "properties": { "logic_pattern": { "$ref": "#/$defs/text" }, "depth": { "$ref": "#/$defs/score" }, "rhythm": { "$ref": "#/$defs/text" } }
            },
            "uniqueness": {
              "type": "object", "additionalProperties": false,
              "required": ["signature_phrases", "imagery_system"],
              "properties": { "signature_phrases": { "$ref": "#/$defs/list" }, "imagery_system": { "type": "array", "items": { "$ref": "#/$defs/text" } } }
            },
            "cultural": {
              "type": "object", "additionalProperties": false,
              "required": ["allusions", "knowledge_domains"],
              "properties": { "allusions": { "type": "array", "items": { "$ref": "#/$defs/text" } }, "knowledge_domains": { "$ref": "#/$defs/list" } }
            },
            "rhythm": {
              "type": "object", "additionalProperties": false,
              "required": ["syllable_pattern", "pause_pattern", "tempo"],
              "properties": { "syllable_pattern": { "$ref": "#/$defs/text" }, "pause_pattern": { "$ref": "#/$defs/text" }, "tempo": { "$ref": "#/$defs/text" } }
            }
          }
        },
        "文本量化": {
          "type": "object", "additionalProperties": false,
          "required": ["字数", "段落数", "平均段长", "句子数", "平均句长", "短句占比", "长句占比", "标点密度", "疑问句占比", "第一人称频次", "第二人称频次", "统计方式"],
          "properties": {
            "字数": { "type": "integer", "minimum": 1 },
            "段落数": { "type": "integer", "minimum": 1 },
            "平均段长": { "type": "number", "minimum": 0 },
            "句子数": { "type": "integer", "minimum": 1 },
            "平均句长": { "type": "number", "minimum": 0 },
            "短句占比": { "type": "number", "minimum": 0, "maximum": 1 },
            "长句占比": { "type": "number", "minimum": 0, "maximum": 1 },
            "标点密度": { "type": "number", "minimum": 0 },
            "疑问句占比": { "type": "number", "minimum": 0, "maximum": 1 },
            "第一人称频次": { "type": "number", "minimum": 0 },
            "第二人称频次": { "type": "number", "minimum": 0 },
            "统计方式": { "enum": ["脚本统计", "估算"] }
          }
        }
      }
    }
  }
}
```

---

## 五、合法性硬规则（输出前逐条过）

1. 可被 `json.loads` 直接解析：无 `//` 注释、无尾随逗号、无“与文章1相同”“其他文章分析”“关注点1”“特征词1”“意象1”这类占位符、无省略号。
2. 顶层恰好 8 个键，顺序建议为：元信息 → 作者风格概要 → 跨文本恒定特征 → 主题相关适应特征 → 单篇详细分析 → 风格变化分析 → 综合模仿指南 → 模仿速查卡。
3. `单篇详细分析` 的键数 = `元信息.样本数量` = `样本清单` 条数；每个 `文章N` 都完整展开，不得省略。
4. 每个 `原文例证` 都能在对应样本里逐字找到；`出现篇数` 的分子 ÷ 分母 ≥ 2/3（单篇样本除外，须在置信度说明写明）。
5. 评分对象 `score` 为 1-5 整数，`依据` 指向文本事实（句长、标点、口语词、论证层级等），不得只写“较正式”“情感适中”。
6. 除 `allusions`、`imagery_system`、`avoided_words` 外，数组至少 1 项，字符串非空。
7. `文本量化` 11 个数值字段均为数字（不带 `%`、不带单位），`统计方式` 只能二选一；用脚本统计时数字与脚本输出一致（可四舍五入到 1-2 位小数）。

> 校验命令：`python scripts/validate_profile.py 风格分析_xxx.json`（退出码 0 为通过）。
