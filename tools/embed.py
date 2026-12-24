from fastembed import TextEmbedding

def load_model():
    return TextEmbedding("BAAI/bge-small-en-v1.5", cache_dir="index/model")
