from pinecone import Pinecone

# ---- config ----
API_KEY = "pcsk_6UtPj_6HeieF51JBLsp3BFJinhEaMdHGsvQhzCJt73KzfP3jCkayNGwc8BsyDXappgZYq"
INDEX_NAME = "fao-chatbot-3"
TOP_K = 10_000
BATCH_SIZE = 1000
# ----------------

pc = Pinecone(api_key=API_KEY)
index = pc.Index(INDEX_NAME)

# get index dimension once
dimension = index.describe_index_stats()["dimension"]

response = index.query(
    vector=[0.0] * dimension,  # dummy vector
    top_k=TOP_K,
    include_metadata=False,
    filter={"content": {"$exists": True}},
)

matches = response.get("matches", [])
delete_ids = [m["id"] for m in matches]

print(f"Vectors with 'content' in metadata: {len(delete_ids)}")

# ---- delete in batches ----
for i in range(0, len(delete_ids), BATCH_SIZE):
    batch = delete_ids[i : i + BATCH_SIZE]
    index.delete(ids=batch)
    print(f"Deleted {len(batch)} vectors")
