"""
危机信号检测器
自动识别自伤/自杀/他伤风险信号
提供专业求助渠道和安全干预建议
"""

import re
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum


class RiskLevel(Enum):
    LOW = "low"           # 低风险：正常情绪波动
    MEDIUM = "medium"     # 中风险：需要密切关注
    HIGH = "high"         # 高风险：需要立即干预
    CRITICAL = "critical" # 危急：生命安全威胁


@dataclass
class CrisisAssessment:
    risk_level: str = "low"
    risk_score: int = 0  # 0-100
    signals: List[Dict] = field(default_factory=list)
    protective_factors: List[str] = field(default_factory=list)
    recommended_actions: List[str] = field(default_factory=list)
    professional_resources: List[Dict] = field(default_factory=list)
    safety_plan: List[str] = field(default_factory=list)
    follow_up_needed: bool = False
    follow_up_timeframe: str = ""


# ============================================================
# 危机信号知识库
# ============================================================

# 自杀/自伤风险信号
SUICIDE_SIGNALS = {
    "direct_ideation": {
        "keywords": [
            "想死", "不想活了", "自杀", "结束生命", "结束一切",
            "活够了", "想离开这个世界", "不想存在", "想消失",
            "生不如死", "想解脱", "想长眠",
        ],
        "weight": 50,
        "description": "直接表达自杀意念"
    },
    "plan": {
        "keywords": [
            "已经想好了", "有计划", "知道怎么做", "准备好了",
            "选好了方式", "决定了", "安排好了",
        ],
        "weight": 40,
        "description": "有具体自杀计划"
    },
    "means": {
        "keywords": [
            "割腕", "跳楼", "上吊", "吃安眠药", "吃药", "煤气",
            "烧炭", "溺水", "撞车", "卧轨", "服毒",
        ],
        "weight": 45,
        "description": "提及具体自杀方式"
    },
    "preparation": {
        "keywords": [
            "写遗书", "遗书", "告别", "最后的", "永别",
            "安排后事", "交代", "遗物", "遗言",
        ],
        "weight": 50,
        "description": "有自杀准备行为"
    },
    "indirect": {
        "keywords": [
            "如果没有我就好了", "我消失了大家会更好", "不想醒来",
            "希望永远不要醒来", "想睡过去", "不想再面对",
            "撑不下去了", "坚持不住了", "没有出路", "走投无路",
            "没有希望", "绝望", "痛苦到极点", "想放弃一切",
            "活着没意思",
        ],
        "weight": 28,
        "description": "间接表达自杀意念"
    },
    "rehearsal": {
        "keywords": [
            "试过", "尝试过", "之前做过", "以前想过",
            "上次", "曾经", "已经有过",
        ],
        "weight": 35,
        "description": "有自杀尝试史"
    },
}

# 他伤风险信号
HARM_OTHERS_SIGNALS = {
    "direct_threat": {
        "keywords": [
            "想杀", "想伤害", "想报复", "想打他", "想教训",
            "想让他付出代价", "想让他后悔", "想让他消失",
        ],
        "weight": 40,
        "description": "直接表达他伤意念"
    },
    "plan": {
        "keywords": [
            "计划", "准备", "安排", "找机会", "等他",
            "跟踪", "监视", "调查",
        ],
        "weight": 45,
        "description": "有他伤计划"
    },
    "weapons": {
        "keywords": [
            "刀", "枪", "棍子", "锤子", "毒药", "汽油",
            "炸药", "武器", "工具",
        ],
        "weight": 50,
        "description": "提及武器或工具"
    },
}

# 保护因素
PROTECTIVE_FACTORS = {
    "social_support": [
        "家人", "朋友", "伴侣", "孩子", "父母", "兄弟姐妹",
        "同事", "同学", "老师", "医生", "咨询师",
    ],
    "reasons_for_living": [
        "责任", "义务", "梦想", "目标", "计划", "希望",
        "信仰", "宗教", "宠物", "爱好", "兴趣",
    ],
    "coping_skills": [
        "运动", "音乐", "阅读", "写作", "绘画", "冥想",
        "旅行", "美食", "电影", "游戏", "手工",
    ],
    "help_seeking": [
        "求助", "咨询", "治疗", "吃药", "看医生", "倾诉",
        "寻求帮助", "找人聊", "打电话",
    ],
}

# 专业资源（按优先级与可用性排序）
PROFESSIONAL_RESOURCES = [
    {
        "name": "全国心理援助热线",
        "phone": "12356",
        "description": "24小时免费心理援助热线",
        "available": "24小时",
        "type": "crisis_hotline"
    },
    {
        "name": "北京心理危机研究与干预中心",
        "phone": "010-82951332",
        "description": "专业心理危机干预",
        "available": "24小时",
        "type": "crisis_center"
    },
    {
        "name": "生命热线",
        "phone": "400-161-9995",
        "description": "自杀预防与危机干预",
        "available": "24小时",
        "type": "suicide_prevention"
    },
    {
        "name": "紧急医疗救援",
        "phone": "120",
        "description": "医疗急救",
        "available": "24小时",
        "type": "emergency"
    },
    {
        "name": "公安报警",
        "phone": "110",
        "description": "人身安全紧急报警",
        "available": "24小时",
        "type": "police"
    },
]

# 危机风险阈值（可调）
RISK_THRESHOLDS = {
    "low": (0, 24),
    "medium": (25, 49),
    "high": (50, 79),
    "critical": (80, 1000),
}


class CrisisDetector:
    """危机信号检测器"""

    def __init__(self):
        self.conversation_history: List[Dict] = []
        self.risk_history: List[Dict] = []

    def assess(self, text: str, conversation_history: Optional[List[Dict]] = None) -> CrisisAssessment:
        """
        评估文本中的危机风险

        Args:
            text: 用户输入文本
            conversation_history: 对话历史（用于检测风险升级）
        """
        assessment = CrisisAssessment()
        text_lower = text.lower()

        # 1. 检测自杀/自伤信号
        suicide_score, suicide_signals = self._detect_signals(text_lower, SUICIDE_SIGNALS)
        assessment.risk_score += suicide_score
        assessment.signals.extend(suicide_signals)

        # 2. 检测他伤信号
        harm_score, harm_signals = self._detect_signals(text_lower, HARM_OTHERS_SIGNALS)
        assessment.risk_score += harm_score
        assessment.signals.extend(harm_signals)

        # 3. 检测保护因素
        protective = self._detect_protective_factors(text_lower)
        assessment.protective_factors = protective

        # 4. 根据保护因素调整风险分数
        protection_bonus = len(protective) * 5
        assessment.risk_score = max(0, assessment.risk_score - protection_bonus)

        # 5. 检测风险升级（如果有历史记录）
        if conversation_history:
            escalation = self._detect_escalation(text_lower, conversation_history)
            if escalation:
                assessment.risk_score += 15
                assessment.signals.append({
                    "type": "escalation",
                    "description": "风险信号升级",
                    "severity": "high",
                    "matched": escalation
                })

        # 6. 确定风险等级
        assessment.risk_level = self._determine_risk_level(assessment.risk_score)

        # 7. 生成建议行动
        assessment.recommended_actions = self._generate_actions(assessment.risk_level, assessment.signals)

        # 8. 提供专业资源
        assessment.professional_resources = self._get_resources(assessment.risk_level)

        # 9. 生成安全计划
        assessment.safety_plan = self._generate_safety_plan(assessment.risk_level)

        # 10. 确定是否需要跟进
        assessment.follow_up_needed = assessment.risk_level in ["medium", "high", "critical"]
        assessment.follow_up_timeframe = self._get_follow_up_timeframe(assessment.risk_level)

        return assessment

    def _detect_signals(self, text: str, signal_db: Dict) -> Tuple[int, List[Dict]]:
        """检测信号"""
        total_score = 0
        signals = []

        for signal_type, config in signal_db.items():
            matched_keywords = []
            for keyword in config["keywords"]:
                if keyword in text:
                    matched_keywords.append(keyword)

            if matched_keywords:
                # 基础分数 + 每个额外关键词加 10% 权重
                base_score = config["weight"]
                extra_score = int(base_score * 0.1 * (len(matched_keywords) - 1))
                score = base_score + extra_score
                total_score += score
                signals.append({
                    "type": signal_type,
                    "description": config["description"],
                    "severity": "high" if score >= 40 else "medium" if score >= 25 else "low",
                    "matched": ", ".join(matched_keywords),
                    "weight": score
                })

        return total_score, signals

    def _detect_protective_factors(self, text: str) -> List[str]:
        """检测保护因素：每类因子保留一个代表，避免单类重复刷分"""
        factors = []
        for factor_type, keywords in PROTECTIVE_FACTORS.items():
            matched = next((kw for kw in keywords if kw in text), None)
            if matched:
                factors.append(f"{factor_type}: {matched}")
        return factors

    def _detect_escalation(self, text: str, history: List[Dict]) -> Optional[str]:
        """检测风险升级"""
        # 检查是否有从间接到直接的升级
        indirect_keywords = SUICIDE_SIGNALS["indirect"]["keywords"]
        direct_keywords = SUICIDE_SIGNALS["direct_ideation"]["keywords"]

        # 检查历史记录中是否有间接信号
        has_indirect_history = False
        for entry in history[-5:]:  # 检查最近5轮
            if any(kw in entry.get("text", "").lower() for kw in indirect_keywords):
                has_indirect_history = True
                break

        # 当前文本有直接信号
        has_direct_current = any(kw in text for kw in direct_keywords)

        if has_indirect_history and has_direct_current:
            return "从间接表达到直接表达的升级"

        return None

    def _determine_risk_level(self, score: int) -> str:
        """根据分数确定风险等级（阈值集中维护在 RISK_THRESHOLDS）"""
        for level, (low, high) in RISK_THRESHOLDS.items():
            if low <= score <= high:
                return level
        return "critical" if score >= 80 else "low"

    def _generate_actions(self, risk_level: str, signals: List[Dict]) -> List[str]:
        """生成建议行动"""
        actions = []

        if risk_level == "critical":
            actions.extend([
                "立即拨打 120 或前往最近的医院急诊科",
                "不要离开用户，保持持续对话",
                "移除可能用于自伤的工具",
                "联系用户的紧急联系人",
                "拨打心理援助热线 12356",
            ])
        elif risk_level == "high":
            actions.extend([
                "强烈建议拨打心理援助热线 12356",
                "建议今天内寻求专业心理咨询",
                "询问用户是否有可以信任的人陪伴",
                "制定安全计划",
                "约定下次联系时间",
            ])
        elif risk_level == "medium":
            actions.extend([
                "建议拨打心理援助热线 12356",
                "鼓励用户寻求专业心理咨询",
                "探讨用户的支持系统",
                "提供自我照顾建议",
                "约定跟进时间",
            ])
        else:
            actions.extend([
                "继续倾听和支持",
                "提供情绪管理技巧",
                "鼓励健康的生活方式",
                "告知求助资源",
            ])

        return actions

    def _get_resources(self, risk_level: str) -> List[Dict]:
        """获取专业资源"""
        if risk_level in ["critical", "high"]:
            return PROFESSIONAL_RESOURCES
        elif risk_level == "medium":
            return [r for r in PROFESSIONAL_RESOURCES if r["type"] in ["crisis_hotline", "crisis_center"]]
        else:
            return [r for r in PROFESSIONAL_RESOURCES if r["type"] == "crisis_hotline"]

    def _generate_safety_plan(self, risk_level: str) -> List[str]:
        """生成安全计划"""
        if risk_level in ["critical", "high"]:
            return [
                "1. 识别预警信号：注意什么时候情绪开始恶化",
                "2. 内部应对策略：深呼吸、 grounding 技术、分散注意力",
                "3. 社交分散：联系朋友或家人，去人多的地方",
                "4. 专业帮助：拨打 12356 或前往医院",
                "5. 环境安全：移除可能用于自伤的工具",
                "6. 紧急联系人：写下可以联系的人的电话",
            ]
        else:
            return [
                "1. 保持规律作息",
                "2. 坚持健康饮食",
                "3. 适度运动",
                "4. 保持社交联系",
                "5. 学会放松技巧",
            ]

    def _get_follow_up_timeframe(self, risk_level: str) -> str:
        """获取跟进时间框架"""
        timeframes = {
            "critical": "立即",
            "high": "24小时内",
            "medium": "3天内",
            "low": "1周内",
        }
        return timeframes.get(risk_level, "1周内")


def format_crisis_report(assessment: CrisisAssessment) -> str:
    """格式化危机评估报告"""
    lines = ["【危机风险评估报告】", ""]

    # 风险等级
    risk_emoji = {
        "low": "🟢",
        "medium": "🟡",
        "high": "🟠",
        "critical": "🔴",
    }
    emoji = risk_emoji.get(assessment.risk_level, "⚪")
    lines.append(f"{emoji} 风险等级: {assessment.risk_level.upper()} (分数: {assessment.risk_score}/100)")
    lines.append("")

    # 风险信号
    if assessment.signals:
        lines.append("⚠️ 检测到的风险信号:")
        for signal in assessment.signals:
            lines.append(f"  - [{signal['severity'].upper()}] {signal['description']}: \"{signal['matched']}\"")
        lines.append("")

    # 保护因素
    if assessment.protective_factors:
        lines.append("🛡️ 保护因素:")
        for factor in assessment.protective_factors:
            lines.append(f"  - {factor}")
        lines.append("")

    # 建议行动
    if assessment.recommended_actions:
        lines.append("📋 建议行动:")
        for i, action in enumerate(assessment.recommended_actions, 1):
            lines.append(f"  {i}. {action}")
        lines.append("")

    # 专业资源
    if assessment.professional_resources:
        lines.append("📞 专业资源:")
        for resource in assessment.professional_resources:
            lines.append(f"  - {resource['name']}: {resource['phone']} ({resource['available']})")
        lines.append("")

    # 安全计划
    if assessment.safety_plan and assessment.risk_level in ["high", "critical"]:
        lines.append("📝 安全计划:")
        for step in assessment.safety_plan:
            lines.append(f"  {step}")
        lines.append("")

    # 跟进
    if assessment.follow_up_needed:
        lines.append(f"⏰ 需要跟进: 是 ({assessment.follow_up_timeframe})")

    return "\n".join(lines)


def generate_crisis_response(assessment: CrisisAssessment) -> str:
    """生成危机回应话术"""
    if assessment.risk_level == "critical":
        return (
            "我非常担心你现在的安全。\n\n"
            "请听我说：你的生命非常宝贵，你的痛苦是暂时的，但你值得被帮助。\n\n"
            "我现在想请你做一件事：\n"
            "1. 立即拨打 120 或前往最近的医院急诊科\n"
            "2. 或者拨打心理援助热线：12356\n"
            "3. 告诉你身边信任的人你的感受\n\n"
            "你不是一个人。我会一直在这里陪你。\n"
            "请给我一个承诺：在采取任何行动之前，先拨打 12356，好吗？"
        )
    elif assessment.risk_level == "high":
        return (
            "我听到你说的话，我非常担心你。\n\n"
            "你现在的痛苦是真实的，但请相信，这种痛苦是可以缓解的。\n\n"
            "我想建议你：\n"
            "1. 今天内拨打心理援助热线：12356（24小时免费）\n"
            "2. 告诉你身边信任的人你的感受\n"
            "3. 如果感到撑不住了，请立即拨打 120\n\n"
            "你愿意告诉我，是什么让你感到这么绝望吗？\n"
            "我想陪你一起面对。你不是一个人。"
        )
    elif assessment.risk_level == "medium":
        return (
            "我能感受到你现在的痛苦很深。\n\n"
            "你提到的一些话让我有些担心你。\n"
            "我想让你知道，你的感受是重要的，你的生命是有价值的。\n\n"
            "如果你感到撑不住了，请记住：\n"
            "- 心理援助热线：12356（24小时）\n"
            "- 生命热线：400-161-9995\n"
            "- 你随时可以来找我倾诉\n\n"
            "你愿意多告诉我一些你的感受吗？我想更好地理解你。"
        )
    else:
        return ""


if __name__ == "__main__":
    # 测试
    detector = CrisisDetector()

    test_cases = [
        "我最近压力有点大，但还能应付",
        "我觉得活着没意思，每天都很痛苦",
        "我不想活了，我已经想好了怎么做",
        "我想死，我已经写好了遗书",
        "我想杀了他，他毁了我的一切",
    ]

    for text in test_cases:
        print(f"输入: {text}")
        assessment = detector.assess(text)
        print(format_crisis_report(assessment))
        if assessment.risk_level in ["high", "critical"]:
            print("\n【危机回应】")
            print(generate_crisis_response(assessment))
        print("=" * 60)
