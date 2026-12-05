from pydantic import BaseModel, Field, field_validator
from typing import List, Optional
class SearchRequest(BaseModel):
    query: str = Field(min_length=2,max_length=500)
    jurisdictions: List[str] = Field(default_factory=list,max_length=30)
    limit: int = Field(default=8,ge=1,le=20)
    generate_answer: bool = False
    @field_validator('jurisdictions')
    @classmethod
    def normalize(cls,values): return [v.strip().upper() for v in values if v.strip()]
class SourceResult(BaseModel):
    id:str; title:str; jurisdiction:str; jurisdiction_name:str; source_type:str
    issuer:str; source_url:str; language:str; publication_date:Optional[str]=None
    effective_from:Optional[str]=None; effective_to:Optional[str]=None; status:str
    excerpt:str; score:float; provenance_hash:str
class SearchResponse(BaseModel):
    query:str; total:int; results:List[SourceResult]; answer:str; answer_mode:str; notice:str
