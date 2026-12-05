def split_text(text: str, chunk_size: int = 1100, overlap: int = 160) -> list[str]:
    cleaned = ' '.join(text.split())
    if not cleaned:
        return []
    if chunk_size < 100 or overlap < 0 or overlap >= chunk_size:
        raise ValueError('chunk_size must be >= 100 and 0 <= overlap < chunk_size')
    chunks, start = [], 0
    while start < len(cleaned):
        end = min(len(cleaned), start + chunk_size)
        if end < len(cleaned):
            boundary = cleaned.rfind(' ', start + chunk_size // 2, end)
            if boundary > start:
                end = boundary
        piece = cleaned[start:end].strip()
        if piece:
            chunks.append(piece)
        if end >= len(cleaned):
            break
        start = max(start + 1, end - overlap)
    return chunks
