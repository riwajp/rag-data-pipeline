import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

EMBED_MODEL = "text-embedding-3-small"


def generate_embeddings(texts):
    """
    Accepts: list of strings
    Returns: list of embedding vectors
    """

    if not isinstance(texts, list):
        raise ValueError("generate_embeddings() expects a list of strings")

    # Remove empty/None items
    clean_texts = [t for t in texts if t and t.strip()]

    if not clean_texts:
        return []

    response = client.embeddings.create(model=EMBED_MODEL, input=clean_texts)

    # Extract vectors
    embeddings = [d.embedding for d in response.data]

    return embeddings
