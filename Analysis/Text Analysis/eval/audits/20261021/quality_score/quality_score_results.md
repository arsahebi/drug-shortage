# 483 text features vs MarketScan quality_score_v2

Source: `11_quality_score_analysis.py`. Outcome: the vendor's quality score (higher = worse), labeler x exact product, oral solids, five acute APIs dropped. beta = score percentile points per 1 SD of the feature, SEs clustered by plant. Holm over the 17 features within each spec. any_oai is a comparator and is not in the Holm family.

## Cell flow

```
                                                step  n_cells  n_products  n_plants                                                                              note
       cells with a quality_score_v2 (either cohort)      718        58.0       NaN                                                                               NaN
                oral solids, five acute APIs dropped      660        45.0       NaN                                                                               NaN
                        bridged to exactly one plant      367         NaN      74.0                                  0 cells conflict across rows, 293 have no bridge
                 plant has 483 text (text 2018-2022)      210        41.0      37.0 200 cells in 34 products with >= 2 linked plants identify the fixed-effects slope
... and >= 300 switches in both cohorts (vendor bar)      131         NaN      31.0                                                                               NaN
                 plant has 483 text (text 2018-2026)      245        41.0      43.0 236 cells in 35 products with >= 2 linked plants identify the fixed-effects slope
```

## Diagnostics

```
                                                                     check                 value     n            p
                          max distinct score values within a cell x cohort                     1   NaN          NaN
                                              cells scored in both cohorts                   718   NaN          NaN
                                   cells where CCAE and MDCR scores differ                     0   NaN          NaN
              R2 of score on product fixed effects (all scored oral cells)              0.035603 660.0          NaN
                                    product mean score: min / median / max 0.456 / 0.530 / 0.750  45.0          NaN
                  Spearman of score with its own within-product percentile              0.963892 660.0          NaN
    share of cells whose score equals (rank-0.5)/n within product (+-0.01)              0.057576 660.0          NaN
        Spearman(score, CCAE abandonment pct, numerator=coverage_adjusted)              0.445644 539.0 1.170531e-27
Spearman(score, CCAE abandonment pct, numerator=coverage_adjusted_clipped)              0.446725 539.0 8.449359e-28
   Spearman(score, CCAE abandonment pct, numerator=no_coverage_adjustment)              0.562793 539.0 2.353086e-46
```

## text 2018-2022, product FE

```
                          feature  n_cells  n_plants  n_cells_identifying  beta_pct_pts  ci_lo  ci_hi     p  p_holm17  plant_rho  plant_rho_p
         severity_critmajor_share      210        37                  200        -3.037 -6.681  0.607 0.102     1.000     -0.110        0.515
          contamination_llm_share      210        37                  200        -1.435 -6.465  3.595 0.576     1.000     -0.123        0.469
         data_integrity_llm_share      210        37                  200         1.414 -1.920  4.748 0.406     1.000      0.130        0.442
           patient_risk_llm_share      210        37                  200        -2.436 -6.229  1.357 0.208     1.000     -0.084        0.621
          investigation_llm_share      210        37                  200        -0.790 -4.572  2.991 0.682     1.000     -0.124        0.466
          repeat_cross_insp_share      210        37                  200         0.606 -3.659  4.870 0.781     1.000      0.037        0.828
         scope_facilitywide_share      210        37                  200         3.240 -1.335  7.815 0.165     1.000      0.225        0.180
        cultural_root_cause_share      210        37                  200        -1.354 -5.848  3.141 0.555     1.000     -0.169        0.318
vc_laboratorycontrolssystem_share      210        37                  200         2.378 -1.353  6.109 0.212     1.000      0.165        0.330
           vc_qualitysystem_share      210        37                  200        -0.467 -4.426  3.491 0.817     1.000     -0.066        0.699
   n_laboratorycontrolssystem_obs      210        37                  200         0.241 -3.375  3.857 0.896     1.000      0.045        0.792
              n_qualitysystem_obs      210        37                  200        -2.780 -8.099  2.539 0.306     1.000     -0.104        0.538
  joint_labcontrols_qualitysystem      210        37                  200        -1.455 -6.075  3.166 0.537     1.000      0.071        0.675
  joint_labcontrols_dataintegrity      210        37                  200        -0.727 -4.512  3.058 0.707     1.000      0.027        0.873
  joint_contamination_labcontrols      210        37                  200        -2.939 -7.140  1.262 0.170     1.000     -0.004        0.982
   joint_qualitysystem_production      210        37                  200        -1.061 -5.146  3.023 0.611     1.000      0.072        0.671
                multi_domain_insp      210        37                  200        -0.876 -4.532  2.780 0.639     1.000      0.119        0.483
                          any_oai      210        37                  200        -1.434 -5.293  2.425 0.466       NaN     -0.124        0.465
```

## text 2018-2022, no FE

```
                          feature  n_cells  n_plants  n_cells_identifying  beta_pct_pts  ci_lo  ci_hi     p  p_holm17  plant_rho  plant_rho_p
         severity_critmajor_share      210        37                  210        -1.256 -3.751  1.240 0.324     1.000     -0.110        0.515
          contamination_llm_share      210        37                  210        -1.027 -5.284  3.231 0.636     1.000     -0.123        0.469
         data_integrity_llm_share      210        37                  210         1.742 -1.039  4.523 0.220     1.000      0.130        0.442
           patient_risk_llm_share      210        37                  210        -1.616 -4.231  0.999 0.226     1.000     -0.084        0.621
          investigation_llm_share      210        37                  210         0.035 -2.644  2.714 0.980     1.000     -0.124        0.466
          repeat_cross_insp_share      210        37                  210         0.581 -3.588  4.749 0.785     1.000      0.037        0.828
         scope_facilitywide_share      210        37                  210         1.599 -1.525  4.722 0.316     1.000      0.225        0.180
        cultural_root_cause_share      210        37                  210        -1.497 -4.123  1.129 0.264     1.000     -0.169        0.318
vc_laboratorycontrolssystem_share      210        37                  210         2.003 -0.992  4.999 0.190     1.000      0.165        0.330
           vc_qualitysystem_share      210        37                  210        -0.462 -3.206  2.281 0.741     1.000     -0.066        0.699
   n_laboratorycontrolssystem_obs      210        37                  210        -0.039 -3.175  3.097 0.980     1.000      0.045        0.792
              n_qualitysystem_obs      210        37                  210        -1.606 -5.932  2.721 0.467     1.000     -0.104        0.538
  joint_labcontrols_qualitysystem      210        37                  210        -0.292 -3.540  2.957 0.860     1.000      0.071        0.675
  joint_labcontrols_dataintegrity      210        37                  210         0.113 -2.771  2.996 0.939     1.000      0.027        0.873
  joint_contamination_labcontrols      210        37                  210        -1.995 -5.641  1.652 0.284     1.000     -0.004        0.982
   joint_qualitysystem_production      210        37                  210        -0.763 -4.027  2.501 0.647     1.000      0.072        0.671
                multi_domain_insp      210        37                  210        -0.266 -3.167  2.636 0.858     1.000      0.119        0.483
                          any_oai      210        37                  210        -0.938 -4.019  2.144 0.551       NaN     -0.124        0.465
```

## text 2018-2022, product FE, vendor 300-switch bar

```
                          feature  n_cells  n_plants  n_cells_identifying  beta_pct_pts   ci_lo  ci_hi     p  p_holm17  plant_rho  plant_rho_p
         severity_critmajor_share      131        31                  121        -1.460  -6.659  3.740 0.582     1.000     -0.063        0.736
          contamination_llm_share      131        31                  121         0.567  -5.023  6.157 0.842     1.000     -0.070        0.709
         data_integrity_llm_share      131        31                  121         0.582  -3.923  5.087 0.800     1.000      0.083        0.658
           patient_risk_llm_share      131        31                  121         1.044  -4.162  6.250 0.694     1.000     -0.036        0.847
          investigation_llm_share      131        31                  121        -0.135  -5.460  5.190 0.960     1.000     -0.112        0.548
          repeat_cross_insp_share      131        31                  121         0.839  -3.720  5.398 0.718     1.000     -0.051        0.783
         scope_facilitywide_share      131        31                  121         2.335  -3.079  7.749 0.398     1.000      0.135        0.469
        cultural_root_cause_share      131        31                  121         0.981  -3.431  5.393 0.663     1.000      0.015        0.934
vc_laboratorycontrolssystem_share      131        31                  121         1.512  -3.246  6.270 0.533     1.000      0.059        0.752
           vc_qualitysystem_share      131        31                  121         2.211  -2.847  7.270 0.392     1.000      0.227        0.219
   n_laboratorycontrolssystem_obs      131        31                  121         1.064  -4.136  6.263 0.688     1.000     -0.067        0.721
              n_qualitysystem_obs      131        31                  121         1.691  -4.692  8.073 0.604     1.000      0.109        0.559
  joint_labcontrols_qualitysystem      131        31                  121         1.376  -4.401  7.154 0.641     1.000      0.205        0.268
  joint_labcontrols_dataintegrity      131        31                  121         0.290  -5.978  6.558 0.928     1.000      0.013        0.945
  joint_contamination_labcontrols      131        31                  121        -3.193 -10.155  3.770 0.369     1.000     -0.107        0.568
   joint_qualitysystem_production      131        31                  121         0.335  -5.026  5.697 0.902     1.000      0.076        0.686
                multi_domain_insp      131        31                  121        -0.881  -7.056  5.294 0.780     1.000      0.190        0.306
                          any_oai      131        31                  121        -0.813  -5.789  4.163 0.749       NaN     -0.079        0.671
```

## text 2018-2026, product FE

```
                          feature  n_cells  n_plants  n_cells_identifying  beta_pct_pts  ci_lo  ci_hi     p  p_holm17  plant_rho  plant_rho_p
         severity_critmajor_share      245        43                  236        -0.711 -5.185  3.763 0.755     1.000      0.056        0.721
          contamination_llm_share      245        43                  236        -1.284 -5.194  2.626 0.520     1.000     -0.023        0.884
         data_integrity_llm_share      245        43                  236         1.514 -1.760  4.787 0.365     1.000      0.121        0.439
           patient_risk_llm_share      245        43                  236        -0.850 -3.947  2.247 0.591     1.000      0.089        0.569
          investigation_llm_share      245        43                  236         0.027 -4.354  4.408 0.990     1.000     -0.050        0.751
          repeat_cross_insp_share      245        43                  236         0.482 -3.253  4.216 0.800     1.000      0.240        0.121
         scope_facilitywide_share      245        43                  236        -0.657 -5.372  4.058 0.785     1.000     -0.056        0.719
        cultural_root_cause_share      245        43                  236        -2.776 -6.657  1.104 0.161     1.000     -0.237        0.125
vc_laboratorycontrolssystem_share      245        43                  236         3.010 -0.673  6.693 0.109     1.000      0.230        0.138
           vc_qualitysystem_share      245        43                  236        -2.959 -6.781  0.862 0.129     1.000     -0.149        0.340
   n_laboratorycontrolssystem_obs      245        43                  236         0.190 -3.591  3.970 0.922     1.000      0.104        0.508
              n_qualitysystem_obs      245        43                  236        -2.262 -6.917  2.393 0.341     1.000     -0.106        0.499
  joint_labcontrols_qualitysystem      245        43                  236        -0.763 -4.784  3.259 0.710     1.000      0.088        0.573
  joint_labcontrols_dataintegrity      245        43                  236         0.954 -2.372  4.280 0.574     1.000      0.130        0.405
  joint_contamination_labcontrols      245        43                  236        -2.640 -6.351  1.071 0.163     1.000     -0.041        0.795
   joint_qualitysystem_production      245        43                  236        -1.508 -5.707  2.691 0.482     1.000      0.029        0.853
                multi_domain_insp      245        43                  236        -0.376 -3.777  3.024 0.828     1.000      0.165        0.291
                          any_oai      245        43                  236        -0.918 -4.076  2.240 0.569       NaN     -0.120        0.444
```

## text 2018-2026, no FE

```
                          feature  n_cells  n_plants  n_cells_identifying  beta_pct_pts  ci_lo  ci_hi     p  p_holm17  plant_rho  plant_rho_p
         severity_critmajor_share      245        43                  245         0.454 -2.873  3.781 0.789     1.000      0.056        0.721
          contamination_llm_share      245        43                  245        -1.079 -5.328  3.170 0.619     1.000     -0.023        0.884
         data_integrity_llm_share      245        43                  245         1.396 -1.547  4.338 0.353     1.000      0.121        0.439
           patient_risk_llm_share      245        43                  245        -0.131 -2.824  2.562 0.924     1.000      0.089        0.569
          investigation_llm_share      245        43                  245         0.443 -2.824  3.710 0.790     1.000     -0.050        0.751
          repeat_cross_insp_share      245        43                  245         1.341 -2.117  4.799 0.447     1.000      0.240        0.121
         scope_facilitywide_share      245        43                  245        -0.777 -4.388  2.834 0.673     1.000     -0.056        0.719
        cultural_root_cause_share      245        43                  245        -2.619 -5.735  0.497 0.099     1.000     -0.237        0.125
vc_laboratorycontrolssystem_share      245        43                  245         2.063 -0.834  4.961 0.163     1.000      0.230        0.138
           vc_qualitysystem_share      245        43                  245        -2.594 -5.738  0.550 0.106     1.000     -0.149        0.340
   n_laboratorycontrolssystem_obs      245        43                  245        -0.319 -4.347  3.708 0.877     1.000      0.104        0.508
              n_qualitysystem_obs      245        43                  245        -1.568 -5.694  2.558 0.456     1.000     -0.106        0.499
  joint_labcontrols_qualitysystem      245        43                  245        -0.102 -3.692  3.488 0.956     1.000      0.088        0.573
  joint_labcontrols_dataintegrity      245        43                  245         1.302 -1.829  4.433 0.415     1.000      0.130        0.405
  joint_contamination_labcontrols      245        43                  245        -1.709 -5.217  1.799 0.340     1.000     -0.041        0.795
   joint_qualitysystem_production      245        43                  245        -1.279 -5.150  2.591 0.517     1.000      0.029        0.853
                multi_domain_insp      245        43                  245         0.303 -2.933  3.539 0.854     1.000      0.165        0.291
                          any_oai      245        43                  245        -0.979 -3.736  1.778 0.487       NaN     -0.120        0.444
```
