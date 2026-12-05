import json, urllib.request, urllib.error
from .config import OLLAMA_ENABLED, OLLAMA_URL, OLLAMA_MODEL, OLLAMA_TIMEOUT

def generate_grounded_answer(query, results):
    if not results:
        return 'I could not find a matching passage in the indexed collection. Try another query or add a verified primary source.', 'abstention'
    if not OLLAMA_ENABLED:
        passages='\n\n'.join(f"[{r['id']}] {r['title']} ({r['jurisdiction']}): {r['excerpt']}" for r in results[:5])
        return 'No generative model is enabled. Review these retrieved passages directly:\n\n'+passages+'\n\nVerify each source and its current legal status.', 'retrieval_only'
    sources='\n\n'.join(f"[SOURCE id={r['id']} jurisdiction={r['jurisdiction']} title={r['title']} url={r['source_url']}]\n{r['excerpt']}" for r in results)
    prompt=f'''You are a cautious legal research assistant, not a lawyer. Answer using ONLY the source passages below. Do not invent laws, cases, dates, legal tests or citations. If evidence is insufficient, say so. Never transfer rules between jurisdictions. Cite every material proposition using the exact source ID in square brackets. Do not claim the corpus is exhaustive or current. Do not provide personalized legal advice.\n\nQUESTION: {query}\n\nSOURCES:\n{sources}\n\nGive a concise research summary, limitations, and source IDs used.'''
    payload=json.dumps({'model':OLLAMA_MODEL,'prompt':prompt,'stream':False}).encode()
    req=urllib.request.Request(OLLAMA_URL,data=payload,headers={'Content-Type':'application/json'},method='POST')
    try:
        with urllib.request.urlopen(req,timeout=OLLAMA_TIMEOUT) as response: data=json.loads(response.read().decode())
        answer=data.get('response','').strip()
        if not answer: raise ValueError('empty model response')
        return answer,'ollama:'+OLLAMA_MODEL
    except (urllib.error.URLError,TimeoutError,ValueError,json.JSONDecodeError):
        return 'The local model is unavailable. Retrieved passages are displayed; verify the primary sources directly.','retrieval_fallback'
