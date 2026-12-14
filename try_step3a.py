from assistant.index import Embedder

e = Embedder()   # downloads the model the first time (~130 MB)

texts = [
    "Phase-change memory wears out after many writes.",
    "HBM stacks DRAM dies to give very high bandwidth.",
    "The KV cache grows with the length of the conversation.",
    "I had rice for lunch today.",
]
vectors = e.chunks(texts)
print("Shape:", vectors.shape)

q = e.question("How fast can HBM move data?")
scores = vectors @ q[0]          # dot product with every text at once
for score, text in sorted(zip(scores, texts), reverse=True):
    print(f"{score:.3f}  {text}")