import os
from openai import OpenAI
from dotenv import load_dotenv
from typing import List, Dict, Any
import json
import re

load_dotenv()

class LLMInterpreter:
    def __init__(self, api_key: str = None, base_url: str = "https://openrouter.ai/api/v1", model_name: str = None):
        self.api_key = api_key or os.getenv("OPENROUTER_API_KEY")
        self.model_name = model_name or os.getenv("MODEL_NAME") or "google/gemini-2.0-flash"
        self.base_url = base_url
        
        if self.api_key:
            self.client = OpenAI(
                base_url=self.base_url,
                api_key=self.api_key,
                default_headers={
                    "HTTP-Referer": "https://github.com/antigravity-ai/genomic-llm", # Required by OpenRouter
                    "X-Title": "Genomic Foundation Model Dashboard",
                }
            )
        else:
            self.client = None

    def interpret_genomic_results(self, sequence: str, predicted_tokens: List[str], analysis_summary: str, patient_info: Dict = None, metrics: Dict = None) -> Dict[str, Any]:
        if not self.client:
            return {"error": "API Key missing"}

        p_ctx = f"Patient: {patient_info.get('name', 'N/A')}, Age: {patient_info.get('age', 'N/A')}, Gender: {patient_info.get('gender', 'N/A')}\n"
        m_ctx = f"Metrics: Length={metrics.get('length')}bp, GC={metrics.get('gc')}%\n"

        prompt = f"""
        You are an elite AI Genomic Scientist. Analyze this case and generate a structured, professional production-grade clinical report.
        
        {p_ctx}{m_ctx}
        DNA Fragment: {sequence[:300]}...
        Model Tokens: {', '.join(predicted_tokens[:30])}...
        
        YOU MUST RESPOND ONLY WITH A VALID JSON OBJECT WITH THESE EXACT KEYS:
        1. "genomic_summary": {{ "bp_length": val, "gc_content": val, "confidence": val, "region_type": "string", "model_type": "Transformer" }}
        2. "detected_patterns": [ {{ "region": "string", "pattern": "string", "interpretation": "string", "confidence": val }} ]
        3. "disease_associations": [ {{ "pattern": "string", "condition": "string", "risk_level": "Low/Moderate/High", "evidence": "string" }} ]
        4. "risk_predictions": [ {{ "category": "Cancer/Metabolic/Neurological/Skin", "probability": val, "note": "string" }} ]
        5. "lifestyle_diet": [ {{ "category": "Diet/Avoid/Supplements/Lifestyle", "recommendation": "string", "reason": "string" }} ]
        6. "clinical_recommendations": [ {{ "action": "string", "priority": "High/Medium/Low" }} ]
        7. "ai_clinical_insights": "Detailed text explanation of biological significance"
        8. "mandatory_disclaimer": "MANDATORY MEDICAL DISCLAIMER"
        
        IMPORTANT: ALWAYS use probabilistic language. DO NOT diagnose.
        """

        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": "You are a professional Genomic Reporting Engine. Output only JSON."},
                    {"role": "user", "content": prompt}
                ],
                response_format={ "type": "json_object" } if "gpt-4" in self.model_name or "gemini" in self.model_name else None
            )
            content = response.choices[0].message.content
            
            # Extract and parse JSON
            json_match = re.search(r'\{.*\}', content, re.DOTALL)
            return json.loads(json_match.group() if json_match else content)
        except Exception as e:
            return {"error": str(e), "overall_summary": "Processing failed."}
        except Exception as e:
            return {
                "explanation": f"Error calling OpenRouter API: {str(e)}",
                "solution": "Check your API key and connection."
            }

if __name__ == "__main__":
    # Test with dummy data
    interpreter = LLMInterpreter()
    res = interpreter.interpret_genomic_results(
        "ATGCATGCATGC", 
        ["ATGCAT", "TGCATG"], 
        "Detected potential promoter region."
    )
    print(res)
