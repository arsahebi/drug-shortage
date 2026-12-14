# Round 2: mechanism-matched tests and country (Valisure 42 drugs)

Plan: 20261214b_mechanism_country_specification.md (commit 571d7f6). Effects are percentage-point
differences in the chance a plant x drug fails (linear probability, drug fixed effects, plant-clustered).
M1/M2: per 10 pp more of the inspection's observations in that category. M3: any vs none.

## Sample

labels in file                        758.00
labels linked to one plant            467.00
plant x drug units                    304.00
units with a coded 483 before 2024    254.00
plants                                121.00
labels per unit, mean                   1.54
units with more than one label        103.00

## Mechanism-matched hypotheses

                              hypothesis               outcome country_adjusted  exposed_units  units  base_rate      b      lo     hi     p   n  plants  p_holm3
      M1 lab/DI -> dissolution or dosage failed (plant x drug)               no            165    227      0.291 -0.862  -2.725  1.000 0.364 156      86     0.88
      M1 lab/DI -> dissolution or dosage failed (plant x drug)          country            165    227      0.291 -1.105  -3.038  0.828 0.262 156      86      NaN
      M1 lab/DI -> dissolution or dosage           points lost               no            165    227      0.291  0.202  -0.481  0.886 0.562 170      91      NaN
      M1 lab/DI -> dissolution or dosage           points lost          country            165    227      0.291  0.365  -0.290  1.019 0.275 170      91      NaN
  M2 materials -> toxic elements or talc failed (plant x drug)               no             38    254      0.189 -2.366  -6.780  2.047 0.293 143      84     0.88
  M2 materials -> toxic elements or talc failed (plant x drug)          country             38    254      0.189 -1.171  -5.656  3.314 0.609 143      84      NaN
  M2 materials -> toxic elements or talc           points lost               no             38    254      0.189 -1.902  -3.948  0.145 0.069 161      91      NaN
  M2 materials -> toxic elements or talc           points lost          country             38    254      0.189 -1.456  -3.496  0.584 0.162 161      91      NaN
M3 chemical contamination -> carcinogens failed (plant x drug)               no             24    254      0.134  3.627 -29.504 36.757 0.830  55      45     0.88
M3 chemical contamination -> carcinogens failed (plant x drug)          country             24    254      0.134  4.548 -29.680 38.776 0.795  55      45      NaN
M3 chemical contamination -> carcinogens           points lost               no             24    254      0.134 -3.903 -12.823  5.018 0.391  67      50      NaN
M3 chemical contamination -> carcinogens           points lost          country             24    254      0.134 -2.317 -12.546  7.913 0.657  67      50      NaN

## Country, descriptive (plant x drug units)

      country  units  plants  fail  points                                       outcome
        China     16       8 0.438  15.838                                   any failure
        India    130      52 0.492  20.543                                   any failure
        Other     19      17 0.368  19.140                                   any failure
United States     89      44 0.360  16.271                                   any failure
        China     15       8 0.333   7.493                         dissolution or dosage
        India    120      50 0.325   8.607                         dissolution or dosage
        Other     17      15 0.353  10.098                         dissolution or dosage
United States     75      40 0.213   8.227                         dissolution or dosage
        China     16       8 0.250   8.812 contaminant (carcinogen, toxic element, talc)
        India    130      52 0.300  12.598 contaminant (carcinogen, toxic element, talc)
        Other     19      17 0.263  10.105 contaminant (carcinogen, toxic element, talc)
United States     89      44 0.270   9.338 contaminant (carcinogen, toxic element, talc)

## Country vs US, within drug (effects in pp for 'failed', points for 'points lost')

                                      outcome     measure    contrast     version       b      lo     hi     p   n  plants
                                  any failure      failed India vs US   drug only   5.621 -10.916 22.158 0.505 169      87
                                  any failure points lost India vs US   drug only  -0.444 -10.353  9.466 0.930 195      89
                                  any failure      failed India vs US + FDA class   6.353 -10.188 22.895 0.452 169      87
                                  any failure points lost India vs US + FDA class  -2.100 -11.423  7.223 0.659 195      89
                                  any failure      failed China vs US   drug only -17.598 -47.199 12.003 0.244  69      38
                                  any failure points lost China vs US   drug only -20.963 -41.021 -0.906 0.041  71      38
                                  any failure      failed China vs US + FDA class -19.864 -54.092 14.364 0.255  69      38
                                  any failure points lost China vs US + FDA class -19.695 -42.956  3.565 0.097  71      38
                                  any failure      failed Other vs US   drug only   7.000 -46.104 60.104 0.796  68      42
                                  any failure points lost Other vs US   drug only   4.909 -22.122 31.941 0.722  72      43
                                  any failure      failed Other vs US + FDA class  -0.323 -50.799 50.154 0.990  68      42
                                  any failure points lost Other vs US + FDA class   3.051 -23.021 29.124 0.819  72      43
                        dissolution or dosage      failed India vs US   drug only   5.580 -12.061 23.222 0.535 134      70
                        dissolution or dosage points lost India vs US   drug only  -4.371 -10.591  1.850 0.168 145      72
                        dissolution or dosage      failed India vs US + FDA class   7.512 -10.465 25.488 0.413 134      70
                        dissolution or dosage points lost India vs US + FDA class  -4.253 -10.063  1.557 0.151 145      72
                        dissolution or dosage      failed China vs US   drug only  -5.455 -51.842 40.933 0.818  37      23
                        dissolution or dosage points lost China vs US   drug only -18.548 -37.098  0.001 0.050  39      23
                        dissolution or dosage      failed China vs US + FDA class   2.303 -64.228 68.833 0.946  37      23
                        dissolution or dosage points lost China vs US + FDA class -15.914 -42.166 10.338 0.235  39      23
                        dissolution or dosage      failed Other vs US   drug only  16.000 -45.610 77.610 0.611  42      29
                        dissolution or dosage points lost Other vs US   drug only  -3.640 -29.973 22.693 0.786  42      29
                        dissolution or dosage      failed Other vs US + FDA class  12.322 -52.521 77.165 0.710  42      29
                        dissolution or dosage points lost Other vs US + FDA class  -5.488 -29.798 18.822 0.658  42      29
contaminant (carcinogen, toxic element, talc)      failed India vs US   drug only  -1.166 -20.723 18.391 0.907 125      71
contaminant (carcinogen, toxic element, talc) points lost India vs US   drug only   3.209  -6.082 12.501 0.498 149      77
contaminant (carcinogen, toxic element, talc)      failed India vs US + FDA class  -4.204 -23.841 15.433 0.675 125      71
contaminant (carcinogen, toxic element, talc) points lost India vs US + FDA class   0.665  -7.842  9.172 0.878 149      77
contaminant (carcinogen, toxic element, talc)      failed China vs US   drug only -29.608 -58.077 -1.139 0.042  52      33
contaminant (carcinogen, toxic element, talc) points lost China vs US   drug only -10.207 -23.365  2.950 0.128  54      33
contaminant (carcinogen, toxic element, talc)      failed China vs US + FDA class -32.558 -66.089  0.973 0.057  52      33
contaminant (carcinogen, toxic element, talc) points lost China vs US + FDA class -10.556 -25.254  4.141 0.159  54      33
contaminant (carcinogen, toxic element, talc)      failed Other vs US   drug only  30.488 -13.912 74.888 0.178  45      31
contaminant (carcinogen, toxic element, talc) points lost Other vs US   drug only   8.754 -14.987 32.495 0.470  49      33
contaminant (carcinogen, toxic element, talc)      failed Other vs US + FDA class  22.522 -21.907 66.952 0.320  45      31
contaminant (carcinogen, toxic element, talc) points lost Other vs US + FDA class   8.423 -16.331 33.176 0.505  49      33

## FDA class, within drug

      contrast     measure country_adjusted      b     lo     hi     p   n  plants
OAI vs NAI/VAI      failed               no -0.035 -0.324  0.254 0.813 144      83
OAI vs NAI/VAI      failed          country -0.065 -0.356  0.225 0.660 144      83
OAI vs NAI/VAI points lost               no  9.109 -5.697 23.915 0.228 173      89
OAI vs NAI/VAI points lost          country  9.853 -5.048 24.754 0.195 173      89

## Round-1 group-A definitions on plant x drug units (A vs B among VAI, pp)

signal        threshold  n_A  n_B  plants_A  fail_A  fail_B  diff_pp   lo_pp  hi_pp     p  diff_pp_country  p_country  p_holm18
    S1    T1 OAI median   50  123        23   0.520   0.366   16.832  -6.287 39.951 0.154           16.875      0.143     1.000
    S1  T2 OAI 25th pct   71  102        30   0.493   0.353   17.133  -3.345 37.612 0.101           17.640      0.095     1.000
    S1 T3 VAI top third   71  102        30   0.493   0.353   17.133  -3.345 37.612 0.101           17.640      0.095     1.000
    S2    T1 OAI median   37  136        17   0.514   0.382   12.245 -15.048 39.538 0.379           11.506      0.441     1.000
    S2  T2 OAI 25th pct   66  107        30   0.530   0.336   24.513   4.059 44.966 0.019           24.872      0.017     0.339
    S2 T3 VAI top third   66  107        30   0.530   0.336   24.513   4.059 44.966 0.019           24.872      0.017     0.339
    S3    T1 OAI median   53  120        23   0.472   0.383    5.391 -15.000 25.781 0.604            6.277      0.546     1.000
    S3  T2 OAI 25th pct   76   97        36   0.461   0.371    6.934 -11.539 25.406 0.462            8.130      0.393     1.000
    S3 T3 VAI top third   67  106        30   0.478   0.368    8.424 -11.075 27.924 0.397            8.833      0.377     1.000
    S4    T1 OAI median   64  109        28   0.500   0.358    5.848 -16.966 28.661 0.615            3.748      0.765     1.000
    S4  T2 OAI 25th pct   82   91        37   0.463   0.363    3.571 -16.756 23.898 0.731           -0.076      0.995     1.000
    S4 T3 VAI top third   79   94        34   0.468   0.362    2.927 -18.129 23.983 0.785           -1.000      0.932     1.000
    S5    T1 OAI median   28  145        15   0.536   0.386   21.038  -9.148 51.223 0.172           20.404      0.209     1.000
    S5  T2 OAI 25th pct   30  143        16   0.567   0.378   24.082  -5.635 53.799 0.112           23.500      0.142     1.000
    S5 T3 VAI top third   30  143        16   0.567   0.378   24.082  -5.635 53.799 0.112           23.500      0.142     1.000
    S6    T1 OAI median   60  113        27   0.450   0.389    0.491 -22.823 23.805 0.967            1.374      0.911     1.000
    S6  T2 OAI 25th pct   91   82        42   0.462   0.354    6.913 -14.871 28.697 0.534            5.213      0.657     1.000
    S6 T3 VAI top third   65  108        29   0.462   0.380    3.106 -19.780 25.991 0.790            3.621      0.768     1.000
