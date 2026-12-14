# Silent problem test: Valisure 42-drug scores vs 483 text

Plan: 20261214_silent_problem_specification.md (commit 6b73d45, before outcomes were joined).

## Sample flow

Valisure product rows                                        758
linked to any plant                                          573
linked to one plant                                          467
single-plant rows with a graded 483 before 2024 (primary)    377
plants in primary                                            113
all product x plant pairs with a graded 483                  586

## Thresholds (from text of all graded inspections)

    T1 OAI median  T2 OAI 25th pct  T3 VAI top third
S1          0.800            0.667             0.667
S2          0.750            0.500             0.500
S3          0.293            0.131             0.222
S4          0.200            0.071             0.167
S5          0.127            0.000             0.000
S6          0.500            0.333             0.429

## Failure by FDA class (primary sample)

           size  sum   mean
dqa_grade                  
NAI          16    8  0.500
OAI          26   14  0.538
VAI         335  142  0.424

## Primary family: any failure, A vs B (18 definitions, Holm across 18)

signal        threshold   cut  n_A  n_B  n_C  plants_A  fail_A  fail_B  fail_C  AvsB_OR  AvsB_lo  AvsB_hi  AvsB_p  AvsB_p_holm18  AvsB_ctry_OR  AvsB_ctry_p  AvsC_OR  AvsC_p
    S1    T1 OAI median 0.800   80  255   26        25   0.525   0.392   0.538    1.332    0.482    3.678   0.581            1.0         1.450        0.470    2.004   0.507
    S1  T2 OAI 25th pct 0.667  127  208   26        33   0.472   0.394   0.538    0.995    0.417    2.373   0.991            1.0         1.113        0.805    0.401   0.370
    S1 T3 VAI top third 0.667  127  208   26        33   0.472   0.394   0.538    0.995    0.417    2.373   0.991            1.0         1.113        0.805    0.401   0.370
    S2    T1 OAI median 0.750   68  267   26        21   0.426   0.423   0.538    0.771    0.301    1.972   0.587            1.0         0.801        0.659    0.357   0.458
    S2  T2 OAI 25th pct 0.500  133  202   26        36   0.519   0.361   0.538    1.899    0.828    4.356   0.130            1.0         2.018        0.103    0.501   0.498
    S2 T3 VAI top third 0.500  133  202   26        36   0.519   0.361   0.538    1.899    0.828    4.356   0.130            1.0         2.018        0.103    0.501   0.498
    S3    T1 OAI median 0.293   92  243   26        25   0.533   0.383   0.538    1.332    0.569    3.119   0.508            1.0         1.299        0.553    0.519   0.456
    S3  T2 OAI 25th pct 0.131  140  195   26        42   0.471   0.390   0.538    1.173    0.530    2.596   0.694            1.0         1.145        0.745    0.675   0.617
    S3 T3 VAI top third 0.222  121  214   26        34   0.488   0.388   0.538    1.177    0.532    2.604   0.687            1.0         1.125        0.779    0.483   0.390
    S4    T1 OAI median 0.200  126  209   26        31   0.548   0.349   0.538    1.665    0.721    3.845   0.233            1.0         1.858        0.199    0.473   0.350
    S4  T2 OAI 25th pct 0.071  157  178   26        42   0.529   0.331   0.538    1.925    0.858    4.317   0.112            1.0         2.154        0.097    0.774   0.730
    S4 T3 VAI top third 0.167  151  184   26        38   0.523   0.342   0.538    1.756    0.781    3.949   0.173            1.0         1.984        0.138    0.767   0.722
    S5    T1 OAI median 0.127   56  279   26        18   0.554   0.398   0.538    1.119    0.307    4.081   0.864            1.0         1.043        0.952    2.177   0.539
    S5  T2 OAI 25th pct 0.000   62  273   26        20   0.597   0.385   0.538    1.376    0.420    4.505   0.598            1.0         1.298        0.681    2.372   0.484
    S5 T3 VAI top third 0.000   62  273   26        20   0.597   0.385   0.538    1.376    0.420    4.505   0.598            1.0         1.298        0.681    2.372   0.484
    S6    T1 OAI median 0.500  104  231   26        29   0.529   0.377   0.538    0.900    0.380    2.130   0.810            1.0         1.212        0.708    1.043   0.960
    S6  T2 OAI 25th pct 0.333  156  179   26        45   0.506   0.352   0.538    1.266    0.568    2.820   0.564            1.0         1.538        0.348    0.783   0.723
    S6 T3 VAI top third 0.429  110  225   26        31   0.527   0.373   0.538    0.971    0.414    2.278   0.947            1.0         1.309        0.596    1.096   0.913

## Secondary outcomes (performance, contaminant), A vs B

    outcome signal        threshold   cut  n_A  n_B  n_C  plants_A  fail_A  fail_B  fail_C  AvsB_OR  AvsB_p
  fail_perf     S1    T1 OAI median 0.800   80  255   26        25   0.375   0.231   0.269    2.040   0.249
fail_contam     S1    T1 OAI median 0.800   80  255   26        25   0.250   0.255   0.423    0.433   0.082
  fail_perf     S1  T2 OAI 25th pct 0.667  127  208   26        33   0.323   0.231   0.269    1.186   0.756
fail_contam     S1  T2 OAI 25th pct 0.667  127  208   26        33   0.220   0.274   0.423    0.407   0.052
  fail_perf     S1 T3 VAI top third 0.667  127  208   26        33   0.323   0.231   0.269    1.186   0.756
fail_contam     S1 T3 VAI top third 0.667  127  208   26        33   0.220   0.274   0.423    0.407   0.052
  fail_perf     S2    T1 OAI median 0.750   68  267   26        21   0.221   0.277   0.269    0.487   0.209
fail_contam     S2    T1 OAI median 0.750   68  267   26        21   0.265   0.251   0.423    0.774   0.556
  fail_perf     S2  T2 OAI 25th pct 0.500  133  202   26        36   0.316   0.233   0.269    0.934   0.909
fail_contam     S2  T2 OAI 25th pct 0.500  133  202   26        36   0.308   0.218   0.423    1.577   0.320
  fail_perf     S2 T3 VAI top third 0.500  133  202   26        36   0.316   0.233   0.269    0.934   0.909
fail_contam     S2 T3 VAI top third 0.500  133  202   26        36   0.308   0.218   0.423    1.577   0.320
  fail_perf     S3    T1 OAI median 0.293   92  243   26        25   0.326   0.243   0.269    1.016   0.977
fail_contam     S3    T1 OAI median 0.293   92  243   26        25   0.304   0.235   0.423    0.936   0.899
  fail_perf     S3  T2 OAI 25th pct 0.131  140  195   26        42   0.300   0.241   0.269    0.949   0.922
fail_contam     S3  T2 OAI 25th pct 0.131  140  195   26        42   0.264   0.246   0.423    0.958   0.921
  fail_perf     S3 T3 VAI top third 0.222  121  214   26        34   0.298   0.248   0.269    0.999   0.998
fail_contam     S3 T3 VAI top third 0.222  121  214   26        34   0.281   0.238   0.423    0.793   0.613
  fail_perf     S4    T1 OAI median 0.200  126  209   26        31   0.381   0.196   0.269    1.462   0.421
fail_contam     S4    T1 OAI median 0.200  126  209   26        31   0.310   0.220   0.423    1.314   0.542
  fail_perf     S4  T2 OAI 25th pct 0.071  157  178   26        42   0.363   0.180   0.269    1.336   0.540
fail_contam     S4  T2 OAI 25th pct 0.071  157  178   26        42   0.299   0.213   0.423    2.044   0.103
  fail_perf     S4 T3 VAI top third 0.167  151  184   26        38   0.358   0.190   0.269    1.250   0.633
fail_contam     S4 T3 VAI top third 0.167  151  184   26        38   0.298   0.217   0.423    1.932   0.136
  fail_perf     S5    T1 OAI median 0.127   56  279   26        18   0.393   0.240   0.269    1.330   0.694
fail_contam     S5    T1 OAI median 0.127   56  279   26        18   0.250   0.254   0.423    0.228   0.015
  fail_perf     S5  T2 OAI 25th pct 0.000   62  273   26        20   0.435   0.227   0.269    1.766   0.410
fail_contam     S5  T2 OAI 25th pct 0.000   62  273   26        20   0.290   0.245   0.423    0.320   0.043
  fail_perf     S5 T3 VAI top third 0.000   62  273   26        20   0.435   0.227   0.269    1.766   0.410
fail_contam     S5 T3 VAI top third 0.000   62  273   26        20   0.290   0.245   0.423    0.320   0.043
  fail_perf     S6    T1 OAI median 0.500  104  231   26        29   0.356   0.225   0.269    0.839   0.730
fail_contam     S6    T1 OAI median 0.500  104  231   26        29   0.269   0.247   0.423    0.535   0.211
  fail_perf     S6  T2 OAI 25th pct 0.333  156  179   26        45   0.333   0.207   0.269    0.927   0.874
fail_contam     S6  T2 OAI 25th pct 0.333  156  179   26        45   0.282   0.229   0.423    1.107   0.821
  fail_perf     S6 T3 VAI top third 0.429  110  225   26        31   0.364   0.218   0.269    1.107   0.839
fail_contam     S6 T3 VAI top third 0.429  110  225   26        31   0.273   0.244   0.423    0.564   0.234

## Continuous signals, OR per 10 pp

             sample signal                         signal_name  country_adjusted  OR_per_10pp    lo    hi     p   n
       VAI products     S1                Critical/Major share             False        1.021 0.895 1.165 0.761 264
       VAI products     S1                Critical/Major share              True        1.025 0.898 1.170 0.719 264
       VAI products     S2 Product-system Critical/Major share             False        1.060 0.958 1.172 0.258 264
       VAI products     S2 Product-system Critical/Major share              True        1.067 0.958 1.187 0.238 264
       VAI products     S3                  Patient-risk share             False        0.974 0.848 1.119 0.711 264
       VAI products     S3                  Patient-risk share              True        0.988 0.859 1.137 0.867 264
       VAI products     S4                Data-integrity share             False        0.985 0.850 1.142 0.844 264
       VAI products     S4                Data-integrity share              True        1.042 0.838 1.296 0.709 264
       VAI products     S5       Confirmed-contamination share             False        0.928 0.709 1.215 0.588 264
       VAI products     S5       Confirmed-contamination share              True        0.936 0.714 1.229 0.636 264
       VAI products     S6           Product-quality composite             False        0.961 0.853 1.081 0.506 264
       VAI products     S6           Product-quality composite              True        1.006 0.864 1.170 0.941 264
all graded products     S1                Critical/Major share             False        1.025 0.912 1.151 0.681 316
all graded products     S1                Critical/Major share              True        1.027 0.914 1.154 0.658 316
all graded products     S2 Product-system Critical/Major share             False        1.045 0.956 1.143 0.334 316
all graded products     S2 Product-system Critical/Major share              True        1.049 0.953 1.154 0.330 316
all graded products     S3                  Patient-risk share             False        0.996 0.876 1.132 0.948 316
all graded products     S3                  Patient-risk share              True        1.004 0.886 1.139 0.948 316
all graded products     S4                Data-integrity share             False        0.978 0.851 1.125 0.756 316
all graded products     S4                Data-integrity share              True        1.006 0.852 1.189 0.942 316
all graded products     S5       Confirmed-contamination share             False        1.007 0.815 1.244 0.952 316
all graded products     S5       Confirmed-contamination share              True        1.007 0.816 1.244 0.947 316
all graded products     S6           Product-quality composite             False        0.974 0.873 1.086 0.632 316
all graded products     S6           Product-quality composite              True        0.997 0.880 1.130 0.967 316

## Country

               size  sum   mean
country                        
China            24   10  0.417
India           182   85  0.467
Other            25   10  0.400
United States   146   59  0.404

               fail_perf  fail_contam
country                              
China              0.292        0.208
India              0.291        0.280
Other              0.360        0.160
United States      0.192        0.301

              size                mean              
dqa_grade      NAI   OAI    VAI    NAI    OAI    VAI
country                                             
China          NaN   2.0   22.0    NaN  1.000  0.364
India          8.0  19.0  155.0  0.625  0.632  0.439
Other          NaN   2.0   23.0    NaN  0.000  0.435
United States  8.0   3.0  135.0  0.375  0.000  0.415

                     contrast    OR    lo     hi     p  n_model
                  India vs US 0.795 0.337  1.879 0.602      273
                  China vs US 0.362 0.098  1.344 0.129      120
                  Other vs US 1.071 0.106 10.862 0.954      118
               OAI vs NAI/VAI 1.248 0.314  4.956 0.753      316
OAI vs NAI/VAI (country adj.) 1.374 0.314  6.007 0.673      316

## A vs B within country (T1 threshold)

      country signal                         signal_name  n_A  fail_A  n_B  fail_B           OR    lo      hi     p  n_model
        India     S1                Critical/Major share   38   0.658  117   0.368 1.137000e+01 0.382 338.435 0.160       78
        India     S2 Product-system Critical/Major share   40   0.450  115   0.435 1.022000e+00 0.248   4.211 0.976       78
        India     S3                  Patient-risk share   42   0.667  113   0.354 3.047000e+00 0.318  29.180 0.334       78
        India     S4                Data-integrity share   68   0.632   87   0.287 1.571000e+00 0.299   8.254 0.593       78
        India     S5       Confirmed-contamination share   23   0.826  132   0.371 4.751093e+19   NaN     NaN   NaN       78
        India     S6           Product-quality composite   54   0.667  101   0.317 3.700000e+00 0.476  28.736 0.211       78
United States     S1                Critical/Major share   32   0.375  103   0.427 8.800000e-01 0.137   5.641 0.893       93
United States     S2 Product-system Critical/Major share   22   0.318  113   0.434 3.610000e-01 0.069   1.882 0.227       93
United States     S3                  Patient-risk share   38   0.421   97   0.412 9.680000e-01 0.183   5.122 0.970       93
United States     S4                Data-integrity share   43   0.442   92   0.402 9.490000e-01 0.242   3.712 0.940       93
United States     S5       Confirmed-contamination share   22   0.318  113   0.434 3.660000e-01 0.075   1.780 0.213       93
United States     S6           Product-quality composite   33   0.364  102   0.431 5.020000e-01 0.080   3.164 0.463       93

## Sensitivity samples, any failure, A vs B

                             sample signal        threshold  n_A  n_B  fail_A  fail_B  AvsB_OR  AvsB_p
    sens: all product x plant pairs     S1    T1 OAI median  116  392   0.440   0.401    0.935   0.867
    sens: all product x plant pairs     S1  T2 OAI 25th pct  196  312   0.439   0.391    0.968   0.917
    sens: all product x plant pairs     S1 T3 VAI top third  196  312   0.439   0.391    0.968   0.917
    sens: all product x plant pairs     S2    T1 OAI median  109  399   0.385   0.416    0.739   0.359
    sens: all product x plant pairs     S2  T2 OAI 25th pct  225  283   0.480   0.353    1.461   0.207
    sens: all product x plant pairs     S2 T3 VAI top third  225  283   0.480   0.353    1.461   0.207
    sens: all product x plant pairs     S3    T1 OAI median  143  365   0.510   0.370    1.305   0.373
    sens: all product x plant pairs     S3  T2 OAI 25th pct  218  290   0.477   0.359    1.512   0.180
    sens: all product x plant pairs     S3 T3 VAI top third  187  321   0.481   0.368    1.325   0.352
    sens: all product x plant pairs     S4    T1 OAI median  208  300   0.510   0.340    1.745   0.069
    sens: all product x plant pairs     S4  T2 OAI 25th pct  254  254   0.488   0.331    1.681   0.099
    sens: all product x plant pairs     S4 T3 VAI top third  242  266   0.496   0.331    1.871   0.050
    sens: all product x plant pairs     S5    T1 OAI median   77  431   0.442   0.404    1.084   0.862
    sens: all product x plant pairs     S5  T2 OAI 25th pct   90  418   0.456   0.400    1.018   0.964
    sens: all product x plant pairs     S5 T3 VAI top third   90  418   0.456   0.400    1.018   0.964
    sens: all product x plant pairs     S6    T1 OAI median  165  343   0.485   0.373    1.234   0.495
    sens: all product x plant pairs     S6  T2 OAI 25th pct  256  252   0.488   0.329    1.858   0.046
    sens: all product x plant pairs     S6 T3 VAI top third  181  327   0.503   0.358    1.551   0.158
sens: mean of inspections 2021-2023     S1    T1 OAI median   55  128   0.545   0.344    4.871   0.050
sens: mean of inspections 2021-2023     S1  T2 OAI 25th pct   96   87   0.490   0.310    2.077   0.365
sens: mean of inspections 2021-2023     S1 T3 VAI top third   96   87   0.490   0.310    2.077   0.365
sens: mean of inspections 2021-2023     S2    T1 OAI median   45  138   0.444   0.391    1.863   0.470
sens: mean of inspections 2021-2023     S2  T2 OAI 25th pct   95   88   0.547   0.250    6.828   0.007
sens: mean of inspections 2021-2023     S2 T3 VAI top third   95   88   0.547   0.250    6.828   0.007
sens: mean of inspections 2021-2023     S3    T1 OAI median   62  121   0.597   0.306    6.733   0.002
sens: mean of inspections 2021-2023     S3  T2 OAI 25th pct   92   91   0.489   0.319    1.837   0.363
sens: mean of inspections 2021-2023     S3 T3 VAI top third   78  105   0.538   0.305    3.470   0.031
sens: mean of inspections 2021-2023     S4    T1 OAI median   69  114   0.638   0.263    3.760   0.061
sens: mean of inspections 2021-2023     S4  T2 OAI 25th pct   93   90   0.548   0.256    3.231   0.158
sens: mean of inspections 2021-2023     S4 T3 VAI top third   91   92   0.560   0.250    3.466   0.125
sens: mean of inspections 2021-2023     S5    T1 OAI median   36  147   0.667   0.340    3.366   0.131
sens: mean of inspections 2021-2023     S5  T2 OAI 25th pct   42  141   0.571   0.355    1.291   0.785
sens: mean of inspections 2021-2023     S5 T3 VAI top third   42  141   0.571   0.355    1.291   0.785
sens: mean of inspections 2021-2023     S6    T1 OAI median   69  114   0.536   0.325    2.257   0.189
sens: mean of inspections 2021-2023     S6  T2 OAI 25th pct   94   89   0.553   0.247    5.706   0.014
sens: mean of inspections 2021-2023     S6 T3 VAI top third   73  110   0.548   0.309    2.577   0.127
                 sens: NDA excluded     S1    T1 OAI median   80  253   0.525   0.391    1.339   0.572
                 sens: NDA excluded     S1  T2 OAI 25th pct  127  206   0.472   0.393    1.000   1.000
                 sens: NDA excluded     S1 T3 VAI top third  127  206   0.472   0.393    1.000   1.000
                 sens: NDA excluded     S2    T1 OAI median   68  265   0.426   0.423    0.777   0.598
                 sens: NDA excluded     S2  T2 OAI 25th pct  133  200   0.519   0.360    1.913   0.124
                 sens: NDA excluded     S2 T3 VAI top third  133  200   0.519   0.360    1.913   0.124
                 sens: NDA excluded     S3    T1 OAI median   92  241   0.533   0.382    1.336   0.504
                 sens: NDA excluded     S3  T2 OAI 25th pct  140  193   0.471   0.389    1.178   0.684
                 sens: NDA excluded     S3 T3 VAI top third  121  212   0.488   0.387    1.183   0.677
                 sens: NDA excluded     S4    T1 OAI median  126  207   0.548   0.348    1.677   0.226
                 sens: NDA excluded     S4  T2 OAI 25th pct  157  176   0.529   0.330    1.942   0.108
                 sens: NDA excluded     S4 T3 VAI top third  151  182   0.523   0.341    1.768   0.168
                 sens: NDA excluded     S5    T1 OAI median   56  277   0.554   0.397    1.130   0.852
                 sens: NDA excluded     S5  T2 OAI 25th pct   62  271   0.597   0.384    1.391   0.583
                 sens: NDA excluded     S5 T3 VAI top third   62  271   0.597   0.384    1.391   0.583
                 sens: NDA excluded     S6    T1 OAI median  104  229   0.529   0.376    0.903   0.816
                 sens: NDA excluded     S6  T2 OAI 25th pct  156  177   0.506   0.350    1.274   0.553
                 sens: NDA excluded     S6 T3 VAI top third  110  223   0.527   0.372    0.975   0.953
