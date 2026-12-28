### I Have Been Pwned: Evidence from Florida Voter Registration Data

We used [HIBP](https://haveibeenpwned.com/) and emails from the [Florida voter registration database](https://dataverse.harvard.edu/dataset.xhtml?persistentId=doi:10.7910/DVN/UBIG3F) to study how often an address appears in a recorded breach.

The [archived analysis](https://github.com/themains/pwned_voters/blob/0db22e97fa8bcc4d6d0cd71a70e3be266cee9417/notebooks/05_concat_fl_dat_analyze.ipynb) counted at least one breach in 1,131,494 of 1,348,186 rows (83.9%). The [input notebook](notebooks/03_create_final_left_table.ipynb) reports only 1,311,470 rows before filtering. The earlier analysis could count a row more than once and treated missing results as zeros. The original inputs and run log are needed to establish the rate among distinct eligible addresses. These figures cannot establish the percentage of Florida voters whose data were breached.

The tables and figures below describe the archived rows. The mean number of recorded breaches was 6.2 and the median was 5. For serious breaches the mean was 3.7 and the median was 3. A breach is classified as serious if it involved any of the [listed sensitive data classes](notebooks/05_concat_fl_dat_analyze.ipynb). We cannot tell which fields were exposed for each address.

|       |   total_breaches |   serious_breaches |   non_fab_breaches |
|:------|-----------------:|-------------------:|-------------------:|
| count |        1,348,186 |          1,348,186 |          1,348,186 |
| mean  |      6.22427     |        3.65431     |        6.22425     |
| std   |      5.865       |        3.90145     |        5.86484     |
| min   |      0           |        0           |        0           |
| 25%   |      1           |        1           |        1           |
| 50%   |      5           |        3           |        5           |
| 75%   |     10           |        6           |       10           |
| max   |    390           |      333           |      389           |



### Digital Divide: Sociodemographic Predictors of Breaches

The curves smooth individual breach counts by age, measured as 2022 minus birth year. The median count was 3 through age 25, 5 at ages 26–50 and 51–65, and 4 at ages 66–120. The [second curve](figs/age_winsorized_breaches.png) caps the upper fifth of counts before smoothing.

The median was 5 for both men and women. The 75th percentile was 10 for women and 9 for men. The two rows shown cover 1,326,868 records, leaving 21,318 outside this comparison. For race/ethnicity, NH White, NH Black, and 'Other' have a higher median (5) than other racial groups (4).

<img src = "figs/age_breaches.png" width = 500px>


**Total Breaches by Self-Identified Gender**


| gender   |   count |   mean |   std |   min |   25 |   50 |   75 |   max |
|:---------|--------:|-------:|------:|------:|-----:|-----:|-----:|------:|
| F        |  721828 |    6.4 |   5.8 |     0 |    2 |    5 |   10 |   157 |
| M        |  605040 |    6   |   5.9 |     0 |    1 |    5 |    9 |   390 |


**Total Breaches by Self-Identified Race**

| race_lit         |   count |   mean |   std |   min |   25 |   50 |   75 |   max |
|:-----------------|--------:|-------:|------:|------:|-----:|-----:|-----:|------:|
| Asian            |   30518 |    5.9 |   5.8 |     0 |    1 |    4 |    9 |   154 |
| Hispanic         |  317399 |    5.8 |   5.7 |     0 |    1 |    4 |    9 |   210 |
| Multi-Racial     |   10046 |    5.7 |   5.8 |     0 |    1 |    4 |    9 |   145 |
| NH Black         |  184947 |    5.8 |   5.7 |     0 |    1 |    5 |    9 |   265 |
| NH White         |  750527 |    6.5 |   6   |     0 |    2 |    5 |   10 |   390 |
| Native Americans |    3764 |    5.8 |   5.7 |     0 |    1 |    4 |    9 |    42 |
| Other            |   27028 |    6.2 |   5.9 |     0 |    1 |    5 |    9 |   123 |
| Unknown          |   23957 |    5.3 |   5.6 |     0 |    1 |    4 |    8 |   195 |


### Scripts

1. [Get Emails from Florida Voter DB](notebooks/01_fl_dat.ipynb)
2. [Valid Email Or Not](notebooks/02_valid_email_or_not.ipynb)
3. [Final Data](notebooks/03_create_final_left_table.ipynb)
4. [Get HIBP Data](notebooks/04_get_hibp.ipynb)
5. [Analysis](notebooks/05_concat_fl_dat_analyze.ipynb)

Run the analysis from the repository root with the input table, saved results and log from the same run. Notebook 05 checks that each eligible address has exactly one outcome, that all breach names have metadata, and that the join preserves the number of eligible rows. Only an explicit no-match response in the log counts as zero. The private inputs are excluded from this repository.

Run the offline checks with pandas installed using `python -m unittest discover -s tests`. They use synthetic examples.

### HIBP Data

https://doi.org/10.7910/DVN/NTN9EP

### References

1. https://gsood.com/research/papers/pwned.pdf
2. https://github.com/themains/bad_domains



## 🔗 Adjacent Repositories

- [themains/pwned_pols](https://github.com/themains/pwned_pols) — A third of the politicians have had their data breached at least once. More alarmingly, over one in five have had their sensitive data, such as bank account numbers, biometric data, browsing history, chat logs, credit card CVV, etc., breached.
- [themains/private_blacklight](https://github.com/themains/private_blacklight) — Privacy Online and Digital Divide on Online Privacy
- [themains/pwned](https://github.com/themains/pwned_survey) — How Often Are Americans' Accounts Breached?
- [themains/private_gov](https://github.com/themains/private_gov) — How common are third-party cookies, trackers, key loggers, etc. on government websites?
- [themains/bad_domains](https://github.com/themains/bad_domains) — Exposure to Malicious Websites
