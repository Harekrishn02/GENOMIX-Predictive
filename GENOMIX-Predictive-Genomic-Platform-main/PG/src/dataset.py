import torch
from torch.utils.data import Dataset, DataLoader
from Bio import SeqIO
from typing import List, Optional
import os
from src.tokenizer import DNATokenizer

class GenomicDataset(Dataset):
    def __init__(self, fasta_paths: List[str], tokenizer: DNATokenizer, max_length: int = 512, chunk_size: int = 1000):
        self.tokenizer = tokenizer
        self.max_length = max_length
        self.sequences = []
        
        for path in fasta_paths:
            for record in SeqIO.parse(path, "fasta"):
                seq = str(record.seq).upper()
                # Chunking long sequences
                for i in range(0, len(seq), chunk_size):
                    chunk = seq[i:i + chunk_size]
                    if len(chunk) >= tokenizer.k:
                        self.sequences.append(chunk)

    def __len__(self):
        return len(self.sequences)

    def __getitem__(self, idx):
        sequence = self.sequences[idx]
        encoded = self.tokenizer.encode(sequence, max_length=self.max_length)
        
        # Masking logic for MLM (simplified here, will be refined in trainer)
        input_ids = torch.tensor(encoded)
        labels = input_ids.clone()
        
        # Random masking
        probability_matrix = torch.full(labels.shape, 0.15)
        # Don't mask special tokens
        special_tokens_mask = [
            1 if val in [self.tokenizer.vocab["[CLS]"], self.tokenizer.vocab["[SEP]"], self.tokenizer.vocab["[PAD]"]] else 0
            for val in labels.tolist()
        ]
        probability_matrix.masked_fill_(torch.tensor(special_tokens_mask, dtype=torch.bool), value=0.0)
        
        masked_indices = torch.bernoulli(probability_matrix).bool()
        labels[~masked_indices] = -100  # Only compute loss on masked tokens

        # 80% of the time, replace masked input tokens with tokenizer.mask_token ([MASK])
        indices_replaced = torch.bernoulli(torch.full(labels.shape, 0.8)).bool() & masked_indices
        input_ids[indices_replaced] = self.tokenizer.vocab["[MASK]"]

        # 10% of the time, replace masked input tokens with random token
        indices_random = torch.bernoulli(torch.full(labels.shape, 0.5)).bool() & masked_indices & ~indices_replaced
        random_words = torch.randint(len(self.tokenizer.vocab), labels.shape, dtype=torch.long)
        input_ids[indices_random] = random_words[indices_random]

        # The rest 10% of the time, keep the masked input tokens unchanged
        
        return {
            "input_ids": input_ids,
            "labels": labels
        }

def get_dataloader(fasta_paths: List[str], tokenizer: DNATokenizer, batch_size: int = 8, max_length: int = 512):
    dataset = GenomicDataset(fasta_paths, tokenizer, max_length=max_length)
    return DataLoader(dataset, batch_size=batch_size, shuffle=True)

if __name__ == "__main__":
    # Create a dummy fasta for testing
    dummy_fasta = "dummy.fasta"
    with open(dummy_fasta, "w") as f:
        f.write(">test_seq\n")
        f.write("ATGC" * 100 + "\n")
    
    tokenizer = DNATokenizer(k=3)
    tokenizer.fit(["ATGC" * 100])
    
    dataset = GenomicDataset([dummy_fasta], tokenizer, max_length=20)
    print(f"Dataset size: {len(dataset)}")
    
    sample = dataset[0]
    print(f"Input IDs: {sample['input_ids']}")
    print(f"Labels: {sample['labels']}")
    
    os.remove(dummy_fasta)
