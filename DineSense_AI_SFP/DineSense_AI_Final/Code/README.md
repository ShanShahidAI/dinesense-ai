# DineSense AI V2.0 | Restaurant intelligence
**Riphah International University, Islamabad · BS AI / AI-3-1 · Fall 2026**  
Course: Artificial Intelligence · Instructor: Anees Tariq  
Shan (72387) · Muhammad Salman (72373) · Shaheryar Khan (72775)

## Run locally (VS Code)
Open the `Code` folder in VS Code. Python 3.11–3.13 recommended (tested with 3.13).
```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python Layer3/app.py
```
Open http://127.0.0.1:5000 in a browser. Stop with Ctrl+C. No external AI API or internet required after installing dependencies. Pretrained models are included. Flask is preferred; if absent, a built-in HTTP server uses the same handlers. Localhost only; no authentication, not production-ready.

## Architecture
- Layer1: templates and static HTML/CSS/JS, six views (overview, analyzer, analytics, dataset, model lab, history).
- Layer2: SQLite database, source XML and processed CSV, figures, fitted model pipelines, predictions, evaluation files.
- Layer3: notebook, config, XML processing, model training, prediction, expert rules, analytics, database and server, tests.

## Reproduce training and notebook
From `Code`: `python Layer3/train.py`, then `python Layer3/evaluate.py` for end-to-end scores. Open `Layer3/DineSense_AI.ipynb` in VS Code Jupyter, select the same environment and Run All. Training selects each winner by validation macro F1, refits on train+validation, evaluates on the held-out internal test. Identical normalized text is grouped to prevent leakage across splits. TF-IDF is fitted only on training data (or train+validation at final refit). Aspect prediction uses multilabel one-vs-rest; sentiment is conditioned on the category. The website uses heuristic clause segmentation and trained aspect predictions, then aspect-conditioned sentiment. Advice is explicit expert rules. No probability or calibration claim.

## Dataset & evaluation
SemEval 2014 Task 4 restaurant portion, supplied Kaggle ZIP: https://www.kaggle.com/datasets/charitarth/semeval-2014-task-4-aspectbasedsentimentanalysis ; official task: https://alt.qcri.org/semeval2014/task4/. Original training XML: 3,041 sentences / 3,713 category-sentiment annotations. Five categories, four polarities. 800 official test sentences have no sentiment gold labels in this archive; Phase B provides category names, used only for unlabeled prediction. The internal 70/15/15 grouped split is not the official benchmark. The legacy handwritten CSV is kept for provenance, not used in training. Dataset redistribution rights are not verified; keep private, review terms before public upload.

See `Layer2/results/metrics.json` for validation and test numbers, `end_to_end.json` for complete aspect+sentiment pair evaluation, `TEST_RESULTS.txt` for tests. Sentiment accuracy is conditional on known gold aspects; end-to-end metrics are separate. Rare conflict labels remain difficult; sarcasm, implicit aspects, multi-aspect clauses and domain shift may fail. English only. Saved local reviews are optional and can be exported or deleted.

## Tests
From Code: `python -m unittest discover -s Layer3/tests -v`. The supplied build executed the notebook and 8 tests including real HTTP fallback requests, input validation, split checks, database and export. Flask runtime and interactive browser layout were not verified in this environment. No paid services.
