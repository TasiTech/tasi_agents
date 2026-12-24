import os
import json
import logging
import time
import traceback
from uuid import uuid4
from typing import Any, List, Dict, Optional, Union

from src.knowledge_base.knowledge_databases.base_db import BaseDB
from src.knowledge_base.kb_defs import Chunk
from src.common import logger, split_batch, RETRIEVAL_TYPE_VECTOR, RETRIEVAL_TYPE_KEYWORD, RETRIEVAL_TYPE_HYBRID, RETRIEVAL_TYPE_REGEX, KNOWLEDGE_BASE_INDEX_ROOT
from src.common.config import g_config

embedding_config = g_config.get("embedding", {}) or {}
embedding_params = embedding_config.get("params", {}) or {}
embedding_batch_size = embedding_params.get("batch_size", 50)

def _init_filter(chunk_list: list):
    chunk_list.sort(key=lambda x: x.metadata.get('_score', 0), reverse=True)
    return chunk_list[0:10]

class ChromaDB(BaseDB):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._init_embedding()
        self._init_image_embedding()
        self._init_reranker()
        try:
            import chromadb
            from chromadb.config import Settings
        except ImportError:
            raise ValueError(
                "Could not import chromadb python package. "
                "Please install it with `pip install chromadb`."
            )

        self.persist_directory = kwargs.get(
            "persist_directory",
            os.path.join(os.getcwd(), "data", "chroma"),
        )
        # If url is provided, we might be connecting to a remote chroma
        # But commonly we act as local persistent or http client
        if self._client_url:
             # Assume url is http://host:port
             # Parse host and port
             from urllib.parse import urlparse
             parsed = urlparse(self._client_url)
             host = parsed.hostname
             port = parsed.port or 8000
             self._client = chromadb.HttpClient(host=host, port=port)
        else:
             if not os.path.exists(self.persist_directory):
                 os.makedirs(self.persist_directory, exist_ok=True)
             self._client = chromadb.PersistentClient(path=self.persist_directory)

    def _where_filter(self, doc_ids: Optional[List[str]] = None, metadata: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
        filters: List[Dict[str, Any]] = []
        if doc_ids:
            if len(doc_ids) == 1:
                filters.append({self._file_id_key: doc_ids[0]})
            else:
                filters.append({self._file_id_key: {"$in": doc_ids}})

        doc_version = ""
        if metadata:
            doc_version = str(metadata.get("doc_version") or metadata.get("document_version") or metadata.get("version") or "").strip()
        if doc_version:
            filters.append({"doc_version": doc_version})

        if not filters:
            return None
        if len(filters) == 1:
            return filters[0]
        return {"$and": filters}

    def _get_collection_names(self, kb_id: str):
        # Chroma collection names requirements: 3-63 characters, alphanumeric, dashes, underscores, dots.
        # Ensure kb_id is safe.
        base = f"{KNOWLEDGE_BASE_INDEX_ROOT}_{kb_id}"
        return {
            "text": f"{base}_text",
            "image": f"{base}_image",
            "filename": f"{base}_filename"
        }

    def _get_or_create_collection(self, name: str, embedding_dim: int = None):
        # We can set metadata for distance function. Default is l2. 
        # BaseDB/ES uses COSINE.
        # Chroma uses "cosine" distance.
        metadata = {"hnsw:space": "cosine"}
        
        try:
            return self._client.get_collection(name=name)
        except:
             # If creating, try to hint embedding dimension if useful, though Chroma usually infers on first add
             # or we must recreate if dimension mismatch exists on disk?
             # For now just create.
             return self._client.create_collection(name=name, metadata=metadata)
    
    def _delete_collections(self, kb_id: str):
        names = self._get_collection_names(kb_id)
        for key, name in names.items():
            try:
                self._client.delete_collection(name)
                logger.info(f"Deleted collection {name}")
            except Exception as e:
                # Collection might not exist
                pass

    def add_texts(
            self,
            kb_id,
            doc_id,
            chunks: List[Dict],
            callback=None,
    ) -> List[str]:
        
        names = self._get_collection_names(kb_id)
        text_col = self._get_or_create_collection(names["text"])
        image_col = self._get_or_create_collection(names["image"])
        filename_col = self._get_or_create_collection(names["filename"])

        if not self._embedding:
            raise ValueError("Embedding function must be provided for indexing texts.")

        chunks_num = len(chunks)
        chunk_batches = split_batch(chunks, embedding_batch_size)
        
        try:
            for i, chunk_batch in enumerate(chunk_batches):
                metadatas = [dict(**chunk.metadata) for chunk in chunk_batch]
                texts = [chunk.content for chunk in chunk_batch]
                
                # Normalize metadata for Chroma (no nested lists/dicts allowed usually)
                # We need to serialize complex fields like 'images' or custom dicts
                cleaned_metadatas = []
                for md in metadatas:
                    clean_md = {}
                    for k, v in md.items():
                        if isinstance(v, (str, int, float, bool)):
                            clean_md[k] = v
                        elif v is None:
                            continue
                        else:
                            clean_md[k] = json.dumps(v, ensure_ascii=False)
                    
                    # Add identifiers
                    clean_md[self._file_id_key] = doc_id
                    clean_md[self._kb_key] = kb_id
                    cleaned_metadatas.append(clean_md)

                embeddings = self._embedding.embed_documents(texts)
                
                # Prepare ids
                ids = [str(uuid4()) for _ in texts]
                for idx, clean_md in enumerate(cleaned_metadatas):
                    clean_md["chunk_id"] = ids[idx]
                    clean_md["record_id"] = ids[idx]
                
                # --- 1. Add to Text Collection ---
                if texts:
                    text_col.add(
                        documents=texts,
                        embeddings=embeddings,
                        metadatas=cleaned_metadatas,
                        ids=ids
                    )

                # --- 2. Add to Filename Collection ---
                # ElasticSearchDB indexes filename embedding specifically
                if metadatas and 'filename' in metadatas[0]:
                    filename_text = metadatas[0]['filename']
                    # Use specific filename embedding
                    try:
                        # Extract basic filename
                        short_filename = filename_text.split('/')[-1].split('.')[0]
                        fname_embeddings = self._embedding.embed_documents([short_filename] * len(texts)) # Replicate for each chunk?
                        # ES logic:
                        # filename_embedding = self._embedding.embed_documents(list(filename))[0] -> wait, list(str) splits to chars?
                        # In ES code: filename = filename.split('/')[-1].split('.')[0]
                        # filename_embedding = self._embedding.embed_documents(list(filename))[0] 
                        # This line in ES code looks like it might embed CHARACTERS if list("abc") -> ['a','b','c']? 
                        # Assuming it meant [filename]. 
                        # I will assume we embed the filename string once.
                        
                        # In ES, each chunk gets the filename vector. So we duplicate it.
                        # We use the same IDs so we can link them back? Or new IDs?
                        # If we use same IDs in different collections, that's fine.
                        
                        # Note: We need documents for Chroma. We can just use the short_filename as document text
                        # or the chunk text. Using chunk text allows retrieval context.
                        # But if we search by filename, we want to match filename vector.
                        filename_docs = [chunk.content for chunk in chunk_batch] # Use content so result has content
                        
                        if len(fname_embeddings) == 1 and len(texts) > 1:
                             # Should not happen as I passed list of filenames?
                             # Let's just re-embed to be safe or broadcast
                             pass

                        filename_col.add(
                           documents=filename_docs,
                           embeddings=fname_embeddings, # list of same embedding
                           metadatas=cleaned_metadatas,
                           ids=ids 
                        )
                    except Exception as e:
                        logger.warning(f"Failed to index filename for doc {doc_id}: {e}")

                # --- 3. Add to Image Collection ---
                # Check for images in metadata
                img_ids = []
                img_embeddings = []
                img_metadatas = []
                img_docs = [] # We need text content for these too?

                for j, (text, metadata, clean_md) in enumerate(zip(texts, metadatas, cleaned_metadatas)):
                    chunk_images = metadata.get("images", [])
                    if chunk_images and len(chunk_images) > 0:
                        try:
                            image_items = self._load_image_items_for_metadata(metadata)
                            if image_items:
                                vecs = self._embed_images([item["data"] for item in image_items])
                                for k, vec in enumerate(vecs):
                                    # Create a unique ID for each image
                                    img_id = f"{ids[j]}_img_{k}"
                                    img_ids.append(img_id)
                                    img_embeddings.append(vec)
                                    image_md = dict(clean_md)
                                    image_md["parent_chunk_id"] = ids[j]
                                    if k < len(image_items):
                                        image_md["image_name"] = str(image_items[k].get("name") or "")
                                        if image_items[k].get("path"):
                                            image_md["image_path"] = str(image_items[k]["path"])
                                    img_metadatas.append(image_md)
                                    img_docs.append(text) # Share text content
                        except Exception as e:
                            logger.error(f"Error processing images for chunk: {e}")

                if img_ids:
                    image_col.add(
                        documents=img_docs,
                        embeddings=img_embeddings,
                        metadatas=img_metadatas,
                        ids=img_ids
                    )

                progress = (i * embedding_batch_size + len(chunk_batch)) / chunks_num
                if progress >= 1.0: progress = 0.99
                if callback:
                    callback(prog=progress, msg=f"Indexing document {doc_id} to knowledge base {kb_id}")

            if callback:
                callback(prog=1.0, msg=f"Finished indexing document {doc_id}")
            return [] # ES returns list of errors? BaseDB return List[str] ids. 

        except Exception as e:
            msg = f"Error adding texts to knowledge base {kb_id}: {str(e)}"
            logger.error(msg)
            if callback:
                callback(prog=-1.0, msg=msg)
            raise e

    def _build_chunk(self, id: str, document: str, metadata: dict, score: float = 0.0, retrieval_type="vector") -> Chunk:
        # Restore nested structures from JSON if necessary
        restored_metadata = {}
        for k, v in metadata.items():
            if isinstance(v, str):
                try:
                    val = json.loads(v)
                    if isinstance(val, (list, dict)):
                        restored_metadata[k] = val
                    else:
                        restored_metadata[k] = v
                except:
                    restored_metadata[k] = v
            else:
               restored_metadata[k] = v
        
        restored_metadata["_score"] = score # Normalize score?
        restored_metadata["score"] = score
        restored_metadata["retrieval_type"] = retrieval_type
        restored_metadata["chunk_id"] = restored_metadata.get("chunk_id", id)
        restored_metadata["record_id"] = restored_metadata.get("record_id", id)

        return Chunk(
            content=document,
            metadata=restored_metadata,
            page_picture=None # Chroma doesn't store the picture blob, metadata handles references
        )

    def _iter_regex_chunks(self, kb_id, doc_ids):
        collection = self._get_or_create_collection(self._get_collection_names(kb_id)["text"])
        where = self._where_filter(sorted(doc_ids))
        offset = 0
        while True:
            page = collection.get(where=where, limit=256, offset=offset, include=["documents", "metadatas"])
            for key, text, meta in zip(page["ids"], page["documents"], page["metadatas"]):
                yield self._build_chunk(key, text or "", meta or {}, 1.0, RETRIEVAL_TYPE_REGEX)
            if len(page["ids"]) < 256:
                break
            offset += len(page["ids"])

    def search(self, query: str, k: int = 4, **kwargs: Any) -> List[Chunk]:
        if kwargs.get("retrieval_type") == RETRIEVAL_TYPE_REGEX:
            return self._search_regex(query, k, **kwargs)
        kb_id = kwargs.get("kb_id", "")
        if not kb_id:
             raise ValueError("kb_id is required")

        names = self._get_collection_names(kb_id)
        text_col = self._get_or_create_collection(names["text"])
        filename_col = self._get_or_create_collection(names["filename"])

        retrieval_type = kwargs.get("retrieval_type", RETRIEVAL_TYPE_VECTOR)
        retrieval_threshold = kwargs.get("retrieval_threshold", 0.0)
        start_time = time.perf_counter()
        search_modes = []
        
        where_filter = self._where_filter(kwargs.get("doc_ids"), kwargs.get("metadata") or {})
        
        results_map = {} # deduplicate by chunk id (not chroma id, as image search might diff)
                         # Actually ES uses hit ID = chunk ID. 

        def _process_results(res, r_type):
            if not res or 'ids' not in res: return
            ids = res['ids'][0]
            embeddings = res.get('embeddings', [None]*len(ids)) # Usually not returned unless requested
            documents = res.get('documents', [None]*len(ids))[0]
            metadatas = res.get('metadatas', [None]*len(ids))[0]
            distances = res['distances'][0]

            for id, doc, meta, dist in zip(ids, documents, metadatas, distances):
                # distance to score conversion. Chroma cosine distance: 0 (same) to 2 (opposite).
                # Sim = 1 - dist (approx). Or 1 / (1 + dist).
                # ES score is often > 0.
                score = 1 - dist 
                chunk = self._build_chunk(id, doc, meta, score, r_type)
                
                # Deduplication logic
                # We used uuid4() for ids in text/filename cols. They should be same for same chunk.
                # So we can key by id.
                if id not in results_map:
                    results_map[id] = chunk
                else:
                    # Keep max score
                    if score > results_map[id].metadata["score"]:
                        results_map[id].metadata["score"] = score
                        results_map[id].metadata["_score"] = score

        # 1. Vector Search (Text)
        if retrieval_type in [RETRIEVAL_TYPE_VECTOR, RETRIEVAL_TYPE_HYBRID, RETRIEVAL_TYPE_KEYWORD]:
            search_modes.append("chroma_text_vector")
            # For KEYWORD, we fallback to vector in Chroma for now, or use where={"$contains": ...} if supported (it's not efficiently).
            # We use query_texts which generates embedding.
            # NOTE: If dimension mismatch occurs here (e.g. 1024 vs 384), it means the collection was created with different model/dim.
            # We should probably pass embeddings explicitly to control it, but query_texts automatically uses the embedding function 
            # attached to the collection OR the client default?
            # Actually we didn't attach embedding function to collection, so Chroma uses default SentenceTransformer (all-MiniLM-L6-v2) 
            # which is 384 dim! But we inserted using self._embedding (likely 1024 bge-large).
            
            # FIX: Use self._embedding to generate query embedding explicitly.
            query_embeddings = self._embedding.embed_documents([query])
            
            res = text_col.query(
                query_embeddings=query_embeddings,
                # query_texts=[query], # Don't use this if we provide embeddings
                n_results=k,
                where=where_filter
            )
            _process_results(res, retrieval_type)
        
        # 2. Vector Search (Filename) - Only for Vector/Hybrid
        if retrieval_type in [RETRIEVAL_TYPE_VECTOR, RETRIEVAL_TYPE_HYBRID]:
             search_modes.append("chroma_filename_vector")
             # We search filename collection with SAME query text (embedded against filenames)
             query_embeddings = self._embedding.embed_documents([query])
             res = filename_col.query(
                query_embeddings=query_embeddings,
                n_results=k,
                where=where_filter
            )
             _process_results(res, retrieval_type)

        doc_list = list(results_map.values())
        
        # Rerank
        doc_list = self._rerank_reference(query, doc_list)
        doc_list.sort(key=lambda x: x.metadata['_score'], reverse=True)
        
        doc_list, doc_len = self._filter_reference_list(chunk_list=doc_list,
                                                         top_k=k,
                                                         retrieval_threshold=retrieval_threshold)
        self._log_search_metrics(
            kb_id=kb_id,
            query=query,
            retrieval_type=retrieval_type,
            search_method="+".join(search_modes) or retrieval_type,
            k=k,
            hit_count=len(doc_list),
            elapsed_seconds=time.perf_counter() - start_time,
        )
        return doc_list, doc_len

    def knn_picture_search(self, query, k: int = 4, **kwargs: Any) -> List[Chunk]:
        kb_id = kwargs.get("kb_id", "")
        if not kb_id: return []
        
        names = self._get_collection_names(kb_id)
        image_col = self._get_or_create_collection(names["image"])

        query_embeddings = self._embed_picture_query(query)
        if not query_embeddings:
            return []

        where_filter = self._where_filter(kwargs.get("doc_ids"), kwargs.get("metadata") or {})

        res = image_col.query(
            query_embeddings=query_embeddings,
            n_results=k,
            where=where_filter
        )
        
        results = []
        if res and res['ids']:
            ids = res['ids'][0]
            docs = res['documents'][0]
            metas = res['metadatas'][0]
            dists = res['distances'][0]
            for id, doc, meta, dist in zip(ids, docs, metas, dists):
                score = 1 - dist
                chunk = self._build_chunk(id, doc, meta, score, RETRIEVAL_TYPE_VECTOR)
                results.append(chunk)

        return results

    def _get_existing_chunk_metadata(self, collection, chunk_id: str) -> Optional[Dict[str, Any]]:
        try:
            res = collection.get(ids=[chunk_id], include=["metadatas"])
        except Exception:
            return None
        if not res or not res.get("ids"):
            return None
        metadatas = res.get("metadatas") or []
        return dict(metadatas[0] or {}) if metadatas else {}

    def _image_ids_for_chunk(self, image_col, chunk_id: str) -> List[str]:
        image_ids: List[str] = []
        try:
            res = image_col.get(include=["metadatas"])
        except Exception:
            return image_ids

        ids = res.get("ids") or []
        metadatas = res.get("metadatas") or []
        for image_id, metadata in zip(ids, metadatas):
            metadata = metadata or {}
            if (
                str(image_id).startswith(f"{chunk_id}_img_")
                or metadata.get("parent_chunk_id") == chunk_id
                or metadata.get("chunk_id") == chunk_id
            ):
                image_ids.append(image_id)
        return image_ids

    def delete_chunk(self, kb_id: str, chunk_id: str, **kwargs: Any) -> bool:
        names = self._get_collection_names(kb_id)
        text_col = self._get_or_create_collection(names["text"])
        image_col = self._get_or_create_collection(names["image"])
        filename_col = self._get_or_create_collection(names["filename"])

        metadata = self._get_existing_chunk_metadata(text_col, chunk_id)
        if metadata is None:
            return False
        doc_id = kwargs.get("doc_id")
        if doc_id and metadata.get(self._file_id_key) != doc_id:
            return False

        for col in (text_col, filename_col):
            try:
                col.delete(ids=[chunk_id])
            except Exception:
                pass

        image_ids = self._image_ids_for_chunk(image_col, chunk_id)
        if image_ids:
            try:
                image_col.delete(ids=image_ids)
            except Exception:
                pass
        return True

    def update_chunk(self, kb_id: str, chunk_id: str, content: str, **kwargs: Any) -> bool:
        if not self._embedding:
            raise ValueError("Embedding function must be provided for updating texts.")

        names = self._get_collection_names(kb_id)
        text_col = self._get_or_create_collection(names["text"])
        image_col = self._get_or_create_collection(names["image"])
        filename_col = self._get_or_create_collection(names["filename"])

        metadata = self._get_existing_chunk_metadata(text_col, chunk_id)
        if metadata is None:
            return False
        doc_id = kwargs.get("doc_id")
        if doc_id and metadata.get(self._file_id_key) != doc_id:
            return False

        metadata["chunk_id"] = metadata.get("chunk_id") or chunk_id
        metadata["record_id"] = metadata.get("record_id") or chunk_id
        text_embedding = self._embedding.embed_documents([content])[0]
        text_col.update(
            ids=[chunk_id],
            documents=[content],
            embeddings=[text_embedding],
            metadatas=[metadata],
        )

        filename_metadata = self._get_existing_chunk_metadata(filename_col, chunk_id)
        if filename_metadata is not None:
            filename = str(filename_metadata.get("filename") or metadata.get("filename") or "")
            try:
                filename_text = filename.split("/")[-1].split("\\")[-1].split(".")[0] if filename else content
                filename_embedding = self._embedding.embed_documents([filename_text])[0]
                filename_col.update(
                    ids=[chunk_id],
                    documents=[content],
                    embeddings=[filename_embedding],
                    metadatas=[filename_metadata],
                )
            except Exception as e:
                logger.warning(f"Failed to update filename embedding for chunk {chunk_id}: {e}")

        image_ids = self._image_ids_for_chunk(image_col, chunk_id)
        if image_ids:
            try:
                image_col.update(ids=image_ids, documents=[content] * len(image_ids))
            except Exception:
                pass
        return True

    def delete_doc(self, kb_id, doc_id) -> None:
        names = self._get_collection_names(kb_id)
        for name in names.values():
            try:
                col = self._client.get_collection(name)
                col.delete(where={self._file_id_key: doc_id})
            except:
                pass

    def delete_kb(self, kb_id: str) -> None:
        self._delete_collections(kb_id)

    def index_snapshot(self, kb_id, doc_ids, fields):
        # Return all data
        names = self._get_collection_names(kb_id)
        # Mainly return from text collection
        text_col = self._get_or_create_collection(names["text"])
        
        where_filter = None
        if doc_ids:
            if len(doc_ids) == 1:
                where_filter = {self._file_id_key: doc_ids[0]}
            else:
                where_filter = {self._file_id_key: {"$in": doc_ids}}
        
        # Chroma get()
        res = text_col.get(where=where_filter)
        
        # Convert to ES-like format as expected by caller
        # ES returns {"data": [hit1, hit2...]} where hit is {"_source": {"metadata": ...}}
        data = []
        if res and res['ids']:
             for i in range(len(res['ids'])):
                 meta = res['metadatas'][i] or {}
                 doc = res['documents'][i]
                 
                 # reconstruct metadata
                 full_meta = {}
                 for k, v in meta.items():
                    # json load if needed
                    full_meta[k] = v # simplified
                 full_meta["chunk_id"] = full_meta.get("chunk_id", res["ids"][i])
                 full_meta["record_id"] = full_meta.get("record_id", res["ids"][i])
                 
                 data.append({
                     "_source": {
                         "metadata": full_meta,
                         self._content_key: doc
                     }
                 })

        if fields:
            res_list = []
            for hit in data:
                metadata = hit["_source"].get("metadata", {})
                res_list.append({key: metadata[key] for key in metadata.keys() if key in fields})
            return res_list

        return {"data": data}

    def get_all_doc_ids(self, kb_id: str) -> List[str]:
        doc_ids = set()
        logger.info(f"Getting all doc ids for kb_id {kb_id}")
        names = self._get_collection_names(kb_id)
        logger.info(f"Getting all doc ids for kb_id {kb_id} from collections: {names}")
        for col_name in names.values():
            try:
                logger.info(f"Accessing collection {col_name} to get doc ids")
                col = self._client.get_collection(name=col_name)
                logger.info(f"Successfully accessed collection {col_name} for kb_id {kb_id} {col}")
                result = col.get(include=["metadatas"])
                logger.info(f"Retrieved {len(result.get('metadatas', []))} metadatas from collection {col_name} for kb_id {kb_id}")
                metadatas = result.get("metadatas", [])
                logger.info(f"Processing metadatas to extract doc ids for collection {col_name} and kb_id {kb_id}")
                
                if metadatas:
                    for meta in metadatas:
                        if meta and self._file_id_key in meta:
                            doc_ids.add(meta[self._file_id_key])
                        
            except (Exception, SystemExit) as e:
                logger.error(f"Error {e} accessing collection {col_name} for kb_id {kb_id}: {traceback.format_exc()}")
                pass
                
        return list(doc_ids)
