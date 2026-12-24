import os
import time
from abc import ABC, abstractmethod
from contextlib import closing
from uuid import uuid4
from typing import (
    Any,
    List,
    Dict,
    Optional,
    Union,
)

from src.knowledge_base.knowledge_databases.base_db import BaseDB, DistanceStrategy, RegexSearchError
from src.knowledge_base.kb_defs import Chunk

from src.common import logger, split_batch
from src.common.config import g_config
from src.common import (
    RETRIEVAL_TYPE_VECTOR,
    RETRIEVAL_TYPE_KEYWORD,
    RETRIEVAL_TYPE_REGEX,
    RETRIEVAL_TYPE_HYBRID,
    KNOWLEDGE_BASE_INDEX_ROOT,
)

embedding_config = g_config.get("embedding", {}) or {}
embedding_params = embedding_config.get("params", {}) or {}
embedding_batch_size = embedding_params.get("batch_size", 50)


def _init_filter(chunk_list: list):
    chunk_list.sort(key=lambda x: x.metadata['_score'], reverse=True)
    return chunk_list[0:10]

def _doc_version_filter(doc_version: str) -> Dict[str, Any]:
    return {
        "bool": {
            "should": [
                {"term": {"metadata.doc_version": doc_version}},
                {"term": {"metadata.doc_version.keyword": doc_version}},
            ],
            "minimum_should_match": 1,
        }
    }

class IndexBuilder():
    def index(
            self,
            dims_length: Union[int, None],
            image_dims_length: int,
            text_vector_query_field: str,
            pic_vector_query_field: str,
            file_name_vector_field: str,
            similarity: Union[DistanceStrategy, None]
    ) -> Dict:
        """
        Executes when the index is created.

        Args:
            dims_length: Numeric length of the embedding vectors,
                        or None if not using vector-based query.
            text_vector_query_field: The field containing the vector
                                representations in the index.
            pic_vector_query_field: The field containing the picture vector
                                   representations in the index.
            image_dims_length: Numeric length of the image embedding vectors.
            file_name_vector_field: The field containing the file name vector
                                   representations in the index.    
            similarity: The similarity strategy to use,
                        or None if not using one.

        Returns:
            Dict: The Elasticsearch settings and mappings for the strategy.
        """

        if similarity is DistanceStrategy.COSINE:
            similarityAlgo = "cosine"
        elif similarity is DistanceStrategy.EUCLIDEAN_DISTANCE:
            similarityAlgo = "l2_norm"
        elif similarity is DistanceStrategy.DOT_PRODUCT:
            similarityAlgo = "dot_product"
        elif similarity is DistanceStrategy.MAX_INNER_PRODUCT:
            similarityAlgo = "max_inner_product"
        else:
            raise ValueError(f"Similarity {similarity} not supported.")

        properties = {
            text_vector_query_field: {
                "type": "dense_vector",
                "dims": dims_length,
                "index": True,
                "similarity": similarityAlgo,
            },
            pic_vector_query_field: {
                "type": "dense_vector",
                "dims": image_dims_length,
                "index": True,
                "similarity": similarityAlgo,
            },
            file_name_vector_field: {
                "type": "dense_vector",
                "dims": dims_length,
                "index": True,
                "similarity": similarityAlgo,
            }
        }

        return {
            "settings": {
                "analysis": {
                    "analyzer": {
                        "ik_smart": {
                            "type": "custom",
                            "tokenizer": "ik_smart",
                        }
                    }
                }
            },
            "mappings": {
                "properties": properties
            }
        }


class BaseRetrieval(ABC):
    """Base class for `Elasticsearch` retrieval strategies."""

    @abstractmethod
    def query(
            self,
            query_vector: Union[List[float], None],
            query: Union[str, None],
            k: int,
            fetch_k: int,
            vector_query_field: Union[str, None],
            text_field: Union[str, None],
            filter: List[dict],
            similarity: Union[DistanceStrategy, None],
    ) -> Dict:
        """
        Executes when a search is performed on the store.

        Args:
            query_vector: The query vector,
                          or None if not using vector-based query.
            query: The text query, or None if not using text-based query.
            k: The total number of results to retrieve.
            fetch_k: The number of results to fetch initially.
            vector_query_field: The field containing the vector
                                representations in the index.
            text_field: The field containing the text data in the index.
            filter: List of filter clauses to apply to the query.
            similarity: The similarity strategy to use, or None if not using one.

        Returns:
            Dict: The Elasticsearch query body.
        """


class DenseVectorRetrieval(BaseRetrieval):
    def query(
            self,
            query_vector: Union[List[float], None],
            k: int,
            fetch_k: int,
            text_vector_query_field: Union[str, None],
            file_name_vector_field: Union[str, None],
            filter: List[dict],
    ) -> Dict:
        if not query_vector:
            raise ValueError(
                "You must provide a query_vector"
            )

        knn = [{
            "filter": filter,
            "field": text_vector_query_field,
            "k": k,
            "num_candidates": fetch_k,
            "query_vector": query_vector,
        }]
        #  添加 文件名 做knn 查询
        knn.append({
            "filter": filter,
            "field": file_name_vector_field,
            "k": k,
            "num_candidates": fetch_k,
            "query_vector": query_vector,
        })
       
        return {"knn": knn, "size": k}


class KeywordRetrieval(BaseRetrieval):
    def query(
            self,
            query: Union[str, None],
            k: int,
            text_field: Union[str, None],
            filter: List[dict],
    ) -> Dict:
        if text_field and query:
            query_body = {
                "query": {
                    "bool": {
                        "should": [
                            {
                                "match": {
                                    text_field: {
                                        "query": query,
                                    }
                                },
                            },
                            {
                                "match": {
                                    "metadata.filename": {
                                        "query": query,
                                    }
                                },
                            },
                            {
                                "match": {
                                    "metadata.chaptername": {
                                        "query": query,
                                    }
                                },
                            },
                            {
                                "match": {
                                    "metadata.sectionname": {
                                        "query": query,
                                    }
                                },
                            },
                            {
                                "match": {
                                    "metadata.exhibition_introduction": {
                                        "query": query,
                                    }
                                },
                            },
                            {
                                "match": {
                                    "metadata.explanation_words": {
                                        "query": query,
                                    }
                                },
                            },
                        ],
                        "filter": filter,
                    }
                },
                "size": k
            }
            return query_body
        else:
            raise ValueError(
                "You must provide text_field and query"
            )


class ElasticSearchDB(BaseDB):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._init_embedding()
        self._init_image_embedding()
        self._init_reranker()
        try:
            import elasticsearch
        except ImportError:
            raise ValueError(
                "Could not import weaviate python package. "
                "Please install it with `pip install elasticsearch`."
            )


        self._distance_strategy = (
            DistanceStrategy.COSINE
        )
        self._index_builder = IndexBuilder()

        connection_params: Dict[str, Any] = {}
        connection_params["hosts"] = [self._client_url]

        if self._client_key:
            connection_params["api_key"] = self._client_key
        elif self._username and self._password:
            connection_params["basic_auth"] = (self._username, self._password)

        self._es_client = elasticsearch.Elasticsearch(
            **connection_params,
            headers={"user-agent": "tasi_rag_engine"}
        )

        try:
            self._es_client.info()
        except Exception as e:
            logger.error(f"Error connecting to Elasticsearch: {e}")
            raise e
        
    def _check_kb_inputs(self, kb_id: str):
        if kb_id is None or len(kb_id) == 0:
            raise ValueError("kb_id must be provided for Elasticsearch operations.")
        self._index_name = KNOWLEDGE_BASE_INDEX_ROOT + "_" + kb_id

    def get_all_doc_ids(self, kb_id: str) -> List[str]:
        self._check_kb_inputs(kb_id)
        if not self._es_client.indices.exists(index=self._index_name):
            return []

        # 获取所有文档 ID 的聚合查询
        field = f"metadata.{self._file_id_key}.keyword"
        
        query_body = {
            "size": 0,
            "aggs": {
                "unique_doc_ids": {
                    "terms": {
                        "field": field,
                        "size": 10000
                    }
                }
            }
        }
        
        try:
            response = self._es_client.search(index=self._index_name, body=query_body)
            buckets = response.get("aggregations", {}).get("unique_doc_ids", {}).get("buckets", [])
            return [bucket["key"] for bucket in buckets]
        except Exception as e:
            logger.warning(f"Error getting all doc ids from ES with .keyword: {e}")
            # Fallback
            try:
                field = f"metadata.{self._file_id_key}"
                query_body["aggs"]["unique_doc_ids"]["terms"]["field"] = field
                response = self._es_client.search(index=self._index_name, body=query_body)
                buckets = response.get("aggregations", {}).get("unique_doc_ids", {}).get("buckets", [])
                return [bucket["key"] for bucket in buckets]
            except Exception as e2:
                logger.error(f"Fallback Error getting all doc ids from ES: {e2}")
                return []

    def _create_index_if_not_exists(
            self
    ) -> None:
        """
            Create the Elasticsearch index if it doesn't already exist.
        """
        def update_index(index_name: str):
            settings = self._es_client.indices.get_settings(index=index_name)
            logger.debug(f"Index {index_name} already exists, settings --- {settings}.")
            current_settings = settings[index_name]['settings']['index']
            new_settings = indexSettings["settings"]
            settings_to_update = {}
            for key, value in new_settings.items():
                if key not in current_settings or current_settings[key] != value:
                    settings_to_update[key] = value

            # 如果设置不一致，则更新索引设置
            if settings_to_update:
                self._es_client.indices.put_settings(
                    index=index_name,
                    body={"index": settings_to_update}
                )
                logger.info(f"Updated settings for index: {index_name} {settings_to_update}")
            else:
                logger.debug(f"No settings to update for index: {index_name}")

            mapping = self._es_client.indices.get_mapping(index=index_name)
            current_mapings = mapping[index_name]['mappings']['properties']
            new_mapings = indexSettings["mappings"]['properties']
            mapping_to_update = {}
            for key, value in new_mapings.items():
                if key not in current_mapings or current_mapings[key] != value:
                    mapping_to_update[key] = value
            if mapping_to_update:
                self._es_client.indices.put_mapping(
                    index=index_name,
                    body={"properties": mapping_to_update}
                )
                logger.info(f"Updated mapping for index: {index_name} {mapping_to_update}")
            else:
                logger.debug(f"No mapping to update for index: {index_name}")

        if self._dims_length is None:
            raise ValueError(
                "Cannot create index without specifying dims_length "
                "when the index doesn't already exist. We infer "
                "dims_length from the first embedding. Check that "
                "you have provided an embedding function."
            )

        indexSettings = self._index_builder.index(
            dims_length=self._dims_length,
            image_dims_length=self._image_embedding_dim,
            text_vector_query_field=self._content_vector_key,
            pic_vector_query_field=self._picture_vector_key,
            file_name_vector_field=self._file_name_vector_key,
            similarity=self._distance_strategy
        )

        # 新索引存在的话，则更新设置
        if self._es_client.indices.exists(index=self._index_name):
            update_index(index_name=self._index_name)
        # 新索引不存在的话，则创建
        else:
            logger.info(
                f"Creating index {self._index_name} with settings {indexSettings['settings']} mappings {indexSettings['mappings']}")
            self._es_client.indices.create(index=self._index_name, **indexSettings)

    def _build_doc(self, hit: Dict, retrieval_type) -> Chunk:
        if "metadata" in hit["_source"]:
            hit["_source"]["metadata"]["_score"] = hit["_score"]

        hit["_source"]["metadata"]["retrieval_type"] = retrieval_type
        hit["_source"]["metadata"]["chunk_id"] = hit["_id"]
        hit["_source"]["metadata"]["record_id"] = hit["_id"]

        return Chunk(
            content=hit["_source"].get(self._content_key, ""),
            metadata=hit["_source"]["metadata"],
            page_picture=hit["_source"].get(self._picture_key, None)
        )
    
    def _search(self, query_body, fields, retrieval_type, ids) -> List[Chunk]:
        # Perform the kNN search on the Elasticsearch index and return the results.
        if not self._es_client.indices.exists(index=self._index_name):
            logger.error(f"Index {self._index_name} does not exist.")
            return []
        response = self._es_client.search(
            index=self._index_name,
            **query_body,
            source=fields,
        )
        docs_and_scores = []
        for hit in response["hits"]["hits"]:
            if hit["_id"] in ids:
                continue

            for field in fields:
                if field in hit["_source"] and field not in [
                    "metadata",
                    self._content_key
                ]:
                    if "metadata" not in hit["_source"]:
                        hit["_source"]["metadata"] = {}
                    hit["_source"]["metadata"][field] = hit["_source"][field]

            docs_and_scores.append(
                self._build_doc(hit, retrieval_type=retrieval_type)
            )
            ids.append(hit["_id"])
        return docs_and_scores

    def add_texts(
            self,
            kb_id,
            doc_id,
            chunks: List[Dict],
            callback=None,
    ) -> List[str]:
        try:
            from elasticsearch.helpers import BulkIndexError, bulk
        except ImportError:
            raise ImportError(
                "Could not import elasticsearch python package. "
                "Please install it with `pip install elasticsearch`."
            )

        try:
            self._index_name = KNOWLEDGE_BASE_INDEX_ROOT + "_" + kb_id
            self._create_index_if_not_exists()
            

            if not self._embedding:
                raise ValueError("Embedding function must be provided for indexing texts.")
            
            progress = 0.0
            chunks_num = len(chunks)
            requests = []
           
            chunk_batches = split_batch(chunks, embedding_batch_size)
            for i, chunk_batch in enumerate(chunk_batches):
                metadatas = [dict(**chunk.metadata) for chunk in chunk_batch]
                texts = [chunk.content for chunk in chunk_batch]
                
                embeddings = self._embedding.embed_documents(texts)
            
                # 获取文件名的embedding
                filename_embedding = None
                filename = ""
                if metadatas and 'filename' in metadatas[0]:
                    filename = metadatas[0]['filename']
                    try:
                        filename = filename.split('/')[-1].split('.')[0]
                        filename_embedding = self._embedding.embed_documents(list(filename))[0]
                        logger.debug(f"filename: {filename}")
                    except Exception:
                        logger.debug(f"get filename failed: {filename}")

                ids = [str(uuid4()) for _ in texts]
                for j, (text, embedding, metadata) in enumerate(zip(texts, embeddings, metadatas)):
                    metadata = metadata if metadatas else {}
                    metadata[self._file_id_key] = doc_id
                    metadata[self._kb_key] = kb_id
                    metadata["chunk_id"] = ids[j]
                    metadata["record_id"] = ids[j]
                    
                    # 图片embedding
                    image_items = self._load_image_items_for_metadata(metadata)
                    if image_items:
                        images_vectors = self._embed_images([item["data"] for item in image_items])
                        for idx, (item, img_vector) in enumerate(zip(image_items, images_vectors)):
                            image_metadata = dict(metadata)
                            image_metadata["parent_chunk_id"] = ids[j]
                            image_metadata["image_name"] = str(item.get("name") or "")
                            if item.get("path"):
                                image_metadata["image_path"] = str(item["path"])
                            request = {
                                "_op_type": "index",
                                "_index": self._index_name,
                                "metadata": image_metadata,
                                "_id": f"{ids[j]}_img_{idx}",
                                self._content_key: text,
                            }
                            request[self._picture_vector_key] = img_vector
                            requests.append(request)

                    request = {
                        "_op_type": "index",
                        "_index": self._index_name,
                        "metadata": metadata,
                        "_id": ids[j],
                        self._content_key: text,
                    }
                    if filename_embedding:
                        request[self._file_name_vector_key] = filename_embedding
                    if embeddings:
                        request[self._content_vector_key] = embeddings[j]
                    if filename:
                        request[self._file_name_key] = filename

                    requests.append(request)
                    progress = (i * embedding_batch_size + j) / chunks_num
                    #logger.debug(f"Indexing progress: {progress} {i} {embedding_batch_size} {j} {chunks_num} for document {doc_id} to knowledge base {kb_id}")
                    if progress >= 1.0:
                        progress = 0.99
                    callback(prog=progress, msg=f"Indexing document {doc_id} to knowledge base {kb_id}")

            if len(requests) > 0:
                try:
                    success, failed = bulk(
                        self._es_client,
                        requests,
                        stats_only=True,
                        refresh=True
                    )
                    callback(prog=1.0, msg=f"Finished indexing document {doc_id} to knowledge base {kb_id}")
                except BulkIndexError as e:
                    first_error = e.errors[0].get("index", {}).get("error", {})
                    callback(prog=-1.0, msg=f"Error adding texts to knowledge base {kb_id} for doc_id {doc_id}: {first_error.get('reason')}")
                    raise e

            else:
                callback(prog=1.0, msg=f"Finished indexing document {doc_id} to knowledge base {kb_id} with no texts to add")
        except Exception as e:
            callback(prog=-1.0, msg=f"Error adding texts to knowledge base {kb_id} for doc_id {doc_id}: {e}")
            raise e

    def index_snapshot(self, kb_id, doc_ids, fields):
        self._check_kb_inputs(kb_id)
        self._create_index_if_not_exists()
        # 获取索引结构
        index_structure = self._es_client.indices.get(index=self._index_name)
        res = {"index": index_structure}
        # 获取索引数据
        data = self._es_client.search(index=self._index_name, size=10000)
        hits = data["hits"]["hits"]

        if (doc_ids is None or len(doc_ids) == 0):
            res["data"] = hits
        else:
            index_data = []
            if doc_ids is not None and len(doc_ids) > 0:
                for hit in hits:
                    if hit["_source"]["metadata"][self._file_id_key] in doc_ids:
                        index_data.append(hit)
                filter_data = []
                if kb_id is not None and len(kb_id) > 0:
                    for hit in index_data:
                        if hit["_source"]["metadata"][self._kb_key] in kb_id:
                            filter_data.append(hit)
                    res["data"] = filter_data
                else:
                    res["data"] = index_data
            else:
                filter_data = []
                if kb_id is not None:
                    for hit in hits:
                        if hit["_source"]["metadata"][self._kb_key] in kb_id:
                            filter_data.append(hit)
                    res["data"] = filter_data
        # 只返回fields中的字段
        res_list = []
        if fields is not None and len(fields) > 0:
            for hit in res["data"]:
                metadata = hit["_source"]["metadata"]
                metadata["chunk_id"] = metadata.get("chunk_id", hit.get("_id"))
                metadata["record_id"] = metadata.get("record_id", hit.get("_id"))
                res_item = {}
                for k in metadata.keys():
                    if k in fields:
                        res_item[k] = metadata[k]
                res_list.append(res_item)
            return res_list
        for hit in res["data"]:
            metadata = hit.get("_source", {}).setdefault("metadata", {})
            metadata["chunk_id"] = metadata.get("chunk_id", hit.get("_id"))
            metadata["record_id"] = metadata.get("record_id", hit.get("_id"))
        # 否则返回所有内容
        return res

    def knn_picture_search(self, query, k: int = 4,
                           **kwargs: Any) -> List[Chunk]:

        self._check_kb_inputs(kwargs.get("kb_id", ""))
        self._create_index_if_not_exists()

        query_embedding = self._embed_picture_query(query)
        if not query_embedding:
            return []

        kn_filters = []
        if kwargs.get("doc_ids"):
            doc_ids = kwargs.get("doc_ids")
            knf = {"terms": {f"metadata.{self._file_id_key}": doc_ids}}
            kn_filters.append(knf)
        metadata_filter = kwargs.get("metadata") or {}
        doc_version = str(metadata_filter.get("doc_version") or metadata_filter.get("document_version") or metadata_filter.get("version") or "").strip()
        if doc_version:
            kn_filters.append(_doc_version_filter(doc_version))


        fields = ["metadata", "kn_content"]

        ids = []
        # 构建knn查询
        knn = [{
            "filter": kn_filters,
            "field": self._picture_vector_key,
            "k": k,
            "num_candidates": k,
            "query_vector": query_embedding[0],
        }]

        query_body = {"knn": knn, "size": k}
        response = self._es_client.search(
            index=self._index_name,
            **query_body,
            source=fields,
        )

        # 过滤重复chunk
        docs_and_scores = []
        for hit in response["hits"]["hits"]:
            if hit["_id"] in ids:
                continue

            for field in fields:
                if field in hit["_source"] and field not in [
                    "metadata",
                    self._content_key,
                ]:
                    if "metadata" not in hit["_source"]:
                        hit["_source"]["metadata"] = {}
                    hit["_source"]["metadata"][field] = hit["_source"][field]
            hit["_source"]["metadata"]["score"] = hit["_score"]
            docs_and_scores.append(
                self._build_doc(hit, retrieval_type=RETRIEVAL_TYPE_VECTOR)
            )
            ids.append(hit["_id"])
        return docs_and_scores

    def _iter_regex_chunks(self, kb_id, doc_ids):
        from elasticsearch.helpers import scan

        # Keep the index local to this request, even when another search runs concurrently.
        if any(char in kb_id for char in "*?,:/\\<>"):
            raise RegexSearchError("Invalid knowledge base name")
        index = f"{KNOWLEDGE_BASE_INDEX_ROOT}_{kb_id}"
        if not self._es_client.indices.exists(index=index):
            return
        query = {"_source": [self._content_key, "metadata"]}
        with closing(scan(self._es_client, index=index, query=query, size=256, scroll="1m")) as hits:
            for hit in hits:
                metadata = hit["_source"].setdefault("metadata", {})
                if doc_ids and metadata.get(self._file_id_key) not in doc_ids:
                    continue
                metadata["score"] = hit["_score"] = 1.0
                yield self._build_doc(hit, RETRIEVAL_TYPE_REGEX)

    def search(self, query: str, k: int = 4, **kwargs: Any) -> List[Chunk]:
        """
            Return docs most similar to query.

            Args:
                query: Text to look up documents similar to.
                k: Number of Documents to return. Defaults to 4.

            Returns:
                List of Documents most similar to the query.
        """
        if kwargs.get("retrieval_type") == RETRIEVAL_TYPE_REGEX:
            return self._search_regex(query, k, **kwargs)
        self._check_kb_inputs(kwargs.get("kb_id", ""))
        self._create_index_if_not_exists()

        kn_filters = []
        if kwargs.get("doc_ids"):
            doc_ids = kwargs.get("doc_ids")
            knf = {"terms": {f"metadata.{self._file_id_key}": doc_ids}}
            kn_filters.append(knf)
        metadata_filter = kwargs.get("metadata") or {}
        doc_version = str(metadata_filter.get("doc_version") or metadata_filter.get("document_version") or metadata_filter.get("version") or "").strip()
        if doc_version:
            kn_filters.append(_doc_version_filter(doc_version))

        ids = []
        fields = ["metadata", self._content_key, self._picture_key]
        retrieval_type = kwargs.get("retrieval_type", RETRIEVAL_TYPE_VECTOR)
        retrieval_threshold = kwargs.get("retrieval_threshold", 0.0)
        start_time = time.perf_counter()
        search_method = retrieval_type

        if retrieval_type == RETRIEVAL_TYPE_KEYWORD:
            search_method = "elasticsearch_keyword"
            retrieva = KeywordRetrieval()
            query_body = retrieva.query(
                query=query,
                k=k,
                text_field=self._content_key,
                filter=kn_filters,
            )
            doc_list = self._search(query_body, fields, retrieval_type, ids)
            doc_list = _init_filter(doc_list)
            logger.debug(f"keyword_doc_list --- {len(doc_list)}")

        elif retrieval_type == RETRIEVAL_TYPE_VECTOR:
            search_method = "elasticsearch_dense_vector"
            if self._embedding is None:
                raise ValueError(
                    "_embedding cannot be None for similarity_search when "
                )
            
            embedding = self._embedding.embed_query(query)

            retrieva = DenseVectorRetrieval()
            query_body = retrieva.query(
                query_vector=embedding,
                k=k,
                fetch_k=k,
                text_vector_query_field=self._content_vector_key,
                file_name_vector_field=self._file_name_vector_key,
                filter=kn_filters,
            )
            doc_list = self._search(query_body, fields, retrieval_type, ids)
            doc_list = _init_filter(doc_list)
            logger.debug(f"vector_doc_list --- {len(doc_list)}")
        elif retrieval_type == RETRIEVAL_TYPE_HYBRID:
            search_method = "elasticsearch_keyword+elasticsearch_dense_vector"
            if self._embedding is None:
                raise ValueError(
                    "_embedding cannot be None for similarity_search when "
                )
            retrieva = KeywordRetrieval()
            keyworkd_k = k
            query_body = retrieva.query(
                query=query,
                k=keyworkd_k,
                text_field=self._content_key,
                filter=kn_filters,
            )
            
            embedding = self._embedding.embed_query(query)
            
            keyword_doc_list = self._search(query_body, fields, RETRIEVAL_TYPE_KEYWORD, ids)
            keyword_doc_list = _init_filter(keyword_doc_list)
            logger.debug(f"keyword_doc_list --- {len(keyword_doc_list)}")
            retrieva = DenseVectorRetrieval()
            dense_vector_k = k
            query_body = retrieva.query(
                query_vector=embedding,
                k=dense_vector_k,
                fetch_k=dense_vector_k,
                text_vector_query_field=self._content_vector_key,
                file_name_vector_field=self._file_name_vector_key,
                filter=kn_filters,
            )
            doc_list = self._search(query_body, fields, RETRIEVAL_TYPE_VECTOR, ids)
            doc_list = _init_filter(doc_list)
            logger.debug(f"vector_doc_list --- {len(doc_list)}")
            doc_list.extend(keyword_doc_list)
        else:
            raise ValueError(
                f"invalid retrieval_type {retrieval_type}"
            )
        
        doc_list = self._rerank_reference(query, doc_list)
        doc_list.sort(key=lambda x: x.metadata['score'], reverse=True)
        logger.debug(f"rerank doc_list first 3---- {doc_list[0:3]}")
        doc_list, doc_len = self._filter_reference_list(chunk_list=doc_list,
                                                         top_k=k,
                                                         retrieval_threshold=retrieval_threshold)
        self._log_search_metrics(
            kb_id=kwargs.get("kb_id", ""),
            query=query,
            retrieval_type=retrieval_type,
            search_method=search_method,
            k=k,
            hit_count=len(doc_list),
            elapsed_seconds=time.perf_counter() - start_time,
        )
        
        logger.info(f"filtered doc_list ---- {doc_list} doc_len --- {doc_len}")
        return doc_list, doc_len

    def _chunk_hit_ids(self, chunk_id: str) -> List[str]:
        if not self._es_client.indices.exists(index=self._index_name):
            return []

        try:
            response = self._es_client.search(
                index=self._index_name,
                size=10000,
                source=False,
                query={"match_all": {}},
            )
        except Exception as e:
            logger.error(f"find chunk ids failed for {chunk_id}: {e}")
            return []

        ids = []
        prefix = f"{chunk_id}_img_"
        for hit in response.get("hits", {}).get("hits", []):
            hit_id = str(hit.get("_id") or "")
            if hit_id == chunk_id or hit_id.startswith(prefix):
                ids.append(hit_id)
        return ids

    def delete_chunk(self, kb_id: str, chunk_id: str, **kwargs: Any) -> bool:
        self._check_kb_inputs(kb_id)
        self._create_index_if_not_exists()

        hit_ids = self._chunk_hit_ids(chunk_id)
        if not hit_ids:
            return False

        doc_id = kwargs.get("doc_id")
        deleted = False
        for hit_id in hit_ids:
            try:
                if doc_id:
                    hit = self._es_client.get(index=self._index_name, id=hit_id, source=["metadata"])
                    metadata = hit.get("_source", {}).get("metadata", {})
                    if metadata.get(self._file_id_key) != doc_id:
                        continue
                self._es_client.delete(index=self._index_name, id=hit_id, refresh=True)
                deleted = True
            except Exception as e:
                logger.warning(f"delete chunk {hit_id} failed: {e}")
        return deleted

    def update_chunk(self, kb_id: str, chunk_id: str, content: str, **kwargs: Any) -> bool:
        self._check_kb_inputs(kb_id)
        self._create_index_if_not_exists()
        if not self._embedding:
            raise ValueError("Embedding function must be provided for updating texts.")

        try:
            hit = self._es_client.get(index=self._index_name, id=chunk_id)
        except Exception as e:
            logger.warning(f"chunk {chunk_id} not found for update: {e}")
            return False

        source = hit.get("_source", {})
        metadata = dict(source.get("metadata", {}) or {})
        doc_id = kwargs.get("doc_id")
        if doc_id and metadata.get(self._file_id_key) != doc_id:
            return False

        metadata["chunk_id"] = chunk_id
        metadata["record_id"] = chunk_id
        update_doc = {
            "metadata": metadata,
            self._content_key: content,
            self._content_vector_key: self._embedding.embed_documents([content])[0],
        }

        filename = source.get(self._file_name_key) or metadata.get("filename") or ""
        if filename:
            try:
                short_filename = str(filename).split("/")[-1].split("\\")[-1].split(".")[0]
                update_doc[self._file_name_vector_key] = self._embedding.embed_documents([short_filename])[0]
                update_doc[self._file_name_key] = short_filename
            except Exception as e:
                logger.warning(f"Failed to update filename embedding for chunk {chunk_id}: {e}")

        self._es_client.update(index=self._index_name, id=chunk_id, doc=update_doc, refresh=True)

        for hit_id in self._chunk_hit_ids(chunk_id):
            if hit_id == chunk_id:
                continue
            try:
                self._es_client.update(index=self._index_name, id=hit_id, doc={self._content_key: content}, refresh=True)
            except Exception as e:
                logger.warning(f"update image chunk content {hit_id} failed: {e}")
        return True

    def delete_doc(self, kb_id, doc_id) -> None:
        """Delete documents from the Elasticsearch index."""
        self._check_kb_inputs(kb_id)
        self._create_index_if_not_exists()

        body = {
            "query": {
                "term": {
                    f"metadata.{self._file_id_key}": doc_id
                }
            }
        }
        try:
            resp = self._es_client.delete_by_query(
                index=self._index_name,
                scroll_size="5000",
                body=body,
            )
            logger.debug(f"deleted {self._file_id_key}:{doc_id} from index {resp}")
        except Exception as e:
            logger.error(f"delete: 删除{self._file_id_key}:{doc_id}出错: {e}")
            pass  # 有一种错误是当前表格已经存在

    def delete_kb(self, kb_id: str) -> None:
        self._check_kb_inputs(kb_id)
        if self._es_client.indices.exists(index=self._index_name):
            self._es_client.indices.delete(index=self._index_name)
