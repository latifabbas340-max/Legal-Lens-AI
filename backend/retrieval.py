import re
from collections import Counter
from .db import connect
STOPWORDS={'the','and','for','with','that','this','from','what','when','where','which','who','are','was','were','have','has','how','does','can','into','about','under','over','your','their','its','a','an','of','to','in','on','is','be','or','by'}
def tokenize(text):
    return [w for w in re.findall(r'[a-z0-9]+',text.lower()) if len(w)>1 and w not in STOPWORDS]
def search_documents(query,jurisdictions=None,limit=8):
    terms=Counter(tokenize(query))
    if not terms: return []
    jurisdictions=[j.upper() for j in (jurisdictions or [])]
    sql='SELECT d.*,c.text AS excerpt,c.chunk_index FROM documents d JOIN chunks c ON c.document_id=d.id'
    params=[]
    if jurisdictions:
        sql+=' WHERE d.jurisdiction IN ('+','.join('?' for _ in jurisdictions)+')'; params.extend(jurisdictions)
    with connect() as conn: rows=conn.execute(sql,params).fetchall()
    ranked=[]
    for row in rows:
        haystack=' '.join([row['title'],row['issuer'],row['source_type'],row['excerpt']])
        counts=Counter(tokenize(haystack)); overlap=sum(min(n,counts[t]) for t,n in terms.items())
        if not overlap: continue
        coverage=overlap/max(1,sum(terms.values()))
        bonus=.15 if set(tokenize(row['title'])) & set(terms) else 0
        item=dict(row); item['score']=round(min(1.0,coverage+bonus),3); ranked.append(item)
    ranked.sort(key=lambda x:(x['score'],x['title']),reverse=True)
    unique=[]; seen=set()
    for item in ranked:
        if item['id'] in seen: continue
        seen.add(item['id']); unique.append(item)
        if len(unique)>=limit: break
    return unique
