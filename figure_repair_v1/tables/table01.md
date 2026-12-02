# Table 1: Participant Flow, Inclusion/Exclusion Criteria, and Benchmark Demographics

| Cohort Stage / Parameter                    | Value / Count | Percentage (%) | Details & Operational Criteria                                                                                             |
| ------------------------------------------- | ------------- | -------------- | -------------------------------------------------------------------------------------------------------------------------- |
| Total Participants Requested                | 109           | 100.00%        | Subjects S001 through S109 requested from PhysioNet EEGMMIDB                                                               |
| Stage 1 Automated Preprocessing QC Passed   | 106           | 97.25%         | Continuous recording integrity, 64-channel 10-20 montage, bandpass filtering                                               |
| Stage 1 Automated Preprocessing QC Excluded | 3             | 2.75%          | S044 (>15% bad ch: 18.75%), S069 (>15% bad ch: 18.75%), S091 (100% trials dropped by 800 µV ceiling)                       |
| Stage 2 Trial Count Eligibility Passed      | 105           | 96.33%         | Minimum trial count threshold: min_trials >= 30, balanced classes                                                          |
| Stage 2 Trial Count Eligibility Excluded    | 1             | 0.92%          | S086 (only 24 valid trials retained < 30 trial minimum; class 0: 13, class 1: 11)                                          |
| Final Evaluated Benchmark Cohort            | 105           | 96.33%         | Evaluated across D3, D1m, D1s, and P1 validation designs                                                                   |
| Total Motor Imagery Trials Analyzed         | 4,663         | -              | Mean 44.41 ± 2.12 trials/subject (range 34–57)                                                                             |
| Experimental Task Classes                   | 2             | -              | Left fist (Class 0 / T1) vs. Right fist (Class 1 / T2)                                                                     |
| Acquisition Runs Evaluated                  | 3             | -              | Runs 4, 8, 12 (independent experimental recording runs per participant)                                                    |
| Native 160.0 Hz Hardware Sampling           | 102           | 97.14%         | 102 participants sampled at native 160.0 Hz (640 samples per 4.0s epoch)                                                   |
| Native 128.0 Hz Hardware Sampling           | 3             | 2.86%          | 3 participants (S088, S092, S100) sampled at native 128.0 Hz (512 samples/epoch); 100% evaluable via dynamic filter design |
| Historical Draft Error Refutation           | Verified      | -              | Historical draft line 95 erroneously claimed S088, S092, S100, S104 excluded. All 4 verified present and fully analyzed.   |

