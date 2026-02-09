import hashlib
import os
from typing import Any, Dict, List

from pinecone import Pinecone

from engine.src.utils.embedder import generate_embeddings

# -----------------------------
# CONFIG
# -----------------------------
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
BATCH_SIZE = 300


def embed_and_upsert_chunks(
    chunks: List[Dict[str, Any]],
    index_name: str,
    batch_size: int = BATCH_SIZE,
    clear_index: bool = False,
):
    """
    Embed a list of chunks and upsert them into Pinecone.

    Each chunk should be a dict with at least:
        - heading: str
        - content: str
        - path: str

    Args:
        chunks: List of chunk dictionaries.
        index_name: Pinecone index name.
        batch_size: Number of vectors to upsert per batch.
        clear_index: If True, deletes all existing vectors in the index first.
    """

    # Initialize Pinecone
    pinecone = Pinecone(api_key=PINECONE_API_KEY)
    index = pinecone.Index(index_name)

    # if clear_index:
    #     print("🗑️ Clearing existing Pinecone index...")
    #     index.delete(delete_all=True)
    #     print("✅ Cleared.")

    print(f"📚 Preparing {len(chunks)} vectors...")

    vectors = []

    # Prepare vector payloads
    for chunk in chunks:
        chunk_id = chunk.get("id") or hashlib.sha256(str(chunk).encode()).hexdigest()

        vectors.append(
            {
                "id": chunk_id,
                "values": None,  # will be filled after embedding
                "metadata": {"id": chunk_id, "is_new": True, **chunk},
                "full_content": str(chunk),
            }
        )

    # Embed and upsert in batches
    for i in range(0, len(vectors), batch_size):
        batch = vectors[i : i + batch_size]
        texts = [v["full_content"] for v in batch]

        embeddings = generate_embeddings(texts)

        for v, emb in zip(batch, embeddings):
            v["values"] = emb
            del v["full_content"]  # remove raw text from payload

        index.upsert(vectors=batch)
        print(f"📤 Upserted batch {i // batch_size + 1} ({len(batch)} vectors)")

    print("🎉 Done! All chunks embedded and upserted into Pinecone.")
