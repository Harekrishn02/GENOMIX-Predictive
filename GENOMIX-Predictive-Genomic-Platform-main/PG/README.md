# 🧬 GENOMIX AI: Precision Genomic Evidence Platform

**GenomiX AI** is a cutting-edge clinical dashboard designed for high-resolution genomic sequence interpretation. By combining **Transformer-based deep learning** with **Large Language Models (LLMs)**, it transforms raw DNA data into actionable clinical insights with a premium, medical-grade interface.

---

## 🌟 Vision & Key Features

Modern genomics generates massive datasets that are difficult to interpret manually. **GenomiX AI** bridges this gap by providing:

-   **Deep Sequence Analysis**: Uses a custom BERT-style Transformer to detect non-obvious genomic patterns.
-   **Clinical Knowledge Mapping**: Integrates with global genomic databases (ClinVar, gnomAD) via an AI interpretation engine.
-   **Safe-Guard Validation**: Built-in sequence-level verification to prevent non-DNA data from entering the pipeline.
-   **Premium Glassmorphism UI**: A professional, dark-mode clinical dashboard built for clarity and visual excellence.
-   **Dynamic Intelligence**: Real-time "Accuracy" calculation (Softmax Certainty) for every sequence analyzed.

---

## 🏗️ System Architecture

### 1. The Foundation (Genomic Transformer)
At its core, GenomiX AI uses a **BERT-inspired Transformer** (`src/model.py`) optimized for 6-mer DNA tokenization. 
- **Tokenization**: Sequences are broken into overlapping 6-mers (e.g., `ATGCAT` -> `ATGCAT`, `TGCATG...`).
- **Attention Mechanism**: The model learns long-range dependencies across the sequence to identify motifs associated with specific genomic regions.

### 2. The Interpretation Layer (LLM Integration)
While the Transformer identifies "what" is in the sequence, our **LLM Interpreter** (`src/llm_interpreter.py`) explains "what it means." 
- **Contextual Mapping**: Predicted k-mers and sequence metrics are sent to a high-capacity LLM (via OpenRouter/GPT-4o).
- **Clinical Synthesis**: The system maps patterns to known disease associations, risk factors, and lifestyle recommendations.

### 3. The Interface (Streamlit + Custom CSS)
The frontend (`src/dashboard.py`) is engineered for professional use:
- **Glassmorphism Design**: High-contrast, transparent cards for better information hierarchy.
- **Custom HTML Engine**: Tables built from scratch to support automatic text wrapping and complex clinical data display.

---

## 🛠️ Technology Stack

| Component | Technology | Role |
| :--- | :--- | :--- |
| **Backend** | FastAPI | High-performance REST API & Model Serving |
| **Models** | PyTorch | Transformer Inference & MLM Training |
| **Logic** | LLM (GPT-4o) | Biological Knowledge Synthesis |
| **Frontend** | Streamlit | Clinical Dashboard & Data Visualization |
| **Styling** | Vanilla CSS/HTML | Custom Glassmorphism UI & Table Engine |

---

## 🚀 Getting Started

### 1. Prerequisites
Ensure you have Python 3.9+ and the following API configuration:
-   **OpenRouter API Key**: Required for the clinical interpretation engine.

### 2. Installation
```bash
# Clone the repository
git clone <repo-url>
cd <repo-name>

# Install dependencies
pip install -r requirements.txt
```

### 3. Configuration
Create a `.env` file in the project root:
```env
OPENROUTER_API_KEY=your_key_here
```

### 4. Running the Platform
You must run both the Backend and the Frontend:

**Terminal 1 (Backend API):**
```bash
python -m src.api.main
```

**Terminal 2 (Frontend Dashboard):**
```bash
streamlit run src/dashboard.py
```

---

## 🧪 Advanced Usage (Training)

If you wish to fine-tune the Transformer on a custom genomic dataset (FASTA):
1. Place dataset in `data/`
2. Execute training:
   ```bash
   python -m src.train_on_data data/your_file.fasta --epochs 10 --batch_size 32
   ```

---

*Disclaimer: This platform is for research and informational purposes only. It does not provide medical diagnosis or treatment advice.*
