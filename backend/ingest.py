import argparse, hashlib, uuid
from pathlib import Path
from urllib.parse import urlparse
from .chunking import split_text
from .db import connect, initialize

def extract_text(path: Path) -> str:
    if path.suffix.lower() in {'.txt', '.md'}:
        return path.read_text(encoding='utf-8')
    if path.suffix.lower() == '.pdf':
        try:
            import fitz
        except ImportError as exc:
            raise RuntimeError('Install PyMuPDF: pip install PyMuPDF') from exc
        with fitz.open(path) as pdf:
            return '\n'.join(page.get_text() for page in pdf)
    raise ValueError('Supported files: .txt, .md, .pdf')

def ingest_text(*, title, jurisdiction, jurisdiction_name, source_type, issuer, source_url,
                text, language='en', publication_date=None, effective_from=None,
                effective_to=None, status='pending_review'):
    parsed = urlparse(source_url)
    if parsed.scheme not in {'http', 'https'} or not parsed.netloc:
        raise ValueError('source_url must be a valid http(s) URL')
    normalized = ' '.join(text.split())
    if len(normalized) < 30:
        raise ValueError('Document text must contain at least 30 characters')
    doc_id = 'll-' + uuid.uuid4().hex[:12]
    digest = hashlib.sha256(normalized.encode('utf-8')).hexdigest()
    chunks = split_text(normalized)
    initialize()
    with connect() as conn:
        conn.execute('''INSERT INTO documents
        (id,title,jurisdiction,jurisdiction_name,source_type,issuer,source_url,language,
         publication_date,effective_from,effective_to,status,provenance_hash)
         VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)''',
         (doc_id,title,jurisdiction.upper(),jurisdiction_name,source_type,issuer,source_url,
          language,publication_date,effective_from,effective_to,status,digest))
        conn.executemany('INSERT INTO chunks(document_id,chunk_index,text) VALUES(?,?,?)',
                         [(doc_id,i,c) for i,c in enumerate(chunks)])
    return {'id':doc_id,'provenance_hash':digest,'chunks':len(chunks)}

def main():
    p=argparse.ArgumentParser(description='Ingest an authorized legal document')
    for arg in ['file','jurisdiction','jurisdiction-name','title','issuer','source-url']:
        p.add_argument('--'+arg, required=True)
    p.add_argument('--source-type',default='Legal document'); p.add_argument('--language',default='en')
    p.add_argument('--publication-date'); p.add_argument('--effective-from'); p.add_argument('--effective-to')
    p.add_argument('--status',default='pending_review')
    a=p.parse_args(); result=ingest_text(title=a.title,jurisdiction=a.jurisdiction,
      jurisdiction_name=a.jurisdiction_name,source_type=a.source_type,issuer=a.issuer,
      source_url=a.source_url,text=extract_text(Path(a.file)),language=a.language,
      publication_date=a.publication_date,effective_from=a.effective_from,
      effective_to=a.effective_to,status=a.status)
    print(result)

if __name__ == '__main__': main()
