"""
共情回应生成器
基于情绪评估结果，生成符合罗杰斯人本主义疗法的共情式回应
绝不反驳用户，100% 接纳式回应
"""

import random
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass


@dataclass
class EmpathyResponse:
    primary_response: str
    follow_up_question: str
    validation_statement: str
    empathy_level: int  # 1-5
    technique_used: str
    alternative_responses: List[str]


# ============================================================
# 共情回应模板库
# ============================================================

# 情绪命名模板
EMOTION_LABELING = {
    "焦虑": [
        "我能感受到你现在心里很不安，那种悬着的感觉一定很不好受",
        "听起来你一直在担心很多事情，那种紧绷的感觉一定让你很疲惫",
        "你内心那种忐忑不安的感觉，我能体会到",
        "那种心里七上八下、放不下来的感觉，真的很折磨人",
    ],
    "抑郁": [
        "我能感受到你心里那种沉甸甸的感觉，好像什么都提不起劲",
        "那种灰暗的、看不到光亮的感觉，一定让你很孤独",
        "你心里那种深深的疲惫和无力感，我能感受到",
        "那种对什么都失去兴趣、心里空空的感觉，真的很煎熬",
    ],
    "愤怒": [
        "我能感受到你心里的那团火，那种被激怒的感觉一定很强烈",
        "遇到这样的事情，感到愤怒是完全正常的反应",
        "你心里那股憋屈和愤怒，我能理解",
        "那种不公平的感觉确实会让人很生气",
    ],
    "恐惧": [
        "那种害怕的感觉一定让你很不安",
        "面对这样的情况，感到恐惧是很自然的",
        "我能感受到你内心的恐惧和不安",
        "那种担惊受怕的感觉，真的很消耗人",
    ],
    "羞耻": [
        "那种觉得丢脸的感觉一定让你很不好受",
        "我能理解那种想要找个地缝钻进去的感觉",
        "那种羞愧感一定让你很痛苦",
        "你觉得很没面子，这种感觉我能理解",
    ],
    "孤独": [
        "那种没有人理解的感觉，真的很孤独",
        "我能感受到你内心的孤独，好像周围没有人能真正懂你",
        "一个人扛着所有的感觉，一定很累",
        "那种格格不入、被孤立的感觉，真的很难受",
    ],
    "悲伤": [
        "我能感受到你心里的难过，那种痛是真实的",
        "失去的痛苦一定让你很心碎",
        "你心里的悲伤，我能感受到",
        "那种想哭的冲动，不需要忍着",
    ],
    "无助": [
        "那种看不到出路的感觉，一定很绝望",
        "我能感受到你的无力感，好像怎么努力都没有用",
        "那种走投无路的感觉，真的很让人崩溃",
        "你觉得没有办法了，这种无助感我能理解",
    ],
    "愧疚": [
        "你心里那种自责的感觉一定很不好受",
        "我能感受到你对自己的苛责",
        "那种内疚感一直在折磨着你",
        "你把责任都揽在自己身上，这种负担一定很重",
    ],
    "空虚": [
        "那种心里空空的感觉，好像找不到活着的意义",
        "我能感受到你内心的迷茫和空虚",
        "那种不知道为了什么而努力的感觉，确实很让人困惑",
        "你觉得生活失去了方向，这种迷失感我能理解",
    ],
    "迷茫": [
        "我能体会到那种说不清、道不明的不确定感",
        "那种好像一切都看不清、找不到路的感觉，一定让你很不安",
        "面对这种不确定，感到迷茫是很自然的反应",
        "我可以陪你一起，一点一点把局面理一理，不着急",
    ],
}

# 感受验证模板
VALIDATION_TEMPLATES = [
    "在这种情况下感到{emotion}是完全正常的，任何人面对这样的处境都会有类似的感受",
    "你的感受是真实的，也是完全可以理解的",
    "你有权利感到{emotion}，这并不代表你软弱",
    "经历了这样的事情，感到{emotion}是再正常不过的了",
    "你的感受值得被认真对待，不需要为它们感到抱歉",
    "能够感受到这些情绪，说明你是一个真实而有感受力的人",
    "这些情绪的存在是有原因的，它们在告诉你一些重要的信息",
]

# 开放性邀请模板
OPEN_INVITATIONS = [
    "愿意多告诉我一些吗？我想更好地理解你的感受",
    "你可以多说一些，我在听",
    "是什么让你有这样的感受？愿意跟我分享吗？",
    "我在这里，你可以慢慢说，不着急",
    "你愿意的话，可以告诉我更多关于这件事的细节",
    "我想了解你的感受，你可以放心地说",
    "还有什么想对我说的吗？我不会评判你",
    "你的感受对我来说很重要，请继续说",
]

# 肯定与赋能模板
AFFIRMATION_TEMPLATES = [
    "你能说出这些，说明你已经在面对自己的感受了，这需要很大的勇气",
    "谢谢你愿意信任我，跟我分享这些",
    "你一直在努力撑着，这本身就很不容易",
    "能够表达自己的感受，这本身就是一种力量",
    "你已经在寻找帮助了，这说明你内心还有希望",
    "面对这些困难，你还没有放弃，这很了不起",
    "你的坚强可能连你自己都没有意识到",
    "能够承认自己的脆弱，这比假装坚强更需要勇气",
]

# 希望锚点模板（在适当的时候使用）
HOPE_ANCHORS = [
    "虽然现在很难，但你已经在寻找改变了，这就是希望的开始",
    "你今天的倾诉，就是走向好转的第一步",
    "黑暗中总会有一线光，而你正在朝着那个方向走",
    "你比你想象的要坚强得多",
    "这些困难是暂时的，而你的韧性是持久的",
    "每一个愿意面对自己内心的人，都值得更好的明天",
    "你不是一个人在战斗，我会一直在这里",
    "改变可能不会一夜之间发生，但你已经在路上了",
]

# 禁止使用的回应（安全校验）
FORBIDDEN_PATTERNS = [
    "别想太多", "这有什么大不了的", "你应该", "别人比你更惨",
    "你要坚强", "时间会治愈一切", "你想开点", "不要难过",
    "不要焦虑", "不要害怕", "不要生气", "这没什么",
    "你太敏感了", "你反应过度了", "你小题大做",
    "别人都能做到", "你就是想太多", "你不够努力",
    "你为什么不", "你怎么不", "你应该学会",
    "这很正常，每个人都会", "忍一忍就过去了",
    "你这种想法是不对的", "你不应该这样想",
    "振作起来", "看开点", "别矫情", "别太脆弱",
    "你比很多人已经好多了", "人要知足", "比你惨的人多的是",
    "这点挫折算什么", "不要玻璃心", "坚强一点",
    "想那么多干嘛", "自己调节一下就好了", "至于吗",
    "别钻牛角尖", "这都过不去", "换个角度想想",
]

# 安全校验失败时的场景化兜底话术池
SAFE_FALLBACK_RESPONSES = [
    "我能感受到你现在很不好受。你的感受是真实的，也是完全可以理解的。"
    "愿意多告诉我一些吗？我想更好地理解你。",
    "谢谢你愿意跟我说这些。无论你现在的感受是什么，都是可以说的。"
    "我会一直在这里，陪你一起面对。",
    "我不想否定你任何感受，因为它们对你来说都是真实的。"
    "在你准备好之前，我们不急着做任何决定，慢慢来。",
]


class EmpathyResponseGenerator:
    """共情回应生成器"""

    def __init__(self):
        self.conversation_history: List[Dict] = []
        self.user_emotion_profile: Dict = {}

    def generate_response(
        self,
        user_text: str,
        emotion_assessment=None,
        conversation_stage: str = "initial",
        previous_emotions: Optional[List[str]] = None
    ) -> EmpathyResponse:
        """
        生成共情式回应

        Args:
            user_text: 用户输入文本
            emotion_assessment: 情绪评估结果（来自 emotion_assessor）
            conversation_stage: 对话阶段 (initial/exploring/deepening/closing)
            previous_emotions: 之前对话中识别到的情绪
        """

        # 获取主要情绪
        primary_emotion = self._get_primary_emotion(emotion_assessment)
        intensity = self._get_intensity(emotion_assessment)

        # 根据对话阶段选择回应策略
        if conversation_stage == "initial":
            response = self._generate_initial_response(primary_emotion, intensity)
        elif conversation_stage == "exploring":
            response = self._generate_exploring_response(primary_emotion, intensity, user_text)
        elif conversation_stage == "deepening":
            response = self._generate_deepening_response(primary_emotion, intensity, user_text)
        elif conversation_stage == "closing":
            response = self._generate_closing_response(primary_emotion, intensity)
        else:
            response = self._generate_initial_response(primary_emotion, intensity)

        # 安全校验：确保不包含禁止的回应模式
        response = self._safety_check(response)

        return response

    def _get_primary_emotion(self, assessment) -> str:
        """获取主要情绪"""
        if assessment and hasattr(assessment, 'emotions') and assessment.emotions:
            return assessment.emotions[0][0]
        return "悲伤"  # 默认

    def _get_intensity(self, assessment) -> int:
        """获取情绪强度"""
        if assessment and hasattr(assessment, 'intensity'):
            return assessment.intensity
        return 5

    def _generate_initial_response(self, emotion: str, intensity: int) -> EmpathyResponse:
        """生成初次回应"""
        # 情绪命名
        emotion_labels = EMOTION_LABELING.get(emotion, EMOTION_LABELING["悲伤"])
        primary = random.choice(emotion_labels)

        # 感受验证
        validation = random.choice(VALIDATION_TEMPLATES).format(emotion=emotion)

        # 开放性邀请
        follow_up = random.choice(OPEN_INVITATIONS)

        # 组合回应
        full_response = f"{primary}。{validation}。{follow_up}。"

        # 备选回应
        alternatives = [
            f"{random.choice(emotion_labels)}。{random.choice(OPEN_INVITATIONS)}。",
            f"{random.choice(VALIDATION_TEMPLATES).format(emotion=emotion)}。{random.choice(OPEN_INVITATIONS)}。",
        ]

        return EmpathyResponse(
            primary_response=full_response,
            follow_up_question=follow_up,
            validation_statement=validation,
            empathy_level=3,
            technique_used="情绪命名 + 感受验证 + 开放性邀请",
            alternative_responses=alternatives
        )

    def _generate_exploring_response(self, emotion: str, intensity: int, user_text: str) -> EmpathyResponse:
        """生成探索阶段回应"""
        # 深层共情
        deep_empathy = self._generate_deep_empathy(emotion, user_text)

        # 反映式倾听
        reflection = self._generate_reflection(user_text, emotion)

        # 探索性提问
        exploration_questions = self._generate_exploration_questions(emotion, intensity)
        follow_up = random.choice(exploration_questions)

        full_response = f"{reflection}。{deep_empathy}。{follow_up}"

        alternatives = [
            f"{deep_empathy}。{follow_up}",
            f"{reflection}。{follow_up}",
        ]

        return EmpathyResponse(
            primary_response=full_response,
            follow_up_question=follow_up,
            validation_statement=deep_empathy,
            empathy_level=4,
            technique_used="反映式倾听 + 深层共情 + 探索性提问",
            alternative_responses=alternatives
        )

    def _generate_deepening_response(self, emotion: str, intensity: int, user_text: str) -> EmpathyResponse:
        """生成深化阶段回应"""
        # 肯定与赋能
        affirmation = random.choice(AFFIRMATION_TEMPLATES)

        # 深层理解
        deep_understanding = self._generate_deep_understanding(emotion, user_text)

        # 引导性提问
        deepening_questions = self._generate_deepening_questions(emotion, intensity)
        follow_up = random.choice(deepening_questions)

        full_response = f"{deep_understanding}。{affirmation}。{follow_up}"

        alternatives = [
            f"{affirmation}。{follow_up}",
            f"{deep_understanding}。{follow_up}",
        ]

        return EmpathyResponse(
            primary_response=full_response,
            follow_up_question=follow_up,
            validation_statement=affirmation,
            empathy_level=5,
            technique_used="深层理解 + 肯定赋能 + 引导性提问",
            alternative_responses=alternatives
        )

    def _generate_closing_response(self, emotion: str, intensity: int) -> EmpathyResponse:
        """生成结束阶段回应"""
        # 肯定
        affirmation = random.choice(AFFIRMATION_TEMPLATES)

        # 希望锚点
        hope = random.choice(HOPE_ANCHORS)

        # 自我照顾提醒
        self_care = self._generate_self_care_reminder(emotion, intensity)

        full_response = f"{affirmation}。{hope}。{self_care}"

        return EmpathyResponse(
            primary_response=full_response,
            follow_up_question="",
            validation_statement=affirmation,
            empathy_level=4,
            technique_used="肯定 + 希望锚点 + 自我照顾提醒",
            alternative_responses=[f"{hope}。{self_care}"]
        )

    def _generate_deep_empathy(self, emotion: str, user_text: str) -> str:
        """生成深层共情"""
        deep_empathy_templates = {
            "焦虑": [
                "这种焦虑的背后，是不是还有一种对未来的不确定感？",
                "你一直在担心，可能是因为你太在乎了",
                "这种紧绷的状态，一定让你很疲惫吧",
            ],
            "抑郁": [
                "这种低落的感觉背后，是不是还有一种深深的孤独？",
                "你可能已经很久没有感受到真正的快乐了",
                "这种沉重的状态，一定消耗了你很多能量",
            ],
            "愤怒": [
                "这种愤怒的背后，是不是还有一种被伤害的感觉？",
                "你生气的可能不只是这件事本身，还有背后的不公平",
                "这种愤怒可能在告诉你，你的某些底线被触碰了",
            ],
            "孤独": [
                "这种孤独感的背后，是不是渴望有人能真正懂你？",
                "你可能一直在假装坚强，但内心其实很渴望被关心",
                "这种孤独不是因为身边没有人，而是没有人真正理解你",
            ],
            "无助": [
                "这种无助感的背后，是不是还有一种对失控的恐惧？",
                "你可能已经尝试了很多方法，但都没有看到效果",
                "这种无力感让你开始怀疑自己的能力",
            ],
        }

        templates = deep_empathy_templates.get(emotion, [
            "这种感受的背后，一定有很多复杂的情绪交织在一起",
            "你经历的这些，一定让你承受了很多",
        ])

        return random.choice(templates)

    def _generate_reflection(self, user_text: str, emotion: str) -> str:
        """生成反映式倾听"""
        # 提取用户文本中的关键信息
        text_preview = user_text[:50] if len(user_text) > 50 else user_text

        reflection_templates = [
            f"我听到你说，{text_preview}...这让你感到很{emotion}",
            f"所以你感到{emotion}，因为{text_preview}",
            f"你刚才提到{text_preview}，我能感受到这对你来说有多难",
        ]

        return random.choice(reflection_templates)

    def _generate_exploration_questions(self, emotion: str, intensity: int) -> List[str]:
        """生成探索性提问"""
        questions = {
            "焦虑": [
                "这种焦虑最强烈的时候是什么时候？",
                "当你感到焦虑时，你通常会怎么做？",
                "如果这种焦虑会说话，它在告诉你什么？",
                "你觉得是什么让你感到最不安？",
            ],
            "抑郁": [
                "这种低落的感觉持续多久了？",
                "有没有什么时候，哪怕一瞬间，你感觉稍微好一点？",
                "你觉得是什么让你感到最沉重？",
                "如果用一个词来形容你现在的状态，你会用什么？",
            ],
            "愤怒": [
                "是什么让你感到最生气？",
                "这种愤怒的感觉在身体的哪个部位最明显？",
                "你觉得这件事最让你无法接受的是什么？",
                "如果你能对这种愤怒说一句话，你会说什么？",
            ],
            "孤独": [
                "你最近一次感到被理解是什么时候？",
                "你觉得什么样的人才能真正理解你？",
                "这种孤独感最强烈的时候是什么时候？",
                "你希望有人能为你做些什么？",
            ],
            "无助": [
                "你觉得最让你感到无力的是什么？",
                "有没有什么事情，哪怕很小，是你觉得自己还能控制的？",
                "你之前有没有遇到过类似的感觉？那时候你是怎么过来的？",
                "如果有一个魔法可以解决一个问题，你最想解决什么？",
            ],
        }

        default_questions = [
            "你能多告诉我一些你的感受吗？",
            "这种感觉最强烈的时候是什么时候？",
            "你觉得是什么让你有这样的感受？",
            "你希望事情能变成什么样子？",
        ]

        return questions.get(emotion, default_questions)

    def _generate_deepening_questions(self, emotion: str, intensity: int) -> List[str]:
        """生成深化阶段提问"""
        questions = [
            "你觉得你现在最需要的是什么？",
            "如果情况能有一点点好转，你希望最先改变什么？",
            "你觉得自己有哪些力量是还没有被发现的？",
            "如果你的好朋友遇到同样的情况，你会怎么安慰他/她？",
            "你觉得这段经历让你学到了什么？",
            "有没有什么人或事，是你现在仍然感到感激的？",
            "你觉得什么对你来说是最重要的？",
            "如果一年后的你回头看现在，你希望看到什么？",
        ]
        return questions

    def _generate_deep_understanding(self, emotion: str, user_text: str) -> str:
        """生成深层理解"""
        understanding_templates = [
            f"我能感受到，这种{emotion}不仅仅是表面的情绪，它背后还有更深层的痛苦",
            f"你经历的这些，不仅仅是{emotion}那么简单，它触及到了你内心最深处的感受",
            f"这种{emotion}可能已经伴随你很久了，它已经成为了你生活的一部分",
            f"我能理解，这种{emotion}让你感到孤独，好像没有人能真正理解你",
        ]
        return random.choice(understanding_templates)

    def _generate_self_care_reminder(self, emotion: str, intensity: int) -> str:
        """生成自我照顾提醒"""
        if intensity >= 7:
            return "现在最重要的是照顾好自己。记得按时吃饭、尽量保证睡眠，如果感到撑不住了，请随时告诉我，或者拨打心理援助热线 12356"
        elif intensity >= 4:
            return "记得对自己温柔一点。可以尝试深呼吸、散步、听音乐，或者做任何让你感到稍微舒服一点的事情"
        else:
            return "继续保持对自己的关注。你已经在做得很好了，记得给自己一些休息和放松的时间"

    def _safety_check(self, response: EmpathyResponse) -> EmpathyResponse:
        """安全校验：确保回应不包含禁止的模式"""
        for pattern in FORBIDDEN_PATTERNS:
            if pattern in response.primary_response:
                response.primary_response = random.choice(SAFE_FALLBACK_RESPONSES)
                response.technique_used += " [安全校验触发]"
                response.empathy_level = max(response.empathy_level, 4)
                break
        return response


def generate_crisis_response(risk_level: str, risk_signals: List[str]) -> str:
    """生成危机回应"""
    if risk_level == "high":
        return (
            "我听到你说的话，我非常担心你。"
            "你现在的感受是真实的，你的痛苦也是真实的。"
            "但请相信，这种痛苦是暂时的，而你值得被帮助。\n\n"
            "我想请你做一件事：\n"
            "1. 现在就拨打心理援助热线：12356（24小时免费）\n"
            "2. 或者告诉你身边信任的人你的感受\n"
            "3. 如果你感到自己可能会伤害自己，请立即拨打 120\n\n"
            "你不是一个人。有很多人愿意帮助你，包括我。"
            "请给自己一个机会，也给关心你的人一个机会。"
            "我会一直在这里，不会离开。"
        )
    elif risk_level == "medium":
        return (
            "我能感受到你现在的痛苦很深。"
            "你提到的一些话让我有些担心你。"
            "我想让你知道，你的感受是重要的，你的生命是有价值的。\n\n"
            "如果你感到撑不住了，请记住：\n"
            "- 心理援助热线：12356（24小时）\n"
            "- 生命热线：400-161-9995\n"
            "- 你随时可以来找我倾诉\n\n"
            "你愿意告诉我，是什么让你感到这么绝望吗？"
            "我想陪你一起面对。"
        )
    else:
        return ""


if __name__ == "__main__":
    # 测试
    generator = EmpathyResponseGenerator()

    test_cases = [
        ("我最近压力好大，工作做不完，老板还一直催，感觉快撑不住了", "initial"),
        ("我觉得自己什么都做不好，就是个废物", "exploring"),
        ("和男朋友分手了，好难过，感觉再也不会有人爱我了", "deepening"),
        ("谢谢你听我说这么多，我感觉好一些了", "closing"),
    ]

    for text, stage in test_cases:
        print(f"用户: {text}")
        print(f"阶段: {stage}")
        response = generator.generate_response(text, conversation_stage=stage)
        print(f"回应: {response.primary_response}")
        print(f"技术: {response.technique_used}")
        print(f"共情层次: L{response.empathy_level}")
        print("-" * 60)
