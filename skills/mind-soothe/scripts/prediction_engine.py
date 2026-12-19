"""
话术推演预测引擎
基于当前对话上下文和情绪评估结果，预判用户接下来可能说的话
提前准备针对性的疏导策略
"""

import json
import random
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field, asdict
from enum import Enum


class ConversationPhase(Enum):
    OPENING = "opening"          # 开场倾诉
    VENTING = "venting"          # 情绪宣泄
    EXPLORING = "exploring"      # 深入探索
    RESISTANCE = "resistance"    # 阻抗阶段
    INSIGHT = "insight"          # 领悟阶段
    ACTION = "action"            # 行动准备
    CLOSING = "closing"          # 结束阶段


@dataclass
class PredictedUtterance:
    text: str
    probability: float  # 0-1
    trigger_condition: str
    recommended_response: str
    technique: str
    category: str  # resistance/deepening/shift/positive/negative


@dataclass
class PredictionResult:
    predictions: List[PredictedUtterance] = field(default_factory=list)
    conversation_phase: str = "opening"
    phase_confidence: float = 0.5
    recommended_strategy: str = ""
    next_techniques: List[str] = field(default_factory=list)
    warning_signals: List[str] = field(default_factory=list)

    def to_dict(self):
        return asdict(self)


# ============================================================
# 话术推演知识库
# ============================================================

# 基于情绪类型的推演模板
EMOTION_TRAJECTORY = {
    "焦虑": {
        "escalation": [
            "但是万一真的发生了怎么办...",
            "我控制不了自己不去想...",
            "我越想越害怕...",
            "如果最坏的情况发生了，我真的不知道该怎么办...",
            "我感觉心跳好快，好像要窒息了...",
        ],
        "resistance": [
            "我知道我不应该焦虑，但我就是做不到...",
            "你说的这些方法我试过了，没用...",
            "别人都不会像我这样...",
            "我就是控制不住自己...",
        ],
        "shift": [
            "也许我可以试试看...",
            "你说的有道理，我之前没想过...",
            "好像确实没有那么糟...",
            "我可以先从小事做起...",
        ],
        "deepening": [
            "其实我焦虑的不只是这件事...",
            "我从小就很容易紧张...",
            "我觉得我一直在担心失去什么...",
            "可能是因为我太在乎了...",
        ],
    },
    "抑郁": {
        "escalation": [
            "我觉得永远不会好了...",
            "我什么都不想做，连起床都困难...",
            "我觉得我是个负担...",
            "没有人会在乎我...",
            "我已经很久没有开心过了...",
        ],
        "resistance": [
            "你不明白，我真的做不到...",
            "这些方法对我没用...",
            "我已经试过了，都没有用...",
            "我就是个没用的人...",
        ],
        "shift": [
            "也许情况没有我想的那么糟...",
            "我今天确实完成了一件小事...",
            "有人关心我的感觉还不错...",
            "也许我可以再试一次...",
        ],
        "deepening": [
            "其实我一直觉得自己不够好...",
            "我从小就被要求要做到最好...",
            "我觉得我从来没有真正被爱过...",
            "我害怕别人看到真实的我...",
        ],
    },
    "愤怒": {
        "escalation": [
            "我越想越气，凭什么是我...",
            "我真想报复回去...",
            "这个世界太不公平了...",
            "我受够了，我不想再忍了...",
        ],
        "resistance": [
            "你不理解，他/她真的太过分了...",
            "我没办法不生气...",
            "忍气吞声不是我的风格...",
            "我为什么要原谅他/她...",
        ],
        "shift": [
            "也许我可以换个角度看...",
            "生气确实解决不了问题...",
            "我不想让这件事继续影响我...",
            "也许我可以先冷静下来...",
        ],
        "deepening": [
            "其实我生气的背后是很受伤...",
            "我觉得我的付出没有被看到...",
            "我一直觉得自己被忽视了...",
            "我害怕再次被伤害...",
        ],
    },
    "孤独": {
        "escalation": [
            "没有人真正关心我...",
            "我永远都是一个人...",
            "我不属于任何地方...",
            "没有人会想念我...",
        ],
        "resistance": [
            "你不明白，我真的没有朋友...",
            "社交对我来说太难了...",
            "我已经习惯了一个人...",
            "别人不会喜欢真实的我...",
        ],
        "shift": [
            "也许我可以试着主动联系别人...",
            "其实也有一些人对我不错...",
            "我可以先从小范围开始...",
            "也许我需要给别人一个机会...",
        ],
        "deepening": [
            "我从小就不知道怎么和人相处...",
            "我害怕被拒绝...",
            "我觉得没有人会喜欢真实的我...",
            "我曾经被最好的朋友背叛过...",
        ],
    },
    "无助": {
        "escalation": [
            "我试过了所有方法，都没用...",
            "我觉得我永远都改变不了...",
            "没有人能帮助我...",
            "我已经放弃了...",
        ],
        "resistance": [
            "你不明白，我真的没有办法了...",
            "这些建议对我没用...",
            "我的情况不一样...",
            "我已经尽力了...",
        ],
        "shift": [
            "也许还有我没试过的方法...",
            "我可以再坚持一下...",
            "也许我需要寻求帮助...",
            "情况可能会慢慢好转...",
        ],
        "deepening": [
            "我一直觉得自己不够好...",
            "我害怕再次失败...",
            "我觉得我一直在孤军奋战...",
            "我不知道自己还能坚持多久...",
        ],
    },
}

# 基于认知扭曲的推演模板
DISTORTION_TRAJECTORY = {
    "非黑即白": [
        "如果做不到最好，那就是失败",
        "我要么成功，要么就是废物",
        "没有中间地带，只有好或坏",
    ],
    "过度概括": [
        "我什么都做不好",
        "每次都是这样",
        "永远都不会改变",
    ],
    "灾难化": [
        "如果失败了，我的人生就完了",
        "这是最坏的结果",
        "我无法承受这样的后果",
    ],
    "应该陈述": [
        "我应该做到完美",
        "我必须让所有人满意",
        "我不应该犯任何错误",
    ],
    "贴标签": [
        "我就是个失败者",
        "我太笨了",
        "我不值得被爱",
    ],
    "个人化": [
        "都是我的错",
        "如果不是我，事情不会变成这样",
        "我应该为所有人的问题负责",
    ],
}

# 基于对话阶段的推演模板
PHASE_TRAJECTORY = {
    ConversationPhase.OPENING: {
        "next_likely": [
            "其实还有一件事...",
            "我不知道该怎么说...",
            "你可能觉得我很矫情...",
            "我从来没跟别人说过这些...",
        ],
        "strategy": "继续保持开放和接纳，鼓励用户继续表达",
        "techniques": ["反映式倾听", "情绪命名", "正常化"],
    },
    ConversationPhase.VENTING: {
        "next_likely": [
            "我说完了，感觉好一些了...",
            "谢谢你听我说这些...",
            "我不知道该怎么办...",
            "你觉得我该怎么办？",
        ],
        "strategy": "情绪宣泄后，开始引导用户探索深层感受和需求",
        "techniques": ["总结确认", "深层共情", "需求探索"],
    },
    ConversationPhase.EXPLORING: {
        "next_likely": [
            "其实我一直在想...",
            "可能是因为...",
            "我从来没有这样想过...",
            "你说得对，我确实...",
        ],
        "strategy": "用户开始自我探索，继续深化理解，准备认知重构",
        "techniques": ["苏格拉底式提问", "认知重构", "例外探索"],
    },
    ConversationPhase.RESISTANCE: {
        "next_likely": [
            "但是...",
            "可是...",
            "我试过了，没用...",
            "你不明白...",
        ],
        "strategy": "用户出现阻抗，不要争论，用共情和好奇心化解",
        "techniques": ["共情式回应", "动机式访谈", "滚雪球技术"],
    },
    ConversationPhase.INSIGHT: {
        "next_likely": [
            "我明白了...",
            "原来是这样...",
            "我从来没有意识到...",
            "也许我可以换个方式...",
        ],
        "strategy": "用户获得领悟，巩固新认知，准备行为激活",
        "techniques": ["巩固领悟", "行为激活", "制定行动计划"],
    },
    ConversationPhase.ACTION: {
        "next_likely": [
            "我可以试试看...",
            "我想先从...开始",
            "我会努力的...",
            "谢谢你，我感觉有希望了...",
        ],
        "strategy": "用户准备行动，提供具体支持，设定小目标",
        "techniques": ["目标设定", "行动计划", "自我照顾提醒"],
    },
    ConversationPhase.CLOSING: {
        "next_likely": [
            "谢谢你，我感觉好多了...",
            "我会试试看的...",
            "我下次再来找你...",
            "再见...",
        ],
        "strategy": "结束对话，巩固成果，留下开放的门",
        "techniques": ["总结", "肯定", "希望锚点", "自我照顾提醒"],
    },
}

# 阻抗类型识别与应对
RESISTANCE_TYPES = {
    "否认": {
        "signals": ["我没事", "我很好", "不需要帮助", "这不是问题"],
        "response": "我尊重你的感受。也许现在还不是谈论这个的时候，但当你准备好了，我在这里。",
    },
    "合理化": {
        "signals": ["这很正常", "每个人都会这样", "没什么大不了的", "我习惯了"],
        "response": "你说得对，这确实是很常见的经历。但常见不代表不痛苦。你的感受值得被认真对待。",
    },
    "转移": {
        "signals": ["不说这个了", "换个话题吧", "其实我更想聊...", "对了，你知道吗..."],
        "response": "好的，我们可以聊你想聊的。但我想让你知道，之前的话题我也很关心，我们可以随时回来。",
    },
    "理智化": {
        "signals": ["从理性角度分析...", "客观地说...", "逻辑上讲...", "理论上..."],
        "response": "你的分析很有道理。但我想知道，在这些理性的分析背后，你的感受是什么？",
    },
    "对抗": {
        "signals": ["你不懂", "你不明白", "这对我没用", "你说得容易"],
        "response": "你说得对，我可能无法完全理解你的感受。但我愿意倾听，愿意尝试理解。你可以帮助我更好地理解你吗？",
    },
}


class PredictionEngine:
    """话术推演预测引擎"""

    def __init__(self):
        self.conversation_history: List[Dict] = []
        self.user_profile: Dict = {}
        self.current_phase: ConversationPhase = ConversationPhase.OPENING

    def predict(
        self,
        user_text: str,
        emotion_assessment=None,
        conversation_history: Optional[List[Dict]] = None,
        turn_count: int = 1
    ) -> PredictionResult:
        """
        预测用户接下来可能说的话

        Args:
            user_text: 当前用户输入
            emotion_assessment: 情绪评估结果
            conversation_history: 对话历史
            turn_count: 对话轮次
        """
        result = PredictionResult()

        # 1. 判断对话阶段
        self.current_phase = self._detect_phase(user_text, turn_count, conversation_history)
        result.conversation_phase = self.current_phase.value
        result.phase_confidence = 0.7

        # 2. 获取主要情绪和认知扭曲
        primary_emotion = self._get_primary_emotion(emotion_assessment)
        distortions = self._get_distortions(emotion_assessment)
        intensity = self._get_intensity(emotion_assessment)

        # 3. 基于情绪轨迹预测
        emotion_predictions = self._predict_by_emotion(primary_emotion, intensity, user_text)
        result.predictions.extend(emotion_predictions)

        # 4. 基于认知扭曲预测
        distortion_predictions = self._predict_by_distortion(distortions)
        result.predictions.extend(distortion_predictions)

        # 5. 基于对话阶段预测
        phase_predictions = self._predict_by_phase(self.current_phase)
        result.predictions.extend(phase_predictions)

        # 6. 检测阻抗信号
        resistance = self._detect_resistance(user_text)
        if resistance:
            result.warning_signals.append(f"检测到阻抗类型: {resistance}")
            resistance_prediction = self._predict_resistance_trajectory(resistance)
            if resistance_prediction:
                result.predictions.append(resistance_prediction)

        # 7. 生成推荐策略
        result.recommended_strategy = self._generate_strategy(
            self.current_phase, primary_emotion, intensity, distortions
        )

        # 8. 推荐下一步技术
        result.next_techniques = self._recommend_techniques(
            self.current_phase, primary_emotion, intensity
        )

        # 9. 按概率排序并去重
        result.predictions = self._deduplicate_and_sort(result.predictions)

        return result

    def _detect_phase(self, user_text: str, turn_count: int, history: Optional[List[Dict]]) -> ConversationPhase:
        """检测当前对话阶段"""
        text_lower = user_text.lower()

        # 危机信号优先级最高——一旦出现危机，阶段强制标记以便配套应急策略
        crisis_signals = ("不想活了", "想死", "自杀", "自残", "伤害自己")
        if any(s in text_lower for s in crisis_signals):
            return ConversationPhase.RESISTANCE  # 危机期按阻抗阶段处理并触发保护性策略

        # 阻抗信号
        resistance_signals = ["但是", "可是", "不过", "然而", "我试过了", "没用", "你不明白", "你不懂"]
        if any(s in text_lower for s in resistance_signals):
            return ConversationPhase.RESISTANCE

        # 领悟信号
        insight_signals = ["我明白了", "原来", "我突然意识到", "你说得对", "也许我可以"]
        if any(s in text_lower for s in insight_signals):
            return ConversationPhase.INSIGHT

        # 行动信号
        action_signals = ["我可以试", "我会努力", "我想开始", "我打算", "我决定"]
        if any(s in text_lower for s in action_signals):
            return ConversationPhase.ACTION

        # 结束信号
        closing_signals = ["谢谢", "感觉好多了", "我要走了", "再见", "下次再聊", "我先休息"]
        if any(s in text_lower for s in closing_signals):
            return ConversationPhase.CLOSING

        # 阶段判定参考轮次，但设置合理上限
        if turn_count <= 2:
            return ConversationPhase.OPENING
        elif turn_count <= 4:
            return ConversationPhase.VENTING
        elif turn_count <= 8:
            return ConversationPhase.EXPLORING
        elif turn_count <= 12:
            return ConversationPhase.EXPLORING
        else:
            # 超过 12 轮仍未出现结束/行动信号，需要主动邀请收束
            return ConversationPhase.CLOSING

    def _get_primary_emotion(self, assessment) -> str:
        if assessment and hasattr(assessment, 'emotions') and assessment.emotions:
            return assessment.emotions[0][0]
        return "悲伤"

    def _get_distortions(self, assessment) -> List[str]:
        if assessment and hasattr(assessment, 'cognitive_distortions'):
            return assessment.cognitive_distortions
        return []

    def _get_intensity(self, assessment) -> int:
        if assessment and hasattr(assessment, 'intensity'):
            return assessment.intensity
        return 5

    def _predict_by_emotion(self, emotion: str, intensity: int, user_text: str) -> List[PredictedUtterance]:
        """基于情绪轨迹预测"""
        predictions = []
        trajectory = EMOTION_TRAJECTORY.get(emotion, {})

        # 根据强度选择轨迹
        if intensity >= 7:
            category = "escalation"
        elif intensity >= 4:
            category = "resistance"
        else:
            category = "shift"

        utterances = trajectory.get(category, [])
        for i, text in enumerate(utterances[:3]):
            prob = 0.7 - (i * 0.15)
            predictions.append(PredictedUtterance(
                text=text,
                probability=prob,
                trigger_condition=f"情绪{emotion}强度{intensity}/10",
                recommended_response=self._get_response_for_utterance(text, emotion, category),
                technique=self._get_technique_for_category(category),
                category=category
            ))

        # 也添加深化预测
        deepening = trajectory.get("deepening", [])
        for i, text in enumerate(deepening[:2]):
            predictions.append(PredictedUtterance(
                text=text,
                probability=0.5 - (i * 0.1),
                trigger_condition=f"情绪{emotion}深层探索",
                recommended_response=self._get_response_for_utterance(text, emotion, "deepening"),
                technique="深层共情 + 探索性提问",
                category="deepening"
            ))

        return predictions

    def _predict_by_distortion(self, distortions: List[str]) -> List[PredictedUtterance]:
        """基于认知扭曲预测"""
        predictions = []
        for distortion in distortions[:2]:
            utterances = DISTORTION_TRAJECTORY.get(distortion, [])
            for i, text in enumerate(utterances[:2]):
                predictions.append(PredictedUtterance(
                    text=text,
                    probability=0.6 - (i * 0.1),
                    trigger_condition=f"认知扭曲: {distortion}",
                    recommended_response=f"我注意到你用了'{distortion}'的思维方式。让我们一起看看，有没有其他可能的看法？",
                    technique="认知重构",
                    category="cognitive"
                ))
        return predictions

    def _predict_by_phase(self, phase: ConversationPhase) -> List[PredictedUtterance]:
        """基于对话阶段预测"""
        predictions = []
        phase_data = PHASE_TRAJECTORY.get(phase, {})
        utterances = phase_data.get("next_likely", [])

        for i, text in enumerate(utterances[:3]):
            predictions.append(PredictedUtterance(
                text=text,
                probability=0.6 - (i * 0.1),
                trigger_condition=f"对话阶段: {phase.value}",
                recommended_response=phase_data.get("strategy", "继续倾听和共情"),
                technique=", ".join(phase_data.get("techniques", [])),
                category="phase"
            ))

        return predictions

    def _detect_resistance(self, user_text: str) -> Optional[str]:
        """检测阻抗类型"""
        text_lower = user_text.lower()
        for resistance_type, config in RESISTANCE_TYPES.items():
            for signal in config["signals"]:
                if signal in text_lower:
                    return resistance_type
        return None

    def _predict_resistance_trajectory(self, resistance_type: str) -> Optional[PredictedUtterance]:
        """预测阻抗轨迹"""
        config = RESISTANCE_TYPES.get(resistance_type)
        if config:
            return PredictedUtterance(
                text=f"[阻抗持续] 用户可能继续使用{resistance_type}策略",
                probability=0.5,
                trigger_condition=f"阻抗类型: {resistance_type}",
                recommended_response=config["response"],
                technique="动机式访谈 - 滚雪球技术",
                category="resistance"
            )
        return None

    def _get_response_for_utterance(self, utterance: str, emotion: str, category: str) -> str:
        """为预测的话术生成推荐回应"""
        response_templates = {
            "escalation": [
                f"我能感受到你的{emotion}在加深。让我们一起慢下来，先深呼吸几次，好吗？",
                f"这种{emotion}的感觉越来越强烈了。我想让你知道，我在这里，不会离开。",
                f"我听到你的{emotion}在升级。让我们先停下来，照顾一下你的感受。",
            ],
            "resistance": [
                "我理解你觉得这些方法可能没用。我们可以一起找到适合你的方式。",
                "你的顾虑是有道理的。让我们不急着找解决方案，先多了解一些你的感受。",
                "我尊重你的想法。也许我们可以换个角度来看这个问题。",
            ],
            "shift": [
                "我很高兴看到你在尝试新的想法。这需要很大的勇气。",
                "你的开放态度让我很感动。让我们一起探索这种可能性。",
                "这是一个很好的开始。你觉得接下来可以怎么做？",
            ],
            "deepening": [
                "谢谢你愿意分享这么深层的感受。这需要很大的信任。",
                "我能感受到这对你来说有多重要。让我们继续探索。",
                "你的自我觉察能力很强。这种理解是改变的开始。",
            ],
        }

        templates = response_templates.get(category, response_templates["deepening"])
        return random.choice(templates)

    def _get_technique_for_category(self, category: str) -> str:
        """获取对应类别的技术"""
        techniques = {
            "escalation": "稳定化技术 + 接地练习",
            "resistance": "动机式访谈 + 共情式回应",
            "shift": "肯定赋能 + 行为激活",
            "deepening": "深层共情 + 探索性提问",
            "cognitive": "认知重构 + 证据检验",
        }
        return techniques.get(category, "共情式倾听")

    def _generate_strategy(self, phase: ConversationPhase, emotion: str, intensity: int, distortions: List[str]) -> str:
        """生成整体策略建议"""
        strategies = []

        # 基于阶段
        phase_strategies = {
            ConversationPhase.OPENING: "建立信任关系，鼓励表达，不急于给建议",
            ConversationPhase.VENTING: "充分接纳情绪宣泄，提供安全的空间",
            ConversationPhase.EXPLORING: "引导深层探索，帮助用户理解自己的感受和需求",
            ConversationPhase.RESISTANCE: "不争论，用共情和好奇心化解阻抗",
            ConversationPhase.INSIGHT: "巩固新领悟，准备转化为行动",
            ConversationPhase.ACTION: "支持具体行动，设定可实现的小目标",
            ConversationPhase.CLOSING: "总结成果，留下希望，保持开放的门",
        }
        strategies.append(phase_strategies.get(phase, "继续倾听和共情"))

        # 基于情绪强度
        if intensity >= 8:
            strategies.append("情绪强度很高，优先稳定化，不急于探索")
        elif intensity >= 6:
            strategies.append("情绪强度较高，先处理情绪，再处理问题")

        # 基于认知扭曲
        if distortions:
            strategies.append(f"注意{distortions[0]}的认知模式，适时进行认知重构")

        return "; ".join(strategies)

    def _recommend_techniques(self, phase: ConversationPhase, emotion: str, intensity: int) -> List[str]:
        """推荐下一步技术"""
        techniques = []

        # 基础技术
        techniques.append("反映式倾听")
        techniques.append("情绪命名")

        # 基于阶段
        if phase in [ConversationPhase.OPENING, ConversationPhase.VENTING]:
            techniques.extend(["正常化", "感受验证", "开放性邀请"])
        elif phase == ConversationPhase.EXPLORING:
            techniques.extend(["深层共情", "探索性提问", "需求探索"])
        elif phase == ConversationPhase.RESISTANCE:
            techniques.extend(["动机式访谈", "滚雪球技术", "共情式回应"])
        elif phase == ConversationPhase.INSIGHT:
            techniques.extend(["巩固领悟", "认知重构", "例外探索"])
        elif phase == ConversationPhase.ACTION:
            techniques.extend(["行为激活", "目标设定", "行动计划"])
        elif phase == ConversationPhase.CLOSING:
            techniques.extend(["总结", "肯定", "希望锚点", "自我照顾提醒"])

        # 基于强度
        if intensity >= 7:
            techniques.insert(0, "稳定化技术")
            techniques.insert(1, "接地练习")

        return techniques

    def _deduplicate_and_sort(self, predictions: List[PredictedUtterance]) -> List[PredictedUtterance]:
        """去重并按概率排序：相同文本同一类别视为重复，不同类别保留"""
        seen = set()
        unique = []
        for p in predictions:
            key = (p.text, p.category)
            if key not in seen:
                seen.add(key)
                unique.append(p)
        return sorted(unique, key=lambda x: x.probability, reverse=True)[:8]


def format_prediction_report(result: PredictionResult) -> str:
    """格式化预测报告"""
    lines = ["【话术推演预测报告】", ""]

    lines.append(f"📍 对话阶段: {result.conversation_phase} (置信度: {result.phase_confidence:.0%})")
    lines.append("")

    if result.predictions:
        lines.append("🔮 预测话术:")
        for i, p in enumerate(result.predictions[:5], 1):
            lines.append(f"  {i}. \"{p.text}\"")
            lines.append(f"     概率: {p.probability:.0%} | 类别: {p.category}")
            lines.append(f"     触发条件: {p.trigger_condition}")
            lines.append(f"     推荐回应: {p.recommended_response[:60]}...")
            lines.append("")

    if result.warning_signals:
        lines.append("⚠️ 预警信号:")
        for signal in result.warning_signals:
            lines.append(f"  - {signal}")
        lines.append("")

    lines.append(f"📋 推荐策略: {result.recommended_strategy}")
    lines.append("")

    if result.next_techniques:
        lines.append("🛠️ 推荐技术:")
        for tech in result.next_techniques[:5]:
            lines.append(f"  - {tech}")

    return "\n".join(lines)


if __name__ == "__main__":
    # 测试
    engine = PredictionEngine()

    # 模拟情绪评估结果
    class MockAssessment:
        emotions = [("焦虑", 8.5), ("无助", 6.0)]
        intensity = 7
        cognitive_distortions = ["灾难化", "应该陈述"]
        psychological_needs = ["掌控感", "被认可"]

    test_cases = [
        ("我最近压力好大，工作做不完，老板还一直催", 1),
        ("但是我真的做不到，我试过了", 3),
        ("也许我可以试试看", 5),
        ("谢谢你，我感觉好多了", 7),
    ]

    for text, turn in test_cases:
        print(f"用户: {text} (轮次: {turn})")
        result = engine.predict(text, MockAssessment(), turn_count=turn)
        print(format_prediction_report(result))
        print("=" * 60)
