import base64
from uuid import uuid4
import json
import math
import re
from datetime import datetime

import requests
import logging
import os
import sys
sys.path.append(os.path.dirname(__file__))
sys.path.append(os.path.join(os.path.dirname(os.path.realpath(__file__)), ".."))

def emotion_to_chinese(emotion):
    emotion_mapping = {
        "neutral": "平静",
        "happy": "高兴",
        "sad": "伤心",
        "angry": "生气",
        "fearful": "害怕",
        "disgusted": "厌恶",
        "surprised": "惊讶"
    }
    return emotion_mapping.get(emotion, emotion)

def singleton(cls, *args, **kw):
    instances = {}

    def _singleton():
        key = str(cls) + str(os.getpid())
        if key not in instances:
            instances[key] = cls(*args, **kw)
        return instances[key]

    return _singleton

def random_uuid() -> str:
    return str(uuid4().hex)

def split_batch(samples, batch_size):
    # 先将content为空的过滤掉
    number_samples = len(samples)
    batches = []
    for i in range(0, number_samples, batch_size):
        batch = samples[i:i + batch_size]
        batches.append(batch)
    return batches


# 去除重复chunk
def filter_duplicate_chunks(chunk_list):
    ids = []
    return_list = []
    try:
        for chunk in chunk_list:
            if chunk["metadata"]['chunk_id'] in ids:
                continue
            # 有效止期在今天之前的都过滤掉
            if "validity_end_time" in chunk["metadata"] and len(chunk["metadata"]["validity_end_time"].strip()) != 0:
                validity_end_time = datetime.strptime(chunk["metadata"]["validity_end_time"], '%Y-%m-%d %H:%M:%S')
                # 获取当前日期和时间
                current_date = datetime.now()
                if validity_end_time < current_date:
                    logging.info(f'this chunk is filtered for overdue: {chunk}')
                    continue
            return_list.append(chunk)
            ids.append(chunk["metadata"]['chunk_id'])
        return return_list
    except Exception as e:
        logging.error(f'parse validity end time failed: {e}')
        return chunk_list

# 按标点符号切分句子
def _split_segment_by_punctuation(text):
    # 定义包含标点符号的正则表达式模式，并使用捕获组
    pattern = r'([。！？\n])'
    # 使用 re.split() 函数按标点符号切割字符串
    parts = re.split(pattern, text)
    # 合并标点符号与前面的部分
    sentences = [parts[i] + parts[i + 1] for i in range(0, len(parts) - 1, 2)]
    # 如果原文本以标点符号结尾，最后一个部分会是空字符串，需去除
    if len(parts) % 2 != 0:
        sentences.append(parts[-1])
    return sentences


# 余弦相似度
def cosine_similarity(vector_a, vector_b):
    dot = sum(a * b for a, b in zip(vector_a, vector_b))
    mag_a = math.sqrt(sum(a ** 2 for a in vector_a))
    mag_b = math.sqrt(sum(a ** 2 for a in vector_b))
    if mag_a * mag_b == 0:
        return 0
    else:
        return dot / (mag_a * mag_b)


# 图片重排
def rerank_picture(image_query_embedding, chunk_list):
    for chunk in chunk_list:
        max_score = 0
        highest_score_index = 0
        for i in range(10):
            picture_vector = "kn_vector_picture_" + str(i)
            if picture_vector in chunk.metadata:
                score = cosine_similarity(image_query_embedding, chunk.metadata[picture_vector])
                if score > max_score:
                    chunk.metadata['score'] = score
                    max_score = score
                    highest_score_index = i
                del chunk.metadata[picture_vector]
        chunk.metadata['highest_score_image_index'] = highest_score_index
    return chunk_list


# 图片top3选2
def filter_image_chunks(total_chunk_list):
    if len(total_chunk_list) <= 2:
        return total_chunk_list
    top_chunks = [total_chunk_list[0]]
    try:
        if total_chunk_list[1]["metadata"]["exhibition_name"] != top_chunks[0]["metadata"]["exhibition_name"]:
            top_chunks.append(total_chunk_list[1])
            return top_chunks
        if total_chunk_list[2]["metadata"]["exhibition_name"] != top_chunks[0]["metadata"]["exhibition_name"]:
            top_chunks.append(total_chunk_list[2])
            return top_chunks
        else:
            top_chunks.append(total_chunk_list[1])
            return top_chunks
    except Exception as e:
        logging.error(f"filter_image_chunks failed: {e}, {total_chunk_list[0:3]}")
        return total_chunk_list[0:2]


# 去除停用词
def handle_query(query):
    patts = [
        (
            r"是*(什么样的|哪家|一下|那家|请问|啥样|咋样了|什么时候|何时|何地|何人|是否|是不是|多少|哪里|怎么样|哪儿|怎么|如何|哪些|是啥|啥是|啊|吗|呢|吧|咋|什么|有没有|呀)是*",
            ""),
        (r"(^| )(what|who|how|which|where|why)('re|'s)? ", " "),
        (
            r"(^| )('s|'re|is|are|were|was|do|does|did|don't|doesn't|didn't|has|have|be|there|you|me|your|my|mine|just|please|may|i|should|would|wouldn't|will|won't|done|go|for|with|so|the|a|an|by|i'm|it's|he's|she's|they|they're|you're|as|by|on|in|at|up|out|down) ",
            " ")
    ]
    for r, p in patts:
        query = re.sub(r, p, query, flags=re.IGNORECASE)
    return query.replace("?", "").replace("？", "")


# 只保留中文字符
def keep_chinese(text):
    # 正则表达式匹配中文字符的范围
    chinese_pattern = re.compile(r'[\u4e00-\u9fff]+')
    # 查找所有符合条件的中文字符并连接成字符串
    result = ''.join(chinese_pattern.findall(text))
    return result


def is_only_spaces_and_punctuation(s):
    # 正则表达式解释：
    # ^ 表示字符串的开始
    # [ ] 表示字符集
    # \s 匹配任何空白字符，包括空格、制表符、换行符等
    # [!"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~] 匹配所有ASCII标点符号
    # $ 表示字符串的结束
    # * 表示前面的字符集出现零次或多次
    pattern = r'^[ \s!"#$%&\'()*+,\-./:;<=>?@[\]^_`{|}~]+$'
    s = s.replace(" ", '')
    # 使用re.match检查整个字符串是否匹配正则表达式
    if re.match(pattern, s):
        return True
    else:
        return False


def remove_emoji(text):
    emoji_pattern = re.compile(
        "["
        "\U0001F600-\U0001F64F"  # 表情符号
        "\U0001F300-\U0001F5FF"  # 符号&象形文字
        "\U0001F680-\U0001F6FF"  # 交通工具&地图
        "\U0001F1E0-\U0001F1FF"  # 国旗
        "\U00002700-\U000027BF"  # 杂项符号
        "\U0001F900-\U0001F9FF"  # 补充表情
        "\U00002600-\U000026FF"  # 杂项符号
        "\U00002B50-\U00002B55"  # 星星等
        "]+",
        flags=re.UNICODE
    )
    return emoji_pattern.sub(r'', text)
