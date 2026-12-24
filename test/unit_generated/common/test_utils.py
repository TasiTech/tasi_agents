from __future__ import annotations

from test.unit_generated._helpers import (
    assert_behavior_negative,
    assert_behavior_positive,
    assert_function_count_snapshot,
    assert_function_snapshot,
    assert_module_importable,
    assert_source_compilable,
    assert_symbol_snapshot,
)

MODULE_PATH = "src.common.utils"
SOURCE_FILE = "src/common/utils.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['emotion_to_chinese', 'singleton', 'random_uuid', 'split_batch', 'filter_duplicate_chunks', '_split_segment_by_punctuation', 'cosine_similarity', 'rerank_picture', 'filter_image_chunks', 'handle_query', 'keep_chinese', 'is_only_spaces_and_punctuation', 'remove_emoji']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'emotion_to_chinese', 'is_async': False, 'signature': '(emotion)', 'occurrence': 1}, {'qualname': 'singleton', 'is_async': False, 'signature': '(cls, *args, **kw)', 'occurrence': 1}, {'qualname': 'random_uuid', 'is_async': False, 'signature': '() -> str', 'occurrence': 1}, {'qualname': 'split_batch', 'is_async': False, 'signature': '(samples, batch_size)', 'occurrence': 1}, {'qualname': 'filter_duplicate_chunks', 'is_async': False, 'signature': '(chunk_list)', 'occurrence': 1}, {'qualname': '_split_segment_by_punctuation', 'is_async': False, 'signature': '(text)', 'occurrence': 1}, {'qualname': 'cosine_similarity', 'is_async': False, 'signature': '(vector_a, vector_b)', 'occurrence': 1}, {'qualname': 'rerank_picture', 'is_async': False, 'signature': '(picture_embedding, chunk_list)', 'occurrence': 1}, {'qualname': 'filter_image_chunks', 'is_async': False, 'signature': '(total_chunk_list)', 'occurrence': 1}, {'qualname': 'handle_query', 'is_async': False, 'signature': '(query)', 'occurrence': 1}, {'qualname': 'keep_chinese', 'is_async': False, 'signature': '(text)', 'occurrence': 1}, {'qualname': 'is_only_spaces_and_punctuation', 'is_async': False, 'signature': '(s)', 'occurrence': 1}, {'qualname': 'remove_emoji', 'is_async': False, 'signature': '(text)', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_emotion_to_chinese() -> None:
    assert_function_snapshot(SOURCE_FILE, 'emotion_to_chinese', {'qualname': 'emotion_to_chinese', 'is_async': False, 'signature': '(emotion)', 'occurrence': 1})


def test_behavior_positive_1__0001_emotion_to_chinese() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'emotion_to_chinese', 'is_async': False, 'signature': '(emotion)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_emotion_to_chinese() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'emotion_to_chinese', 'is_async': False, 'signature': '(emotion)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_emotion_to_chinese() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'emotion_to_chinese', 'is_async': False, 'signature': '(emotion)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_emotion_to_chinese() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'emotion_to_chinese', 'is_async': False, 'signature': '(emotion)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_singleton() -> None:
    assert_function_snapshot(SOURCE_FILE, 'singleton', {'qualname': 'singleton', 'is_async': False, 'signature': '(cls, *args, **kw)', 'occurrence': 1})


def test_behavior_positive_1__0002_singleton() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'singleton', 'is_async': False, 'signature': '(cls, *args, **kw)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_singleton() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'singleton', 'is_async': False, 'signature': '(cls, *args, **kw)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_singleton() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'singleton', 'is_async': False, 'signature': '(cls, *args, **kw)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_singleton() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'singleton', 'is_async': False, 'signature': '(cls, *args, **kw)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_random_uuid() -> None:
    assert_function_snapshot(SOURCE_FILE, 'random_uuid', {'qualname': 'random_uuid', 'is_async': False, 'signature': '() -> str', 'occurrence': 1})


def test_behavior_positive_1__0003_random_uuid() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'random_uuid', 'is_async': False, 'signature': '() -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_random_uuid() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'random_uuid', 'is_async': False, 'signature': '() -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_random_uuid() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'random_uuid', 'is_async': False, 'signature': '() -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_random_uuid() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'random_uuid', 'is_async': False, 'signature': '() -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_split_batch() -> None:
    assert_function_snapshot(SOURCE_FILE, 'split_batch', {'qualname': 'split_batch', 'is_async': False, 'signature': '(samples, batch_size)', 'occurrence': 1})


def test_behavior_positive_1__0004_split_batch() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'split_batch', 'is_async': False, 'signature': '(samples, batch_size)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_split_batch() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'split_batch', 'is_async': False, 'signature': '(samples, batch_size)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_split_batch() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'split_batch', 'is_async': False, 'signature': '(samples, batch_size)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_split_batch() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'split_batch', 'is_async': False, 'signature': '(samples, batch_size)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_filter_duplicate_chunks() -> None:
    assert_function_snapshot(SOURCE_FILE, 'filter_duplicate_chunks', {'qualname': 'filter_duplicate_chunks', 'is_async': False, 'signature': '(chunk_list)', 'occurrence': 1})


def test_behavior_positive_1__0005_filter_duplicate_chunks() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'filter_duplicate_chunks', 'is_async': False, 'signature': '(chunk_list)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_filter_duplicate_chunks() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'filter_duplicate_chunks', 'is_async': False, 'signature': '(chunk_list)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_filter_duplicate_chunks() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'filter_duplicate_chunks', 'is_async': False, 'signature': '(chunk_list)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_filter_duplicate_chunks() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'filter_duplicate_chunks', 'is_async': False, 'signature': '(chunk_list)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_split_segment_by_punctuation() -> None:
    assert_function_snapshot(SOURCE_FILE, '_split_segment_by_punctuation', {'qualname': '_split_segment_by_punctuation', 'is_async': False, 'signature': '(text)', 'occurrence': 1})


def test_behavior_positive_1__0006_split_segment_by_punctuation() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_split_segment_by_punctuation', 'is_async': False, 'signature': '(text)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_split_segment_by_punctuation() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_split_segment_by_punctuation', 'is_async': False, 'signature': '(text)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_split_segment_by_punctuation() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_split_segment_by_punctuation', 'is_async': False, 'signature': '(text)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_split_segment_by_punctuation() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_split_segment_by_punctuation', 'is_async': False, 'signature': '(text)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_cosine_similarity() -> None:
    assert_function_snapshot(SOURCE_FILE, 'cosine_similarity', {'qualname': 'cosine_similarity', 'is_async': False, 'signature': '(vector_a, vector_b)', 'occurrence': 1})


def test_behavior_positive_1__0007_cosine_similarity() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'cosine_similarity', 'is_async': False, 'signature': '(vector_a, vector_b)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_cosine_similarity() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'cosine_similarity', 'is_async': False, 'signature': '(vector_a, vector_b)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_cosine_similarity() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'cosine_similarity', 'is_async': False, 'signature': '(vector_a, vector_b)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_cosine_similarity() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'cosine_similarity', 'is_async': False, 'signature': '(vector_a, vector_b)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_rerank_picture() -> None:
    assert_function_snapshot(SOURCE_FILE, 'rerank_picture', {'qualname': 'rerank_picture', 'is_async': False, 'signature': '(picture_embedding, chunk_list)', 'occurrence': 1})


def test_behavior_positive_1__0008_rerank_picture() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'rerank_picture', 'is_async': False, 'signature': '(picture_embedding, chunk_list)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_rerank_picture() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'rerank_picture', 'is_async': False, 'signature': '(picture_embedding, chunk_list)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_rerank_picture() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'rerank_picture', 'is_async': False, 'signature': '(picture_embedding, chunk_list)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_rerank_picture() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'rerank_picture', 'is_async': False, 'signature': '(picture_embedding, chunk_list)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_filter_image_chunks() -> None:
    assert_function_snapshot(SOURCE_FILE, 'filter_image_chunks', {'qualname': 'filter_image_chunks', 'is_async': False, 'signature': '(total_chunk_list)', 'occurrence': 1})


def test_behavior_positive_1__0009_filter_image_chunks() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'filter_image_chunks', 'is_async': False, 'signature': '(total_chunk_list)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_filter_image_chunks() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'filter_image_chunks', 'is_async': False, 'signature': '(total_chunk_list)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_filter_image_chunks() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'filter_image_chunks', 'is_async': False, 'signature': '(total_chunk_list)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_filter_image_chunks() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'filter_image_chunks', 'is_async': False, 'signature': '(total_chunk_list)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_handle_query() -> None:
    assert_function_snapshot(SOURCE_FILE, 'handle_query', {'qualname': 'handle_query', 'is_async': False, 'signature': '(query)', 'occurrence': 1})


def test_behavior_positive_1__0010_handle_query() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'handle_query', 'is_async': False, 'signature': '(query)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_handle_query() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'handle_query', 'is_async': False, 'signature': '(query)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_handle_query() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'handle_query', 'is_async': False, 'signature': '(query)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_handle_query() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'handle_query', 'is_async': False, 'signature': '(query)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0011_keep_chinese() -> None:
    assert_function_snapshot(SOURCE_FILE, 'keep_chinese', {'qualname': 'keep_chinese', 'is_async': False, 'signature': '(text)', 'occurrence': 1})


def test_behavior_positive_1__0011_keep_chinese() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'keep_chinese', 'is_async': False, 'signature': '(text)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0011_keep_chinese() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'keep_chinese', 'is_async': False, 'signature': '(text)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0011_keep_chinese() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'keep_chinese', 'is_async': False, 'signature': '(text)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0011_keep_chinese() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'keep_chinese', 'is_async': False, 'signature': '(text)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0012_is_only_spaces_and_punctuation() -> None:
    assert_function_snapshot(SOURCE_FILE, 'is_only_spaces_and_punctuation', {'qualname': 'is_only_spaces_and_punctuation', 'is_async': False, 'signature': '(s)', 'occurrence': 1})


def test_behavior_positive_1__0012_is_only_spaces_and_punctuation() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'is_only_spaces_and_punctuation', 'is_async': False, 'signature': '(s)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0012_is_only_spaces_and_punctuation() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'is_only_spaces_and_punctuation', 'is_async': False, 'signature': '(s)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0012_is_only_spaces_and_punctuation() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'is_only_spaces_and_punctuation', 'is_async': False, 'signature': '(s)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0012_is_only_spaces_and_punctuation() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'is_only_spaces_and_punctuation', 'is_async': False, 'signature': '(s)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0013_remove_emoji() -> None:
    assert_function_snapshot(SOURCE_FILE, 'remove_emoji', {'qualname': 'remove_emoji', 'is_async': False, 'signature': '(text)', 'occurrence': 1})


def test_behavior_positive_1__0013_remove_emoji() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'remove_emoji', 'is_async': False, 'signature': '(text)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0013_remove_emoji() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'remove_emoji', 'is_async': False, 'signature': '(text)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0013_remove_emoji() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'remove_emoji', 'is_async': False, 'signature': '(text)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0013_remove_emoji() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'remove_emoji', 'is_async': False, 'signature': '(text)', 'occurrence': 1}, variant=2)
