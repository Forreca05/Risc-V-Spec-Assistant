from sentence_transformers import SentenceTransformer
import numpy as np
import json

sections = []
with open("data/sections.jsonl", encoding="utf-8") as f:
    for line in f:
        sections.append(json.loads(line))

vectors = np.load("data/vectors.npy")

if (vectors.shape[0] != len(sections)):
    raise ValueError("Wrong shape")

model = SentenceTransformer("BAAI/bge-m3")

def search(question, k):
    question_vector = model.encode(question, normalize_embeddings=True)

    scores = vectors @ question_vector

    ranking = np.argsort(scores)[::-1]
    top_positions = ranking[:k]

    results = []
    for position in top_positions:
        section = sections[position]
        results.append({"score": scores[position], "section": section})
    return results

if __name__ == "__main__":
    while True:
        question = input("Pergunta: ")
        results = search(question, 5)
        for result in results:
            section = result["section"]
            print(f"{result['score']:.3f}", " > ".join(section["path"]))
            print("     ", section["file"], section["line"])
