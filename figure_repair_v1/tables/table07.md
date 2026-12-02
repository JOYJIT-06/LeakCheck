# Table 7: BCa Bootstrap Resampling Parameters, Confidence Intervals, and Convergence

| Contrast                             | Bootstrap Resamples B | Resample Matrix Hash | Estimator Type                | Point Estimate (pp) | 95% BCa Lower Bound (pp) | 95% BCa Upper Bound (pp) | Confidence Margin Width (pp) | CI Method        | Deterministic Seed |
| ------------------------------------ | --------------------- | -------------------- | ----------------------------- | ------------------- | ------------------------ | ------------------------ | ---------------------------- | ---------------- | ------------------ |
| D1s − D3 (Size-Matched Headline)     | 10,000                | 2aeb5c4176b5ef7e     | Hodges-Lehmann Location Shift | -5.65               | -7.33                    | -3.82                    | 3.51                         | BCa (Efron 1987) | 42                 |
| D1m − D3 (k-Matched Random)          | 10,000                | 2aeb5c4176b5ef7e     | Hodges-Lehmann Location Shift | -5.78               | -7.56                    | -4.00                    | 3.56                         | BCa (Efron 1987) | 42                 |
| D1m − D1s (Trial Partition Confound) | 10,000                | 2aeb5c4176b5ef7e     | Hodges-Lehmann Location Shift | -0.20               | -0.73                    | +0.33                    | 1.07                         | BCa (Efron 1987) | 42                 |
| P1 − D3 (Global Supervised Leakage)  | 10,000                | 2aeb5c4176b5ef7e     | Hodges-Lehmann Location Shift | +22.22              | +18.99                   | +24.90                   | 5.91                         | BCa (Efron 1987) | 42                 |

