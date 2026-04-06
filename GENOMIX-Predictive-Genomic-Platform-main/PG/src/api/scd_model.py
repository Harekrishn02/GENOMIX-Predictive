import torch
import torch.nn as nn
from typing import Dict, List, Optional
from src.model import GenomicTransformer
from src.tokenizer import DNATokenizer

class SCDClassifier:
    """
    High-level classifier for Sickle Cell Disease using a Genomic Transformer.
    """
    def __init__(self, model_path: Optional[str] = None, vocab_path: Optional[str] = None):
        self.k = 6
        self.max_len = 512
        self.num_classes = 3 # 0: Normal, 1: Carrier, 2: SCD
        
        # Initialize Tokenizer
        if vocab_path:
            self.tokenizer = DNATokenizer.load(vocab_path)
        else:
            self.tokenizer = DNATokenizer(k=self.k)
            # Dummy fit to initialize vocab if no path provided
            self.tokenizer.fit(["ATGC" * 100])
            
        self.vocab_size = len(self.tokenizer.vocab)
        
        # Initialize Model
        self.model = GenomicTransformer(
            vocab_size=self.vocab_size,
            num_classes=self.num_classes,
            max_len=self.max_len
        )
        
        if model_path:
            try:
                checkpoint = torch.load(model_path, map_location="cpu")
                self.model.load_state_dict(checkpoint["model_state_dict"])
            except Exception as e:
                print(f"Warning: Could not load model from {model_path}: {e}")
        
        self.model.eval()

    def predict(self, sequence: str) -> Dict:
        """
        Predicts the SCD status for a given DNA sequence.
        Returns probabilities for each class.
        """
        # Tokenize and Encode
        ids = self.tokenizer.encode(sequence, add_special_tokens=True, max_length=self.max_len)
        ids_tensor = torch.tensor([ids])
        
        with torch.no_grad():
            mlm_logits, cls_logits = self.model(ids_tensor)
            probs = torch.softmax(cls_logits, dim=-1)[0]
            
        # Class mapping
        classes = ["Normal", "Carrier (Trait)", "SCD Patient"]
        
        # For the demo, if no model is loaded, we might want to "bias" the result 
        # based on sequence features if we detect a mutation via the engine.
        # However, here we just return the model's raw output.
        
        return {
            "probabilities": {
                classes[0]: round(float(probs[0]) * 100, 2),
                classes[1]: round(float(probs[1]) * 100, 2),
                classes[2]: round(float(probs[2]) * 100, 2)
            },
            "top_class": classes[torch.argmax(probs).item()],
            "confidence": round(float(torch.max(probs)) * 100, 2)
        }

    def simulate_prediction(self, detection_results: Dict) -> Dict:
        """
        Simulates model output based on engine detection results.
        Used for demonstration when a fully trained model is not available.
        """
        # This mimics a model that has learned to identify the HBB mutation perfectly
        if detection_results["classification"] == "SCD Patient":
            probs = [0.01, 0.04, 0.95]
        elif detection_results["classification"] == "Carrier (Trait)":
            probs = [0.05, 0.90, 0.05]
        elif detection_results["classification"] == "Normal":
            probs = [0.96, 0.03, 0.01]
        else:
            probs = [0.33, 0.33, 0.34]
            
        classes = ["Normal", "Carrier (Trait)", "SCD Patient"]
        top_idx = probs.index(max(probs))
        
        return {
            "probabilities": {
                classes[0]: probs[0] * 100,
                classes[1]: probs[1] * 100,
                classes[2]: probs[2] * 100
            },
            "top_class": classes[top_idx],
            "confidence": probs[top_idx] * 100
        }
