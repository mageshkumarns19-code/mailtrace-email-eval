# Evaluating email threat classifiers on real present-day mail

Code, data splits, aggregate results and the evaluation protocol for the manuscript
*[paper title]* (submitted to *Computer Standards & Interfaces*).

A DeBERTa-v3-base classifier (legitimate / spam / phishing) trained on public email corpora reaches
0.988 macro-F1 on its in-distribution test split but flags 92.9% of real present-day legitimate mail.
Adding real legitimate mail from other senders, processed on the owner's device, brings this to 3.1%.
The repository lets you rebuild the data, retrain the models, recompute every number in Table 5 on the
public evaluation sets, and redraw the figures.

## Contents

| Folder | What it holds |
|---|---|
| `notebooks/` | `01_preprocess_kaggle` (cleaning, deduplication, splits), `01b_modern_data_v6` (PhishFuzzer and own-mail grouped splits, leakage guard), `02_train_deberta_kaggle` (training and evaluation, one run per seed), `03_eval_saved_models_cpu` (scoring saved models on CPU). Outputs cleared. |
| `privacy/` | `prepare_own_emails.py`: labels, masks and sender-hashes a mailbox **on your own computer** (Algorithm 1, lines 6–10). |
| `data/` | `DOWNLOAD.md` (where to get each corpus) and `splits/` (message IDs of every train / validation / test split). |
| `results/` | Predictions on the public evaluation sets, Table 5 values with confidence intervals, per-seed results, run summaries and training histories, embeddings and Integrated Gradients examples used for the figures. |
| `figures/` | Scripts that redraw Figs. 1–11 and S1–S5. |
| `protocol/` | The evaluation protocol (Table 4, requirements R1–R14) as Word, LaTeX and source. |

## What is not included, and why

* **Personal mail.** The real-mail held-out set (863 messages, 87 senders) and the 3,339 training and validation
  messages from the author's mailbox cannot be shared, even masked. Their message IDs are removed from
  `splits_v6own.json`; only their counts are listed. To reproduce this part, run `privacy/prepare_own_emails.py`
  on a mailbox you are entitled to use and follow notebook `01b`.
* **Public corpora.** Their licences do not allow redistribution; see `data/DOWNLOAD.md`.
* **Model weights.** About 740 MB each; published as a GitHub release (see *Model weights* below).

## Reproducing the results

1. **Environment.** Python 3.13; `pip install -r requirements.txt`. Training used Kaggle with 2 × NVIDIA T4 (16 GB).
2. **Data.** Download the corpora listed in `data/DOWNLOAD.md`, then run `notebooks/01_preprocess_kaggle.ipynb`.
   The resulting split IDs should match `data/splits/splits_v5.json`.
3. **Modern data.** Run `notebooks/01b_modern_data_v6.ipynb` without own mail (data version v6) and, optionally,
   with your own prepared mail (v6own).
4. **Training.** Run `notebooks/02_train_deberta_kaggle.ipynb` once per data version and seed
   (v5: 42; v6: 42; v6own: 42, 123, 2026). Each run takes 3.4–4.9 h on 2 × T4; settings are in Table 3 and in
   `results/run_summaries/*.json`.
5. **Evaluation.** The training notebook scores every evaluation set; `notebooks/03_eval_saved_models_cpu.ipynb`
   scores saved models on a CPU. `results/table5_build.py` rebuilds Table 5 from `results/ablation_ci.json`.
6. **Figures.** Run the scripts in `figures/` from inside `results/` (they read the files there).
   Panels that show own-mail results are drawn only where the private files are present.

Expected values on the public sets (ensemble): in-distribution macro-F1 0.985; PhishFuzzer held-out macro-F1 0.750,
legitimate FPR 17.9%, ROC-AUC 0.945; Nazario 2023–2025 phishing recall 95.4%; IWSPA-AP adversarial legitimate FPR 67.9%.
Small differences are expected from GPU non-determinism.

## Model weights

Download from the *Releases* page: `v5_seed42`, `v6_seed42`, `v6own_seed42`, `v6own_seed123`, `v6own_seed2026`
(`model.safetensors` with tokenizer files). Load with
`AutoModelForSequenceClassification.from_pretrained(<folder>)`.

## Citation

Please cite the article (details in `CITATION.cff`, to be completed on publication).

## Licence

Code: MIT (see `LICENSE`). The public corpora keep their own licences.
