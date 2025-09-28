import hashlib
import math

def pseudo_embedding_from_bytes(b: bytes, dim: int = 128):
    """Genera un vector determinista desde los bytes (placeholder).
       ¡Reemplázalo por tu servicio/SDK de embeddings faciales!"""
    h = hashlib.sha256(b).digest()
    # Expandimos hash a dim floats:
    out = []
    seed = h
    while len(out) < dim:
        seed = hashlib.sha256(seed).digest()
        for byte in seed:
            out.append((byte / 255.0) * 2 - 1)  # [-1, 1]
            if len(out) == dim:
                break
    return out

def cosine_similarity(a, b):
    # a y b: listas de floats
    dot = sum(x*y for x, y in zip(a, b))
    na = math.sqrt(sum(x*x for x in a))
    nb = math.sqrt(sum(y*y for y in b))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)
