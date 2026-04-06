import re
from typing import Dict, List, Tuple, Optional

class SCDEngine:
    """
    Engine for Sickle Cell Disease (SCD) Genomic Analysis.
    Focuses on the HBB gene (Beta-Globin) on Chromosome 11.
    Specifically looks for the GAG -> GTG mutation at Codon 6.
    """
    
    # HBB Gene Region (GRCh38: chr11:5,225,466-5,227,071)
    # The mutation occurs at chr11:5,227,002
    # Normal Codon 6: GAG (Glutamic Acid)
    # Mutated Codon 6: GTG (Valine)
    
    HBB_LUSC_SEQUENCE = "ATGGTGCACCTGACTCCTGAGGAGAAGTCTGCCGTTACTGCCCTGTGGGGCAAGGTGAACGTGGATGAAGTTGGTGGTGAGGCCCTGGGCAGGCTGCTGGTGGTCTACCCTTGGACCCAGAGGTTCTTTGAGTCCTTTGGGGATCTGTCCACTCCTGATGCTGTTATGGGCAACCCTAAGGTGAAGGCTCATGGCAAGAAAGTGCTCGG" # Partial reference
    
    def __init__(self):
        pass

    def validate_dna(self, sequence: str) -> Tuple[bool, str]:
        """Validates if the sequence contains only valid DNA characters."""
        sequence = sequence.upper().strip()
        if not sequence:
            return False, "Empty sequence provided."
        
        invalid_chars = re.findall(r'[^ATGCN]', sequence)
        if invalid_chars:
            unique_invalid = set(invalid_chars)
            return False, f"Invalid characters found in sequence: {', '.join(unique_invalid)}"
        
        return True, "Success"

    def clean_sequence(self, sequence: str) -> str:
        """Cleans sequence from whitespace and newlines."""
        return sequence.upper().replace(" ", "").replace("\n", "").replace("\r", "")

    def detect_mutation(self, sequence: str) -> Dict:
        sequence = self.clean_sequence(sequence)

        # 🔹 Step 1: Find HBB gene start
        hbb_marker = "ATGGTGCACCTGACTCCTGA"
        start_pos = sequence.find(hbb_marker)

        # ❌ If HBB not found
        if start_pos == -1:
            return {
                "normal_found": False,
                "mutated_found": False,
                "positions": [],
                "classification": "Undetermined (HBB region not detected)",
                "confidence": 0.3
            }

        # 🔹 Step 2: Extract HBB region
        hbb_seq = sequence[start_pos:start_pos + 1600]

        # 🔹 Step 3: Get codon 6 (Biologically codon 6 is index 18 in sequence)
        # Sequence: ATG(1) GTG(2) CAC(3) CTG(4) ACT(5) CCT(6) GAG(7)
        # We target GAG at index 18
        codon_pos = 6 * 3 
        codon = hbb_seq[codon_pos:codon_pos + 3]

        results = {
            "normal_found": False,
            "mutated_found": False,
            "positions": [],
            "classification": "Unknown",
            "confidence": 0.0
        }

        # 🔹 Step 4: Detect mutation
        if codon == "GTG":
            results["mutated_found"] = True
            results["positions"].append({
                "index": start_pos + codon_pos,
                "original": "GAG",
                "detected": "GTG",
                "status": "Mutation Found"
            })
            results["classification"] = "SCD Patient"
            results["confidence"] = 0.99

        elif codon == "GAG":
            results["normal_found"] = True
            results["positions"].append({
                "index": start_pos + codon_pos,
                "original": "GAG",
                "detected": "GAG",
                "status": "Normal"
            })
            results["classification"] = "Normal"
            results["confidence"] = 0.99

        else:
            results["classification"] = f"Unknown Mutation ({codon})"
            results["confidence"] = 0.6

        return results

    def calculate_metrics(self, sequence: str) -> Dict:
        """Calculates basic genomic metrics."""
        sequence = self.clean_sequence(sequence)
        length = len(sequence)
        if length == 0:
            return {"length": 0, "gc_content": 0}
            
        g_count = sequence.count('G')
        c_count = sequence.count('C')
        gc_content = ((g_count + c_count) / length) * 100
        
        return {
            "length": length,
            "gc_content": round(gc_content, 2)
        }
