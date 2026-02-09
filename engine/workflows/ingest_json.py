from engine.src.ingest_content import embed_and_upsert_chunks
from engine.src.utils.files import read_json

CHUNKS_JSON_FILE_PATH = (
    "/home/riwaj/Desktop/Work/FOA Project/data-pipeline/fixed-chunks.json"
)
INDEX_NAME = "fao-chatbot-3"


chunks = read_json(CHUNKS_JSON_FILE_PATH)

embed_and_upsert_chunks(chunks, INDEX_NAME, 50, clear_index=False)
