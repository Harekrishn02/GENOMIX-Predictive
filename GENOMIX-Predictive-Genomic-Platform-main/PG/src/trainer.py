import torch
import torch.nn as nn
from torch.optim import Adam
from torch.utils.data import DataLoader
from tqdm import tqdm
import os
from typing import Optional

class DNATrainer:
    def __init__(
        self, 
        model: nn.Module, 
        train_loader: DataLoader, 
        val_loader: Optional[DataLoader] = None,
        lr: float = 1e-4,
        device: str = "cpu"
    ):
        self.model = model.to(device)
        self.train_loader = train_loader
        self.val_loader = val_loader
        self.optimizer = Adam(model.parameters(), lr=lr)
        self.criterion = nn.CrossEntropyLoss()
        self.device = device

    def train_epoch(self, epoch: int):
        self.model.train()
        total_loss = 0
        pbar = tqdm(self.train_loader, desc=f"Epoch {epoch}")
        
        for batch in pbar:
            input_ids = batch["input_ids"].to(self.device)
            labels = batch["labels"].to(self.device)
            
            self.optimizer.zero_grad()
            
            # Forward pass
            outputs = self.model(input_ids)
            if isinstance(outputs, tuple):
                mlm_logits, cls_logits = outputs
            else:
                mlm_logits = outputs
            
            # Reshape for CrossEntropy
            loss = self.criterion(mlm_logits.reshape(-1, mlm_logits.size(-1)), labels.reshape(-1))
            
            loss.backward()
            self.optimizer.step()
            
            total_loss += loss.item()
            pbar.set_postfix(loss=loss.item())
            
        return total_loss / len(self.train_loader)

    def evaluate(self):
        if not self.val_loader:
            return None
            
        self.model.eval()
        total_loss = 0
        with torch.no_grad():
            for batch in self.val_loader:
                input_ids = batch["input_ids"].to(self.device)
                labels = batch["labels"].to(self.device)
                outputs = self.model(input_ids)
                loss = self.criterion(outputs.view(-1, outputs.size(-1)), labels.view(-1))
                total_loss += loss.item()
                
        return total_loss / len(self.val_loader)

    def save_checkpoint(self, path: str):
        torch.save({
            'model_state_dict': self.model.state_dict(),
            'optimizer_state_dict': self.optimizer.state_dict(),
        }, path)
        print(f"Checkpoint saved to {path}")

    def load_checkpoint(self, path: str):
        checkpoint = torch.load(path, map_location=self.device)
        self.model.load_state_dict(checkpoint['model_state_dict'])
        self.optimizer.load_state_dict(checkpoint['optimizer_state_dict'])
        print(f"Checkpoint loaded from {path}")

if __name__ == "__main__":
    from src.model import GenomicTransformer
    from src.dataset import GenomicDataset, get_dataloader
    from src.tokenizer import DNATokenizer
    
    # Setup dummy data
    fasta_path = "sample.fasta"
    with open(fasta_path, "w") as f:
        f.write(">test\nATGC" * 50)
        
    tokenizer = DNATokenizer(k=3)
    tokenizer.fit(["ATGC" * 50])
    
    train_loader = get_dataloader([fasta_path], tokenizer, batch_size=2, max_length=20)
    
    model = GenomicTransformer(vocab_size=len(tokenizer.vocab))
    trainer = DNATrainer(model, train_loader)
    
    print("Starting toy training...")
    loss = trainer.train_epoch(1)
    print(f"Epoch 1 Loss: {loss}")
    
    trainer.save_checkpoint("model_checkpoint.pt")
    os.remove(fasta_path)
    os.remove("model_checkpoint.pt")
