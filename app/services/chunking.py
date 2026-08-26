import re
from dataclasses import dataclass
from typing import List, Optional
from app.core.config import get_settings
settings=get_settings()
STRUCTURE_PATTERN=re.compile(r"(?m)^((?:Section|Clause|Article)\s+\d+[A-Za-z0-9\.\(\)]*(?:\s+[^\n]+)?|\d{1,2}\.\s+[A-Z][A-Za-z ]{2,50})")
@dataclass
class Chunk:
    text:str; chunk_index:int; section_label:Optional[str]; page_number:Optional[int]
def _approx_token_count(text:str)->int: return int(len(text.split())/0.75)
def _fixed_size_split(text:str,page_number:Optional[int],start_index:int)->List[Chunk]:
    words=text.split(); wpc=int(settings.chunk_token_size*0.75); ow=int(settings.chunk_token_overlap*0.75)
    out=[]; i=0; idx=start_index
    while i < len(words):
        out.append(Chunk(' '.join(words[i:i+wpc]), idx, None, page_number)); idx+=1
        if i+wpc>=len(words): break
        i += wpc-ow
    return out
def structure_aware_chunk(pages:List[str])->List[Chunk]:
    all_chunks=[]; chunk_idx=0
    for page_number,page_text in enumerate(pages,start=1):
        if not page_text.strip(): continue
        matches=list(STRUCTURE_PATTERN.finditer(page_text))
        if not matches:
            sub=_fixed_size_split(page_text,page_number,chunk_idx); all_chunks.extend(sub); chunk_idx+=len(sub); continue
        for i,m in enumerate(matches):
            start=m.start(); end=matches[i+1].start() if i+1<len(matches) else len(page_text)
            section_text=page_text[start:end].strip(); label=m.group(1).strip()
            if _approx_token_count(section_text) <= settings.chunk_token_size:
                all_chunks.append(Chunk(section_text,chunk_idx,label,page_number)); chunk_idx+=1
            else:
                sub=_fixed_size_split(section_text,page_number,chunk_idx)
                for c in sub: c.section_label=label
                all_chunks.extend(sub); chunk_idx+=len(sub)
    return all_chunks
