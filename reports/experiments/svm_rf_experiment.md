# Svm Rf Experiment

- **Dataset**: featured_startups.csv (80-20 stratified split)
- **Seed**: 42
- **Splits**: train=10667, test=2667

## Model Comparison Table

| Model | Accuracy | ROC-AUC | F1 | Balanced Acc | MCC | Training (s) |
|---|---|---|---|---|---|---|
| Random Forest | 0.6880 | 0.7458 | 0.7141 | 0.6850 | 0.3719 | 28.30 |
| Support Vector Machine | 0.5643 | 0.5816 | 0.6420 | 0.5527 | 0.1131 | 858.05 |

## Tuning Improvements
- **Random Forest**: Accuracy ++0.0285 pp, ROC-AUC ++0.0512
- **Support Vector Machine**: Accuracy ++0.0457 pp, ROC-AUC ++0.0723