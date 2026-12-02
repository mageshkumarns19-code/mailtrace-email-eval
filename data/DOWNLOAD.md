# Data sources

None of these corpora is redistributed here. Download them from their original sources and place them where
`notebooks/01_preprocess_kaggle.ipynb` expects them (see the configuration cell).

| ID in paper | Corpus | Source | Used for |
|---|---|---|---|
| [D1] | Phishing Email Dataset (CEAS 2008, Enron, Ling-Spam, Nazario, Nigerian Fraud, SpamAssassin as CSV) | Kaggle: `naserabdullahalam/phishing-email-dataset` | Public training pool |
| [D2] | phishing_pot | https://github.com/rf-peixoto/phishing_pot | Public training pool (recent phishing) |
| [D3] | PhishFuzzer | https://github.com/DataPhish/PhishFuzzer | Modern synthetic mail (training and held-out groups) |
| [D4] | Nazario phishing corpus, 2023–2025 | https://monkey.org/~jose/phishing/ | External test: recent phishing |
| [D5] | IWSPA-AP 2023 adversarial and synthetic sets | https://github.com/ReDASers/IWSPA-2023-Adversarial-Synthetic-Dataset | External tests |

The notebook fetches [D2]–[D5] automatically when internet access is on; [D1] is attached as a Kaggle dataset.
Check each source's licence and terms before use. Open raw phishing messages only inside a virtual machine.

## Split files

`splits/splits_v5.json`, `splits_v6.json` and `splits_v6own.json` list the message IDs of each split. IDs are
stable hashes of the normalised text, so a rebuilt pool can be checked against them. Own-mail IDs are removed from
`splits_v6own.json`; the key `_own_mail_counts_not_released` gives their counts.
