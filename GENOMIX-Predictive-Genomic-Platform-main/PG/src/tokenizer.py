import json
import os
from typing import List, Dict, Union

class DNATokenizer:
    def __init__(self, k: int = 6, stride: int = 1, vocab: Dict[str, int] = None):
        self.k = k
        self.stride = stride
        self.special_tokens = ["[PAD]", "[UNK]", "[CLS]", "[SEP]", "[MASK]"]
        self.vocab = vocab or self._create_base_vocab()
        self.id_to_token = {v: k for k, v in self.vocab.items()}

    def _create_base_vocab(self) -> Dict[str, int]:
        vocab = {token: i for i, token in enumerate(self.special_tokens)}
        return vocab

    def tokenize(self, sequence: str) -> List[str]:
        sequence = sequence.upper()
        tokens = []
        for i in range(0, len(sequence) - self.k + 1, self.stride):
            tokens.append(sequence[i:i + self.k])
        return tokens

    def encode(self, sequence: str, add_special_tokens: bool = True, max_length: int = None) -> List[int]:
        tokens = self.tokenize(sequence)
        ids = [self.vocab.get(token, self.vocab["[UNK]"]) for token in tokens]
        
        if add_special_tokens:
            ids = [self.vocab["[CLS]"]] + ids + [self.vocab["[SEP]"]]
            
        if max_length:
            if len(ids) > max_length:
                ids = ids[:max_length]
            else:
                ids = ids + [self.vocab["[PAD]"]] * (max_length - len(ids))
        return ids

    def decode(self, ids: List[int]) -> str:
        tokens = [self.id_to_token.get(idx, "[UNK]") for idx in ids if idx not in [self.vocab["[PAD]"], self.vocab["[CLS]"], self.vocab["[SEP]"]]]
        if not tokens:
            return ""
        
        # Reconstruct sequence from k-mers
        sequence = tokens[0]
        for token in tokens[1:]:
            sequence += token[-self.stride:]
        return sequence

    def fit(self, sequences: List[str]):
        """Generate vocabulary from a list of DNA sequences."""
        unique_kmers = set()
        for seq in sequences:
            tokens = self.tokenize(seq)
            unique_kmers.update(tokens)
        
        for kmer in sorted(list(unique_kmers)):
            if kmer not in self.vocab:
                self.vocab[kmer] = len(self.vocab)
        
        self.id_to_token = {v: k for k, v in self.vocab.items()}

    def fit_from_fasta(self, path: str):
        """Generate vocabulary from a FASTA file."""
        from Bio import SeqIO
        unique_kmers = set()
        for record in SeqIO.parse(path, "fasta"):
            seq = str(record.seq).upper()
            tokens = self.tokenize(seq)
            unique_kmers.update(tokens)
        
        for kmer in sorted(list(unique_kmers)):
            if kmer not in self.vocab:
                self.vocab[kmer] = len(self.vocab)
        
        self.id_to_token = {v: k for k, v in self.vocab.items()}

    def save(self, path: str):
        config = {
            "k": self.k,
            "stride": self.stride,
            "vocab": self.vocab
        }
        with open(path, 'w') as f:
            json.dump(config, f)

    @classmethod
    def load(cls, path: str):
        with open(path, 'r') as f:
            config = json.load(f)
        return cls(k=config["k"], stride=config["stride"], vocab=config["vocab"])

if __name__ == "__main__":
    # Test
    tokenizer = DNATokenizer(k=3, stride=1)
    test_seq = "ATGCATGC"
    tokenizer.fit([test_seq])
    print(f"Vocab size: {len(tokenizer.vocab)}")
    
    encoded = tokenizer.encode(test_seq, max_length=10)
    print(f"Encoded: {encoded}")
    
    decoded = tokenizer.decode(encoded)
    print(f"Decoded: {decoded}")
    assert decoded == test_seq
