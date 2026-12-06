
# small_colon =  re.compile(r'(^[a-z])(*.):\n')
# capital_colon = re.compile(r'(^[A-Z])(*.):\n')
# small_plain = re.compile(r'(^[a-z])(*.)\n')
# capital_plain = re.compile(r'(^[A-Z])(*.)\n')
# small_dead = re.compile(r'(^[a-z])(*.)(,|.)')
# capital_dead = re.compile(r'(^[A-Z])(*.)(,|.)')

import re
import datetime
chapter = re.compile(r'{ (\d+) }(.*?)(?={|\Z)', re.DOTALL)

class Chapter:
    def __init__(self, num, title, full_text):
        self.num = num
        self.title = title
        self.text = full_text
contents = [] # hold the content of all the chapter objects


chapters = {}
with open('./rag_initial/book_for_numbers.txt', 'r') as f:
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

with open(f'{now}.txt', 'w') as f:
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
parent_chunk_size = 2000
child_chunk_size = 450

for chapter in contents:
    chunk_chapter_name = chapter.title
    chunk_chapter_num = chapter.num
    chapter_text = chapter.text
    parent_chunks = [chapter_text[i: i + parent_chunk_size] for i in range(0,len(chapter_text),parent_chunk_size)]
    for p, parent_chunk in enumerate(parent_chunks):
        child_chunks = [parent_chunk[i:i + child_chunk_size] for i in range(0, len(parent_chunk), child_chunk_size)]
        for c, child_chunk in enumerate(child_chunks):
            ch_id = f"{chunk_chapter_num:02}_{p:02}_{c:02}"
            chunk = Chunk(ch_id,parent_chunk, child_chunk, chunk_chapter_num, chunk_chapter_name)
            chunks.append(chunk)

for ch in chunks:
    print(vars(ch))