from app.chunking import split_text
from app.ingest import ingest_text
from app.retrieval import search_documents

def test_chunking():
    text='privacy and data protection ' * 100
    chunks=split_text(text,250,30)
    assert chunks and chunks[0][:10]==text[:10]

def test_ingest_retrieve_and_jurisdiction(isolated_db):
    result=ingest_text(title='Test privacy law',jurisdiction='EU',jurisdiction_name='European Union',source_type='Regulation',issuer='Test authority',source_url='https://example.org/law',text='This legal document discusses privacy, personal data protection and lawful processing in a test context.')
    assert result['chunks']>=1
    assert len(search_documents('privacy personal data',['EU'],5))==1
    assert search_documents('privacy personal data',['US'],5)==[]

def test_bad_url_rejected(isolated_db):
    import pytest
    with pytest.raises(ValueError):
        ingest_text(title='Test title',jurisdiction='XX',jurisdiction_name='Test',source_type='Act',issuer='Issuer',source_url='javascript:alert(1)',text='This is a sufficiently long document text for the ingestion validation test.')

def test_stopword_query_empty(isolated_db):
    assert search_documents('the and is',[],5)==[]
