# DineSense AI V2.0 — migration audit (2026-12-16)

The student supplied the newer `DineSense_AI_SFP.zip` and it was inspected independently. This branch still contains the earlier runnable educational implementation; this document is a migration record, not a claim that V2.0 is already uploaded.

## Verified changes in the supplied package

- Three-layer architecture: Layer1 templates/static, Layer2 dataset/database/models/figures/predictions/results, Layer3 notebook/training/evaluation/inference/analytics/server/tests.
- SemEval 2014 restaurant data: 3,041 training sentences, 3,713 annotated aspect-sentiment pairs and 800 official test sentences without sentiment gold labels in the supplied archive.
- Trained multilabel aspect detection and aspect-conditioned sentiment; both selected Linear SVM on validation macro F1 against Logistic Regression and Multinomial Naive Bayes.
- Supplied internal held-out test: aspect macro F1 0.790027; sentiment accuracy 0.665480 and macro F1 0.489271 (with known aspects); end-to-end micro F1 0.554850. These are not official benchmark test scores.
- SQLite optional local review history, updated 19-cell notebook (9 code cells), updated report and presentation.
- Eight supplied tests were independently rerun and passed using Python 3.13.5 and scikit-learn 1.8.0; JavaScript syntax check passed. Flask-specific execution and interactive browser layout remain unverified.

## Migration status

The complete latest package has been cleaned locally, with virtual environment executables, bytecode caches and existing review-history database removed. The new archive and model/document binaries are not committed here. The source dataset notice and `.gitignore` explicitly state that redistribution rights are unverified and exclude dataset/derived review files from Git; this is a public repository. Review distribution rights or choose a private repository before full migration. Keep the current implementation intact until the complete replacement can be transferred; do not mix incompatible old and new models.
