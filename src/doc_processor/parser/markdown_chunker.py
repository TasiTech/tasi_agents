import os
import sys  
import re
import copy
from io import BytesIO
from typing import Any, Dict, Iterable, List, Literal, Tuple, Callable, TypedDict, Optional, Union
from abc import  abstractmethod

sys.path.append(os.path.dirname(__file__))
sys.path.append(os.path.join(os.path.dirname(os.path.realpath(__file__)), ".."))
sys.path.append(os.path.join(os.path.dirname(os.path.realpath(__file__)), "../.."))

from src.common import logger
from ..document import Document

# 用于去除标点符号的正则表达式
def _remove_punctuation(text):
    text = re.sub(r'[^\w\u4e00-\u9fa5]+', '', text)
    return text


def _calculate_overlap(str1, str2):
    '''
    ## 计算两个字符串的重叠部分长度
    # 确定较短字符串的长度
    ## str1是前一个chunk的内容，str2是后一个chunk的内容
    '''
    min_length = min(len(str1), len(str2))
    
    # 从后向前遍历，寻找重叠部分
    for i in range(1, min_length + 1):
        if str1[-i:] == str2[:i]:
            return i
    
    # 如果没有找到重叠部分，返回0
    return 0


# 解析函数
def _parse_content(block):
    # 定义正则表达式用于匹配每个有序列表，确保能够匹配到最后一个标题
    pattern = re.compile(r'(\d+)\.\s([^\n]+)([\s\S]+?)(?=\n\d+\.|\Z)', re.MULTILINE)

    # 匹配所有有序列表
    matches = pattern.findall(block['content'])
    if not matches:
        return False, [{
            "content": block['content'].strip(),
            "metadata": block['metadata']
        }]

    # 提取每个有序列表并返回格式化的结果
    result = []
    for match in matches:
        content = f"{match[0]}. {match[1]}{match[2]}"
        result.append({
            "content": content.strip(),
            "metadata": block['metadata']
        })

    return True, result


class LineType(TypedDict):
    """Line type as typed dict."""

    metadata: Dict[str, str]
    content: str


class HeaderType(TypedDict):
    """Header type as typed dict."""

    level: int
    name: str
    data: str

class MarkdownHeaderTextSplitter:
    """Splitting markdown files based on specified headers."""

    def __init__(
        self,
        headers_to_split_on: List[Tuple[str, str]],
        return_each_line: bool = False,
        strip_headers: bool = True,
    ):
        """Create a new MarkdownHeaderTextSplitter.

        Args:
            headers_to_split_on: Headers we want to track
            return_each_line: Return each line w/ associated headers
            strip_headers: Strip split headers from the content of the chunk
        """
        # Output line-by-line or aggregated into chunks w/ common headers
        self.return_each_line = return_each_line
        # Given the headers we want to split on,
        # (e.g., "#, ##, etc") order by length
        self.headers_to_split_on = sorted(
            headers_to_split_on, key=lambda split: len(split[0]), reverse=True
        )
        # Strip headers split headers from the content of the chunk
        self.strip_headers = strip_headers


    def aggregate_lines_to_chunks(self, lines: List[LineType]) ->List[dict]:
            #### 更改了数据输出格式，把原来不能直接写入json的数据格式转换为可以直接写入json的数据格式
            # self, lines: List[LineType]) -> List[Document]:

        """Combine lines with common metadata into chunks
        Args:
            lines: Line of text / associated header metadata
        """
        aggregated_chunks: List[LineType] = []

        for line in lines:
            if (
                aggregated_chunks
                and aggregated_chunks[-1]["metadata"] == line["metadata"]
            ):
                # If the last line in the aggregated list
                # has the same metadata as the current line,
                # append the current content to the last lines's content
                aggregated_chunks[-1]["content"] += "  \n" + line["content"]
            elif (
                aggregated_chunks
                and aggregated_chunks[-1]["metadata"] != line["metadata"]
                # may be issues if other metadata is present
                and len(aggregated_chunks[-1]["metadata"]) < len(line["metadata"])
                and aggregated_chunks[-1]["content"].split("\n")[-1][0] == "#"
                and not self.strip_headers
            ):
                # If the last line in the aggregated list
                # has different metadata as the current line,
                # and has shallower header level than the current line,
                # and the last line is a header,
                # and we are not stripping headers,
                # append the current content to the last line's content
                aggregated_chunks[-1]["content"] += "  \n" + line["content"]
                # and update the last line's metadata
                aggregated_chunks[-1]["metadata"] = line["metadata"]
            else:
                # Otherwise, append the current line to the aggregated list
                aggregated_chunks.append(line)
        #### 更改了数据输出格式，把原来不能直接写入json的数据格式转换为可以直接写入json的数据格式
        # return [
        #     Document(content=chunk["content"], metadata=chunk["metadata"])
        #     for chunk in aggregated_chunks
        # ]
        return [{"content": chunk["content"], "metadata": chunk["metadata"]} for chunk in aggregated_chunks]

    def split_text(self, text: str) -> List[dict]:
            # self, text: str) -> List[Document]:
        """Split markdown file
        Args:
            text: Markdown file"""

        # Split the input text by newline character ("\n").
        lines = text.split("\n")
        # Final output
        lines_with_metadata: List[LineType] = []
        # Content and metadata of the chunk currently being processed
        current_content: List[str] = []
        current_metadata: Dict[str, str] = {}
        # Keep track of the nested header structure
        # header_stack: List[Dict[str, Union[int, str]]] = []
        header_stack: List[HeaderType] = []
        initial_metadata: Dict[str, str] = {}

        in_code_block = False
        opening_fence = ""

        for line in lines:
            stripped_line = line.strip()
            # Remove all non-printable characters from the string, keeping only visible
            # text.
            stripped_line = "".join(filter(str.isprintable, stripped_line))
            if not in_code_block:
                # Exclude inline code spans
                if stripped_line.startswith("```") and stripped_line.count("```") == 1:
                    in_code_block = True
                    opening_fence = "```"
                elif stripped_line.startswith("~~~"):
                    in_code_block = True
                    opening_fence = "~~~"
            else:
                if stripped_line.startswith(opening_fence):
                    in_code_block = False
                    opening_fence = ""

            if in_code_block:
                current_content.append(stripped_line)
                continue

            # Check each line against each of the header types (e.g., #, ##)
            for sep, name in self.headers_to_split_on:
                # Check if line starts with a header that we intend to split on
                if stripped_line.startswith(sep) and (
                    # Header with no text OR header is followed by space
                    # Both are valid conditions that sep is being used a header
                    len(stripped_line) == len(sep) or stripped_line[len(sep)] == " "
                ):
                    # Ensure we are tracking the header as metadata
                    if name is not None:
                        # Get the current header level
                        current_header_level = sep.count("#")

                        # Pop out headers of lower or same level from the stack
                        while (
                            header_stack
                            and header_stack[-1]["level"] >= current_header_level
                        ):
                            # We have encountered a new header
                            # at the same or higher level
                            popped_header = header_stack.pop()
                            # Clear the metadata for the
                            # popped header in initial_metadata
                            if popped_header["name"] in initial_metadata:
                                initial_metadata.pop(popped_header["name"])

                        # Push the current header to the stack
                        header: HeaderType = {
                            "level": current_header_level,
                            "name": name,
                            "data": stripped_line[len(sep) :].strip(),
                        }
                        header_stack.append(header)
                        # Update initial_metadata with the current header
                        initial_metadata[name] = header["data"]

                    # Add the previous line to the lines_with_metadata
                    # only if current_content is not empty
                    if current_content:
                        lines_with_metadata.append(
                            {
                                "content": "\n".join(current_content),
                                "metadata": current_metadata.copy(),
                            }
                        )
                        current_content.clear()

                    if not self.strip_headers:
                        current_content.append(stripped_line)

                    break
            else:
                if stripped_line:
                    current_content.append(stripped_line)
                elif current_content:
                    lines_with_metadata.append(
                        {
                            "content": "\n".join(current_content),
                            "metadata": current_metadata.copy(),
                        }
                    )
                    current_content.clear()

            current_metadata = initial_metadata.copy()

        if current_content:
            lines_with_metadata.append(
                {"content": "\n".join(current_content), "metadata": current_metadata}
            )

        # lines_with_metadata has each line with associated header metadata
        # aggregate these into chunks based on common metadata
        if not self.return_each_line:
            return self.aggregate_lines_to_chunks(lines_with_metadata)
        else:
            #### 更改了数据输出格式，把原来不能直接写入json的数据格式转换为可以直接写入json的数据格式
            # return [
            #     Document(content=chunk["content"], metadata=chunk["metadata"])
            #     for chunk in lines_with_metadata
            # ]
            return [{"content": chunk["content"], "metadata": chunk["metadata"]} for chunk in lines_with_metadata]


def _split_text_with_regex(
    text: str, separator: str, keep_separator: Union[bool, Literal["start", "end"]]
) -> List[str]:
    # Now that we have the separator, split the text
    if separator:
        if keep_separator:
            # The parentheses in the pattern keep the delimiters in the result.
            _splits = re.split(f"({separator})", text)
            splits = (
                ([_splits[i] + _splits[i + 1] for i in range(0, len(_splits) - 1, 2)])
                if keep_separator == "end"
                else ([_splits[i] + _splits[i + 1] for i in range(1, len(_splits), 2)])
            )
            if len(_splits) % 2 == 0:
                splits += _splits[-1:]
            splits = (
                (splits + [_splits[-1]])
                if keep_separator == "end"
                else ([_splits[0]] + splits)
            )
        else:
            splits = re.split(separator, text)
    else:
        splits = list(text)
    return [s for s in splits if s != ""]

class TextSplitter:
    """Interface for splitting text into chunks."""

    def __init__(
        self,
        chunk_size: int = 500,
        chunk_overlap: int = 50,
        length_function: Callable[[str], int] = len,
        keep_separator: Union[bool, Literal["start", "end"]] = False,
        add_start_index: bool = False,
        strip_whitespace: bool = True,
    ) -> None:
        """Create a new TextSplitter.

        Args:
            chunk_size: Maximum size of chunks to return
            chunk_overlap: Overlap in characters between chunks
            length_function: Function that measures the length of given chunks
            keep_separator: Whether to keep the separator and where to place it
                            in each corresponding chunk (True='start')
            add_start_index: If `True`, includes chunk's start index in metadata
            strip_whitespace: If `True`, strips whitespace from the start and end of
                              every document
        """
        if chunk_overlap > chunk_size:
            raise ValueError(
                f"Got a larger chunk overlap ({chunk_overlap}) than chunk size "
                f"({chunk_size}), should be smaller."
            )
        self._chunk_size = chunk_size
        self._chunk_overlap = chunk_overlap
        self._length_function = length_function
        self._keep_separator = keep_separator
        self._add_start_index = add_start_index
        self._strip_whitespace = strip_whitespace

    @abstractmethod
    def split_text(self, text: str) -> List[str]:
        """Split text into multiple components."""

    def create_documents(
        self, texts: List[str], metadatas: Optional[List[dict]] = None
    ) -> List[dict]:
    # -> List[Document]:
        """Create documents from a list of texts."""
        _metadatas = metadatas or [{}] * len(texts)
        documents = []
        for i, text in enumerate(texts):
            index = 0
            previous_chunk_len = 0
            for chunk in self.split_text(text):
                metadata = copy.deepcopy(_metadatas[i])
                if self._add_start_index:
                    offset = index + previous_chunk_len - self._chunk_overlap
                    index = text.find(chunk, max(0, offset))
                    metadata["start_index"] = index
                    previous_chunk_len = len(chunk)
                new_doc = Document(content=chunk, metadata=metadata)
                documents.append(new_doc)
        #### 更改了数据输出格式，把原来不能直接写入json的数据格式转换为可以直接写入json的数据格式
        # return documents
        return [{"content": doc.content, "metadata": doc.metadata} for doc in documents]

    # def split_documents(self, documents: Iterable[Document]) -> List[Document]:
    def split_documents(self, documents: List[dict]) -> List[dict]:
        """Split documents."""
        texts, metadatas = [], []
        for doc in documents:
            texts.append(doc["content"])
            metadatas.append(doc["metadata"])
        return self.create_documents(texts, metadatas=metadatas)

    def _join_docs(self, docs: List[str], separator: str) -> Optional[str]:
        text = separator.join(docs)
        if self._strip_whitespace:
            text = text.strip()
        if text == "":
            return None
        else:
            return text

    def _merge_splits(self, splits: Iterable[str], separator: str) -> List[str]:
        # We now want to combine these smaller pieces into medium size
        # chunks to send to the LLM.
        separator_len = self._length_function(separator)

        docs = []
        current_doc: List[str] = []
        total = 0
        for d in splits:
            _len = self._length_function(d)
            if (
                total + _len + (separator_len if len(current_doc) > 0 else 0)
                > self._chunk_size
            ):
                if total > self._chunk_size:
                    logger.warning(
                        f"Created a chunk of size {total}, "
                        f"which is longer than the specified {self._chunk_size}"
                    )
                if len(current_doc) > 0:
                    doc = self._join_docs(current_doc, separator)
                    if doc is not None:
                        docs.append(doc)
                    # Keep on popping if:
                    # - we have a larger chunk than in the chunk overlap
                    # - or if we still have any chunks and the length is long
                    while total > self._chunk_overlap or (
                        total + _len + (separator_len if len(current_doc) > 0 else 0)
                        > self._chunk_size
                        and total > 0
                    ):
                        total -= self._length_function(current_doc[0]) + (
                            separator_len if len(current_doc) > 1 else 0
                        )
                        current_doc = current_doc[1:]
            current_doc.append(d)
            total += _len + (separator_len if len(current_doc) > 1 else 0)
        doc = self._join_docs(current_doc, separator)
        if doc is not None:
            docs.append(doc)
        return docs

class RecursiveCharacterTextSplitter(TextSplitter):
    """Splitting text by recursively look at characters.

    Recursively tries to split by different characters to find one
    that works.
    """

    def __init__(
        self,
        separators: Optional[List[str]] = None,
        keep_separator: bool = True,
        is_separator_regex: bool = False,
        **kwargs: Any,
    ) -> None:
        """Create a new TextSplitter."""
        super().__init__(keep_separator=keep_separator, **kwargs)
        self._separators = separators or ["\n\n", "\n", " ", ""]
        self._is_separator_regex = is_separator_regex

    def _split_text(self, text: str, separators: List[str]) -> List[str]:
        """Split incoming text and return chunks."""
        final_chunks = []
        # Get appropriate separator to use
        separator = separators[-1]
        new_separators = []
        for i, _s in enumerate(separators):
            _separator = _s if self._is_separator_regex else re.escape(_s)
            if _s == "":
                separator = _s
                break
            if re.search(_separator, text):
                separator = _s
                new_separators = separators[i + 1 :]
                break

        _separator = separator if self._is_separator_regex else re.escape(separator)
        splits = _split_text_with_regex(text, _separator, self._keep_separator)

        # Now go merging things, recursively splitting longer texts.
        _good_splits = []
        _separator = "" if self._keep_separator else separator
        for s in splits:
            if self._length_function(s) < self._chunk_size:
                _good_splits.append(s)
            else:
                if _good_splits:
                    merged_text = self._merge_splits(_good_splits, _separator)
                    final_chunks.extend(merged_text)
                    _good_splits = []
                if not new_separators:
                    final_chunks.append(s)
                else:
                    other_info = self._split_text(s, new_separators)
                    final_chunks.extend(other_info)
        if _good_splits:
            merged_text = self._merge_splits(_good_splits, _separator)
            final_chunks.extend(merged_text)
        return final_chunks

    def split_text(self, text: str) -> List[str]:
        return self._split_text(text, self._separators)

class MarkdownChunker:
    SUPPORTED_CHUNK_MODES = {
        "markdown",
        "hybrid",
        "recursive",
        "fixed_size",
        "fixed",
        "sentence",
        "paragraph",
        "page",
        "qa_pair",
        "qa",
        "structure",
        "semantic",
    }

    @staticmethod
    def _normalize_chunk_mode(chunk_mode: str) -> str:
        mode = str(chunk_mode or "markdown").strip().lower().replace("-", "_")
        if mode == "fixed":
            return "fixed_size"
        if mode == "qa":
            return "qa_pair"
        if mode in MarkdownChunker.SUPPORTED_CHUNK_MODES:
            return mode
        logger.warning("Unsupported document chunk_mode %r; falling back to markdown.", chunk_mode)
        return "markdown"

    @staticmethod
    def _read_markdown_document(filename, binary=None) -> str:
        if binary is None and isinstance(filename, str):
            with open(filename, "r", encoding="utf-8") as file:
                return file.read()
        if isinstance(filename, bytes):
            return BytesIO(filename).read().decode("utf-8")
        if binary is not None:
            return BytesIO(binary).read().decode("utf-8")
        raise ValueError("Invalid input type of Markdown Parser")

    @staticmethod
    def _chunk_images(content: str) -> List[str]:
        return [image_link for image_link in re.findall(r"\!\[.*?\]\((.*?)\)", content or "")]

    @staticmethod
    def _format_meta_header(metadata: Dict[str, str]) -> Tuple[str, ...]:
        if not metadata:
            return ()
        return ("{}".format(", ".join(
            ["{}:{}".format(k, _remove_punctuation(v)) for k, v in metadata.items()]
        )),)

    def _simple_chunk(self, content: str, metadata: Optional[Dict[str, str]], start: int, end: int) -> dict:
        text = str(content or "").strip()
        metadata = metadata or {}
        return {
            "content": text,
            "images": self._chunk_images(text),
            "meta_header": self._format_meta_header(metadata),
            "meta_position": [max(start, 0), max(end, max(start, 0))],
        }

    def _chunks_from_texts(self, texts: List[str], source_text: str, chunk_size: int, chunk_overlap: int) -> List[dict]:
        splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap, keep_separator=True)
        chunks = []
        search_start = 0
        for text in texts:
            for split in splitter.split_text(text):
                content = split.strip()
                if not content:
                    continue
                start = source_text.find(content, search_start)
                if start < 0:
                    start = source_text.find(content)
                if start < 0:
                    start = search_start
                end = start + len(content) - 1
                chunks.append(self._simple_chunk(content, {}, start, end))
                search_start = max(end + 1 - chunk_overlap, 0)
        return chunks

    def _fixed_size_chunks(self, text: str, chunk_size: int, chunk_overlap: int) -> List[dict]:
        step = max(chunk_size - chunk_overlap, 1)
        chunks = []
        for start in range(0, len(text), step):
            end = min(start + chunk_size, len(text))
            content = text[start:end].strip()
            if content:
                chunks.append(self._simple_chunk(content, {}, start, end - 1))
            if end >= len(text):
                break
        return chunks

    def _sentence_chunks(self, text: str, chunk_size: int, chunk_overlap: int) -> List[dict]:
        sentences = [
            part.strip()
            for part in re.split(r"(?<=[。！？.!?])\s+|(?<=[。！？.!?])", text)
            if part.strip()
        ]
        return self._chunks_from_texts(sentences or [text], text, chunk_size, chunk_overlap)

    def _paragraph_chunks(self, text: str, chunk_size: int, chunk_overlap: int) -> List[dict]:
        paragraphs = [part.strip() for part in re.split(r"\n\s*\n+", text) if part.strip()]
        return self._chunks_from_texts(paragraphs or [text], text, chunk_size, chunk_overlap)

    def _page_chunks(self, text: str, chunk_size: int, chunk_overlap: int) -> List[dict]:
        if "\f" in text:
            pages = [part.strip() for part in text.split("\f") if part.strip()]
        else:
            pages = [
                part.strip()
                for part in re.split(r"(?=^#{1,6}\s*(?:page|第\s*\d+\s*页)\b)", text, flags=re.IGNORECASE | re.MULTILINE)
                if part.strip()
            ]
        return self._chunks_from_texts(pages or [text], text, chunk_size, chunk_overlap)

    def _qa_pair_chunks(self, text: str, chunk_size: int, chunk_overlap: int) -> List[dict]:
        pattern = re.compile(
            r"(?ims)(?:^|\n)\s*(?:Q|Question|问题|问)[:：]\s*(.+?)(?:\n\s*(?:A|Answer|答案|答)[:：]\s*(.+?))(?=\n\s*(?:Q|Question|问题|问)[:：]|\Z)"
        )
        pairs = [f"Q: {question.strip()}\nA: {answer.strip()}" for question, answer in pattern.findall(text)]
        return self._chunks_from_texts(pairs or [text], text, chunk_size, chunk_overlap)

    def _sentence_chunks(self, text: str, chunk_size: int, chunk_overlap: int) -> List[dict]:
        sentences = [
            part.strip()
            for part in re.split(r"(?<=[\u3002\uff01\uff1f.!?])\s+|(?<=[\u3002\uff01\uff1f.!?])", text)
            if part.strip()
        ]
        return self._chunks_from_texts(sentences or [text], text, chunk_size, chunk_overlap)

    def _page_chunks(self, text: str, chunk_size: int, chunk_overlap: int) -> List[dict]:
        if "\f" in text:
            pages = [part.strip() for part in text.split("\f") if part.strip()]
        else:
            pages = [
                part.strip()
                for part in re.split(r"(?=^#{1,6}\s*(?:page|\u7b2c\s*\d+\s*\u9875)\b)", text, flags=re.IGNORECASE | re.MULTILINE)
                if part.strip()
            ]
        return self._chunks_from_texts(pages or [text], text, chunk_size, chunk_overlap)

    def _qa_pair_chunks(self, text: str, chunk_size: int, chunk_overlap: int) -> List[dict]:
        pattern = re.compile(
            r"(?ims)(?:^|\n)\s*(?:Q|Question|\u95ee\u9898|\u95ee)[:\uff1a]\s*(.+?)(?:\n\s*(?:A|Answer|\u7b54\u6848|\u7b54)[:\uff1a]\s*(.+?))(?=\n\s*(?:Q|Question|\u95ee\u9898|\u95ee)[:\uff1a]|\Z)"
        )
        pairs = [f"Q: {question.strip()}\nA: {answer.strip()}" for question, answer in pattern.findall(text)]
        return self._chunks_from_texts(pairs or [text], text, chunk_size, chunk_overlap)

    def _structure_chunks(self, text: str, chunk_size: int, chunk_overlap: int) -> List[dict]:
        headers_to_split_on = [
            ("#", "Header 1"),
            ("##", "Header 2"),
            ("###", "Header 3"),
            ("####", "Header 4"),
            ("#####", "Header 5"),
            ("######", "Header 6")
        ]
        splitter = MarkdownHeaderTextSplitter(headers_to_split_on=headers_to_split_on, return_each_line=False, strip_headers=False)
        chunks = []
        search_start = 0
        for block in splitter.split_text(text):
            content = str(block.get("content") or "").strip()
            if not content:
                continue
            start = text.find(content, search_start)
            if start < 0:
                start = text.find(content)
            if start < 0:
                start = search_start
            end = start + len(content) - 1
            chunks.append(self._simple_chunk(content, block.get("metadata") or {}, start, end))
            search_start = end + 1
        if not chunks:
            return self._chunks_from_texts([text], text, chunk_size, chunk_overlap)
        return chunks

    @staticmethod
    def _semantic_tokens(text: str) -> set:
        normalized = _remove_punctuation(str(text or "").lower())
        if re.search(r"[\u4e00-\u9fa5]", normalized):
            return {normalized[i : i + 2] for i in range(max(len(normalized) - 1, 0))} or {normalized}
        return {part for part in re.split(r"\s+", normalized) if part}

    def _semantic_chunks(self, text: str, chunk_size: int, chunk_overlap: int) -> List[dict]:
        paragraphs = [part.strip() for part in re.split(r"\n\s*\n+", text) if part.strip()]
        if len(paragraphs) <= 1:
            return self._sentence_chunks(text, chunk_size, chunk_overlap)
        grouped = []
        current = []
        current_tokens = set()
        for paragraph in paragraphs:
            tokens = self._semantic_tokens(paragraph)
            similarity = len(current_tokens & tokens) / max(len(current_tokens | tokens), 1) if current_tokens else 1
            current_len = len("\n\n".join(current))
            if current and (similarity < 0.08 or current_len + len(paragraph) > chunk_size):
                grouped.append("\n\n".join(current))
                current = [paragraph]
                current_tokens = set(tokens)
            else:
                current.append(paragraph)
                current_tokens |= tokens
        if current:
            grouped.append("\n\n".join(current))
        return self._chunks_from_texts(grouped, text, chunk_size, chunk_overlap)

    def __call__(self, filename, binary=None, chunk_size=500, chunk_overlap=50, from_page=0,
                 to_page=100000, callback=None, **kwargs):
        mode = self._normalize_chunk_mode(kwargs.get("chunk_mode", "markdown"))
        if mode not in {"markdown", "hybrid"}:
            markdown_document = self._read_markdown_document(filename, binary)
            if mode == "recursive":
                return self._chunks_from_texts([markdown_document], markdown_document, chunk_size, chunk_overlap)
            if mode == "fixed_size":
                return self._fixed_size_chunks(markdown_document, chunk_size, chunk_overlap)
            if mode == "sentence":
                return self._sentence_chunks(markdown_document, chunk_size, chunk_overlap)
            if mode == "paragraph":
                return self._paragraph_chunks(markdown_document, chunk_size, chunk_overlap)
            if mode == "page":
                return self._page_chunks(markdown_document, chunk_size, chunk_overlap)
            if mode == "qa_pair":
                return self._qa_pair_chunks(markdown_document, chunk_size, chunk_overlap)
            if mode == "structure":
                return self._structure_chunks(markdown_document, chunk_size, chunk_overlap)
            if mode == "semantic":
                return self._semantic_chunks(markdown_document, chunk_size, chunk_overlap)

        headers_to_split_on = [
            ("#", "Header 1"),
            ("##", "Header 2"),
            ("###", "Header 3"),
            ("####", "Header 4"),
            ("#####", "Header 5"),
            ("######", "Header 6")
        ]
        ## 先按照标题级次切
        first_header_splitter = MarkdownHeaderTextSplitter(
            headers_to_split_on=headers_to_split_on, return_each_line=False, strip_headers=False
        )
        ## 再按照长度切割
        second_text_splitter = RecursiveCharacterTextSplitter(chunk_size = chunk_size, chunk_overlap = chunk_overlap, keep_separator= True)
        if binary is None and isinstance(filename, str):    ## 如果文件名是字符串，且binary == None，那么读取本地文件
            with open (filename, 'r', encoding='utf-8') as file:
                markdown_document = file.read()
        elif isinstance(filename, bytes):   ## 如果文件名是bytes，那么就把它当作二进制形式文本内容
            markdown_document = BytesIO(filename).read().decode("utf-8")
        elif binary is not None:   ## 如果文件名是字符串，且binary != None，那么读传入的binary作为内容
            markdown_document = BytesIO(binary).read().decode("utf-8")
        else:   ## 非法输入
            raise ValueError("Invalid input type of Markdown Parser")
        ## 先按照标题级次切
        result = first_header_splitter.split_text(markdown_document)
        chunks = []
        start_pos = 0   ## 记录每个chunk的起始位置
        end_pos = 0
        for i, block_result in enumerate(result):
            # 判断是否包含加粗文本并进一步切分
            result = self._split_by_bold_text(block_result)
            for j, block in enumerate(result):
                is_list = False
                image_pattern = r'\!\[.*?\]\((.*?)\)'   # 图片的正则表达式
                if re.search(image_pattern, block['content'].strip()):
                    is_list, block = _parse_content(block)
                else:
                    block = [{
                        "content": block['content'].strip(),
                        "metadata": block['metadata']
                    }]

                for x, bock_list in enumerate(block):
                    if is_list:
                        sm_chunks = [bock_list]
                    else:
                        sm_chunks = second_text_splitter.split_documents([bock_list])
                    for j,sm_chunk in enumerate(sm_chunks):
                        content = sm_chunk["content"]
                        ## 定义一个正则表达式来匹配图片链接
                        pattern = r'\!\[.*?\]\((.*?)\)'  # 匹配 ![ 和 ] 之间的内容，包括括号内的内容
                        image_list = [image_link for image_link in re.findall(pattern, content)]

                        chunk = {}
                        chunk["content"] = content
                        chunk["images"] = image_list
                        if j != 0:  ## 如果不是一个header的第一个chunk
                            start_pos = pre_end_pos + 1 - min(chunk_overlap, _calculate_overlap(pre_content, content))  ## 减去overlap。注意输入顺序！
                        if j != len(sm_chunks) - 1:    ## 如果不是一个header的最后一个chunk。相邻两个herder之间有换行符，但一个header的子chunk之间没有
                            end_pos = start_pos + len(content) - 1  ## -1是因为从0开始，end - start = len - 1
                        elif j == len(sm_chunks) - 1 and i != len(result) - 1:  ## 如果是一个header的最后一个chunk，但不是最后一个header
                            end_pos = start_pos + len(content)  ## +1是因为header结尾换行符
                        else:   ## 如果是最后一个header的最后一个chunk
                            end_pos = start_pos + len(content) - 1  ## 最后一个header的最后一个chunk没有结尾换行符
                        # 添加metadata，并去除标点和空格，确保格式正确
                        chunk["meta_header"] = ("{}".format(", ".join(
                            ["{}:{}".format(k, _remove_punctuation(v)) for k, v in sm_chunk["metadata"].items()])),)

                        chunk["meta_position"] = [start_pos, end_pos]
                        pre_end_pos = end_pos  ## 记录当前chunk的结束位置,用来计算下一个chunk的起始位置
                        pre_content = content  ## 记录当前chunk的内容，用来计算overlap
                        chunks.append(chunk)
            start_pos = end_pos + 1  ## 下一个header的起始位置。不会再和上一个header的chunk有重叠
        return chunks

    @staticmethod
    def _split_by_bold_text(block) -> List[dict]:
        """
            根据加粗字体标记(以**开头)和换行符，切分文档内容，并根据Header层级动态插入内容。

            参数：
              block (dict): 包含文本内容和元数据的字典。

            返回：
              list: 分段后的文本列表，包含更新后的Header结构。
        """
        # 获取内容并去除首尾空格
        content = block['content'].strip()

        # 定义正则表达式，找到以 ** 开头的加粗段落标题和内容
        pattern = r"(\*\*[^\n]*\n[ ]*)"

        # 切分符合条件的段落
        matches = re.findall(pattern, content)
        if not matches:
            # 如果未找到任何加粗内容，则返回原始内容作为单独的 chunk
            return [{"content": content, "metadata": block['metadata']}]

        # 初始化结果列表和缓存不符合条件的内容
        processed_results = []
        buffer = ""

        # 获取初始的元数据
        base_metadata = block['metadata'].copy()
        # 提取加粗内容前的文本作为单独 chunk
        pre_bold_match = re.split(pattern, content, maxsplit=1)
        if len(pre_bold_match) > 1:  # 如果存在加粗前的文本
            pre_bold_content = pre_bold_match[0].strip()
            if pre_bold_content:
                # 将前置内容作为一个独立的 chunk 加入结果
                processed_results.append({
                    "content": pre_bold_content,
                    "metadata": base_metadata
                })


        for part in re.split(pattern, content):
            part = part.strip()
            if not part:
                continue

            if part.startswith("**"):
                # 如果缓冲区有内容，将其追加到上一个 chunk
                if buffer and processed_results:
                    processed_results[-1]['content'] += f"\n{buffer}"
                    buffer = ""

                # 提取加粗内容作为 Header
                new_metadata = base_metadata.copy()
                bold_content = part.split("\n", 1)[0].strip("*")

                # 获取当前 Header 最大层级
                header_prefix = 'Header '
                existing_headers = [key for key in new_metadata.keys() if key.startswith(header_prefix)]
                max_header_level = max(
                    [int(key.split(' ')[1]) for key in existing_headers], default=0
                )

                # 设置新的 Header 层级
                new_header_level = max_header_level + 1
                new_metadata[f'{header_prefix}{new_header_level}'] = bold_content

                # 添加到结果列表
                processed_results.append({
                    "content": part,
                    "metadata": new_metadata
                })
            else:
                # 缓存不符合条件的内容
                buffer += f"\n{part}" if buffer else part

        # 如果缓冲区还有内容，追加到最后一个 chunk
        if buffer and processed_results:
            processed_results[-1]['content'] += f"\n{buffer}"

        # 返回最终结果
        return processed_results


if __name__ == "__main__":
    markdown_parser = MarkdownChunker()
    filename = "/mnt/nvme_workspace1/wuyou/tasi_doc_processor/src/b0fb96c1-64d5-4640-816c-7c4760ced882.md"
    
    with open(filename, "r") as f:
        binary = f.read().encode("utf-8")
        markdown_parser(filename, binary)
