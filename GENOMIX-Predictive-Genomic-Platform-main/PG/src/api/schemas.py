from pydantic import BaseModel, Field
from typing import List, Optional, Dict

class GenomicVariant(BaseModel):
    coordinate: str = Field(..., example="chr11:5227002")
    reference: str = Field(..., example="A")
    alternate: str = Field(..., example="T")
    zygosity: str = Field(..., example="Heterozygous")
    rsid: Optional[str] = "rs334"
    consequence: str = Field(..., example="p.Glu6Val (Missense)")

class AnalysisResult(BaseModel):
    status: str = "success"
    classification: str = Field(..., example="Carrier (Sickle Cell Trait)")
    confidence: float = Field(..., ge=0.0, le=1.0)
    mutation_detected: bool
    genotype: str = Field(..., example="A/T")
    variants: List[GenomicVariant]
    clinical_notes: str
    recommendations: List[str]
    disclaimer: str = "FOR RESEARCH USE ONLY. NOT FOR CLINICAL DIAGNOSIS."

class AnalysisRequest(BaseModel):
    sequence: str
    filename: Optional[str] = "unknown.fasta"
    metadata: Optional[Dict] = {}
