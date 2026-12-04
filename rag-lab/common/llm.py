"""LLM + embedding helpers shared by all chapters."""
import os
from functools import lru_cache

from dotenv import load_dotenv

load_dotenv()


@lru_cache
def get_embedder():
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(os.getenv("EMBED_MODEL", "BAAI/bge-small-en-v1.5"))


def embed(texts):
    """Return L2-normalised embeddings (so dot product == cosine similarity)."""
    return get_embedder().encode(list(texts), normalize_embeddings=True)


@lru_cache
def _client():
    from openai import OpenAI

    return OpenAI(
        base_url=os.getenv("LLM_BASE_URL", "https://api.groq.com/openai/v1"),
        api_key=os.environ["LLM_API_KEY"],
    )


def chat(prompt, system="You are a helpful assistant.", temperature=0.0):
    resp = _client().chat.completions.create(
        model=os.getenv("LLM_MODEL", "llama-3.3-70b-versatile"),
        temperature=temperature,
        messages=[{"role": "system", "content": system}, {"role": "user", "content": prompt}],
    )
    return resp.choices[0].message.content
