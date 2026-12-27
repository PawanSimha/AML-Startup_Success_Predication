# Model Safety Audit Report

**Date:** 2026-12-26 12:38:39
**Status:** ALL CHECKS PASSED
**Summary:** 52/52 checks passed, 0 failed

---

## Artifact Checksums

| Artifact | SHA256 Checksum |
|----------|-----------------|
| `artifacts\feature_builder.pkl` | `4d135b2bd0f237e2...` |
| `artifacts\feature_metadata.json` | `19160240722967ff...` |
| `artifacts\feature_selector.pkl` | `69009650a253536c...` |
| `artifacts\label_encoder.pkl` | `18504579ee551995...` |
| `artifacts\preprocessor.pkl` | `5bda08977592760e...` |
| `artifacts\scaler.pkl` | `b77d6e683f794755...` |
| `models\best_model\model.joblib` | `18eda3239305020b...` |
| `models\metadata.json` | `f4ba1c4374286dab...` |

---

## Audit Results

| # | Check | Result | Detail |
|---|-------|--------|--------|
| 1 | Artifact exists: preprocessor.pkl | :white_check_mark: | C:\Users\pawan\SNPSU\All the Projects\Completed Projects\3rd Sem - MCA - SNPSU\AML - Startup Success Predication\artifacts\preprocessor.pkl |
| 2 | Artifact exists: feature_builder.pkl | :white_check_mark: | C:\Users\pawan\SNPSU\All the Projects\Completed Projects\3rd Sem - MCA - SNPSU\AML - Startup Success Predication\artifacts\feature_builder.pkl |
| 3 | Artifact exists: scaler.pkl | :white_check_mark: | C:\Users\pawan\SNPSU\All the Projects\Completed Projects\3rd Sem - MCA - SNPSU\AML - Startup Success Predication\artifacts\scaler.pkl |
| 4 | Artifact exists: feature_selector.pkl | :white_check_mark: | C:\Users\pawan\SNPSU\All the Projects\Completed Projects\3rd Sem - MCA - SNPSU\AML - Startup Success Predication\artifacts\feature_selector.pkl |
| 5 | Artifact exists: label_encoder.pkl | :white_check_mark: | C:\Users\pawan\SNPSU\All the Projects\Completed Projects\3rd Sem - MCA - SNPSU\AML - Startup Success Predication\artifacts\label_encoder.pkl |
| 6 | Artifact exists: feature_metadata.json | :white_check_mark: | C:\Users\pawan\SNPSU\All the Projects\Completed Projects\3rd Sem - MCA - SNPSU\AML - Startup Success Predication\artifacts\feature_metadata.json |
| 7 | Artifact exists: model.joblib | :white_check_mark: | C:\Users\pawan\SNPSU\All the Projects\Completed Projects\3rd Sem - MCA - SNPSU\AML - Startup Success Predication\models\best_model\model.joblib |
| 8 | Artifact exists: metadata.json | :white_check_mark: | C:\Users\pawan\SNPSU\All the Projects\Completed Projects\3rd Sem - MCA - SNPSU\AML - Startup Success Predication\models\metadata.json |
| 9 | Preprocessor loads | :white_check_mark: | Preprocessor |
| 10 | Preprocessor has transformer | :white_check_mark: | transformer=ColumnTransformer |
| 11 | Preprocessor numeric_features | :white_check_mark: | ['funding_total_usd', 'funding_rounds'] |
| 12 | Preprocessor categorical_features | :white_check_mark: | ['category_list', 'country_code', 'state_code', 'region'] |
| 13 | Numeric pipeline has StandardScaler | :white_check_mark: | Pipeline(steps=[('scaler', StandardScaler())]) |
| 14 | Categorical pipeline has OrdinalEncoder | :white_check_mark: | Pipeline(steps=[('ordinal',
                 OrdinalEncoder(handle_unknown='use_encoded_value',
                                unknown_value=-1))]) |
| 15 | OrdinalEncoder fitted (categories exist) | :white_check_mark: | 4 categorical features: [['are', 'arg', 'aus'], ['1', '10', '11'], ['aarhus', 'aberdeen', 'accra'], ['3d', '3d printing', '3d technology']] |
| 16 | Scaler loads | :white_check_mark: | StandardScaler |
| 17 | Scaler fitted on 15 features | :white_check_mark: | n_features_in_=15 (expected 15) |
| 18 | Scaler has non-NaN means | :white_check_mark: | mean_ shape=(15,) |
| 19 | Scaler has non-NaN scales | :white_check_mark: | scale_ shape=(15,) |
| 20 | Label encoder loads | :white_check_mark: | OrdinalEncoder |
| 21 | Label encoder has 4 feature categories | :white_check_mark: | [80, 199, 549, 475] |
| 22 | Feature metadata loads | :white_check_mark: | 17 keys |
| 23 | feature_order has 15 features | :white_check_mark: | ['funding_total_usd', 'funding_rounds', 'company_age_years', 'time_to_first_funding_days', 'funding_duration_days', 'funding_duration_years', 'avg_funding_per_round', 'funding_frequency', 'funding_tot |
| 24 | All required metadata fields present | :white_check_mark: | 13 fields OK |
| 25 | imputation_values present | :white_check_mark: | {'funding_total_usd': 5800000.0, 'funding_rounds': 1.0} |
| 26 | global_success_rate present | :white_check_mark: | 0.5322 |
| 27 | industry_success_rate populated | :white_check_mark: | 474 industries |
| 28 | Feature selector loads | :white_check_mark: | FeatureSelector |
| 29 | Feature selector has result | :white_check_mark: | recommended_features=['category_list', 'funding_total_usd', 'country_code', 'state_code', 'region']... |
| 30 | Best model loads | :white_check_mark: | XGBClassifier |
| 31 | Model expects 15 features | :white_check_mark: | n_features_in_=15 (expected 15) |
| 32 | Model predict_proba works | :white_check_mark: | probability=0.5096 |
| 33 | Models metadata loads | :white_check_mark: | 6 models |
| 34 | Best model metrics present | :white_check_mark: | {'roc_auc': 0.8146, 'f1': 0.764, 'accuracy': 0.7405} |
| 35 | Best model ROC AUC >= 0.8 | :white_check_mark: | roc_auc=0.8146 |
| 36 | feature_metadata.best_model == models best_model | :white_check_mark: | artifacts says 'xgboost', models says 'xgboost' |
| 37 | No target/identifier columns leaked as features | :white_check_mark: | 4/4 checks passed: status not in feature_order; success not in feature_order; permalink not in feature_order; name not in feature_order |
| 38 | Required inference columns don't include target | :white_check_mark: | required_inference_columns=['funding_total_usd', 'funding_rounds', 'country_code', 'category_list', 'state_code', 'region', 'founded_at', 'first_funding_at', 'last_funding_at'] |
| 39 | FeatureBuilder loads | :white_check_mark: | FeatureBuilder |
| 40 | FeatureBuilder has feature descriptions | :white_check_mark: | 9 engineered features |
| 41 | InferencePipeline loads | :white_check_mark: | model=best_model |
| 42 | Pipeline model_name matches BEST_MODEL_NAME | :white_check_mark: | best_model |
| 43 | Pipeline preprocessor loaded | :white_check_mark: | Preprocessor |
| 44 | Pipeline feature_builder loaded | :white_check_mark: | FeatureBuilder |
| 45 | Pipeline scaler loaded | :white_check_mark: | StandardScaler |
| 46 | Pipeline model loaded | :white_check_mark: | XGBClassifier |
| 47 | Pipeline has 15 model_features | :white_check_mark: | ['funding_total_usd', 'funding_rounds', 'company_age_years', 'time_to_first_funding_days', 'funding_duration_days', 'funding_duration_years', 'avg_funding_per_round', 'funding_frequency', 'funding_tot |
| 48 | Pipeline predict_proba works | :white_check_mark: | probability=0.2145 |
| 49 | Pipeline explain works | :white_check_mark: | keys=['success_probability', 'shap_values', 'intelligence'] |
| 50 | Intelligence health_score > 0 | :white_check_mark: | startup_health_score=34 |
| 51 | Intelligence has recommendations | :white_check_mark: | ['Diversify investor base before Series B', 'Accelerate product milestones to offset time-to-exit risk', 'Expand to seco |
| 52 | feature_metadata order == model_features | :white_check_mark: | match=True |

---

## Conclusion

**ALL CHECKS PASSED - Model is safe for production.**

_52/52 checks passing._
