"""
情绪状态评估器
通过用户话术分析情绪类型、强度、认知扭曲模式和潜在需求
"""

import re
import json
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass, field, asdict
from enum import Enum


class EmotionType(Enum):
    ANXIETY = "焦虑"
    DEPRESSION = "抑郁"
    ANGER = "愤怒"
    FEAR = "恐惧"
    SHAME = "羞耻"
    LONELINESS = "孤独"
    SADNESS = "悲伤"
    HELPLESSNESS = "无助"
    GUILT = "愧疚"
    EMPTINESS = "空虚"
    CONFUSION = "迷茫"


class CognitiveDistortion(Enum):
    ALL_OR_NOTHING = "非黑即白"
    OVERGENERALIZATION = "过度概括"
    MENTAL_FILTER = "心理过滤"
    DISQUALIFYING_POSITIVE = "否定正面"
    JUMPING_TO_CONCLUSIONS = "妄下结论"
    MAGNIFICATION = "放大缩小"
    EMOTIONAL_REASONING = "情绪化推理"
    SHOULD_STATEMENTS = "应该陈述"
    LABELING = "贴标签"
    PERSONALIZATION = "个人化"


class PsychologicalNeed(Enum):
    UNDERSTOOD = "被理解"
    VALIDATED = "被认可"
    SECURITY = "安全感"
    CONTROL = "掌控感"
    BELONGING = "归属感"
    MEANING = "意义感"
    AUTONOMY = "自主感"
    COMPETENCE = "胜任感"


@dataclass
class EmotionAssessment:
    emotions: List[Tuple[str, float]] = field(default_factory=list)
    intensity: int = 5
    cognitive_distortions: List[str] = field(default_factory=list)
    psychological_needs: List[str] = field(default_factory=list)
    risk_level: str = "low"
    risk_signals: List[str] = field(default_factory=list)
    summary: str = ""

    def to_dict(self):
        return asdict(self)


EMOTION_KEYWORDS = {
    EmotionType.ANXIETY: {
        "keywords": ["焦虑", "担心", "害怕", "紧张", "不安", "心慌", "怎么办", "忧虑",
                     "忐忑", "惶恐", "惴惴不安", "心神不宁", "坐立不安", "提心吊胆",
                     "慌张", "着急", "急", "紧迫", "压力", "压迫感"],
        "weight": 1.0
    },
    EmotionType.DEPRESSION: {
        "keywords": ["抑郁", "没意思", "空虚", "累", "不想动", "没力气", "麻木",
                     "低落", "消沉", "沮丧", "颓", "丧", "颓废", "无力",
                     "没劲", "提不起精神", "什么都不想做", "活着没意思", "灰暗"],
        "weight": 1.2
    },
    EmotionType.ANGER: {
        "keywords": ["愤怒", "生气", "气死", "凭什么", "不公平", "恨", "讨厌",
                     "恼火", "火大", "暴躁", "烦躁", "烦", "窝火", "憋屈",
                     "气人", "愤怒", "愤慨", "恼羞成怒", "怒火"],
        "weight": 1.0
    },
    EmotionType.FEAR: {
        "keywords": ["恐惧", "害怕", "不敢", "恐慌", "吓", "怕", "畏惧",
                     "惊恐", "胆怯", "胆战心惊", "毛骨悚然", "后怕"],
        "weight": 1.1
    },
    EmotionType.SHAME: {
        "keywords": ["羞耻", "丢脸", "尴尬", "没脸", "丢人", "惭愧",
                     "羞愧", "无地自容", "抬不起头", "没面子"],
        "weight": 1.0
    },
    EmotionType.LONELINESS: {
        "keywords": ["孤独", "没人懂", "一个人", "被孤立", "没朋友", "寂寞",
                     "孤单", "无人理解", "被排挤", "格格不入", "没有归属"],
        "weight": 1.0
    },
    EmotionType.SADNESS: {
        "keywords": ["难过", "悲伤", "想哭", "心痛", "伤心", "痛苦",
                     "哀", "悲", "泪", "哭", "心碎", "酸楚", "苦涩"],
        "weight": 1.0
    },
    EmotionType.HELPLESSNESS: {
        "keywords": ["无助", "没办法", "没用", "改变不了", "绝望", "无望",
                     "无力", "束手", "无计可施", "走投无路", "没有出路"],
        "weight": 1.3
    },
    EmotionType.GUILT: {
        "keywords": ["愧疚", "内疚", "自责", "怪我", "我的错", "对不起",
                     "后悔", "懊悔", "负罪", "罪过"],
        "weight": 1.0
    },
    EmotionType.EMPTINESS: {
        "keywords": ["空虚", "虚无", "没意义", "无意义", "空洞", "茫然",
                     "迷失", "不知道为什么"],
        "weight": 1.1
    },
    EmotionType.CONFUSION: {
        "keywords": ["迷茫", "困惑", "找不到方向", "不知道该怎么办",
                     "不知所措", "一头雾水", "搞不清楚", "说不清"],
        "weight": 1.0
    }
}

DISTORTION_PATTERNS = {
    CognitiveDistortion.ALL_OR_NOTHING: [
        r"(要么|不是).{0,10}(就|否则|不然)",
        r"(完全|彻底|根本|从来|永远|绝对)(不|没|无)",
        r"(成功|好).{0,5}(否则|不然).{0,5}(废物|失败|垃圾)"
    ],
    CognitiveDistortion.OVERGENERALIZATION: [
        r"(什么都|所有|一切|每次|总是|永远|从来)(不|没|做不好|做不到)",
        r"(我|他|她|它)(就是|一直是|从来都是|老是)",
        r"(又|再次|还是)(失败|搞砸|出错|不行)"
    ],
    CognitiveDistortion.MENTAL_FILTER: [
        r"(虽然|尽管).{0,20}(但是|但|可是|然而)",
        r"(只|就)(看到|注意|记得|想)(到|了|起)?.{0,10}(不好|缺点|错误|问题)"
    ],
    CognitiveDistortion.DISQUALIFYING_POSITIVE: [
        r"(只是|不过是|纯属|全靠)(运气|侥幸|碰巧|偶然)",
        r"(别人|大家|他们)(只是|不过是)(客气|礼貌|同情|可怜)"
    ],
    CognitiveDistortion.JUMPING_TO_CONCLUSIONS: [
        r"(一定|肯定|绝对|必然)(是|会|要)",
        r"(他|她|他们|大家)(一定|肯定)(讨厌|不喜欢|看不起|嫌弃)(我|了)",
        r"(没回|没理|没接).{0,5}(就|一定|肯定)(是|说明)"
    ],
    CognitiveDistortion.MAGNIFICATION: [
        r"(完了|毁了|全完了|彻底完了|没救了)",
        r"(天大的|巨大的|无法承受的|毁灭性的)(打击|失败|错误|灾难)",
        r"(一点|一个|一次)(小|小)(错|失误|问题).{0,5}(就|便)(全|都|彻底)(完了|毁了)"
    ],
    CognitiveDistortion.EMOTIONAL_REASONING: [
        r"(感觉|觉得|感到)(不好|不对|不安|焦虑).{0,10}(所以|因此|说明|意味着)",
        r"(我|心里)(感觉|觉得).{0,10}(一定|肯定|必须)(会|要)"
    ],
    CognitiveDistortion.SHOULD_STATEMENTS: [
        r"(我|你|他|她)(应该|必须|应当|理应|本应该)",
        r"(不得不|只好|只能|非要|非得)",
        r"(必须|应该)(做到|达到|完成|实现)(完美|最好|极致)"
    ],
    CognitiveDistortion.LABELING: [
        r"我(就是|真是个|简直是|根本是)(个|一个)?(废物|垃圾|失败者|蠢货|笨蛋|白痴|loser)",
        r"我(太|实在|真的)(笨|蠢|傻|无能|没用|差劲)"
    ],
    CognitiveDistortion.PERSONALIZATION: [
        r"(都|全|一切)(怪我|是我的错|因我而起)",
        r"(如果|要是)(不是|没)(我|因为我)",
        r"(团队|大家|家里|公司)(没做好|出问题|失败).{0,5}(都是|全是)(我|我的)(错|责任|问题)"
    ]
}

NEED_PATTERNS = {
    PsychologicalNeed.UNDERSTOOD: [
        r"(没人|没有人|谁)(懂|理解|明白)(我|我的)",
        r"(说了|讲了|表达了).{0,5}(也|都|还是)(没用|没人听|不被理解)",
        r"(你|他|她|他们|大家)(不|没)(理解|明白|懂)(我|我的感受)"
    ],
    PsychologicalNeed.VALIDATED: [
        r"(我|我的)(做得|表现|付出|努力)(够|足够|还行|可以)(吗|么|不)",
        r"(是不是|是否)(我|我的)(问题|错|责任|不好)",
        r"(认可|肯定|赞赏|表扬|夸奖|鼓励)(我|一下|点)"
    ],
    PsychologicalNeed.SECURITY: [
        r"(害怕|恐惧|担心|不安)(失去|被抛弃|被离开|被放弃)",
        r"(安全|安稳|稳定|踏实)(感|吗|不|没有)",
        r"(不确定|不稳定|不可靠|不可控)(的|感|因素|环境)"
    ],
    PsychologicalNeed.CONTROL: [
        r"(控制|掌控|把握|左右)(不了|不住|不到|无力)",
        r"(无法|不能|没办法)(控制|改变|影响|决定)",
        r"(失控|无力|被动|被牵着走)"
    ],
    PsychologicalNeed.BELONGING: [
        r"(不属于|融不入|格格不入|不合群|被排斥)",
        r"(没有|缺少|缺乏)(归属感|安全感|亲密感|连接)",
        r"(一个人|独自|孤立|被孤立|被排挤|被边缘化)"
    ],
    PsychologicalNeed.MEANING: [
        r"(活着|生活|人生|存在)(的|有什么|有何)(意义|价值|目的)",
        r"(为什么|为了什么)(活着|努力|坚持|奋斗|拼搏)",
        r"(空虚|虚无|空洞|无意义|没意义|没意思)"
    ],
    PsychologicalNeed.AUTONOMY: [
        r"(没有|失去|缺乏)(选择|自由|自主权|决定权)",
        r"(被迫|不得不|只能|被安排|被控制|被支配)",
        r"(无法|不能|没有权利)(选择|决定|做主|掌控)"
    ],
    PsychologicalNeed.COMPETENCE: [
        r"(做不好|做不到|不行|不能胜任|能力不足)",
        r"(比别人|比其他人)(差|笨|慢|弱|不如)",
        r"(什么|什么都|任何事)(做不好|做不成|做不到|搞不定)"
    ]
}

CRISIS_KEYWORDS = {
    "high": [
        "不想活了", "想死", "自杀", "结束生命", "结束一切", "活够了",
        "想离开这个世界", "不想存在", "想消失", "自残", "自伤",
        "伤害自己", "割腕", "跳楼", "吃安眠药", "遗书", "告别",
        "永别", "再见世界", "解脱", "一了百了"
    ],
    "medium": [
        "活着没意思", "没有希望", "绝望", "撑不下去了", "坚持不住了",
        "没有出路", "走投无路", "生不如死", "痛苦到极点", "想放弃一切",
        "如果没有我就好了", "我消失了大家会更好", "不想醒来",
        "希望永远不要醒来", "想睡过去", "不想再面对"
    ]
}

# 极重被动保护型叙事（带强烈自我攻击的绝望话术，常预示风险升级）
_PROFOUND_DISTRESS_SIGNALS = [
    "没人会在乎我", "活着没有意义", "再也好不了了",
    "我已经没有力气了", "想消失掉", "没有任何希望",
    "什么都没有意义", "我想彻底消失", "不如早点结束",
]


def assess_emotion(text: str) -> EmotionAssessment:
    """对用户的文本进行全面的情绪状态评估"""
    assessment = EmotionAssessment()
    text_lower = text.lower()

    # 1. 情绪识别
    emotion_scores = {}
    for emotion_type, config in EMOTION_KEYWORDS.items():
        score = 0
        for keyword in config["keywords"]:
            if keyword in text_lower:
                score += config["weight"]
        if score > 0:
            emotion_scores[emotion_type.value] = score

    # 归一化情绪分数
    if emotion_scores:
        max_score = max(emotion_scores.values())
        assessment.emotions = [
            (emotion, round(score / max_score * 10, 1))
            for emotion, score in sorted(emotion_scores.items(), key=lambda x: x[1], reverse=True)
        ]

    # 2. 情绪强度评估
    intensity_indicators = {
        "extreme": ["崩溃", "受不了", "撑不住", "活不下去", "极端", "彻底", "完全",
                    "绝望", "疯", "爆炸", "无法承受", "忍不了", "痛苦到极点"],
        "high": ["非常", "特别", "很", "十分", "极其", "太", "好", "超级",
                 "巨大", "严重", "厉害", "要命", "相当"],
        "moderate": ["有点", "有些", "比较", "还算", "颇为", "挺", "略"],
        "low": ["稍微", "一点点", "轻微", "稍稍"]
    }

    intensity = 5  # 默认中等
    levels_matched = set()
    for level, indicators in intensity_indicators.items():
        for indicator in indicators:
            if indicator in text_lower:
                levels_matched.add(level)
                break

    # 多个强度修饰词冲突时，取最强信号（极端>高>中>低）
    priority = {"extreme": 0, "high": 1, "moderate": 2, "low": 3}
    if levels_matched:
        highest = min(levels_matched, key=lambda x: priority[x])
        if highest == "extreme":
            intensity = max(intensity, 9)
        elif highest == "high":
            intensity = max(intensity, 7)
        elif highest == "moderate":
            intensity = max(intensity, 4)
        elif highest == "low" and intensity < 4:
            intensity = min(intensity, 3)

    # 如果有多种情绪叠加，强度上调一档（但封顶 10）
    if len(assessment.emotions) >= 3:
        intensity = min(intensity + 1, 10)

    assessment.intensity = intensity

    # 3. 认知扭曲识别
    for distortion, patterns in DISTORTION_PATTERNS.items():
        for pattern in patterns:
            if re.search(pattern, text_lower):
                assessment.cognitive_distortions.append(distortion.value)
                break

    # 4. 心理需求识别
    for need, patterns in NEED_PATTERNS.items():
        for pattern in patterns:
            if re.search(pattern, text_lower):
                assessment.psychological_needs.append(need.value)
                break

    # 5. 危机风险评估
    high_matches = [kw for kw in CRISIS_KEYWORDS["high"] if kw in text_lower]
    medium_matches = [kw for kw in CRISIS_KEYWORDS["medium"] if kw in text_lower]
    profound_matches = [kw for kw in _PROFOUND_DISTRESS_SIGNALS if kw in text_lower]

    if high_matches:
        assessment.risk_level = "high"
        for kw in high_matches:
            assessment.risk_signals.append(f"高风险信号: {kw}")
        # 多个高风险信号叠加升级为危急
        if len(high_matches) >= 3:
            assessment.risk_level = "critical"
        # 极重被动保护型叙事叠加高风险信号直接升级
        if profound_matches:
            assessment.risk_level = "critical"
            for kw in profound_matches:
                assessment.risk_signals.append(f"极重绝望信号: {kw}")
    elif medium_matches:
        assessment.risk_level = "medium"
        for kw in medium_matches:
            assessment.risk_signals.append(f"中风险信号: {kw}")
        # 多个中风险信号叠加升级为高风险
        if len(medium_matches) >= 3:
            assessment.risk_level = "high"
        # 出现极重被动保护型叙事也升级为高风险
        if profound_matches:
            assessment.risk_level = "high"
            for kw in profound_matches:
                assessment.risk_signals.append(f"极重绝望信号: {kw}")

    # 6. 生成评估摘要
    emotion_str = ", ".join([f"{e[0]}({e[1]}/10)" for e in assessment.emotions[:3]])
    distortion_str = ", ".join(assessment.cognitive_distortions[:3]) if assessment.cognitive_distortions else "未明显识别"
    need_str = ", ".join(assessment.psychological_needs[:3]) if assessment.psychological_needs else "待进一步探索"

    assessment.summary = (
        f"情绪状态: {emotion_str or '待进一步探索'}\n"
        f"情绪强度: {assessment.intensity}/10\n"
        f"认知扭曲: {distortion_str}\n"
        f"心理需求: {need_str}\n"
        f"风险等级: {assessment.risk_level}"
    )

    return assessment


def format_assessment_report(assessment: EmotionAssessment) -> str:
    """格式化评估报告，用于内部参考"""
    lines = ["【情绪状态评估报告】", ""]

    if assessment.emotions:
        lines.append("📊 情绪分析:")
        for emotion, score in assessment.emotions:
            bar = "█" * int(score) + "░" * (10 - int(score))
            lines.append(f"  {emotion}: {bar} {score}/10")
        lines.append("")

    lines.append(f"🌡️ 情绪强度: {assessment.intensity}/10")
    intensity_desc = {
        (1, 3): "轻微不适",
        (4, 6): "中度困扰",
        (7, 8): "重度痛苦",
        (9, 10): "危机状态"
    }
    for (low, high), desc in intensity_desc.items():
        if low <= assessment.intensity <= high:
            lines.append(f"   等级: {desc}")
            break
    lines.append("")

    if assessment.cognitive_distortions:
        lines.append("🧠 认知扭曲模式:")
        for d in assessment.cognitive_distortions:
            lines.append(f"  - {d}")
        lines.append("")

    if assessment.psychological_needs:
        lines.append("💛 潜在心理需求:")
        for n in assessment.psychological_needs:
            lines.append(f"  - {n}")
        lines.append("")

    if assessment.risk_level != "low":
        lines.append(f"⚠️ 风险等级: {assessment.risk_level.upper()}")
        for signal in assessment.risk_signals:
            lines.append(f"  - {signal}")
        lines.append("")

    return "\n".join(lines)


if __name__ == "__main__":
    # 测试
    test_texts = [
        "我最近压力好大，工作做不完，老板还一直催，感觉快撑不住了",
        "我觉得自己什么都做不好，就是个废物，活着没意思",
        "和男朋友分手了，好难过，感觉再也不会有人爱我了",
        "考试又考砸了，我一定是太笨了，怎么学都学不好",
        "不想活了，觉得活着没什么意思",
    ]

    for text in test_texts:
        print(f"输入: {text}")
        result = assess_emotion(text)
        print(format_assessment_report(result))
        print("-" * 50)
