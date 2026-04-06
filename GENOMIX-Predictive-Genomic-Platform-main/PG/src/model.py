import torch
import torch.nn as nn
import math
from typing import Optional

class PositionalEncoding(nn.Module):
    def __init__(self, d_model: int, max_len: int = 5000):
        super().__init__()
        pe = torch.zeros(max_len, d_model)
        position = torch.arange(0, max_len, dtype=torch.float).unsqueeze(1)
        div_term = torch.exp(torch.arange(0, d_model, 2).float() * (-math.log(10000.0) / d_model))
        pe[:, 0::2] = torch.sin(position * div_term)
        pe[:, 1::2] = torch.cos(position * div_term)
        self.register_buffer('pe', pe)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Args:
            x: Tensor, shape [seq_len, batch_size, embedding_dim]
        """
        x = x + self.pe[:x.size(0)].unsqueeze(1)
        return x

class GenomicTransformer(nn.Module):
    def __init__(
        self, 
        vocab_size: int, 
        d_model: int = 128, 
        nhead: int = 4, 
        num_layers: int = 6, 
        dim_feedforward: int = 512, 
        dropout: float = 0.1,
        max_len: int = 512,
        num_classes: Optional[int] = None
    ):
        super().__init__()
        self.model_type = 'Transformer'
        self.d_model = d_model
        
        self.embedding = nn.Embedding(vocab_size, d_model)
        self.pos_encoder = PositionalEncoding(d_model, max_len)
        
        encoder_layers = nn.TransformerEncoderLayer(d_model, nhead, dim_feedforward, dropout)
        self.transformer_encoder = nn.TransformerEncoder(encoder_layers, num_layers)
        
        # MLM Head
        self.mlm_head = nn.Linear(d_model, vocab_size)
        
        # Optional Classification Head
        self.num_classes = num_classes
        if num_classes:
            self.classifier = nn.Sequential(
                nn.Linear(d_model, d_model),
                nn.ReLU(),
                nn.Dropout(dropout),
                nn.Linear(d_model, num_classes)
            )

    def forward(self, src: torch.Tensor, src_key_padding_mask: Optional[torch.Tensor] = None) -> torch.Tensor:
        """
        Args:
            src: Tensor, shape [batch_size, seq_len]
            src_key_padding_mask: Tensor, shape [batch_size, seq_len]
        """
        # Transformer takes [seq_len, batch_size, d_model]
        src = src.transpose(0, 1) # [seq_len, batch_size]
        
        x = self.embedding(src) * math.sqrt(self.d_model)
        x = self.pos_encoder(x)
        output = self.transformer_encoder(x, src_key_padding_mask=src_key_padding_mask)
        
        # MLM predictions
        mlm_logits = self.mlm_head(output)
        mlm_logits = mlm_logits.transpose(0, 1).contiguous() # [batch_size, seq_len, vocab_size]
        
        if self.num_classes:
            # Use CLS token for classification (at index 0)
            cls_repr = output[0] # [batch_size, d_model]
            cls_logits = self.classifier(cls_repr)
            return mlm_logits, cls_logits
            
        return mlm_logits

if __name__ == "__main__":
    # Test
    vocab_size = 100
    model = GenomicTransformer(vocab_size=vocab_size, num_classes=2)
    src = torch.randint(0, vocab_size, (8, 32)) # batch_size=8, seq_len=32
    mlm_out, cls_out = model(src)
    print(f"MLM output shape: {mlm_out.shape}") # [8, 32, 100]
    print(f"CLS output shape: {cls_out.shape}") # [8, 2]
    
    assert mlm_out.shape == (8, 32, 100)
    assert cls_out.shape == (8, 2)
    print("Model test passed!")
