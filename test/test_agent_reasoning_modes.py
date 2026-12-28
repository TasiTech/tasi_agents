from types import SimpleNamespace

from src.agent.llm_agent import LLMAgent
from src.agent.loop_agent import LoopAgent
from src.agent.rag_agent import RAGAgent
from src.agent.task_agent import TaskAgent


def _stream_chunk(content: str):
    return SimpleNamespace(
        choices=[
            SimpleNamespace(
                delta=SimpleNamespace(
                    content=content,
                    get=lambda key, default=None: content if key == "content" else default,
                )
            )
        ]
    )


def _prepare_direct_agent(agent, captured):
    agent.name = "direct"
    agent.instruction = ""
    agent.args = {}
    agent.user_id = "tester"
    agent.use_emotion = False
    agent.language = None
    agent._get_context = lambda *args, **kwargs: ""  # type: ignore[attr-defined]
    agent._build_messages = lambda *args, **kwargs: [{"role": "user", "content": "hello"}]  # type: ignore[attr-defined]
    agent._extract_emotion_from_stream = lambda content, emotion, pending: {  # type: ignore[attr-defined]
        "emit": True,
        "content": content,
        "emotion": emotion,
        "pending_text": pending,
    }
    agent._save_to_memory = lambda *args, **kwargs: None  # type: ignore[attr-defined]
    agent._persist_session_assistant_message = lambda *args, **kwargs: None
    agent._generate_followup_questions = lambda *args, **kwargs: []

    def fake_call_llm(*args, **kwargs):
        captured.update(kwargs)
        return [_stream_chunk("ok")]

    agent._call_llm = fake_call_llm  # type: ignore[attr-defined]


def test_llm_agent_disables_reasoning_for_direct_response() -> None:
    captured = {}
    agent = object.__new__(LLMAgent)
    _prepare_direct_agent(agent, captured)

    chunks = list(agent.generate("hello"))

    assert chunks[0].content == "ok"
    assert captured["reasoning_enabled"] is False


def test_llm_agent_filters_streamed_think_content() -> None:
    captured = {}
    agent = object.__new__(LLMAgent)
    _prepare_direct_agent(agent, captured)

    def fake_call_llm(*args, **kwargs):
        captured.update(kwargs)
        return [
            _stream_chunk("<th"),
            _stream_chunk("ink>hidden"),
            _stream_chunk("</th"),
            _stream_chunk("ink>visible"),
        ]

    agent._call_llm = fake_call_llm  # type: ignore[attr-defined]

    chunks = list(agent.generate("hello"))

    text_chunks = [chunk.content for chunk in chunks if chunk.data_type == "text"]
    assert text_chunks == ["visible"]
    assert captured["reasoning_enabled"] is False


def test_llm_agent_from_config_forces_knowledge_base_disabled() -> None:
    agent = LLMAgent.from_config(
        {"agent_class": "LLMAgent", "name": "simple", "instruction": "", "memory": False},
        args={"language": "Chinese", "use_knowledge_base": True, "kb_id": "kb_111111", "doc_ids": ["doc_1"]},
    )

    assert agent.args["language"] == "Chinese"
    assert agent.args["use_knowledge_base"] is False
    assert "kb_id" not in agent.args
    assert "doc_ids" not in agent.args


def test_task_agent_default_config_disables_reasoning() -> None:
    assert TaskAgent.default_config()["reasoning_enabled"] is False


def test_loop_agent_defaults_reasoning_on() -> None:
    agent = object.__new__(LoopAgent)
    agent.args = {}
    agent.reasoning_enabled = agent._resolve_reasoning_enabled(default=True)

    assert agent._root_reasoning_llm_kwargs() == {"reasoning_enabled": True}


def test_rag_agent_disables_reasoning_for_answer_generation_by_default() -> None:
    captured = {}
    agent = object.__new__(RAGAgent)
    _prepare_direct_agent(agent, captured)
    agent._retrieve_references = lambda query: []  # type: ignore[attr-defined]
    agent._format_references = lambda references: "No references."  # type: ignore[attr-defined]
    agent.knowledge_base_only = False

    chunks = list(agent.generate("hello"))

    assert chunks[0].content == "ok"
    assert captured["reasoning_enabled"] is False


def test_rag_agent_respects_enabled_reasoning_setting() -> None:
    captured = {}
    agent = object.__new__(RAGAgent)
    _prepare_direct_agent(agent, captured)
    agent._retrieve_references = lambda query: []  # type: ignore[attr-defined]
    agent._format_references = lambda references: "No references."  # type: ignore[attr-defined]
    agent.knowledge_base_only = False
    agent.args = {"reasoning_enabled": True}

    chunks = list(agent.generate("hello"))

    assert chunks[0].content == "ok"
    assert captured["reasoning_enabled"] is True


def test_rag_agent_filters_streamed_think_content() -> None:
    captured = {}
    agent = object.__new__(RAGAgent)
    _prepare_direct_agent(agent, captured)
    agent._retrieve_references = lambda query: []  # type: ignore[attr-defined]
    agent._format_references = lambda references: "No references."  # type: ignore[attr-defined]
    agent.knowledge_base_only = False

    def fake_call_llm(*args, **kwargs):
        captured.update(kwargs)
        return [
            _stream_chunk("<think>hidden"),
            _stream_chunk("</think>answer"),
        ]

    agent._call_llm = fake_call_llm  # type: ignore[attr-defined]

    chunks = list(agent.generate("hello"))

    text_chunks = [chunk.content for chunk in chunks if chunk.data_type == "text"]
    assert text_chunks == ["answer"]
    assert captured["reasoning_enabled"] is False


def test_rag_agent_adds_kb_only_rules_and_refusal_instruction_to_prompt() -> None:
    captured = {}
    agent = object.__new__(RAGAgent)
    agent.name = "rag"
    agent.instruction = ""
    agent.use_emotion = False
    agent.language = None
    agent.use_knowledge_base = True
    agent.knowledge_base_only = True
    agent.refusal_instruction = "Refuse when there is no knowledge base evidence."
    agent._get_context = lambda *args, **kwargs: "base prompt"  # type: ignore[attr-defined]
    agent._retrieve_references = lambda query: [  # type: ignore[attr-defined]
        {"content": "The policy allows refunds within 7 days.", "metadata": {"doc_name": "Policy"}}
    ]
    agent._extract_emotion_from_stream = lambda content, emotion, pending: {  # type: ignore[attr-defined]
        "emit": True,
        "content": content,
        "emotion": emotion,
        "pending_text": pending,
    }
    agent._save_to_memory = lambda *args, **kwargs: None  # type: ignore[attr-defined]

    def fake_build_messages(query, system_instruction, history=None):
        captured["system_instruction"] = system_instruction
        return [{"role": "system", "content": system_instruction}, {"role": "user", "content": query}]

    def fake_call_llm(*args, **kwargs):
        captured.update(kwargs)
        return [_stream_chunk("ok")]

    agent._build_messages = fake_build_messages  # type: ignore[attr-defined]
    agent._call_llm = fake_call_llm  # type: ignore[attr-defined]

    chunks = list(agent.generate("refund?"))

    system_instruction = captured["system_instruction"]
    assert chunks[0].content == "ok"
    assert "Refusal Policy" in system_instruction
    assert "Refuse when there is no knowledge base evidence." in system_instruction
    assert "Answer only with the retrieved knowledge base context" in system_instruction
    assert "The policy allows refunds within 7 days." in system_instruction


def test_rag_agent_uses_kb_priority_rules_when_kb_only_is_disabled() -> None:
    captured = {}
    agent = object.__new__(RAGAgent)
    agent.name = "rag"
    agent.instruction = ""
    agent.use_emotion = False
    agent.language = None
    agent.use_knowledge_base = True
    agent.knowledge_base_only = False
    agent.refusal_instruction = "Refuse when there is no knowledge base evidence."
    agent._get_context = lambda *args, **kwargs: "base prompt"  # type: ignore[attr-defined]
    agent._retrieve_references = lambda query: [  # type: ignore[attr-defined]
        {"content": "The policy allows refunds within 7 days.", "metadata": {"doc_name": "Policy"}}
    ]
    agent._extract_emotion_from_stream = lambda content, emotion, pending: {  # type: ignore[attr-defined]
        "emit": True,
        "content": content,
        "emotion": emotion,
        "pending_text": pending,
    }
    agent._save_to_memory = lambda *args, **kwargs: None  # type: ignore[attr-defined]

    def fake_build_messages(query, system_instruction, history=None):
        captured["system_instruction"] = system_instruction
        return [{"role": "system", "content": system_instruction}, {"role": "user", "content": query}]

    def fake_call_llm(*args, **kwargs):
        captured.update(kwargs)
        return [_stream_chunk("ok")]

    agent._build_messages = fake_build_messages  # type: ignore[attr-defined]
    agent._call_llm = fake_call_llm  # type: ignore[attr-defined]

    chunks = list(agent.generate("refund?"))

    system_instruction = captured["system_instruction"]
    assert chunks[0].content == "ok"
    assert "Use the retrieved knowledge base context as the primary source" in system_instruction
    assert "If you add general model knowledge" in system_instruction
    assert "Answer only with the retrieved knowledge base context" not in system_instruction
    assert "Refusal Policy" not in system_instruction
    assert "The policy allows refunds within 7 days." in system_instruction


def test_rag_agent_falls_back_to_model_knowledge_without_retrieval_results() -> None:
    captured = {}
    agent = object.__new__(RAGAgent)
    agent.name = "rag"
    agent.instruction = ""
    agent.use_emotion = False
    agent.language = None
    agent.use_knowledge_base = True
    agent.knowledge_base_only = False
    agent.refusal_instruction = "Refuse when there is no knowledge base evidence."
    agent._get_context = lambda *args, **kwargs: "base prompt"  # type: ignore[attr-defined]
    agent._retrieve_references = lambda query: []  # type: ignore[attr-defined]
    agent._extract_emotion_from_stream = lambda content, emotion, pending: {  # type: ignore[attr-defined]
        "emit": True,
        "content": content,
        "emotion": emotion,
        "pending_text": pending,
    }
    agent._save_to_memory = lambda *args, **kwargs: None  # type: ignore[attr-defined]

    def fake_build_messages(query, system_instruction, history=None):
        captured["system_instruction"] = system_instruction
        return [{"role": "system", "content": system_instruction}, {"role": "user", "content": query}]

    def fake_call_llm(*args, **kwargs):
        captured.update(kwargs)
        return [_stream_chunk("model answer")]

    agent._build_messages = fake_build_messages  # type: ignore[attr-defined]
    agent._call_llm = fake_call_llm  # type: ignore[attr-defined]

    chunks = list(agent.generate("general question?"))

    system_instruction = captured["system_instruction"]
    assert chunks[0].content == "model answer"
    assert "No relevant knowledge base content was retrieved" in system_instruction
    assert "using your general model knowledge" in system_instruction
    assert "Refusal Policy" not in system_instruction


def test_rag_agent_refuses_without_retrieval_results_in_kb_only_mode() -> None:
    captured = {"called_llm": False}
    agent = object.__new__(RAGAgent)
    agent.name = "rag"
    agent.instruction = ""
    agent.use_emotion = False
    agent.language = None
    agent.use_knowledge_base = True
    agent.knowledge_base_only = True
    agent.refusal_instruction = "No KB answer."
    agent._get_context = lambda *args, **kwargs: "base prompt"  # type: ignore[attr-defined]
    agent._retrieve_references = lambda query: []  # type: ignore[attr-defined]
    agent._save_to_memory = lambda *args, **kwargs: None  # type: ignore[attr-defined]

    def fake_call_llm(*args, **kwargs):
        captured["called_llm"] = True
        return [_stream_chunk("model answer")]

    agent._call_llm = fake_call_llm  # type: ignore[attr-defined]

    chunks = list(agent.generate("general question?"))

    assert chunks[0].content == "No KB answer."
    assert captured["called_llm"] is False


def test_rag_agent_from_config_loads_kb_and_refusal_settings(monkeypatch) -> None:
    monkeypatch.setattr("src.agent.base_agent.get_llm_provider", lambda *args, **kwargs: object())

    agent = RAGAgent.from_config(
        {
            "agent_class": "RAGAgent",
            "name": "rag",
            "instruction": "",
            "memory": False,
            "kb_id": "kb_docs",
            "top_k": 8,
            "retrieval_type": "rt_vector",
            "retrieval_threshold": 0.25,
            "knowledge_base_only": False,
            "refusal_instruction": "Say there is no evidence.",
        },
        user_id="tester",
        session_id="session",
        args={},
    )

    assert agent.use_knowledge_base is True
    assert agent.knowledge_base_only is False
    assert agent.default_kb_id == "kb_docs"
    assert agent.default_doc_ids == []
    assert agent.default_top_k == 8
    assert agent.default_retrieval_type == "rt_vector"
    assert agent.default_retrieval_threshold == 0.25
    assert agent.refusal_instruction == "Say there is no evidence."


def test_rag_agent_from_config_accepts_nested_retrieval_settings(monkeypatch) -> None:
    monkeypatch.setattr("src.agent.base_agent.get_llm_provider", lambda *args, **kwargs: object())

    agent = RAGAgent.from_config(
        {
            "agent_class": "RAGAgent",
            "name": "rag",
            "instruction": "",
            "memory": False,
            "retrieval": {
                "kb_id": "kb_nested",
                "doc_ids": ["doc_1"],
                "top_k": 6,
                "type": "rt_hybrid",
                "threshold": 0.45,
            },
        },
        user_id="tester",
        session_id="session",
        args={},
    )

    assert agent.default_kb_id == "kb_nested"
    assert agent.default_doc_ids == ["doc_1"]
    assert agent.default_top_k == 6
    assert agent.default_retrieval_type == "rt_hybrid"
    assert agent.default_retrieval_threshold == 0.45


def test_rag_agent_from_config_accepts_legacy_response_instruction(monkeypatch) -> None:
    monkeypatch.setattr("src.agent.base_agent.get_llm_provider", lambda *args, **kwargs: object())

    agent = RAGAgent.from_config(
        {
            "agent_class": "RAGAgent",
            "name": "rag",
            "instruction": "",
            "memory": False,
            "response_instruction": "Legacy refusal text.",
        },
        user_id="tester",
        session_id="session",
        args={},
    )

    assert agent.refusal_instruction == "Legacy refusal text."
