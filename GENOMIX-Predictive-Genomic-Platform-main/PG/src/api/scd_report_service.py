import os
from typing import Dict, List, Any
from src.llm_interpreter import LLMInterpreter

class SCDReportService:
    """
    Service to generate structured clinical reports for Sickle Cell Disease.
    Integrates results from SCDEngine and SCDClassifier with LLM synthesis.
    """
    def __init__(self, interpreter: LLMInterpreter):
        self.interpreter = interpreter

    def generate_report(self, 
        patient_info: Dict, 
        engine_results: Dict, 
        model_results: Dict, 
        metrics: Dict
    ) -> Dict[str, Any]:
        """
        Synthesizes all analysis results into a professional clinical report.
        """
        
        # Construct a specialized prompt for SCD
        prompt = f"""
        You are an elite Clinical Genomicist specializing in Hematology and Sickle Cell Disease (SCD).
        Generate a highly structured, biotech-grade clinical report for the following patient and genomic findings.
        
        ### PATIENT CONTEXT
        Name: {patient_info.get('name')}
        Age: {patient_info.get('age')}
        Gender: {patient_info.get('gender')}
        
        ### GENOMIC METRICS
        Sequence Length: {metrics.get('length')} bp
        GC Content: {metrics.get('gc_content')}%
        Analysis Confidence: {model_results.get('confidence')}%
        Target Gene: HBB (Beta-Globin)
        
        ### MUTATION DETECTION (Hard Evidence)
        Detected Mutations: {engine_results.get('positions')}
        Engine Classification: {engine_results.get('classification')}
        
        ### AI MODEL PREDICTIONS (Probabilistic)
        Classification: {model_results.get('top_class')}
        Confidence: {model_results.get('confidence')}%
        Probability Distribution: {model_results.get('probabilities')}
        
        ### REPORT STRUCTURE REQUIREMENTS
        YOU MUST PROVIDE A JSON OBJECT WITH THESE EXACT SECTIONS:
        
        1. "genomic_summary": {{ "bp_length": int, "gc_content": float, "target_gene": "HBB", "confidence": float }}
        2. "mutation_analysis": [ {{ "position": "Codon 6", "normal": "GAG", "detected": string, "status": string }} ]
        3. "diagnosis_classification": {{ "condition": string, "risk_level": "Low/Moderate/High", "confidence": float }}
        4. "clinical_interpretation": {{ "mutation_explanation": string, "biological_impact": string, "hemoglobin_impact": string }}
        5. "future_risk": [ {{ "factor": string, "probability": float, "notes": string }} ]
        6. "lifestyle_diet": [ {{ "category": string, "recommendation": string, "reason": string }} ]
        7. "clinical_recommendations": [ {{ "action": string, "priority": "High/Medium/Low" }} ]
        8. "mandatory_disclaimer": "This report is AI-generated and is not a medical diagnosis. Clinical confirmation is required."

        RULES:
        - Use probabilistic language (e.g., "suggests", "indicates a risk of").
        - NEVER give a definitive diagnosis.
        - The interpretation should explain that GAG encodes Glutamic Acid and GTG encodes Valine, causing hemoglobin S formation.
        - For lifestyle, focus on hydration, iron balance, and avoiding triggers like high altitude.
        """
        
        if not self.interpreter.client:
            # Fallback mock report if no LLM key
            return self._mock_report(patient_info, engine_results, model_results, metrics)

        try:
            response = self.interpreter.client.chat.completions.create(
                model=self.interpreter.model_name,
                messages=[
                    {"role": "system", "content": "You are a Clinical Genomic Reporting Engine for SCD. Output only valid JSON matching the requested schema."},
                    {"role": "user", "content": prompt}
                ],
                response_format={ "type": "json_object" }
            )
            import json
            import re
            content = response.choices[0].message.content
            json_match = re.search(r'\{.*\}', content, re.DOTALL)
            report_data = json.loads(json_match.group() if json_match else content)
            
            # --- SCHEMA VALIDATION (Senior Best Practice) ---
            # Ensure clinical_interpretation and other mandatory keys exist to prevent frontend crash
            required_keys = ["genomic_summary", "mutation_analysis", "diagnosis_classification", "clinical_interpretation", "future_risk", "lifestyle_diet", "clinical_recommendations", "mandatory_disclaimer"]
            default_report = self._mock_report(patient_info, engine_results, model_results, metrics)
            
            for key in required_keys:
                if key not in report_data:
                    report_data[key] = default_report[key]
            
            # Sub-key validation for clinical_interpretation
            if "biological_impact" not in report_data.get("clinical_interpretation", {}):
                report_data.setdefault("clinical_interpretation", {})["biological_impact"] = default_report["clinical_interpretation"]["biological_impact"]
            if "hemoglobin_impact" not in report_data.get("clinical_interpretation", {}):
                report_data.setdefault("clinical_interpretation", {})["hemoglobin_impact"] = default_report["clinical_interpretation"]["hemoglobin_impact"]
            
            return report_data
        except Exception as e:
            print(f"LLM Error (SCD Report): {e}")
            return self._mock_report(patient_info, engine_results, model_results, metrics)

    def _mock_report(self, patient_info, engine_results, model_results, metrics) -> Dict:
        """Fallback mock report in case of LLM failure."""
        condition = model_results.get('top_class', 'Unknown')
        risk = "High" if "SCD" in condition else "Moderate" if "Carrier" in condition else "Low"
        
        return {
            "genomic_summary": {
                "bp_length": metrics.get('length'),
                "gc_content": metrics.get('gc_content'),
                "target_gene": "HBB",
                "confidence": model_results.get('confidence')
            },
            "mutation_analysis": [
                {
                    "position": "Codon 6",
                    "normal": "GAG",
                    "detected": engine_results.get('positions')[0]['detected'] if engine_results.get('positions') else "GAG",
                    "status": engine_results.get('positions')[0]['status'] if engine_results.get('positions') else "Normal"
                }
            ],
            "diagnosis_classification": {
                "condition": condition,
                "risk_level": risk,
                "confidence": model_results.get('confidence')
            },
            "clinical_interpretation": {
                "mutation_explanation": "A point mutation at Codon 6 of the HBB gene.",
                "biological_impact": "Substitution of Glutamic Acid with Valine.",
                "hemoglobin_impact": "Causes polymerization of deoxygenated hemoglobin."
            },
            "future_risk": [
                {"factor": "Vaso-occlusive crises", "probability": 85.0 if risk == "High" else 5.0, "notes": "Monitor hydration."}
            ],
            "lifestyle_diet": [
                {"category": "Hydration", "recommendation": "High water intake", "reason": "Prevent sickling"}
            ],
            "clinical_recommendations": [
                {"action": "Hemoglobin electrophoresis", "priority": "High"}
            ],
            "mandatory_disclaimer": "This report is AI-generated and is not a medical diagnosis. Clinical confirmation is required."
        }
