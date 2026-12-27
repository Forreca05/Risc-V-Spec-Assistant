from sentence_transformers import SentenceTransformer
import numpy as np
import json

sections = []
with open("data/sections.jsonl", encoding="utf-8") as f:
    for line in f:
        sections.append(json.loads(line))

def build_text(section):
    path = " > ".join(section["path"])
    return path + "\n" + section["text"]

texts = [build_text(n) for n in sections]

model = SentenceTransformer("BAAI/bge-m3")
model.max_seq_length = 1024
vectors = model.encode(texts, normalize_embeddings=True, batch_size=1, show_progress_bar=True)
print(vectors.shape)

np.save("data/vectors.npy", vectors)