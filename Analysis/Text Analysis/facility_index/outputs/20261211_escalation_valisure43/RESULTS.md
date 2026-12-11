# Escalation test, Valisure 43 Redica corpus (run 2026-12-11)

Primary sample: 333 NAI/VAI DQA inspections (2015+) at 161 facilities with 36 months of follow-up (FDA export ends 2026-09-09).
Escalations: 28 (8.4%); next-inspection OAI 25, warning letter 15.
By class: {'NAI': {'size': 21, 'sum': 2}, 'VAI': {'size': 312, 'sum': 26}}

## Model comparison (text = baseline + text features)

              analysis    model                    eval   n  facilities  events  n_train  events_train  auc_base  auc_text  d_auc  d_auc_lo  d_auc_hi  top10_base  top10_text  d_top10  d_top10_lo  d_top10_hi  share_text_better  fold_auc_base  fold_auc_text
           primary 36m logistic train <2021, test 2021+  66          64       5    267.0          23.0     0.397     0.334 -0.062    -0.354     0.159       0.000       0.000    0.000       0.000       0.143                NaN            NaN            NaN
           primary 36m logistic              grouped CV 333         161      28      NaN           NaN     0.539     0.556  0.017    -0.085     0.116       0.121       0.152    0.030      -0.111       0.129               0.65          0.524          0.549
           primary 36m   forest train <2021, test 2021+  66          64       5    267.0          23.0     0.349     0.308 -0.041    -0.183     0.109       0.000       0.000    0.000       0.000       0.000                NaN            NaN            NaN
           primary 36m   forest              grouped CV 333         161      28      NaN           NaN     0.569     0.582  0.013    -0.063     0.097       0.152       0.182    0.030      -0.062       0.156               0.70          0.563          0.579
            24m window logistic              grouped CV 366         167      17      NaN           NaN     0.538     0.562  0.024    -0.098     0.175       0.027       0.081    0.054       0.000       0.139               0.70          0.535          0.588
36m, re-inspected only logistic              grouped CV 208         114      25      NaN           NaN     0.505     0.574  0.070    -0.078     0.236       0.095       0.143    0.048      -0.182       0.238               0.90          0.492          0.570
    36m, next OAI only logistic              grouped CV 333         161      25      NaN           NaN     0.538     0.544  0.007    -0.083     0.118       0.152       0.091   -0.061      -0.194       0.061               0.60          0.515          0.532

## Single-feature AUC (36m sample, no model)

                           feature   auc  mean_esc  mean_no
                               vai 0.495     0.929    0.938
                       n_obs_total 0.605     4.821    3.810
                        prior_esc5 0.548     0.214    0.118
                    yrs_since_last 0.326     1.873    2.657
                          no_prior 0.492     0.036    0.052
                           c_india 0.615     0.643    0.413
                           c_china 0.493     0.036    0.049
                           c_other 0.467     0.036    0.102
                            year_c 0.485    -1.314   -1.188
          severity_critmajor_share 0.620     0.597    0.456
          data_integrity_llm_share 0.542     0.149    0.159
           contamination_llm_share 0.587     0.100    0.046
      contamination_risk_llm_share 0.552     0.457    0.393
           investigation_llm_share 0.517     0.343    0.293
            patient_risk_llm_share 0.601     0.257    0.153
               n_repeat_cross_insp 0.568     0.714    0.430
         vc_productionsystem_share 0.496     0.114    0.143
          vc_materialssystem_share 0.501     0.042    0.066
vc_facilitiesequipmentsystem_share 0.561     0.279    0.246
 vc_laboratorycontrolssystem_share 0.467     0.234    0.283
  vc_packaginglabelingsystem_share 0.480     0.000    0.015

## Escalation by class and Critical/Major share tercile

                      size  sum   mean
dqa_grade cm_tercile                  
NAI       low           11    1  0.091
          mid            6    1  0.167
          high           4    0  0.000
VAI       low          100    4  0.040
          mid          105    7  0.067
          high         107   15  0.140
