export interface PatientInfo {
  name: string;
  age: number;
  gender: string;
}

export interface MutationPosition {
  index: number;
  original: string;
  detected: string;
  status: string;
}

export interface EngineResults {
  normal_found: boolean;
  mutated_found: boolean;
  positions: MutationPosition[];
  classification: string;
  confidence: number;
}

export interface ModelPrediction {
  probabilities: Record<string, number>;
  top_class: string;
  confidence: number;
}

export interface GenomicSummary {
  bp_length: number;
  gc_content: number;
  target_gene: string;
  confidence: number;
}

export interface ClinicalReport {
  genomic_summary: GenomicSummary;
  mutation_analysis: Array<{
    position: string;
    normal: string;
    detected: string;
    status: string;
  }>;
  diagnosis_classification: {
    condition: string;
    risk_level: string;
    confidence: number;
  };
  clinical_interpretation: {
    mutation_explanation: string;
    biological_impact: string;
    hemoglobin_impact: string;
  };
  future_risk: Array<{
    factor: string;
    probability: number;
    notes: string;
  }>;
  lifestyle_diet: Array<{
    category: string;
    recommendation: string;
    reason: string;
  }>;
  clinical_recommendations: Array<{
    action: string;
    priority: string;
  }>;
  mandatory_disclaimer: string;
}

export interface AnalysisResponse {
  status: string;
  patient: PatientInfo;
  metrics: {
    length: number;
    gc_content: number;
  };
  analysis: EngineResults;
  model_prediction: ModelPrediction;
  report: ClinicalReport;
}
