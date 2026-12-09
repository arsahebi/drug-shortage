# Product-cell analysis: all 17 fixed text features

Plant mean of the 17 step02 features over 2018-2022 inspections (all observations). Same
unit, outcome and model as product_cell_results.md. Holm over the 17 within each window.

## main 2016Q3-2022Q4, both cohorts

                          feature  n_cells  n_plants  beta_pct_pts   ci_lo  ci_hi     p  p_holm17  plant_rho
         severity_critmajor_share      136        31         0.994 -10.277 12.266 0.863     1.000      0.046
          contamination_llm_share      136        31        -2.639  -9.607  4.329 0.458     1.000     -0.074
         data_integrity_llm_share      136        31        12.505   6.702 18.308 0.000     0.000      0.354
           patient_risk_llm_share      136        31        -3.373 -10.218  3.472 0.334     1.000     -0.084
          investigation_llm_share      136        31         1.784  -9.348 12.917 0.753     1.000      0.015
          repeat_cross_insp_share      136        31        -4.028 -10.520  2.465 0.224     1.000     -0.280
         scope_facilitywide_share      136        31        -2.660  -9.461  4.142 0.443     1.000      0.087
        cultural_root_cause_share      136        31        -1.567 -11.990  8.855 0.768     1.000     -0.145
vc_laboratorycontrolssystem_share      136        31         9.941   3.311 16.571 0.003     0.046      0.375
           vc_qualitysystem_share      136        31        -8.066 -12.945 -3.187 0.001     0.018     -0.350
   n_laboratorycontrolssystem_obs      136        31         0.857  -7.761  9.474 0.846     1.000      0.267
              n_qualitysystem_obs      136        31       -10.823 -16.608 -5.037 0.000     0.004     -0.350
  joint_labcontrols_qualitysystem      136        31        -7.804 -14.645 -0.962 0.025     0.305     -0.110
  joint_labcontrols_dataintegrity      136        31         5.502  -3.452 14.456 0.228     1.000      0.239
  joint_contamination_labcontrols      136        31        -4.837 -12.077  2.404 0.190     1.000     -0.011
   joint_qualitysystem_production      136        31        -7.780 -13.023 -2.538 0.004     0.047     -0.199
                multi_domain_insp      136        31        -5.896 -13.754  1.961 0.141     1.000      0.066
                          any_oai      136        31        -3.773 -10.802  3.256 0.293       NaN     -0.032

## half A 2016Q3-2019Q4, both cohorts

                          feature  n_cells  n_plants  beta_pct_pts   ci_lo  ci_hi     p  p_holm17  plant_rho
         severity_critmajor_share       88        27         0.143 -11.140 11.427 0.980     1.000      0.042
          contamination_llm_share       88        27         4.788  -4.086 13.662 0.290     1.000      0.149
         data_integrity_llm_share       88        27         3.078  -6.450 12.606 0.527     1.000      0.282
           patient_risk_llm_share       88        27        -1.272  -9.967  7.423 0.774     1.000     -0.054
          investigation_llm_share       88        27         5.273  -6.901 17.446 0.396     1.000      0.155
          repeat_cross_insp_share       88        27        -3.592 -10.164  2.979 0.284     1.000     -0.176
         scope_facilitywide_share       88        27        -2.860 -11.565  5.845 0.520     1.000      0.168
        cultural_root_cause_share       88        27        -6.822 -12.210 -1.433 0.013     0.209     -0.110
vc_laboratorycontrolssystem_share       88        27         2.751  -6.791 12.292 0.572     1.000      0.246
           vc_qualitysystem_share       88        27        -8.284 -13.032 -3.536 0.001     0.011     -0.224
   n_laboratorycontrolssystem_obs       88        27         4.153  -5.401 13.706 0.394     1.000      0.433
              n_qualitysystem_obs       88        27        -2.885 -11.889  6.120 0.530     1.000     -0.013
  joint_labcontrols_qualitysystem       88        27         1.011 -10.443 12.466 0.863     1.000      0.207
  joint_labcontrols_dataintegrity       88        27         1.956  -8.447 12.359 0.712     1.000      0.313
  joint_contamination_labcontrols       88        27         4.154  -3.005 11.314 0.255     1.000      0.382
   joint_qualitysystem_production       88        27         1.277  -6.908  9.461 0.760     1.000      0.094
                multi_domain_insp       88        27         3.011  -6.464 12.485 0.533     1.000      0.457
                          any_oai       88        27         0.001  -9.017  9.019 1.000       NaN      0.061

## half B 2020Q1-2022Q4, both cohorts

                          feature  n_cells  n_plants  beta_pct_pts   ci_lo  ci_hi     p  p_holm17  plant_rho
         severity_critmajor_share      111        30         3.395  -5.666 12.456 0.463     1.000      0.228
          contamination_llm_share      111        30        -4.978 -10.468  0.512 0.076     0.604     -0.097
         data_integrity_llm_share      111        30        12.920   8.284 17.556 0.000     0.000      0.566
           patient_risk_llm_share      111        30        -1.202  -8.401  5.998 0.744     1.000      0.053
          investigation_llm_share      111        30         3.943  -5.017 12.903 0.388     1.000      0.313
          repeat_cross_insp_share      111        30        -3.992  -9.054  1.070 0.122     0.855     -0.173
         scope_facilitywide_share      111        30        -5.601  -9.954 -1.247 0.012     0.140     -0.253
        cultural_root_cause_share      111        30        -1.138 -12.696 10.420 0.847     1.000     -0.084
vc_laboratorycontrolssystem_share      111        30        10.598   4.888 16.308 0.000     0.004      0.491
           vc_qualitysystem_share      111        30        -7.636 -12.584 -2.687 0.002     0.035     -0.185
   n_laboratorycontrolssystem_obs      111        30         0.911  -8.997 10.818 0.857     1.000      0.222
              n_qualitysystem_obs      111        30       -10.102 -16.863 -3.341 0.003     0.044     -0.269
  joint_labcontrols_qualitysystem      111        30        -7.286 -14.551 -0.022 0.049     0.493     -0.137
  joint_labcontrols_dataintegrity      111        30         6.229  -3.123 15.581 0.192     1.000      0.345
  joint_contamination_labcontrols      111        30        -6.721 -13.013 -0.429 0.036     0.399     -0.284
   joint_qualitysystem_production      111        30        -8.632 -13.547 -3.716 0.001     0.009     -0.219
                multi_domain_insp      111        30        -7.186 -14.840  0.467 0.066     0.591     -0.141
                          any_oai      111        30        -2.820  -7.661  2.021 0.254       NaN     -0.021

## CCAE 7q 2019Q1-2020Q3

                          feature  n_cells  n_plants  beta_pct_pts   ci_lo  ci_hi     p  p_holm17  plant_rho
         severity_critmajor_share      119        31         4.184  -8.707 17.075 0.525     1.000     -0.038
          contamination_llm_share      119        31         1.381 -10.474 13.235 0.819     1.000      0.123
         data_integrity_llm_share      119        31         2.863  -5.983 11.709 0.526     1.000      0.014
           patient_risk_llm_share      119        31        -1.098 -12.540 10.345 0.851     1.000     -0.045
          investigation_llm_share      119        31        -7.223 -18.969  4.522 0.228     1.000     -0.324
          repeat_cross_insp_share      119        31        -5.840 -13.126  1.447 0.116     1.000     -0.257
         scope_facilitywide_share      119        31        -7.638 -15.834  0.558 0.068     1.000     -0.149
        cultural_root_cause_share      119        31        -3.815 -10.166  2.535 0.239     1.000     -0.094
vc_laboratorycontrolssystem_share      119        31         5.887  -4.979 16.754 0.288     1.000      0.176
           vc_qualitysystem_share      119        31        -8.256 -14.771 -1.741 0.013     0.221     -0.156
   n_laboratorycontrolssystem_obs      119        31         1.588 -12.032 15.207 0.819     1.000      0.288
              n_qualitysystem_obs      119        31        -6.717 -16.182  2.748 0.164     1.000     -0.126
  joint_labcontrols_qualitysystem      119        31         1.062 -10.681 12.805 0.859     1.000      0.196
  joint_labcontrols_dataintegrity      119        31         0.603 -11.203 12.408 0.920     1.000      0.041
  joint_contamination_labcontrols      119        31         0.834 -10.385 12.052 0.884     1.000      0.108
   joint_qualitysystem_production      119        31        -5.367 -14.432  3.698 0.246     1.000      0.040
                multi_domain_insp      119        31         1.253  -9.015 11.521 0.811     1.000      0.239
                          any_oai      119        31         3.412  -8.474 15.299 0.574       NaN      0.115

## CCAE 7q 2021Q1-2022Q3

                          feature  n_cells  n_plants  beta_pct_pts   ci_lo  ci_hi     p  p_holm17  plant_rho
         severity_critmajor_share      135        32        -1.364  -9.653  6.924 0.747     1.000     -0.073
          contamination_llm_share      135        32        -5.606 -12.336  1.124 0.103     1.000     -0.260
         data_integrity_llm_share      135        32         3.692  -1.118  8.502 0.133     1.000      0.093
           patient_risk_llm_share      135        32        -4.164 -10.496  2.168 0.197     1.000     -0.094
          investigation_llm_share      135        32        -1.525 -10.372  7.322 0.735     1.000     -0.097
          repeat_cross_insp_share      135        32        -4.058  -9.917  1.801 0.175     1.000     -0.116
         scope_facilitywide_share      135        32        -2.150  -4.909  0.609 0.127     1.000     -0.192
        cultural_root_cause_share      135        32         0.514  -4.877  5.905 0.852     1.000      0.032
vc_laboratorycontrolssystem_share      135        32         3.297  -2.236  8.831 0.243     1.000      0.196
           vc_qualitysystem_share      135        32        -3.880  -8.058  0.299 0.069     1.000     -0.347
   n_laboratorycontrolssystem_obs      135        32        -4.315 -10.241  1.612 0.154     1.000      0.023
              n_qualitysystem_obs      135        32        -8.928 -12.750 -5.106 0.000     0.000     -0.428
  joint_labcontrols_qualitysystem      135        32        -8.001 -13.362 -2.639 0.003     0.055     -0.420
  joint_labcontrols_dataintegrity      135        32        -1.778  -9.400  5.844 0.648     1.000     -0.071
  joint_contamination_labcontrols      135        32        -5.196 -11.905  1.514 0.129     1.000     -0.167
   joint_qualitysystem_production      135        32        -5.629 -12.333  1.075 0.100     1.000     -0.188
                multi_domain_insp      135        32        -6.114 -12.759  0.532 0.071     1.000     -0.249
                          any_oai      135        32        -4.862 -10.977  1.254 0.119       NaN     -0.305

## CCAE 7q 2023Q1-2024Q3 (replication)

                          feature  n_cells  n_plants  beta_pct_pts   ci_lo  ci_hi     p  p_holm17  plant_rho
         severity_critmajor_share      156        31        -3.895 -12.196  4.406 0.358     1.000     -0.090
          contamination_llm_share      156        31        -1.300  -7.371  4.771 0.675     1.000      0.006
         data_integrity_llm_share      156        31         2.530  -6.889 11.948 0.599     1.000     -0.024
           patient_risk_llm_share      156        31         4.379  -0.707  9.465 0.092     1.000      0.281
          investigation_llm_share      156        31        -2.564 -10.055  4.928 0.502     1.000      0.037
          repeat_cross_insp_share      156        31        -5.625 -11.592  0.341 0.065     0.905     -0.229
         scope_facilitywide_share      156        31        -3.344  -9.175  2.487 0.261     1.000     -0.003
        cultural_root_cause_share      156        31        -7.969 -13.423 -2.516 0.004     0.071     -0.230
vc_laboratorycontrolssystem_share      156        31         2.181  -4.869  9.232 0.544     1.000      0.184
           vc_qualitysystem_share      156        31        -5.156  -9.600 -0.712 0.023     0.367     -0.293
   n_laboratorycontrolssystem_obs      156        31         4.489   0.075  8.902 0.046     0.693      0.154
              n_qualitysystem_obs      156        31        -0.598  -8.662  7.465 0.884     1.000     -0.158
  joint_labcontrols_qualitysystem      156        31        -2.031 -10.133  6.071 0.623     1.000     -0.244
  joint_labcontrols_dataintegrity      156        31         3.883  -2.540 10.306 0.236     1.000      0.004
  joint_contamination_labcontrols      156        31        -1.012  -7.980  5.955 0.776     1.000     -0.143
   joint_qualitysystem_production      156        31        -0.118  -7.342  7.106 0.974     1.000     -0.047
                multi_domain_insp      156        31        -1.370  -9.630  6.889 0.745     1.000     -0.129
                          any_oai      156        31        -4.763 -10.933  1.407 0.130       NaN     -0.087

## Numerator sensitivity

n_coverage_ended exceeds n_stops in part of the delivered data, so the primary
numerator can go negative. These three definitions bound that.

                numerator  share_cells_negative_rate                           feature  beta_pct_pts   ci_lo  ci_hi     p
        coverage_adjusted                      0.047          data_integrity_llm_share        12.505   6.702 18.308 0.000
        coverage_adjusted                      0.047 vc_laboratorycontrolssystem_share         9.941   3.311 16.571 0.003
        coverage_adjusted                      0.047            vc_qualitysystem_share        -8.066 -12.945 -3.187 0.001
        coverage_adjusted                      0.047               n_qualitysystem_obs       -10.823 -16.608 -5.037 0.000
        coverage_adjusted                      0.047                           any_oai        -3.773 -10.802  3.256 0.293
coverage_adjusted_clipped                      0.000          data_integrity_llm_share        12.378   7.025 17.730 0.000
coverage_adjusted_clipped                      0.000 vc_laboratorycontrolssystem_share         9.781   3.678 15.884 0.002
coverage_adjusted_clipped                      0.000            vc_qualitysystem_share        -7.267 -12.065 -2.469 0.003
coverage_adjusted_clipped                      0.000               n_qualitysystem_obs        -7.534 -13.968 -1.100 0.022
coverage_adjusted_clipped                      0.000                           any_oai        -3.313 -10.248  3.622 0.349
   no_coverage_adjustment                      0.000          data_integrity_llm_share         8.953   0.333 17.573 0.042
   no_coverage_adjustment                      0.000 vc_laboratorycontrolssystem_share         6.975   0.085 13.865 0.047
   no_coverage_adjustment                      0.000            vc_qualitysystem_share        -0.807  -8.026  6.411 0.826
   no_coverage_adjustment                      0.000               n_qualitysystem_obs         4.201  -5.667 14.069 0.404
   no_coverage_adjustment                      0.000                           any_oai        -1.705  -8.280  4.870 0.611

## Diagnostics

                                                         check   n   rho     p
                      CCAE vs MDCR agreement, plant-pooled SAR  55 0.158 0.249
        CCAE vs MDCR agreement, cell within-product percentile 404 0.362 0.000
CCAE cell percentile stability, 2016Q3-2019Q4 vs 2020Q1-2022Q4 290 0.156 0.008
CCAE cell percentile stability, 2016Q3-2019Q4 vs 2023Q1-2024Q3 210 0.101 0.144
CCAE cell percentile stability, 2020Q1-2022Q4 vs 2023Q1-2024Q3 303 0.289 0.000

## CCAE quarterly abandonment (oral, non-acute, all labelers)

quarter  n_switches  adj_stops  n_stops  n_coverage_ended  abandonment  coverage_share_of_stops
2016-01       66515       1678     6162              3727       0.0252                   0.6048
2016-04      302790      11199    32048             17725       0.0370                   0.5531
2016-07      436741       3203    56918             48330       0.0073                   0.8491
2016-10      440445      -6237   103008            103171      -0.0142                   1.0016
2017-01      352781      24203    50920             21396       0.0686                   0.4202
2017-04      389828      24844    56018             26102       0.0637                   0.4660
2017-07      500779       7984    76687             62322       0.0159                   0.8127
2017-10      460602       4424   112828            101970       0.0096                   0.9038
2018-01      524953      33103    71439             30480       0.0631                   0.4267
2018-04      473072      31064    68086             30289       0.0657                   0.4449
2018-07      441560      15859    65005             43057       0.0359                   0.6624
2018-10      553448      12542   120128             99934       0.0227                   0.8319
2019-01      517293      37008    77651             32629       0.0715                   0.4202
2019-04      460613      34862    71023             29068       0.0757                   0.4093
2019-07      584548      20704    88951             59459       0.0354                   0.6684
2019-10      475474      14033   106019             85191       0.0295                   0.8035
2020-01      435812      33897    64423             24708       0.0778                   0.3835
2020-04      467597      36087    73573             30375       0.0772                   0.4129
2020-07      553330      19399    86950             58803       0.0351                   0.6763
2020-10      489273      16574   116308             91770       0.0339                   0.7890
2021-01      452087      36642    70662             26190       0.0811                   0.3706
2021-04      383789      31946    65715             27095       0.0832                   0.4123
2021-07      366599      20668    67296             40854       0.0564                   0.6071
2021-10      376029      20781    95520             68812       0.0553                   0.7204
2022-01      364745      31148    60855             23609       0.0854                   0.3880
2022-04      352935      31867    61644             24437       0.0903                   0.3964
2022-07      330281      22229    59179             31850       0.0673                   0.5382
2022-10      402424      25303    93105             61674       0.0629                   0.6624
2023-01      412903      37870    69467             24582       0.0917                   0.3539
2023-04      364229      34197    63457             23285       0.0939                   0.3669
2023-07      394518      18402    69102             43533       0.0466                   0.6300
2023-10      419885      18895   106920             79937       0.0450                   0.7476
2024-01      400377      34908    69022             25837       0.0872                   0.3743
2024-04      394341      31411    70769             31719       0.0797                   0.4482
2024-07      240000      19240    38407             15006       0.0802                   0.3907
2024-10        4897        520      801               190       0.1062                   0.2372
