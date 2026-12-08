import re
import datetime
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np

#chunking
chapter = re.compile(r'{ (\d+) }(.*?)(?={|\Z)', re.DOTALL)

class Chapter:
    def __init__(self, num, title, full_text):
        self.num = num
        self.title = title
        self.text = full_text
contents = [] # hold the content of all the chapter objects


chapters = {}
with open('./rag_initial/book_for_numbers.txt', encoding='utf-8') as f:
    content = f.read()
    chs = chapter.findall(content)
    for i, ch in chs:
        chapters[i] = ch
chapter_title = {}

for l, chapter in chapters.items():
    inital_text = chapter[:450]
    lines = inital_text.splitlines()[1:]
    type_1 = False
    type_2 = False
    temp = []
    for i, line in enumerate(lines):
        if ':' in line:
            type_2 = True
        if '.' in line or ',' in line:
            if not type_2:
                type_1 = True
            else:
                temp = lines[:i+1]
        else:
            continue
        if type_1:
            title_remove = lines[0].split()
            txt = chapter.lstrip()
            for words in title_remove:
                txt = txt.removeprefix(words)
                txt = txt.lstrip()
            curr_chap = Chapter(l,lines[0], txt)
            contents.append(curr_chap)
            break
        elif type_2 and len(temp) > 0:
            temp = temp[::-1]
            start = -1
            for i, tmp_line in enumerate(temp):
                if tmp_line[0].isupper():
                    start = i + 1
                    found = True
                    break
                else:
                    continue
            title = ' '.join(temp[start:][::-1])
            # print(f"{l} : {title}")
            title_remove = title.split()
            txt = chapter.lstrip()
            for word in title_remove:
                txt = txt.removeprefix(word)
                txt = txt.lstrip()

            curr_chap = Chapter(l, title, txt)
            contents.append(curr_chap)
            break
now = datetime.datetime.now().strftime("%Y-%m-%d_%H_%M_%S")

with open(f'{now}.txt','w', encoding='utf-8') as f:
    lines = [f"chapter_title : {ch.title}\n chapter_num : {ch.num}\n chapter_content : {ch.text}\n\n" for ch in contents]
    f.writelines(lines)
    
chunks = [] # a list storing all the chunks
class Chunk:
    def __init__(self, chunk_id, chunk_parent_para, chunk_text, ch_num, ch_title):
        self.chunk_id = chunk_id
        self.ch_num = ch_num
        self.ch_title = ch_title
        self.chunk_parent_para = chunk_parent_para
        self.chunk_text = chunk_text
parent_chunk_size = 4000
child_chunk_size = 1450
overlap_size = 200

for chapter in contents:
    chunk_chapter_name = chapter.title
    chunk_chapter_num = chapter.num
    chapter_text = chapter.text
    parent_chunks = [chapter_text[i: i + parent_chunk_size] for i in range(0,len(chapter_text),parent_chunk_size)]
    for p, parent_chunk in enumerate(parent_chunks):
        child_chunks = []
        for i in range(0, len(parent_chunk), child_chunk_size - overlap_size):
            actual_content = parent_chunk[i:i + child_chunk_size]
            child_chunks.append(actual_content)
        for c, child_chunk in enumerate(child_chunks):
            ch_id = f"{chunk_chapter_num:02}_{p:02}_{c:02}"
            chunk = Chunk(ch_id,parent_chunk, child_chunk, chunk_chapter_num, chunk_chapter_name)
            chunks.append(chunk)


#embedding
model = SentenceTransformer(
    "nomic-ai/nomic-embed-text-v1.5",
    trust_remote_code=True
)

raw_chunk_text = [ch.chunk_text for ch in chunks]

# Embed book passages
documents = ["search_document: " + chunk for chunk in raw_chunk_text]

doc_embeddings = model.encode(
    documents,
    normalize_embeddings=True,
    show_progress_bar=True
)


# Embed a question
query = "WHat you really mean by illusion of rereading and how to overcome it and what exactly is wrong like how reading is bad"

query_embedding = model.encode(
    ["search_query: " + query],
    normalize_embeddings=True
)

vectors = np.asarray(
    doc_embeddings,
    dtype="float32"
)


dimension = vectors.shape[1]
index = faiss.IndexFlatIP(dimension)
index.add(vectors)

query_vector = np.asarray(
    query_embedding,
    dtype="float32"
)
scores, indices = index.search(query_vector, k=6)

for idx, score in zip(indices[0], scores[0]):
    chunk = chunks[idx]
    print("Score:", score)
    print("Chapter:", chunk.ch_num)
    print("Title:", chunk.ch_title)
    print("Chunk ID:", chunk.chunk_id)
    print("Passage:", chunk.chunk_text)
    print("-" * 50)