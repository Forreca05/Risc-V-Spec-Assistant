from sentence_transformers import SentenceTransformer

sentences = ["How do I swap the value of a CSR?", 
             "Como troco o valor de um CSR?",
             "csrrw atomically swaps values in the CSRs and integer registers", 
             "The fence instruction orders memory accesses"]

model = SentenceTransformer("BAAI/bge-m3")
vectors = model.encode(sentences, normalize_embeddings=True)
print(vectors.shape)
print(vectors[1] @ vectors[0])
print(vectors[1] @ vectors[2])
print(vectors[2] @ vectors[0])
print(vectors[3] @ vectors[0])


