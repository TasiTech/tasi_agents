"""Account-owned preferences inferred from ordinary chat requests."""
from __future__ import annotations

import re
from hashlib import sha256
from typing import Literal
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field


Language = Literal["Chinese", "English", "Cantonese"]
Detail = Literal["brief", "balanced", "detailed"]
AnswerFormat = Literal["paragraphs", "bullets", "table"]
WorkTopic = Literal["software", "operations", "knowledge", "documents", "data"]


class ReplyPreferences(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    language: Language | None = None
    detail: Detail | None = None
    format: AnswerFormat | None = None


class ProfilePreferences(ReplyPreferences):
    name: str = Field(default="", max_length=48)
    work_context: str = Field(default="", max_length=300)


class PersonalizationEdit(BaseModel):
    model_config = ConfigDict(extra="forbid")

    revision: str = Field(max_length=32)
    enabled: bool
    suggest_from_chat: bool
    learn_from_chat: bool | None = None
    preferences: ProfilePreferences


class UserPersonalization(BaseModel):
    revision: str = ""
    enabled: bool = False
    suggest_from_chat: bool = False
    learn_from_chat: bool = False
    preferences: ProfilePreferences = Field(default_factory=ProfilePreferences)
    suggestions: ReplyPreferences = Field(default_factory=ReplyPreferences)
    learned: ReplyPreferences = Field(default_factory=ReplyPreferences)
    frequent_topics: list[WorkTopic] = Field(default_factory=list)


class Observation(BaseModel):
    value: str
    session: str


class StoredPersonalization(UserPersonalization):
    observations: dict[str, Observation] = Field(default_factory=dict)

    def public(self) -> UserPersonalization:
        return UserPersonalization.model_validate(self.model_dump(exclude={"observations"}))


class PersonalizationConflict(RuntimeError):
    pass


def _store():
    from src.common.data_base import get_database_client

    return get_database_client()


def _key(user_id):
    return f"user:personalization:v1:{user_id}"


def _read(db, key):
    raw = db.get(key)
    return raw, StoredPersonalization.model_validate(raw) if raw is not None else StoredPersonalization()


def get_profile(user_id: str) -> UserPersonalization:
    return _read(_store(), _key(user_id))[1].public()


def save_profile(user_id: str, edit: PersonalizationEdit) -> UserPersonalization:
    db, key = _store(), _key(user_id)
    for _ in range(4):
        raw, current = _read(db, key)
        if current.revision != edit.revision:
            break
        learn = current.learn_from_chat if edit.learn_from_chat is None else edit.learn_from_chat
        changed = {field for field in ReplyPreferences.model_fields
                   if getattr(edit.preferences, field) != getattr(current.preferences, field)}
        suggestions = current.suggestions.model_dump(exclude=changed)
        saved = current.model_copy(update={
            "revision": uuid4().hex,
            "enabled": edit.enabled,
            "suggest_from_chat": edit.suggest_from_chat,
            "learn_from_chat": learn,
            "preferences": edit.preferences,
            "suggestions": ReplyPreferences.model_validate(
                suggestions if edit.enabled and edit.suggest_from_chat else {}
            ),
            "learned": ReplyPreferences.model_validate(current.learned.model_dump(exclude=changed)),
            "observations": {field: observation for field, observation in current.observations.items()
                             if edit.enabled and learn and field not in changed},
        })
        if db.compare_and_set_json(key, raw, saved.model_dump()):
            return saved.public()
    raise PersonalizationConflict("Personalization changed since it was loaded")


def clear_profile(user_id: str, revision: str) -> UserPersonalization:
    db, key = _store(), _key(user_id)
    for _ in range(4):
        raw, current = _read(db, key)
        if current.revision != revision:
            break
        if db.compare_and_set_json(key, raw, None):
            return UserPersonalization()
    raise PersonalizationConflict("Personalization changed since it was loaded")


def dismiss_suggestions(user_id: str, revision: str) -> UserPersonalization:
    return _clear_fields(user_id, revision, suggestions=ReplyPreferences())


def clear_learning(user_id: str, revision: str) -> UserPersonalization:
    return _clear_fields(user_id, revision, learned=ReplyPreferences(), frequent_topics=[], observations={})


def _clear_fields(user_id: str, revision: str, **fields) -> UserPersonalization:
    db, key = _store(), _key(user_id)
    for _ in range(4):
        raw, current = _read(db, key)
        if current.revision != revision:
            break
        if all(getattr(current, field) == value for field, value in fields.items()):
            return current.public()
        cleared = current.model_copy(update={"revision": uuid4().hex, **fields})
        if db.compare_and_set_json(key, raw, cleared.model_dump()):
            return cleared.public()
    raise PersonalizationConflict("Personalization changed since it was loaded")


_CHINESE = re.compile(r"(?:请\s*)?(?:请记住|记住|从现在起|以后|今后|默认)\s*[:：，,]?\s*(?:请\s*)?(?P<rule>.+)")
_ENGLISH = re.compile(r"(?:please\s+)?(?:remember|from now on|always)\s*[:,]?\s*(?:please\s+)?(?P<rule>.+)", re.I)
_LANGUAGE = {"中文": "Chinese", "普通话": "Chinese", "英文": "English", "英语": "English", "粤语": "Cantonese",
             "chinese": "Chinese", "english": "English", "cantonese": "Cantonese"}
_DETAIL = {"简洁": "brief", "简短": "brief", "详细": "detailed", "适中": "balanced", "精简": "brief", "简要": "brief",
           "concise": "brief", "brief": "brief", "detailed": "detailed", "balanced": "balanced"}
_FORMAT = {"条目": "bullets", "列表": "bullets", "分点": "bullets", "表格": "table", "段落": "paragraphs",
           "bullet points": "bullets", "a table": "table", "paragraphs": "paragraphs"}
_RULES = (
    ("language", re.compile(r"用(中文|普通话|英文|英语|粤语)(?:回答|回复)(?:我)?|(?:reply|answer|respond) in (chinese|english|cantonese)", re.I), _LANGUAGE),
    ("detail", re.compile(r"(?:回答|回复)?(简洁|简短|详细|适中|精简)(?:一点)?(?:回答|回复)?|(?:be|keep replies) (concise|brief|detailed|balanced)", re.I), _DETAIL),
    ("format", re.compile(r"(?:用|以)?(条目|列表|分点|表格|段落)(?:形式)?(?:回答|回复|展示)(?:我)?|(?:reply|answer|respond) (?:in|with) (bullet points|a table|paragraphs)", re.I), _FORMAT),
)

_REQUEST_RULES = (
    ("language", re.compile(
        r"^用(中文|普通话|英文|英语|粤语)(?:来)?(?:回答|回复|说明|解释|列出|总结|写)|"
        r"^(?:reply|answer|respond|explain|summarize) in (chinese|english|cantonese)\b", re.I), _LANGUAGE),
    ("detail", re.compile(
        r"^(简洁|简短|详细|精简|简要)(?:一点)?(?:回答|回复|说明|解释|介绍|总结|分析|概括)|"
        r"^(?:provide|give)(?: me)? a (concise|brief|detailed|balanced)\b", re.I), _DETAIL),
    ("format", re.compile(
        r"^(?:(?:用|以)(条目|列表|分点|表格|段落)(?:的?形式)?|(分点))(?:回答|回复|列出|展示|说明|总结|比较)|"
        r"^(?:把.{1,50}?)?(?:整理|汇总|输出)成(条目|列表|表格|段落)|"
        r"^(?:reply|answer|respond|list|compare|summarize)\b[^.!?]{0,140}?\b(?:in|with) "
        r"(bullet points|a table|paragraphs)\b", re.I), _FORMAT),
)
_TOPIC_REQUEST = re.compile(
    r"^(?:帮我\s*)?(?:用|以|实现|开发|重构|修复|编写|写|生成|制作|创建|做|分析|统计|计算|"
    r"检查|排查|部署|更新|优化|查找|检索|导入|整理|汇总|配置)|"
    r"^(?:build|create|write|test|review|fix|deploy|configure|debug|analyze|calculate|search|summarize)\b", re.I
)
_TOPIC_RULES: dict[WorkTopic, re.Pattern] = {
    "software": re.compile(r"代码|单元测试|接口测试|重构|代码审查|\b(?:refactor|code review|unit tests?)\b", re.I),
    "operations": re.compile(r"部署|服务器|容器|沙箱|运维|服务日志|\b(?:deploy|docker|kubernetes|server logs?)\b", re.I),
    "knowledge": re.compile(r"知识库|向量检索|\b(?:knowledge base|RAG|vector search)\b", re.I),
    "documents": re.compile(r"文档|演示稿|幻灯片|\b(?:pptx?|docx|powerpoint|presentation)\b", re.I),
    "data": re.compile(r"数据分析|汇总统计|数据报表|\b(?:xlsx|csv|spreadsheet|data analysis)\b", re.I),
}


def _explicit_preference(text: str) -> dict:
    # Whole-message matches only. Quoted examples, pasted content and unrelated facts are not learned.
    text = text.strip().rstrip("。.!！").strip()
    if not text or len(text) > 120 or any(char in text for char in "\r\n"):
        return {}
    directive = _CHINESE.fullmatch(text) or _ENGLISH.fullmatch(text)
    if directive:
        for field, pattern, values in _RULES:
            if match := pattern.fullmatch(directive["rule"]):
                value = next(group for group in match.groups() if group is not None)
                return {field: values[value.lower()]}
    return {}


def _usage_signals(text: str) -> tuple[dict, list[WorkTopic]]:
    text = text.strip()
    if len(text) > 240 or re.search(r'[\r\n`"“”「」『』<>]|不要|不用|别用|无需|\b(?:do not|don\'t|without)\b', text, re.I):
        return {}, []
    request = re.sub(r"^(?:请\s*|please\s+)", "", text, flags=re.I)
    preferences = {}
    for field, pattern, values in _REQUEST_RULES:
        if match := pattern.match(request):
            value = next(group for group in match.groups() if group is not None)
            preferences[field] = values[value.lower()]
    topics = [topic for topic, pattern in _TOPIC_RULES.items()
              if _TOPIC_REQUEST.match(request) and pattern.search(request)]
    return preferences, topics


def _learn(profile: StoredPersonalization, text: str, session_id: str) -> StoredPersonalization:
    explicit = _explicit_preference(text)
    preferences, topics = ({}, []) if explicit else _usage_signals(text)
    session = sha256(session_id.encode()).hexdigest()[:24]
    learned = profile.learned.model_dump(exclude_none=True)
    frequent_topics = list(profile.frequent_topics)
    observations = dict(profile.observations)

    def confirmed(field: str, value: str) -> bool:
        previous = observations.get(field)
        if field in explicit or (previous and previous.value == value and previous.session != session):
            observations.pop(field, None)
            return True
        if not previous or previous.value != value:
            observations[field] = Observation(value=value, session=session)
        return False

    for field, value in (explicit or preferences).items():
        if getattr(profile.preferences, field) is not None:
            continue
        if learned.get(field) == value:
            observations.pop(field, None)
        elif confirmed(field, value):
            learned[field] = value
    for topic in topics:
        if topic not in frequent_topics and confirmed(f"topic:{topic}", topic):
            frequent_topics.append(topic)

    return profile.model_copy(update={
        "learned": ReplyPreferences.model_validate(learned),
        "frequent_topics": frequent_topics,
        "observations": observations,
    })


def profile_for_turn(user_id: str, text: str = "", language: str | None = None, *,
                     session_id: str | None = None) -> dict:
    """Return reply defaults and optionally learn from this authenticated turn."""
    db, key = _store(), _key(user_id)
    raw, profile = _read(db, key)
    revision = profile.revision
    for _ in range(4):
        if not profile.enabled or profile.revision != revision:
            break
        if profile.learn_from_chat and session_id:
            updated = _learn(profile, text, session_id)
        elif profile.suggest_from_chat and (explicit := _explicit_preference(text)):
            pending = profile.suggestions.model_dump(exclude_none=True)
            for field, value in explicit.items():
                if value == getattr(profile.preferences, field):
                    pending.pop(field, None)
                else:
                    pending[field] = value
            updated = profile.model_copy(update={"suggestions": ReplyPreferences.model_validate(pending)})
        else:
            break
        if updated == profile:
            break
        if db.compare_and_set_json(key, raw, updated.model_dump()):
            profile = updated
            break
        raw, profile = _read(db, key)

    if not profile.enabled:
        return {}
    defaults = profile.learned.model_dump(exclude_none=True) if profile.learn_from_chat else {}
    defaults.update({field: value for field, value in profile.preferences.model_dump(exclude_none=True).items() if value})
    if profile.learn_from_chat and profile.frequent_topics:
        defaults["frequent_work_topics"] = profile.frequent_topics
    if language and language.strip().casefold() != "auto":
        defaults.pop("language", None)
    return defaults
