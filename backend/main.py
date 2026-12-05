import json, hashlib
from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from .config import APP_NAME, ALLOWED_ORIGINS, NOTICE
from .db import initialize, connect, document_count
from .models import SearchRequest, SearchResponse, SourceResult
from .retrieval import search_documents
from .llm import generate_grounded_answer

@asynccontextmanager
async def lifespan(app):
    startup()
    yield

app=FastAPI(title=APP_NAME,description='Global jurisdiction-aware legal research with source-grounded retrieval.',version='0.2.0',lifespan=lifespan)
app.add_middleware(CORSMiddleware,allow_origins=ALLOWED_ORIGINS,allow_credentials=False,allow_methods=['GET','POST'],allow_headers=['Content-Type'])
DATA=Path(__file__).parent/'data'
DEMO=json.loads((DATA/'demo_sources.json').read_text(encoding='utf-8'))
REGISTRY=json.loads((DATA/'source_registry.json').read_text(encoding='utf-8'))

def startup():
    initialize()
    from .chunking import split_text
    with connect() as conn:
        for item in DEMO:
            if conn.execute('SELECT 1 FROM documents WHERE id=?',(item['id'],)).fetchone(): continue
            digest=hashlib.sha256(item['text'].encode()).hexdigest()
            conn.execute('''INSERT INTO documents (id,title,jurisdiction,jurisdiction_name,source_type,issuer,source_url,language,publication_date,effective_from,effective_to,status,provenance_hash) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)''',
              (item['id'],item['title'],item['jurisdiction'],item['jurisdiction_name'],item['source_type'],item['issuer'],item['source_url'],item.get('language','en'),item.get('publication_date'),item.get('effective_from'),item.get('effective_to'),item.get('status','illustrative_demo'),digest))
            conn.executemany('INSERT INTO chunks(document_id,chunk_index,text) VALUES(?,?,?)',[(item['id'],i,c) for i,c in enumerate(split_text(item['text']))])

@app.get('/api/health')
def health(): return {'status':'ok','service':APP_NAME,'version':app.version}
@app.get('/api/jurisdictions')
def jurisdictions():
    items={(x['code'],x['name'],x['region']) for x in REGISTRY}
    with connect() as conn:
        for row in conn.execute('SELECT DISTINCT jurisdiction,jurisdiction_name FROM documents'):
            items.add((row['jurisdiction'],row['jurisdiction_name'],'Other'))
    return [{'code':c,'name':n,'region':r} for c,n,r in sorted(items,key=lambda x:x[1])]
@app.get('/api/sources')
def sources(): return REGISTRY
@app.get('/api/documents')
def documents(jurisdiction:str|None=None):
    sql='SELECT id,title,jurisdiction,jurisdiction_name,source_type,issuer,source_url,language,publication_date,effective_from,effective_to,status FROM documents'; params=[]
    if jurisdiction: sql+=' WHERE jurisdiction=?'; params.append(jurisdiction.upper())
    sql+=' ORDER BY jurisdiction,title'
    with connect() as conn: rows=conn.execute(sql,params).fetchall()
    return {'total':len(rows),'documents':[dict(r) for r in rows]}
@app.get('/api/stats')
def stats():
    with connect() as conn:
        count=conn.execute('SELECT COUNT(DISTINCT jurisdiction) FROM documents').fetchone()[0]
        pending=conn.execute("SELECT COUNT(*) FROM documents WHERE status='pending_review'").fetchone()[0]
    return {'documents':document_count(),'jurisdictions_with_indexed_documents':count,'pending_review':pending,'official_source_registry_jurisdictions':len(REGISTRY)}
@app.post('/api/search',response_model=SearchResponse)
def search(request:SearchRequest):
    matches=search_documents(request.query,request.jurisdictions,request.limit)
    results=[SourceResult(id=x['id'],title=x['title'],jurisdiction=x['jurisdiction'],jurisdiction_name=x['jurisdiction_name'],source_type=x['source_type'],issuer=x['issuer'],source_url=x['source_url'],language=x['language'],publication_date=x['publication_date'],effective_from=x['effective_from'],effective_to=x['effective_to'],status=x['status'],excerpt=x['excerpt'],score=x['score'],provenance_hash=x['provenance_hash']) for x in matches]
    if request.generate_answer: answer,mode=generate_grounded_answer(request.query,matches)
    else: answer,mode='Search results are ready. Open each primary source and verify the relevant current text. Enable local Ollama for a generated summary.','retrieval'
    return SearchResponse(query=request.query,total=len(results),results=results,answer=answer,answer_mode=mode,notice=NOTICE)
                      
