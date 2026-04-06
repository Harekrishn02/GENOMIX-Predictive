import argparse
import os
import torch
from src.tokenizer import DNATokenizer
from src.model import GenomicTransformer
from src.dataset import get_dataloader
from src.trainer import DNATrainer

def train_custom(fasta_path: str, k: int = 6, epochs: int = 5, batch_size: int = 8, model_save_path: str = "model_checkpoint.pt"):
    if not os.path.exists(fasta_path):
        print(f"Error: File {fasta_path} not found.")
        return

    print(f"--- Training on {fasta_path} ---")
    
    # 1. Initialize Tokenizer and fit on data
    tokenizer = DNATokenizer(k=k)
    print("Fitting tokenizer on sequences...")
    # For very large files, we might want to sample or use a different approach
    # but for now, we'll read and fit.
    tokenizer.fit_from_fasta(fasta_path) 
    print(f"Vocab Size: {len(tokenizer.vocab)}")
    
    # 2. Setup Model
    model = GenomicTransformer(vocab_size=len(tokenizer.vocab))
    
    # 3. Setup DataLoader
    dataloader = get_dataloader([fasta_path], tokenizer, batch_size=batch_size)
    
    # 4. Trainer
    trainer = DNATrainer(model, dataloader)
    
    # 5. Training Loop
    for epoch in range(1, epochs + 1):
        loss = trainer.train_epoch(epoch)
        print(f"Epoch {epoch} Loss: {loss:.4f}")
        
    # 6. Save Model and Tokenizer
    trainer.save_checkpoint(model_save_path)
    tokenizer.save("vocab.json")
    print(f"Done! Model saved to {model_save_path} and vocab to vocab.json")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train Genomic Model on custom DNA data.")
    parser.add_argument("fasta", type=str, help="Path to the FASTA file.")
    parser.add_argument("--k", type=int, default=6, help="K-mer size.")
    parser.add_argument("--epochs", type=int, default=5, help="Number of epochs.")
    parser.add_argument("--batch_size", type=int, default=8, help="Batch size.")
    parser.add_argument("--output", type=str, default="model_checkpoint.pt", help="Output model path.")
    
    args = parser.parse_args()
    train_custom(args.fasta, args.k, args.epochs, args.batch_size, args.output)
