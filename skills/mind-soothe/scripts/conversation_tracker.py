"""
对话追踪与进展记录器
追踪用户对话历史、情绪变化趋势、疏导进展阶段

默认工作目录为用户临时目录（避免在源码包内产生 state.json）。
如需指定路径，请显式传入绝对路径。
"""

import json
import os
import tempfile
from datetime import datetime
from typing import Dict, List, Optional
from dataclasses import dataclass, field, asdict


_DEFAULT_WORKSPACE_DIR = os.path.join(tempfile.gettempdir(), "mind-soothe")


@dataclass
class ConversationTurn:
    timestamp: str
    user_text: str
    emotion_primary: str = ""
    emotion_intensity: int = 5
    emotions_detected: List[str] = field(default_factory=list)
    cognitive_distortions: List[str] = field(default_factory=list)
    risk_level: str = "low"
    response_given: str = ""
    technique_used: str = ""
    phase: str = "opening"


@dataclass
class UserProfile:
    user_id: str = "default"
    first_session: str = ""
    last_session: str = ""
    total_sessions: int = 0
    total_turns: int = 0

    # 情绪趋势
    emotion_trend: List[Dict] = field(default_factory=list)  # [{date, emotion, intensity}]
    dominant_emotions: List[str] = field(default_factory=list)
    average_intensity: float = 5.0

    # 认知模式
    recurring_distortions: List[str] = field(default_factory=list)
    core_beliefs: List[str] = field(default_factory=list)

    # 需求画像
    primary_needs: List[str] = field(default_factory=list)

    # 进展追踪
    current_phase: str = "opening"
    phase_history: List[str] = field(default_factory=list)
    breakthroughs: List[str] = field(default_factory=list)
    action_commitments: List[Dict] = field(default_factory=list)

    # 风险追踪
    risk_history: List[Dict] = field(default_factory=list)
    highest_risk_level: str = "low"
    last_risk_assessment: str = ""

    # 有效技术记录
    effective_techniques: List[str] = field(default_factory=list)
    ineffective_techniques: List[str] = field(default_factory=list)

    # 会话摘要
    session_summaries: List[str] = field(default_factory=list)
    key_themes: List[str] = field(default_factory=list)


class ConversationTracker:
    """对话追踪器"""

    def __init__(self, workspace_dir: Optional[str] = None):
        self.workspace_dir = workspace_dir or _DEFAULT_WORKSPACE_DIR
        self.state_file = os.path.join(self.workspace_dir, "state.json")
        self.profile = UserProfile()
        self.current_turns: List[ConversationTurn] = []
        self._ensure_workspace()
        self._load_state()

    def _ensure_workspace(self):
        """确保工作目录存在"""
        os.makedirs(self.workspace_dir, exist_ok=True)

    def _load_state(self):
        """加载状态"""
        if os.path.exists(self.state_file):
            try:
                with open(self.state_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if "profile" in data:
                        profile_data = data["profile"]
                        for key, value in profile_data.items():
                            if hasattr(self.profile, key):
                                setattr(self.profile, key, value)
                    if "current_turns" in data:
                        self.current_turns = [
                            ConversationTurn(**turn) for turn in data["current_turns"]
                        ]
            except (json.JSONDecodeError, TypeError):
                pass

    def save_state(self):
        """保存状态"""
        data = {
            "profile": asdict(self.profile),
            "current_turns": [asdict(turn) for turn in self.current_turns],
            "last_updated": datetime.now().isoformat(),
        }
        with open(self.state_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def record_turn(
        self,
        user_text: str,
        emotion_assessment=None,
        response_given: str = "",
        technique_used: str = "",
        phase: str = "opening",
        risk_level: str = "low",
    ):
        """记录一轮对话"""
        turn = ConversationTurn(
            timestamp=datetime.now().isoformat(),
            user_text=user_text,
            response_given=response_given,
            technique_used=technique_used,
            phase=phase,
            risk_level=risk_level,
        )

        # 填充情绪评估数据
        if emotion_assessment:
            if hasattr(emotion_assessment, 'emotions') and emotion_assessment.emotions:
                turn.emotion_primary = emotion_assessment.emotions[0][0]
                turn.emotions_detected = [e[0] for e in emotion_assessment.emotions]
            if hasattr(emotion_assessment, 'intensity'):
                turn.emotion_intensity = emotion_assessment.intensity
            if hasattr(emotion_assessment, 'cognitive_distortions'):
                turn.cognitive_distortions = emotion_assessment.cognitive_distortions

        self.current_turns.append(turn)
        self._update_profile(turn)
        self.save_state()

    def _update_profile(self, turn: ConversationTurn):
        """更新用户画像"""
        now = datetime.now().isoformat()

        # 基础统计
        if not self.profile.first_session:
            self.profile.first_session = now
        self.profile.last_session = now
        self.profile.total_turns += 1

        # 情绪趋势
        self.profile.emotion_trend.append({
            "date": now[:10],
            "emotion": turn.emotion_primary,
            "intensity": turn.emotion_intensity,
        })

        # 更新主导情绪
        if turn.emotion_primary and turn.emotion_primary not in self.profile.dominant_emotions:
            self.profile.dominant_emotions.append(turn.emotion_primary)

        # 更新平均强度
        intensities = [t.get("intensity", 5) for t in self.profile.emotion_trend[-20:]]
        self.profile.average_intensity = sum(intensities) / len(intensities) if intensities else 5.0

        # 更新认知扭曲
        for d in turn.cognitive_distortions:
            if d not in self.profile.recurring_distortions:
                self.profile.recurring_distortions.append(d)

        # 更新阶段
        if turn.phase != self.profile.current_phase:
            self.profile.phase_history.append(f"{self.profile.current_phase} -> {turn.phase}")
            self.profile.current_phase = turn.phase

        # 风险追踪
        risk_levels = {"low": 0, "medium": 1, "high": 2, "critical": 3}
        if risk_levels.get(turn.risk_level, 0) > risk_levels.get(self.profile.highest_risk_level, 0):
            self.profile.highest_risk_level = turn.risk_level
        self.profile.last_risk_assessment = now

        if turn.risk_level != "low":
            self.profile.risk_history.append({
                "date": now,
                "level": turn.risk_level,
                "text_preview": turn.user_text[:100],
            })

    def get_emotion_trend_summary(self) -> str:
        """获取情绪趋势摘要"""
        if not self.profile.emotion_trend:
            return "暂无情绪数据"

        recent = self.profile.emotion_trend[-10:]
        lines = ["【情绪趋势】"]

        for entry in recent:
            intensity_bar = "█" * entry.get("intensity", 5) + "░" * (10 - entry.get("intensity", 5))
            lines.append(f"  {entry.get('date', 'N/A')}: {entry.get('emotion', 'N/A')} {intensity_bar} {entry.get('intensity', 5)}/10")

        avg = self.profile.average_intensity
        lines.append(f"\n  平均强度: {avg:.1f}/10")

        if len(recent) >= 2:
            first_half = recent[:len(recent)//2]
            second_half = recent[len(recent)//2:]
            avg_first = sum(e.get("intensity", 5) for e in first_half) / len(first_half)
            avg_second = sum(e.get("intensity", 5) for e in second_half) / len(second_half)

            if avg_second < avg_first - 0.5:
                lines.append("  趋势: 📉 情绪强度在下降（好转迹象）")
            elif avg_second > avg_first + 0.5:
                lines.append("  趋势: 📈 情绪强度在上升（需要关注）")
            else:
                lines.append("  趋势: ➡️ 情绪强度基本稳定")

        return "\n".join(lines)

    def get_progress_summary(self) -> str:
        """获取进展摘要"""
        lines = ["【疏导进展摘要】"]
        lines.append(f"  当前阶段: {self.profile.current_phase}")
        lines.append(f"  总对话轮次: {self.profile.total_turns}")
        lines.append(f"  主导情绪: {', '.join(self.profile.dominant_emotions[:3]) or '暂无'}")
        lines.append(f"  反复出现的认知扭曲: {', '.join(self.profile.recurring_distortions[:3]) or '暂无'}")
        lines.append(f"  最高风险等级: {self.profile.highest_risk_level}")

        if self.profile.breakthroughs:
            lines.append(f"  突破性时刻: {len(self.profile.breakthroughs)} 次")

        if self.profile.action_commitments:
            lines.append(f"  行动承诺: {len(self.profile.action_commitments)} 项")

        return "\n".join(lines)

    def get_recommended_focus(self) -> str:
        """获取推荐的疏导重点"""
        lines = ["【推荐疏导重点】"]

        # 基于主导情绪
        emotion_focus = {
            "焦虑": "重点关注焦虑管理技术：深呼吸、 grounding、认知重构",
            "抑郁": "重点关注行为激活：小步骤行动、愉悦活动、社交连接",
            "愤怒": "重点关注愤怒管理：情绪调节、 assertiveness 训练、放松技术",
            "孤独": "重点关注社交连接：人际关系探索、社交技能、归属感重建",
            "无助": "重点关注赋能：可控圈探索、小成功体验、自我效能感重建",
            "空虚": "重点关注意义重建：价值观探索、目标设定、意义感培养",
        }

        for emotion in self.profile.dominant_emotions[:2]:
            if emotion in emotion_focus:
                lines.append(f"  - {emotion_focus[emotion]}")

        # 基于认知扭曲
        if self.profile.recurring_distortions:
            lines.append(f"  - 需要持续挑战的认知扭曲: {', '.join(self.profile.recurring_distortions[:3])}")

        # 基于风险
        if self.profile.highest_risk_level in ["high", "critical"]:
            lines.append("  - ⚠️ 需要持续关注安全风险，确保专业支持到位")

        return "\n".join(lines)

    def end_session(self, session_summary: str = ""):
        """结束当前会话"""
        self.profile.total_sessions += 1
        if session_summary:
            self.profile.session_summaries.append(session_summary)
        self.current_turns = []
        self.save_state()

    def get_session_count(self) -> int:
        """获取当前会话轮次"""
        return len(self.current_turns)


if __name__ == "__main__":
    import shutil

    # 演示模式使用临时目录，避免在源码包中落盘
    demo_dir = os.path.join(tempfile.gettempdir(), "mind-soothe-demo")
    shutil.rmtree(demo_dir, ignore_errors=True)
    tracker = ConversationTracker(workspace_dir=demo_dir)

    # 模拟记录
    class MockAssessment:
        emotions = [("焦虑", 8.0)]
        intensity = 7
        cognitive_distortions = ["灾难化"]

    tracker.record_turn("我最近压力好大", MockAssessment(), "我能感受到...", "情绪命名", "opening")
    tracker.record_turn("工作做不完，老板一直催", MockAssessment(), "听起来...", "反映式倾听", "venting")

    print(tracker.get_emotion_trend_summary())
    print()
    print(tracker.get_progress_summary())
    print()
    print(tracker.get_recommended_focus())
