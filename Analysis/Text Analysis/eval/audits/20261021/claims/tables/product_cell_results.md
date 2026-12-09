# Product-cell analysis: 483 text vs within-product patient outcomes

Unit: labeler x exact product (oral solids), bridged to one plant. Outcome: percentile
among all labelers of the same product (higher = worse), 2016Q3-2022Q4, >= 300 switches.
beta = percentile points per 1 SD of the exposure, product fixed effects, SEs clustered
by plant. Holm over H1-H4 on the primary outcome. plant_rho = Spearman, one row per plant.

## Text window 2018-2022

                        outcome             exposure  n_cells  n_plants  beta_pct_pts   ci_lo  ci_hi     p  p_holm  plant_rho  plant_rho_p
        abandonment (CCAE+MDCR)            lab_share      136        31         9.945   3.383 16.508 0.003   0.009      0.401        0.025
        abandonment (CCAE+MDCR)             di_share      136        31        11.697   5.240 18.154 0.000   0.002      0.351        0.053
        abandonment (CCAE+MDCR)   product_test_share      136        31         4.527  -3.731 12.785 0.283   0.560      0.112        0.550
        abandonment (CCAE+MDCR) H4 product_test x MR      136        31        -7.183 -20.210  5.843 0.280   0.560      0.112        0.550
        abandonment (CCAE+MDCR)      critmajor_share      136        31         0.118 -10.934 11.169 0.983     NaN     -0.055        0.767
        abandonment (CCAE+MDCR)              any_oai      136        31        -3.773 -10.802  3.256 0.293     NaN     -0.032        0.865
             net ER (CCAE+MDCR)            lab_share      136        31         2.881  -0.249  6.010 0.071     NaN      0.300        0.101
             net ER (CCAE+MDCR)             di_share      136        31         0.450  -2.363  3.263 0.754     NaN     -0.172        0.355
             net ER (CCAE+MDCR)   product_test_share      136        31         0.541  -2.327  3.409 0.712     NaN     -0.039        0.834
             net ER (CCAE+MDCR) H4 product_test x MR      136        31         4.460  -3.786 12.705 0.289     NaN     -0.039        0.834
             net ER (CCAE+MDCR)      critmajor_share      136        31        -0.699  -3.762  2.365 0.655     NaN     -0.109        0.561
             net ER (CCAE+MDCR)              any_oai      136        31        -3.269  -7.198  0.661 0.103     NaN     -0.222        0.229
net failure-mode dx (CCAE+MDCR)            lab_share      136        31         0.851  -3.348  5.050 0.691     NaN      0.144        0.439
net failure-mode dx (CCAE+MDCR)             di_share      136        31        -0.923  -4.817  2.971 0.642     NaN     -0.103        0.582
net failure-mode dx (CCAE+MDCR)   product_test_share      136        31        -0.208  -4.479  4.063 0.924     NaN     -0.214        0.248
net failure-mode dx (CCAE+MDCR) H4 product_test x MR      136        31         1.888  -6.482 10.257 0.658     NaN     -0.214        0.248
net failure-mode dx (CCAE+MDCR)      critmajor_share      136        31         0.680  -3.668  5.028 0.759     NaN     -0.122        0.512
net failure-mode dx (CCAE+MDCR)              any_oai      136        31        -0.825  -6.465  4.815 0.774     NaN     -0.262        0.154
        abandonment (CCAE only)            lab_share      181        36         9.515   1.559 17.472 0.019     NaN      0.221        0.196
        abandonment (CCAE only)             di_share      181        36         8.137   0.191 16.082 0.045     NaN      0.210        0.220
        abandonment (CCAE only)   product_test_share      181        36         2.929  -5.855 11.712 0.513     NaN      0.005        0.975
        abandonment (CCAE only) H4 product_test x MR      181        36        -9.514 -23.066  4.037 0.169     NaN      0.005        0.975
        abandonment (CCAE only)      critmajor_share      181        36        -2.823 -14.909  9.264 0.647     NaN     -0.191        0.264
        abandonment (CCAE only)              any_oai      181        36        -4.270 -11.487  2.947 0.246     NaN     -0.133        0.440

## Text window 2018-2026 (sensitivity)

                        outcome             exposure  n_cells  n_plants  beta_pct_pts   ci_lo  ci_hi     p  p_holm  plant_rho  plant_rho_p
        abandonment (CCAE+MDCR)            lab_share      161        37         7.779   0.342 15.215 0.040   0.161      0.250        0.136
        abandonment (CCAE+MDCR)             di_share      161        37         5.925  -0.395 12.246 0.066   0.198      0.175        0.302
        abandonment (CCAE+MDCR)   product_test_share      161        37         3.416  -4.458 11.290 0.395   0.602      0.088        0.605
        abandonment (CCAE+MDCR) H4 product_test x MR      161        37        -7.161 -20.724  6.402 0.301   0.602      0.088        0.605
        abandonment (CCAE+MDCR)      critmajor_share      161        37        -4.797 -10.715  1.121 0.112     NaN     -0.192        0.254
        abandonment (CCAE+MDCR)              any_oai      161        37        -3.032  -8.319  2.254 0.261     NaN     -0.011        0.947
             net ER (CCAE+MDCR)            lab_share      161        37        -1.895  -7.894  4.104 0.536     NaN     -0.054        0.751
             net ER (CCAE+MDCR)             di_share      161        37         1.778  -3.655  7.211 0.521     NaN      0.014        0.935
             net ER (CCAE+MDCR)   product_test_share      161        37        -1.575  -6.168  3.019 0.502     NaN     -0.216        0.200
             net ER (CCAE+MDCR) H4 product_test x MR      161        37         4.785  -4.558 14.128 0.316     NaN     -0.216        0.200
             net ER (CCAE+MDCR)      critmajor_share      161        37        -2.225  -8.146  3.697 0.462     NaN      0.000        0.999
             net ER (CCAE+MDCR)              any_oai      161        37        -1.968  -6.954  3.018 0.439     NaN     -0.068        0.688
net failure-mode dx (CCAE+MDCR)            lab_share      161        37        -2.495  -7.333  2.342 0.312     NaN     -0.127        0.453
net failure-mode dx (CCAE+MDCR)             di_share      161        37        -1.474  -6.083  3.135 0.531     NaN     -0.060        0.724
net failure-mode dx (CCAE+MDCR)   product_test_share      161        37         0.294  -4.312  4.899 0.901     NaN     -0.159        0.348
net failure-mode dx (CCAE+MDCR) H4 product_test x MR      161        37         0.813  -8.247  9.874 0.860     NaN     -0.159        0.348
net failure-mode dx (CCAE+MDCR)      critmajor_share      161        37         1.143  -3.216  5.501 0.607     NaN      0.016        0.926
net failure-mode dx (CCAE+MDCR)              any_oai      161        37        -0.995  -5.395  3.405 0.658     NaN     -0.199        0.236
        abandonment (CCAE only)            lab_share      208        42         6.727  -2.001 15.455 0.131     NaN      0.115        0.469
        abandonment (CCAE only)             di_share      208        42         5.293  -1.592 12.177 0.132     NaN      0.113        0.474
        abandonment (CCAE only)   product_test_share      208        42         0.045  -8.860  8.951 0.992     NaN     -0.093        0.557
        abandonment (CCAE only) H4 product_test x MR      208        42       -12.358 -26.371  1.655 0.084     NaN     -0.093        0.557
        abandonment (CCAE only)      critmajor_share      208        42        -4.865 -12.467  2.737 0.210     NaN     -0.146        0.355
        abandonment (CCAE only)              any_oai      208        42        -3.511 -10.037  3.016 0.292     NaN     -0.083        0.601

## Text window replication: text 2018-2022 -> CCAE 2023-24

                outcome           exposure  n_cells  n_plants  beta_pct_pts   ci_lo  ci_hi     p  p_holm  plant_rho  plant_rho_p
abandonment (CCAE only)          lab_share      156        31         2.503  -5.173 10.179 0.523     NaN      0.174        0.348
abandonment (CCAE only)           di_share      156        31         1.999  -7.910 11.908 0.693     NaN     -0.023        0.900
abandonment (CCAE only) product_test_share      156        31        -4.698 -10.504  1.107 0.113     NaN     -0.228        0.217
abandonment (CCAE only)    critmajor_share      156        31        -3.035 -11.552  5.481 0.485     NaN     -0.171        0.357
abandonment (CCAE only)            any_oai      156        31        -4.763 -10.933  1.407 0.130     NaN     -0.087        0.640

## Text window replication: text 2023-2026 -> CCAE 2023-24

                outcome           exposure  n_cells  n_plants  beta_pct_pts   ci_lo  ci_hi     p  p_holm  plant_rho  plant_rho_p
abandonment (CCAE only)          lab_share      129        27        -8.754 -18.678  1.171 0.084     NaN     -0.190        0.344
abandonment (CCAE only)           di_share      129        27        -5.063 -15.043  4.917 0.320     NaN      0.000        0.999
abandonment (CCAE only) product_test_share      129        27        -0.956 -12.988 11.076 0.876     NaN     -0.161        0.423
abandonment (CCAE only)    critmajor_share      129        27        -2.090 -13.849  9.668 0.727     NaN      0.231        0.246
abandonment (CCAE only)            any_oai      129        27         0.656  -2.785  4.097 0.709     NaN     -0.091        0.652

## H1/H2 robustness (text 2018-2022, primary outcome)

 exposure                                   check   value
lab_share   plant permutation (2000), two-sided p  0.0085
lab_share             CCAE only, same cells: beta 10.8727
lab_share             MDCR only, same cells: beta  9.0180
lab_share    leave out ATORVASTATIN CALCIUM: beta  6.4424
lab_share leave out BUPROPION HYDROCHLORIDE: beta  9.8253
lab_share              leave out LISINOPRIL: beta  9.7916
lab_share leave out METFORMIN HYDROCHLORIDE: beta 10.3074
lab_share    leave out METOPROLOL SUCCINATE: beta 10.6565
lab_share     leave out METOPROLOL TARTRATE: beta 10.0544
lab_share     leave out PANTOPRAZOLE SODIUM: beta 11.2377
lab_share      leave out POTASSIUM CHLORIDE: beta 10.2657
lab_share              leave out TACROLIMUS: beta 10.0784
 di_share   plant permutation (2000), two-sided p  0.0010
 di_share             CCAE only, same cells: beta 11.2753
 di_share             MDCR only, same cells: beta 12.1194
 di_share    leave out ATORVASTATIN CALCIUM: beta  4.6319
 di_share leave out BUPROPION HYDROCHLORIDE: beta 12.0908
 di_share              leave out LISINOPRIL: beta 11.6505
 di_share leave out METFORMIN HYDROCHLORIDE: beta 12.6751
 di_share    leave out METOPROLOL SUCCINATE: beta 13.4879
 di_share     leave out METOPROLOL TARTRATE: beta 11.7252
 di_share     leave out PANTOPRAZOLE SODIUM: beta 12.4332
 di_share      leave out POTASSIUM CHLORIDE: beta 12.2370
 di_share              leave out TACROLIMUS: beta 11.8355
