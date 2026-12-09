# Grade-comparison section: versions for author review

The original section is preserved below. Version D is active in the manuscript and PDF; A, B and C retain the preceding text versions. No earlier analysis results were changed; the new FAERS benchmark is documented separately in S11. The revised Results separates description of within-classification content from the additional post hoc within-VAI outcome comparisons.

## Version A: original section

```latex
\subsection{Inspection grades represent a small share of signal variation}
\label{sec:grade}

We next asked whether narrative measures distinguish inspections that share
the same FDA classification. For this comparison, we used inspections
of human-drug manufacturing quality with an available NAI, VAI or OAI
classification; Methods and Supplementary Information S1 describe selection.
We aggregated
observation labels into 17 inspection-level measures. These include the
share of observations coded Critical or Major and the share carrying a
data-integrity flag. We assessed how much variation in each measure falls
between FDA classifications, relative to the total variation across
inspections. A small share means that inspections within the same
classification still differ on that measure.

For the 160 drug-quality inspections with a known grade (125 VAI, 24 OAI,
11 NAI; 87 facilities), the grade orders the text in the expected direction.
OAI inspections had the highest mean share of Critical or Major observations
(0.69, against 0.52 for VAI and 0.30 for NAI) and of confirmed
contamination (0.17, 0.06 and 0.02). Yet the grade explained little of the
variation. Across the 17 inspection-level signals, the between-grade share
of variance was at most 8.7\% (multi-domain findings) and had a median of
4.2\%. Inspections with the same grade differed widely: 39\% of VAI
inspections (49 of 125) had a Critical-or-Major share at or above the OAI
median, and 48\% (60 of 125) had findings spanning three or more systems,
as 88\% of OAI inspections (21 of 24) did. Table~\ref{tab:grade} reports
the means, variance shares and descriptive Kruskal--Wallis comparisons for
all 17 signals. These are associations between the grade and recorded
content, rather than estimates of regulatory decision quality.
This is a descriptive statement about information content. It does not
imply that any grade was assigned incorrectly.

Figure~\ref{fig:grade} displays the within-grade severity distributions and the variance shares.

\begin{figure}[!htbp]
\captionsetup{font=small}
\centering\includegraphics[width=\textwidth,height=.68\textheight,keepaspectratio]{figures/figure3_grade.pdf}
\caption{\textbf{Inspection signals vary within regulatory classifications.} \textbf{a}, Critical-or-Major observation share in 160 classified drug-quality inspections (NAI, 11; VAI, 125; OAI, 24). Each point is one inspection; boxes show the median and interquartile range, with whiskers to 1.5 times the interquartile range. The dashed line marks the OAI median. Forty-nine of 125 VAI inspections meet or exceed that median. \textbf{b}, Between-grade share of total variance for each of the 17 signals. Bars are descriptive variance shares, without sampling intervals or adjustment for repeated facilities. The classification draws on information beyond the observation narratives; overlap is not evidence of grading error.}
\label{fig:grade}
\end{figure}

\input{generated_tables/grade.tex}
\FloatBarrier

```

## Version B: expanded section before the 21 October simplification

```latex
\subsection{Inspection narratives distinguish findings within the same FDA classification}
\label{sec:grade}

FDA classification summarizes the agency's overall regulatory assessment;
it does not list the types or extent of every finding. We therefore asked
whether inspections assigned the same classification differed in their
coded narrative content. We compared 17 inspection-level measures across
160 drug-quality inspections with known classifications: 125 VAI, 24 OAI
and 11 NAI, at 87 facilities. Each measure summarizes a particular aspect
of the findings, such as the proportion of observations coded Critical or
Major, or the proportion carrying a data-integrity flag.

\paragraph{Differences in content within classifications.}
OAI inspections had higher mean Critical-or-Major shares than VAI and NAI
inspections (0.69, 0.52 and 0.30, respectively), and higher confirmed-contamination shares (0.17, 0.06 and 0.02). These averages nevertheless
concealed substantial overlap. Forty-nine of 125 VAI inspections (39\%)
had a Critical-or-Major share at least as high as the median OAI inspection
(Figure~\ref{fig:grade}a). Findings spanned three or more systems in
60 VAI inspections (48\%) and 21 OAI inspections (88\%). Thus, a shared
VAI classification did not imply a shared narrative profile.

To summarize this overlap across all measures, we calculated how much of
each measure's variation was captured by the three classification-specific
means. For example, for data-integrity share, we compared differences
between the NAI, VAI and OAI means with the total differences across
individual inspections. The classifications captured a median of 4.2\%
of variation across the 17 measures, with a maximum of 8.7\%
(Figure~\ref{fig:grade}b; Table~\ref{tab:grade}). Most variation in these
selected measures therefore occurred among inspections within a
classification. This comparison evaluates what the classification
summarizes about narrative content; it does not assess whether FDA
classified an inspection correctly.

\begin{figure}[!htbp]
\captionsetup{font=small}
\centering\includegraphics[width=\textwidth,height=.68\textheight,keepaspectratio]{figures/figure3_grade.pdf}
\caption{\textbf{Inspection signals vary within regulatory classifications.} \textbf{a}, Critical-or-Major observation share in 160 classified drug-quality inspections (NAI, 11; VAI, 125; OAI, 24). Each point is one inspection; boxes show the median and interquartile range, with whiskers to 1.5 times the interquartile range. The dashed line marks the OAI median. Forty-nine of 125 VAI inspections meet or exceed that median. \textbf{b}, Between-grade share of total variance for each of the 17 signals. Bars are descriptive variance shares, without sampling intervals or adjustment for repeated facilities. The classification draws on information beyond the observation narratives; overlap is not evidence of grading error.}
\label{fig:grade}
\end{figure}

\input{generated_tables/grade.tex}
\FloatBarrier

\paragraph{Exploratory outcome comparisons within VAI.}
We then examined whether these differences in content were associated
with external outcomes among inspections that all received VAI.
We used serious clinical reports and product-defect reports from the FDA
Adverse Event Reporting System (FAERS), and refill-stopping and emergency-visit measures from MarketScan insurance claims. The source-specific
linkages are described below (Table~\ref{tab:data_sources}; Methods).
Eligible samples comprised 100 VAI inspections at 67 facilities for
serious reports, 76 at 52 facilities for product-defect reports, and
33 at 26 facilities for the commercially insured (CCAE) claims cohort.
We evaluated both the presence of each of the six binary findings and
its share of the inspection's observations (burden), adjusting for the
pre-inspection outcome and inspection year, with uncertainty clustered
by facility. These were post hoc association analyses, distinct from
the predictive comparisons reported in the next subsection.

Data-integrity burden showed a positive association with serious reporting
before correction for multiple comparisons: each 10-percentage-point
higher share was associated with a
post-inspection report-count ratio of 1.033 (95\% CI 1.007--1.060;
raw $p=0.014$). The direction remained positive when each facility was
omitted in turn and after additional adjustment for observation count
(Supplementary Information S9). This association did not survive Holm
correction across the eight data-integrity comparisons ($p=0.115$) or
all 48 presence/burden comparisons ($p=0.688$). The product-defect estimate
was also positive but uncertain (1.077, 0.995--1.165 per 10 points).
The corresponding claims estimates did not establish an association.

None of the other five flags had raw $p<0.05$ in the main presence or
burden comparisons. Investigation-failure presence had a product-defect
report-count ratio of 1.33 (0.96--1.84; raw $p=0.085$). Restricting the
analysis to the earliest eligible inspection per facility gave 1.58
(1.11--2.26; raw $p=0.013$), but this sensitivity did not survive
correction across its 24 comparisons ($p=0.300$), and investigation
burden showed essentially no association. Supplementary Information S9
reports all flags, outcomes, small-group exclusions and sensitivity
analyses. The results show that narratives distinguish findings within
VAI and provide exploratory outcome associations; they do not establish
reliably different outcome groups within that classification.

```

Version B explains the variance decomposition in plain language, retains the grade-comparison figure and table, and adds the data-integrity burden result with raw and adjusted significance, the investigation sensitivity, the null results for other flags and claims, and the limitation on a worse-outcome subgroup claim. Methods and Supplementary S9 document the added analyses.

## Version C: focused illustration and FAERS interpretation (earlier 21 October revision)

Figure 4 now uses the same percentage display for two introduced examples from the 17-signal profile. Data-integrity share is then carried into the within-VAI FAERS comparison. The full grade table and variance display move to Supplementary S10; the remaining within-VAI outcome tests remain in S9.

```latex
\subsection{Inspection narratives distinguish findings within the same FDA classification}
\label{sec:grade}

We asked whether inspections with the same FDA classification nevertheless
contained different findings. Observation-level codes were aggregated into
17 inspection-level signals, each describing an aspect of the narrative.
For clarity, Figure~\ref{fig:grade} illustrates two of these signals in
160 classified inspections at 87 facilities. \emph{Critical-or-Major share}
is the percentage of observations assigned either of those severity tiers;
\emph{data-integrity share} is the percentage carrying a data-integrity
flag. The two measures summarize different aspects of the same inspection
profile, rather than alternative definitions of inspection quality.

\paragraph{Different findings under a shared classification.}
Critical-or-Major shares overlapped across FDA classifications
(Figure~\ref{fig:grade}a): 49 of 125 VAI inspections (39\%) had a share
at least as high as the median OAI inspection. Data-integrity share
also varied within VAI (Figure~\ref{fig:grade}b). Sixty-one of the
125 inspections contained a data-integrity finding, while 64 contained
none; among inspections with such findings, their share of observations
varied. Thus, the VAI label alone did not identify either the severity
profile or the extent of recorded data-integrity findings. The complete
17-signal comparisons and variance decomposition are in Supplementary
Information S10. These are descriptions of narrative content, not an
assessment of whether FDA assigned a classification correctly.

\begin{figure}[!htbp]
\captionsetup{font=small}
\centering\includegraphics[width=\textwidth,height=.65\textheight,keepaspectratio]{figures/figure3_grade.pdf}
\caption{\textbf{Two inspection signals vary within the same FDA classification.} \textbf{a}, Percentage of observations coded Critical or Major. \textbf{b}, Percentage carrying a data-integrity flag. Both panels show the same 160 drug-quality inspections (NAI, 11; VAI, 125; OAI, 24) using the same percentage scale; each point represents one inspection. Boxes show medians and interquartile ranges, with whiskers extending to 1.5 times the interquartile range. In panel \textbf{a}, the dashed line marks the OAI median; 49 VAI inspections meet or exceed it. In panel \textbf{b}, 61 VAI inspections have at least one data-integrity finding and 64 have none. These are two illustrations from the 17 inspection-level signals, whose full comparison is reported in Supplementary Information S10. Overlap in coded content does not establish grading error.}
\label{fig:grade}
\end{figure}
\FloatBarrier

\paragraph{Exploratory FAERS associations within VAI.}
We carried forward the data-integrity share---the same inspection-level
signal shown in Figure~\ref{fig:grade}b---to ask whether the amount of
such findings was associated with subsequent reporting among inspections
that all received VAI. The FDA Adverse Event Reporting System (FAERS)
contains spontaneous reports of adverse events and product problems.
The facility linkages and reporting definitions are described in the
next subsection (Table~\ref{tab:data_sources}; Methods). This comparison
holds the FDA classification constant while examining differences in
one of the 17 narrative signals.

Among 100 eligible VAI inspections at 67 facilities, a 10-percentage-point
higher data-integrity share was associated with 3.3\% more serious FAERS
reports in the year after inspection, after adjustment for prior
reporting and inspection year (95\% CI 0.7--6.0\%; uncorrected
$p=0.014$). The direction remained positive when each facility was omitted
and after additional adjustment for observation count. The association
did not survive correction for multiple comparisons (Holm $p=0.115$
across the eight focal data-integrity tests). Product-defect reporting
showed a positive but uncertain estimate, and the other flags did not
establish consistent associations. Supplementary Information S9 reports
all tested flags, outcomes, corrections and sensitivity analyses.

The two comparisons therefore address different questions: Figure~\ref{fig:grade}
shows differences in recorded findings within a classification, whereas
the FAERS analysis explores whether one of those differences corresponds
to subsequent reporting. The data-integrity result is suggestive,
not confirmation of a distinct worse-outcome VAI subgroup or evidence
of manufacturing-caused patient harm.

```


## Version D: concise FAERS association wording (active, 21 October 2026)

```latex
\subsection{Inspection narratives distinguish findings within the same FDA classification}
\label{sec:grade}

We asked whether inspections with the same FDA classification nevertheless
contained different findings. Observation-level codes were aggregated into
17 LLM-derived inspection signals, each describing an aspect of the narrative.
For clarity, Figure~\ref{fig:grade} illustrates two of these signals in
160 classified inspections at 87 facilities. \emph{Critical-or-Major share}
is the percentage of observations assigned either of those severity tiers;
\emph{data-integrity share} is the percentage carrying a data-integrity
flag. The two measures summarize different aspects of the same inspection
profile, rather than alternative definitions of inspection quality.

\paragraph{Different findings under a shared classification.}
Critical-or-Major shares overlapped across FDA classifications
(Figure~\ref{fig:grade}a): 49 of 125 VAI inspections (39\%) had a share
at least as high as the median OAI inspection. Data-integrity share
also varied within VAI (Figure~\ref{fig:grade}b). Sixty-one of the
125 inspections contained a data-integrity finding, while 64 contained
none; among inspections with such findings, their share of observations
varied. Thus, the VAI label alone did not identify either the severity
profile or the extent of recorded data-integrity findings. The complete
17-signal comparisons and variance decomposition are in Supplementary
Information S10. These are descriptions of narrative content, not an
assessment of whether FDA assigned a classification correctly.

\begin{figure}[!htbp]
\captionsetup{font=small}
\centering\includegraphics[width=\textwidth,height=.65\textheight,keepaspectratio]{figures/figure3_grade.pdf}
\caption{\textbf{Two LLM-derived inspection signals vary within the same FDA classification.} \textbf{a}, Percentage of observations coded Critical or Major. \textbf{b}, Percentage carrying a data-integrity flag. Both panels show the same 160 drug-quality inspections (NAI, 11; VAI, 125; OAI, 24) using the same percentage scale; each point represents one inspection. Boxes show medians and interquartile ranges, with whiskers extending to 1.5 times the interquartile range. In panel \textbf{a}, the dashed line marks the OAI median; 49 VAI inspections meet or exceed it. In panel \textbf{b}, 61 VAI inspections have at least one data-integrity finding and 64 have none. These are two illustrations from the LLM-derived inspection signals, whose full comparison is reported in Supplementary Information S10. Overlap in coded content does not establish grading error.}
\label{fig:grade}
\end{figure}
\FloatBarrier

\paragraph{Exploratory FAERS associations within VAI.}
We carried forward the data-integrity share---the same inspection-level
signal shown in Figure~\ref{fig:grade}b---to ask whether the amount of
such findings was associated with subsequent adverse-event reporting among inspections
that all received VAI. The FDA Adverse Event Reporting System (FAERS)
contains spontaneous adverse-event reports and product-problem reports.
FAERS reports were linked to inspection facilities through application numbers
using ProPublica Rx Inspector (Methods). This comparison
holds the FDA classification constant while examining differences in
one of the LLM-derived inspection signals.

Among 100 eligible VAI inspections at 67 facilities, a 10-percentage-point
higher data-integrity share was associated with 3.3\% more serious FAERS
adverse-event reports in the year after inspection, after adjustment for prior
adverse-event reporting and inspection year (95\% CI 0.7--6.0\%; uncorrected
$p=0.014$). The association remained positive in checks that excluded each facility
in turn or accounted for the number of observations per inspection.
However, the evidence did not meet the 0.05 threshold after accounting
for the eight focal data-integrity comparisons (Holm-adjusted $p=0.115$). Supplementary Information S9 reports
all tested flags, outcomes, corrections and sensitivity analyses.

The two comparisons therefore address different questions: Figure~\ref{fig:grade}
shows differences in recorded findings within a classification, whereas
the FAERS analysis explores whether one of those differences corresponds
to subsequent adverse-event reporting. The data-integrity result is suggestive,
not confirmation of a distinct worse-outcome VAI subgroup or evidence
of manufacturing-caused patient harm.
```
