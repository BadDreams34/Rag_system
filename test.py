chunks = []
child_chunk_size = 7
parent_chunks = ['hi hello how are you', 'i m fine and what about you']
for p, parent_chunk in enumerate(parent_chunks):
    child_chunks = []
    overlap = None
    for i in range(0, len(parent_chunk), child_chunk_size):
        actual_content = parent_chunk[i:i + child_chunk_size]
        overlap_len = len(actual_content) / 5
        if overlap is not None:
            actual_content = overlap + actual_content
        child_chunks.append(actual_content)
        overlap = actual_content[-1 * int(overlap_len):]

    for c, child_chunk in enumerate(child_chunks):
        chunks.append(child_chunk)
print(chunks)
