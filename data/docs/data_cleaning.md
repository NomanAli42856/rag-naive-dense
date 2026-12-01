# Data Cleaning

Data cleaning is the process of finding and fixing inaccurate, incomplete, inconsistent or duplicate data so that analysis and models can be trusted. The common saying is garbage in, garbage out.

## Missing values
First measure how much is missing and why. If only a few rows are affected and the loss is random, drop them. Otherwise impute: use the median for skewed numeric columns, the mean for roughly symmetric ones, and the mode or the label Unknown for categories. Adding a flag column that records which values were missing can keep useful information.

## Duplicates and inconsistent values
Duplicate rows inflate counts and totals, so remove them after deciding which columns define a duplicate. Inconsistent text such as lahore, LAHORE and Lahore should be standardised with trimming, case conversion and a mapping of variants to one label.

## Outliers
The IQR rule marks a value as an outlier when it is below Q1 minus 1.5 times the IQR or above Q3 plus 1.5 times the IQR, where IQR is Q3 minus Q1. An outlier is not always an error: investigate it first, because a genuine extreme value carries real information and should not be removed blindly.
