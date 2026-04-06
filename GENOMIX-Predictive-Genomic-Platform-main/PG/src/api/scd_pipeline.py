import re
import logging
from typing import List, Dict, Optional, Tuple, Any
from Bio import SeqIO, pairwise2
from Bio.Seq import Seq
from .schemas import GenomicVariant, AnalysisResult

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("scd_pipeline")

class SCDConfig:
    """Biological Constants for Sickle Cell Disease Analysis."""
    HBB_CHR = "chr11"
    # GRCh38 Coordinates
    HBB_START = 5225466
    HBB_END = 5227071
    RS334_POS = 5227002  # 1-indexed
    
    # Reference HBB Fragment (Normal) from GRCh38 (Codon 2: GTG, Codon 3: CAT)
    # ATG GTG CAT CTG ACT CCT GAG GAG AAG T...
    #                       ^ Mutation at index 18 (G -> T) for HbS
    HBB_REF_FRAGMENT = "ATGGTGCATCTGACTCCTGAGGAGAAGTCTGCCGTTACTGCCCTGTGGGGCAAGGTGAACGTGGATGAAGTTGGTGGTGAGGCCCTGGGCAGGCTGCTGG"
    
    MUTATION_TARGET = "GAG"  # Normal Glu (Codon 7 of ORF, 6th AA of chain)
    MUTATION_HbS = "GTG"     # Sickle Val
    
    DISCLAIMER = "FOR RESEARCH USE ONLY, NOT FOR CLINICAL DIAGNOSIS."

class SCDPipeline:
    def __init__(self):
        self.config = SCDConfig()

    def validate_input(self, sequence: str) -> Tuple[bool, str]:
        """Validates DNA sequence characters and length."""
        seq_clean = re.sub(r'\s+', '', sequence).upper()
        if not seq_clean:
            return False, "Input sequence is empty."
        
        # Support IUPAC codes (A, T, G, C, N, R, Y, S, W, K, M, B, D, H, V)
        valid_chars = set("ATGC NRY SW KMB DVH")
        invalid = [char for char in set(seq_clean) if char not in valid_chars]
        if invalid:
            return False, f"Invalid characters found: {', '.join(invalid)}"
        
        return True, "Success"

    def detect_input_type(self, sequence: str) -> str:
        """Determines if input is a small gene fragment or a large genomic chunk."""
        if len(sequence) < 10000:
            return "GENE_FRAGMENT"
        elif len(sequence) > 100000:
            return "GENOMIC_CONTIG"
        return "UNKNOWN_DNA"

    def find_hbb_locus(self, query_seq: str) -> Optional[Dict[str, Any]]:
        """
        Locates the HBB region using local alignment simulation.
        Handles both forward and reverse-complement orientations.
        """
        logger.info("Aligning query sequence to HBB reference locus...")
        
        # Test Forward
        fwd_alignments = pairwise2.align.localms(query_seq, self.config.HBB_REF_FRAGMENT, 2, -1, -2, -0.5, one_alignment_only=True)
        
        # Test Reverse Complement
        rev_seq = str(Seq(query_seq).reverse_complement())
        rev_alignments = pairwise2.align.localms(rev_seq, self.config.HBB_REF_FRAGMENT, 2, -1, -2, -0.5, one_alignment_only=True)
        
        best_fwd = fwd_alignments[0] if fwd_alignments else None
        best_rev = rev_alignments[0] if rev_alignments else None
        
        # Threshold for detection: 70% of max possible score (2 * len)
        # Using a more robust threshold to handle sequencing variations
        score_threshold = len(self.config.HBB_REF_FRAGMENT) * 1.4
        
        if best_fwd and best_fwd.score >= score_threshold:
            logger.info(f"HBB found on forward strand. Score: {best_fwd.score}")
            return {"strand": "+", "alignment": best_fwd, "seq": query_seq}
        elif best_rev and best_rev.score >= score_threshold:
            logger.info(f"HBB found on reverse complement. Score: {best_rev.score}")
            return {"strand": "-", "alignment": best_rev, "seq": rev_seq}
        
        # Diagnostic logging
        max_score = max(best_fwd.score if best_fwd else 0, best_rev.score if best_rev else 0)
        logger.warning(f"Mapping failed. Best Score: {max_score}, Required: {score_threshold}")
        return None

    def call_variants(self, locus_info: Dict) -> Tuple[str, List[GenomicVariant], float]:
        """
        Extracts variant at chr11:5227002.
        For production, we check for 'GAG' vs 'GTG' at Codon 6.
        """
        full_seq = locus_info["seq"]
        alignment = locus_info["alignment"]
        
        # Find start of match in the query (un-gapped)
        # Using alignment[3] as query-start index
        q_start = alignment[3]
        
        # Codon 6 is at offset 18 from start (ATG is 0,1,2; GTG is 3,4,5...)
        codon_pos = q_start + 18
        detected_codon = full_seq[codon_pos:codon_pos+3]
        
        variants = []
        genotype = "A/A" # Default
        confidence = 0.95 if alignment[2] > 100 else 0.7
        
        # Heterozygous Detection (Simulation via IUPAC W = A or T)
        if "W" in detected_codon or ("A" in detected_codon and "T" in detected_codon and len(detected_codon) == 3):
             genotype = "A/T"
             variants.append(GenomicVariant(
                coordinate=f"{self.config.HBB_CHR}:{self.config.RS334_POS}",
                reference="A",
                alternate="T",
                zygosity="Heterozygous",
                consequence="p.Glu6Val (HbS Carrier)"
             ))
        elif detected_codon == self.config.MUTATION_HbS:
            genotype = "T/T"
            variants.append(GenomicVariant(
                coordinate=f"{self.config.HBB_CHR}:{self.config.RS334_POS}",
                reference="A",
                alternate="T",
                zygosity="Homozygous",
                consequence="p.Glu6Val (SCD Disease)"
            ))
        elif detected_codon == self.config.MUTATION_TARGET:
            genotype = "A/A"
        else:
            # Other variation
            genotype = "U/U" # Unknown
            variants.append(GenomicVariant(
                coordinate=f"{self.config.HBB_CHR}:{self.config.RS334_POS}",
                reference="A",
                alternate=detected_codon[1],
                zygosity="Variant Detected",
                consequence="Unknown codon variation"
            ))
            confidence = 0.5

        return genotype, variants, confidence

    def analyze(self, raw_sequence: str) -> AnalysisResult:
        """Main Orchestration entry point."""
        # 1. Validation
        is_valid, msg = self.validate_input(raw_sequence)
        if not is_valid:
            raise ValueError(msg)
        
        clean_seq = re.sub(r'\s+', '', raw_sequence).upper()
        
        # 2. Alignment
        locus = self.find_hbb_locus(clean_seq)
        
        if not locus:
             return AnalysisResult(
                status="failed",
                classification="HBB Region Not Found",
                confidence=0.0,
                mutation_detected=False,
                genotype="N/A",
                variants=[],
                clinical_notes="The HBB gene region could not be identified in the provided sequence. Analysis aborted.",
                recommendations=["Verify input is a valid chromosome 11 fragment.", "Check sequence orientation."]
            )
        
        # 3. Variant Calling
        gt, variants, conf = self.call_variants(locus)
        
        # 4. Interpretation
        classification = "Normal"
        mut_detected = len(variants) > 0
        notes = "No pathogenic variants detected in the HBB codon 6 region."
        recs = ["Routine genomic screening recommended."]
        
        if gt == "A/T":
            classification = "Carrier (Sickle Cell Trait)"
            notes = "Potential pathogenic variant (rs334 A>T) detected in a heterozygous state. Patient is a carrier (HbA/HbS)."
            recs = ["Genetic counseling recommended.", "Evaluate reproductive risks.", "CBC to check for mild anemia indicators."]
        elif gt == "T/T":
            classification = "Sickle Cell Disease (SCD)"
            notes = "Potential pathogenic variant (rs334 A>T) detected in a homozygous state (HbS/HbS). Consistent with Sickle Cell Disease pathology."
            recs = ["Urgent referral to Hematology.", "Hydration and infection prevention.", "Evaluate for Hydroxyurea therapy."]
        elif gt == "U/U":
            classification = "Indeterminate Variant"
            notes = "Variant detected at HBB codon 6 but does not match classic HbS profile."
            recs = ["Manual review by clinical genomicist.", "Sanger sequencing verification."]

        return AnalysisResult(
            classification=classification,
            confidence=conf,
            mutation_detected=mut_detected,
            genotype=gt,
            variants=variants,
            clinical_notes=notes,
            recommendations=recs
        )
