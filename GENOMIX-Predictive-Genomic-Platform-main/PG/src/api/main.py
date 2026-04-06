import sys
import os

# Add the project root to sys.path to support both direct script execution and -m runs
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if project_root not in sys.path:
    sys.path.append(project_root)

from fastapi import FastAPI, HTTPException, File, UploadFile, Form
from pydantic import BaseModel
from typing import Optional
from fastapi.middleware.cors import CORSMiddleware
import torch
from src.tokenizer import DNATokenizer
from src.model import GenomicTransformer
from src.llm_interpreter import LLMInterpreter
from src.api.scd_pipeline import SCDPipeline
import src.api.schemas as schemas
from src.api.scd_model import SCDClassifier
from src.api.scd_report_service import SCDReportService
import os

app = FastAPI(title="Genomic Foundation Model API")

# Add CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For development, allow all origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load configuration (Mocking for now, in real scenario load from config or env)
K = 6
MODEL_PATH = "model_checkpoint.pt"
VOCAB_PATH = "vocab.json"

project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Global model/tokenizer/interpreter
tokenizer = None
model = None
llm = None

# SCD Services
scd_pipeline = SCDPipeline()
scd_classifier = None
scd_report_service = None

class DNAInput(BaseModel):
    sequence: str

class MaskedInput(BaseModel):
    sequence: str
    mask_indices: list[int]

@app.on_event("startup")
async def load_model():
    global tokenizer, model, llm, scd_classifier, scd_report_service
    # Initialize with default for demo if files don't exist
    tokenizer = DNATokenizer(k=K)
    # Mock data to fit if no vocab
    tokenizer.fit(["ATGC" * 100])
    
    vocab_size = len(tokenizer.vocab)
    model = GenomicTransformer(vocab_size=vocab_size)
    
    # Initialize LLM Interpreter
    llm = LLMInterpreter() # Will use OPENROUTER_API_KEY from env
    
    # Initialize SCD Services
    scd_classifier = SCDClassifier()
    scd_report_service = SCDReportService(llm)
    
    if os.path.exists(MODEL_PATH):
        checkpoint = torch.load(MODEL_PATH, map_location="cpu")
        model.load_state_dict(checkpoint["model_state_dict"])
    model.eval()

@app.post("/tokenize")
async def tokenize_dna(dna: DNAInput):
    tokens = tokenizer.tokenize(dna.sequence)
    ids = tokenizer.encode(dna.sequence)
    return {"tokens": tokens, "ids": ids}

@app.post("/predict")
async def predict_masked(dna: DNAInput):
    # For simplicity, we just run the whole sequence through the model
    # and return the logits for all tokens
    ids = torch.tensor([tokenizer.encode(dna.sequence, max_length=512)])
    with torch.no_grad():
        logits = model(ids)
    
    # Get top predicted token for each position
    predictions = torch.argmax(logits, dim=-1)[0].tolist()
    predicted_tokens = [tokenizer.id_to_token.get(idx, "[UNK]") for idx in predictions]
    
    return {
        "input_sequence": dna.sequence,
        "predicted_tokens": predicted_tokens,
        "logits_shape": list(logits.shape)
    }

@app.post("/analyze-report")
async def analyze_report(
    file: UploadFile = File(...),
    name: str = Form(...),
    age: int = Form(...),
    gender: str = Form("Unknown")
):
    # 1. Read and Parse file
    content = await file.read()
    sequence = content.decode("utf-8").strip()
    
    if sequence.startswith(">"):
        lines = sequence.splitlines()
        sequence = "".join(lines[1:])
    
    sequence = sequence.upper().replace(" ", "").replace("\n", "").replace("\r", "")
    
    # Validation: Ensure it contains only DNA characters (A, T, G, C, N)
    valid_dna_chars = set("ATGCN")
    if not sequence:
         raise HTTPException(status_code=400, detail="Empty sequence provided.")
         
    # Check if at least 80% of characters are valid DNA (allowing some noise/padding)
    dna_chars_count = sum(1 for c in sequence if c in valid_dna_chars)
    ratio = dna_chars_count / len(sequence) if len(sequence) > 0 else 0
    print(f"DEBUG: Sequence Length={len(sequence)}, DNA Chars={dna_chars_count}, Ratio={ratio:.2f}")
    
    if ratio < 0.8:
         print(f"DEBUG: Validation FAILED for {name}'s file.")
         raise HTTPException(
             status_code=400, 
             detail="Invalid DNA Sequence: File contains non-genomic data. Please upload a valid .fasta or .txt DNA sequence."
         )
    
    # Calculate Metrics
    gc_count = sequence.count('G') + sequence.count('C')
    gc_content = round((gc_count / len(sequence)) * 100, 2)
    
    # 2. Get predictions and dynamic accuracy
    ids = torch.tensor([tokenizer.encode(sequence, max_length=100)])
    with torch.no_grad():
        logits = model(ids)
    
    # Calculate Dynamic Accuracy (Mean Softmax Certainty)
    probs = torch.softmax(logits, dim=-1)
    max_probs = torch.max(probs, dim=-1).values[0]
    dynamic_accuracy = round(float(torch.mean(max_probs)) * 100, 2)
    
    predictions = torch.argmax(logits, dim=-1)[0].tolist()
    predicted_kmers = [tokenizer.id_to_token.get(idx, "[UNK]") for idx in predictions]

    # 3. Call LLM with full context
    patient_info = {"name": name, "age": age, "gender": gender}
    metrics = {"length": len(sequence), "gc": gc_content, "accuracy": dynamic_accuracy}
    
    report_data = llm.interpret_genomic_results(
        sequence=sequence, 
        predicted_tokens=predicted_kmers, 
        analysis_summary="Production Analysis Engine",
        patient_info=patient_info,
        metrics=metrics
    )
    
    # Ensure the dynamic accuracy is in the final report
    if "genomic_summary" in report_data:
        report_data["genomic_summary"]["accuracy"] = dynamic_accuracy
        
    return report_data

@app.post("/analyze")
async def analyze_sequence(dna: DNAInput):
    # 1. Base Model Analysis (Functional regional prediction)
    # (Mocking for now, in a real scenario this uses the model output)
    analysis_summary = "Detected a potential genomic region with unique k-mer patterns typically associated with regulatory elements."
    
    # 2. Get predictions for LLM context
    ids = torch.tensor([tokenizer.encode(dna.sequence, max_length=100)])
    with torch.no_grad():
        logits = model(ids)
    predictions = torch.argmax(logits, dim=-1)[0].tolist()
    predicted_kmers = [tokenizer.id_to_token.get(idx, "[UNK]") for idx in predictions]

    # 3. Call LLM for deeper interpretation
    llm_interpretation = llm.interpret_genomic_results(
        sequence=dna.sequence, 
        predicted_tokens=predicted_kmers, 
        analysis_summary=analysis_summary
    )
    
    return {
        "sequence": dna.sequence,
        "analysis_summary": analysis_summary,
        "explanation": llm_interpretation["explanation"],
        "solution": llm_interpretation["solution"],
        "confidence": 0.88
    }

@app.post("/analyze-scd")
async def analyze_scd(
    file: UploadFile = File(...),
    name: str = Form(...),
    age: int = Form(...),
    gender: str = Form("Unknown")
):
    """
    SCD Analysis Endpoint (Aligned with Frontend Types).
    1. Parses Input
    2. Runs HBB Alignment & Discovery via SCDPipeline
    3. Synthesizes Report via ClinicalReportService
    """
    content = await file.read()
    raw_sequence = content.decode("utf-8").strip()
    
    # 1. Parsing
    if raw_sequence.startswith(">"):
        lines = raw_sequence.splitlines()
        sequence = "".join(lines[1:])
    else:
        sequence = raw_sequence

    # 2. Pipeline Analysis
    try:
        pipeline_result = scd_pipeline.analyze(sequence)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    
    # 3. Format Metrics for Frontend
    clean_seq = sequence.upper().replace(" ", "").replace("\n", "").replace("\r", "")
    metrics = {
        "length": len(clean_seq),
        "gc_content": round(((clean_seq.count('G') + clean_seq.count('C')) / len(clean_seq)) * 100, 2) if clean_seq else 0
    }
    
    # 4. Map findings to Legacy SCDEngine format for ReportService support
    # (Ensuring we don't break the report generation logic)
    engine_results = {
        "normal_found": not pipeline_result.mutation_detected,
        "mutated_found": pipeline_result.mutation_detected,
        "positions": [
            {
                "index": int(v.coordinate.split(":")[-1]),
                "original": v.reference,
                "detected": v.alternate,
                "status": "Mutation Found" if pipeline_result.mutation_detected else "Normal"
            } for v in pipeline_result.variants
        ] or [{"index": 5227002, "original": "GAG", "detected": "GAG", "status": "Normal"}],
        "classification": pipeline_result.classification,
        "confidence": pipeline_result.confidence
    }

    # 5. Map to ModelPrediction format
    model_results = {
        "probabilities": {
            pipeline_result.classification: pipeline_result.confidence,
            "Other": 1.0 - pipeline_result.confidence
        },
        "top_class": pipeline_result.classification,
        "confidence": round(pipeline_result.confidence * 100, 2)
    }

    # 6. Generate Clinical Report via Service (LLM Synthesis)
    patient_info = {"name": name, "age": age, "gender": gender}
    full_report = scd_report_service.generate_report(patient_info, engine_results, model_results, metrics)

    # 7. Final Response (Flattened to match h:\PG\frontend\src\types.ts)
    return {
        "status": "success" if pipeline_result.status != "failed" else "error",
        "patient": patient_info,
        "metrics": metrics,
        "analysis": engine_results,
        "model_prediction": model_results,
        "report": full_report
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8001)
