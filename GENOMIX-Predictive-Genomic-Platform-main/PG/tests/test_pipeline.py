import torch
from src.tokenizer import DNATokenizer
from src.model import GenomicTransformer
from src.dataset import GenomicDataset, get_dataloader
from src.trainer import DNATrainer
import os

def test_full_pipeline():
    print("--- Starting Full Pipeline Test ---")
    
    # 1. Setup Data
    fasta_path = "test_data.fasta"
    with open(fasta_path, "w") as f:
        f.write(">gene1\nATGCATGCATGCATGCATGC\n")
        f.write(">gene2\nGCATGCATGCATGCATGCAT\n")
    
    # 2. Tokenizer
    tokenizer = DNATokenizer(k=3)
    tokenizer.fit(["ATGCATGCATGCATGCATGC", "GCATGCATGCATGCATGCAT"])
    print(f"Tokenizer Vocab Size: {len(tokenizer.vocab)}")
    
    # 3. Model
    model = GenomicTransformer(vocab_size=len(tokenizer.vocab), num_classes=2)
    
    # 4. Data Loader
    dataloader = get_dataloader([fasta_path], tokenizer, batch_size=2, max_length=20)
    
    # 5. Trainer
    trainer = DNATrainer(model, dataloader)
    print("Running training for 1 epoch...")
    loss = trainer.train_epoch(1)
    print(f"Training Loss: {loss}")
    
    # 6. Save/Load
    checkpoint_path = "test_model.pt"
    trainer.save_checkpoint(checkpoint_path)
    
    # 7. Inference
    test_seq = "ATGCATGC"
    ids = torch.tensor([tokenizer.encode(test_seq, max_length=20)])
    model.eval()
    with torch.no_grad():
        mlm_logits, cls_logits = model(ids)
    
    print(f"Inference MLM output shape: {mlm_logits.shape}")
    print(f"Inference CLS output shape: {cls_logits.shape}")
    
    # Cleanup
    os.remove(fasta_path)
    os.remove(checkpoint_path)
    print("--- Full Pipeline Test Passed! ---")

if __name__ == "__main__":
    try:
        import torch
        test_full_pipeline()
    except ImportError:
        print("Torch not found. Skipping test until dependencies are installed.")
