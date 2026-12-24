r"""
测试 duckduckgo_search 函数
运行方式：
    cd D:\workspace\tasi_agents
    python -m pytest test/test_duckduckgo_search.py -v
或直接运行：
    python test/test_duckduckgo_search.py
"""
import sys
import os
import json
import unittest
from unittest.mock import patch, MagicMock, call

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../src"))

from agent.functions.duckduck_search import duckduckgo_search


# ── 模拟 DDGS 返回的原始数据 ──────────────────────────────────────────────────
MOCK_RESULTS = [
    {
        "title": "新疆旅游攻略2024",
        "href": "https://example.com/xinjiang-travel",
        "body": "新疆拥有天山、喀纳斯、独库公路等世界级景观，每年吸引数百万游客。",
    },
    {
        "title": "新疆必去景点TOP10",
        "href": "https://example.com/xinjiang-top10",
        "body": "吐鲁番葡萄沟、喀什古城、那拉提草原……每一处都让人叹为观止。",
    },
    {
        "title": "新疆自驾游路线推荐",
        "href": "https://example.com/xinjiang-drive",
        "body": "独库公路被誉为中国最美公路，全程561公里，穿越天山南北。",
    },
]


def _make_mock_ddgs(text_return=None, text_side_effect=None):
    """创建标准 DDGS mock 上下文管理器。"""
    mock = MagicMock()
    mock.__enter__ = MagicMock(return_value=mock)
    mock.__exit__ = MagicMock(return_value=False)
    if text_side_effect is not None:
        mock.text.side_effect = text_side_effect
    else:
        mock.text.return_value = text_return if text_return is not None else []
    return mock


class TestDuckDuckGoSearch(unittest.TestCase):

    # ── 正常搜索 ────────────────────────────────────────────────────────────────
    @patch("agent.functions.duckduck_search.DDGS")
    def test_normal_search_returns_results(self, mock_ddgs_cls):
        """正常搜索：返回正确数量的结果，字段完整。"""
        mock_ddgs_cls.return_value = _make_mock_ddgs(text_return=MOCK_RESULTS)

        result = duckduckgo_search("新疆旅游景点", num=3)
        data = json.loads(result)
        print("\n[Mocked] items:", len(data["reference_list"]), "len:", data["reference_len"])
        self.assertEqual(len(data["reference_list"]), 3)
        self.assertGreater(data["reference_len"], 0)

        first = data["reference_list"][0]
        self.assertIn("content", first)
        self.assertIn("score", first)
        self.assertIn("metadata", first)
        self.assertEqual(first["metadata"]["type"], "duckduckgo_search")
        self.assertEqual(first["metadata"]["title"], "新疆旅游攻略2024")
        self.assertEqual(first["metadata"]["url"], "https://example.com/xinjiang-travel")

    # ── 空结果 ──────────────────────────────────────────────────────────────────
    @patch("agent.functions.duckduck_search.DDGS")
    def test_empty_results(self, mock_ddgs_cls):
        """搜索无结果时，返回空列表，reference_len 为 0。"""
        mock_ddgs_cls.return_value = _make_mock_ddgs(text_return=[])

        result = duckduckgo_search("xxxxxxxxxnotexist", num=5)
        data = json.loads(result)

        self.assertEqual(data["reference_list"], [])
        self.assertEqual(data["reference_len"], 0)

    # ── body 为空的条目被过滤 ───────────────────────────────────────────────────
    @patch("agent.functions.duckduck_search.DDGS")
    def test_items_without_body_are_skipped(self, mock_ddgs_cls):
        """body 为空/None 的条目应被过滤掉。"""
        mock_ddgs_cls.return_value = _make_mock_ddgs(text_return=[
            {"title": "有内容", "href": "https://a.com", "body": "正常摘要文本"},
            {"title": "无内容", "href": "https://b.com", "body": ""},
            {"title": "None内容", "href": "https://c.com", "body": None},
        ])

        result = duckduckgo_search("test", num=5)
        data = json.loads(result)

        self.assertEqual(len(data["reference_list"]), 1)
        self.assertEqual(data["reference_list"][0]["metadata"]["url"], "https://a.com")

    # ── 重试成功 ────────────────────────────────────────────────────────────────
    @patch("agent.functions.duckduck_search.time.sleep")
    @patch("agent.functions.duckduck_search.DDGS")
    def test_retry_succeeds_on_second_attempt(self, mock_ddgs_cls, mock_sleep):
        """首次超时，第二次成功，最终返回正确结果且触发了一次 sleep。"""
        fail_mock = _make_mock_ddgs(text_side_effect=Exception("Connection timeout"))
        ok_mock = _make_mock_ddgs(text_return=MOCK_RESULTS)
        mock_ddgs_cls.side_effect = [fail_mock, ok_mock]

        result = duckduckgo_search("新疆", num=3, retries=3, retry_delay=0.01)
        data = json.loads(result)

        self.assertEqual(len(data["reference_list"]), 3)
        mock_sleep.assert_called_once()  # 只重试了一次，sleep 调用了一次

    # ── 重试全部失败 ────────────────────────────────────────────────────────────
    @patch("agent.functions.duckduck_search.time.sleep")
    @patch("agent.functions.duckduck_search.DDGS")
    def test_all_retries_fail_returns_empty(self, mock_ddgs_cls, mock_sleep):
        """所有重试均失败时，不抛出异常，返回空结果。"""
        mock_ddgs_cls.return_value = _make_mock_ddgs(
            text_side_effect=Exception("Connection timeout")
        )

        result = duckduckgo_search("新疆", num=3, retries=3, retry_delay=0.01)
        data = json.loads(result)

        self.assertEqual(data["reference_list"], [])
        self.assertEqual(data["reference_len"], 0)
        self.assertEqual(mock_sleep.call_count, 2)  # retries=3 → sleep 2次

    # ── 返回值是合法 JSON ───────────────────────────────────────────────────────
    @patch("agent.functions.duckduck_search.DDGS")
    def test_return_value_is_valid_json(self, mock_ddgs_cls):
        """返回值始终是合法 JSON 字符串。"""
        mock_ddgs_cls.return_value = _make_mock_ddgs(text_return=MOCK_RESULTS)

        result = duckduckgo_search("test")
        try:
            json.loads(result)
        except json.JSONDecodeError:
            self.fail("返回值不是合法 JSON")

    # ── 真实网络测试（默认跳过，手动开启）──────────────────────────────────────
    @unittest.skip("需要真实网络，手动去掉 @skip 运行")
    def test_real_network_search(self):
        """真实网络搜索，验证能拿到结果（需联网且 DuckDuckGo 可访问）。"""
        result = duckduckgo_search("新疆旅游景点", num=3)
        data = json.loads(result)
        print("\n[real] items:", len(data["reference_list"]), "len:", data["reference_len"])
        for i, item in enumerate(data["reference_list"], 1):
            print(f"  [{i}] {item['metadata']['title']}")
            print(f"       {item['metadata']['url']}")
            print(f"       {item['content'][:80]}...")
        self.assertGreater(len(data["reference_list"]), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
