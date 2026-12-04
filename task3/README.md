# English-to-Tamil Neural Machine Translation (Transformer From Scratch)

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Praveenraja195/english_to_tamil_transformer/blob/main/HclTech_ass3.ipynb)
![TensorFlow](https://img.shields.io/badge/TensorFlow-2.x-FF6F00?logo=tensorflow&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green.svg)

A complete **4-Layer Encoder–Decoder Transformer** (`9,629,552` trainable parameters) implemented from scratch in TensorFlow/Keras—with zero pretrained weights—to translate English sentences into Tamil. Trained on **250,000 length-aligned parallel pairs** from the **AI4Bharat Samanantar** corpus, the pipeline handles cross-script Unigram subword tokenization, agglutinative Tamil morphology, explicit boolean padding masks, and **SVO → SOV** syntactic reordering.

---

## 1. Architecture & Pipeline Overview

* **Dataset & Curation:** Streams **250,000 concise English–Tamil sentence pairs** (`3–12` words, tight length-ratio alignment) from `ai4bharat/samanantar` with Unicode NFKC normalization and a **`92%` Train (`230,000`) / `4%` Validation (`10,000`) / `4%` Test (`10,000`)** split.
* **Custom Subword Tokenization:** Trains separate **SentencePiece Unigram LM** models (`5,000` English / `6,000` Tamil tokens, `character_coverage=0.9995`) strictly on the training split to segment Tamil's inflected verb and noun suffixes cleanly without out-of-vocabulary (`<unk>`) fallbacks.
* **Model Architecture:**
  * Sinusoidal Positional Embeddings (`d_model = 256`, `MAX_SEQ_LEN = 32`)
  * **4 Encoder Layers & 4 Decoder Layers** (`8` attention heads, `dff = 512`, `dropout = 0.2`) with explicit boolean source/target padding masks
  * **9,629,552** trainable parameters initialized and trained 100% from scratch
* **Training Optimization:** Uses the **Noam warmup learning-rate schedule** (`4,000` warmup steps), Adam optimizer ($\beta_1=0.9, \beta_2=0.98$), **label-smoothed masked cross-entropy loss** ($\epsilon = 0.1$), `EarlyStopping`, and `ModelCheckpoint` over 14 epochs.
* **Inference & Interpretability:** Features a **batched length-normalized Beam Search decoder (`k = 4`, $\alpha = 0.6$)** alongside subword decomposition tables, word-level cross-attention alignment scores, 2D **Cross-Attention Heatmaps** rendered with `Noto Sans Tamil`, and an interactive `ipywidgets` live translator.

---

## 2. Experimental Results (Colab T4 GPU)

| Metric | Result | Engineering Notes |
| :--- | :---: | :--- |
| **Trainable Parameters** | `9,629,552` | 4-Layer Encoder–Decoder Transformer trained 100% from scratch |
| **Dataset & Vocabulary** | `250,000` pairs | `230k / 10k / 10k` split with custom `5k` EN / `6k` TA SentencePiece Unigram |
| **Best Validation Subword Acc** | **`46.48%`** | Epoch 14 optimal checkpoint (+4.97% over initial 3-layer baseline) |
| **Best Validation Loss** | **`3.7593`** | Smooth monotonic convergence across all 14 epochs (`3,593` steps/epoch) |
| **Decoding Strategy** | Beam Search (`k=4`) | Batched GPU tensor decoding with length normalization ($\alpha = 0.6$) |
| **Test Corpus ChrF++ (100 pairs)** | **`37.35`** | +2.56 point gain over 3-layer BPE baseline (`34.79`); peaks at **`100.00%`** |
| **Test Corpus BLEU (100 pairs)** | **`7.14`** | Exact word n-gram precision metric (peaks at **`100.00`** on held-out pairs) |

### Sample Held-Out Test & Live Translations

| English Input | Predicted Tamil (`Beam k=4`) | Reference Tamil | ChrF++ | BLEU |
| :--- | :--- | :--- | :---: | :---: |
| `what is the solution to this ?` | `இதற்கு என்ன தீர்வு ?` | `இதற்கு என்ன தீர்வு ?` | **100.00%** | **100.00** |
| `he demanded that` | `என்று கோரிக்கை விடுத்துள்ளார்` | `என்று கோரிக்கை விடுத்துள்ளார்` | **100.00%** | **100.00** |
| `we are not concerned about that .` | `அதைப் பற்றி எங்களுக்கு கவலை இல்லை .` | `அதுபற்றி எங்களுக்கு கவலை இல்லை .` | **88.60%** | **50.81** |
| `but the officials did not respond .` | `ஆனால் , அதிகாரிகளுக்கு பதில் அளிக்கவில்லை .` | `ஆனால் , அதிகாரிகள் பதில் அளிக்கவில்லை .` | **86.85%** | **37.99** |
| `i am at my home.` *(Live Input)* | `நான் என் வீட்டில் இருக்கிறேன் .` | *N/A (Interactive Live Inference)* | — | — |

---

## 3. Key Findings & Linguistic Analysis

* **Scaling Corpus & Unigram Segmentation:** Scaling from `100k` BPE pairs (`3` layers) to `250k` Unigram pairs (`4` layers) boosted validation subword accuracy from **`41.51%` → `46.48%`**, lowered validation loss from **`4.1991` → `3.7593`**, and lifted Corpus ChrF++ from **`34.79` → `37.35`** with zero overfitting.
* **Syntactic Reordering (`SVO` → `SOV`):** Cross-attention alignment heatmaps confirm that the decoder attends to English objects and prepositional phrases before main verbs, placing inflected Tamil verbs naturally at the clause boundary (e.g., `i am at my home.` → `நான் என் வீட்டில் இருக்கிறேன் .`).
* **Morphological Composition:** SentencePiece Unigram segmentation composes complex agglutinative Tamil verb and case suffixes directly from root/suffix pieces without `<unk>` fallbacks (e.g., `அதிகாரிகளுக்கு` ← `▁அதிகாரி` + `களுக்கு`, `விடுத்துள்ளார்` ← `▁விடுத்துள்ள` + `ார்`).

---

## 4. Repository Structure

* `HclTech_ass3.ipynb` — End-to-end 4-layer Transformer training, beam search, heatmaps, and live widget
* `README.md` — Project architecture, training benchmarks, and linguistic analysis

---

## 5. How to Run

1. Click the **Open in Colab** badge at the top of this README (or open `HclTech_ass3.ipynb` in Google Colab and select **Runtime → Change runtime type → T4 GPU**).
2. Run **Cells 1–9** sequentially from top to bottom (~45 minutes total training time across 14 epochs on T4 GPU).
3. Use the interactive **Live English → Tamil Translator** widget in **Cell 9** to test custom English sentences and inspect their subword splits and cross-attention alignment heatmaps.
