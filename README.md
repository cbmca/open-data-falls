# Can the way you walk predict a fall?

An open-data check on one measure of walking stability, carried out with an AI research assistant.

**Short answer:** not reliably, with this measure and these data. The result moved with analysis settings, and the most promising lead did not hold up in a second group.

- Plain-language summary: `docs/index.html` ([picture below](#preview))
- Full write-up with references: `docs/paper.html`
- [Analysis plan, with deviations](analysis/PLAN.md)

**To read the pages:** GitHub shows HTML files as code. Choose **Code → Download ZIP**, unzip, and open `docs/index.html` in a browser.

**Status:** a working draft. Not peer reviewed. Prepared with AI assistance.

**Disclosure:** the author is the sibling of Patricia M. Young, whose research is the starting point. She is not an author of this work.

## Results

| | |
|---|---|
| Home recordings analysed | 69 people, 29 of them fallers |
| Analysis settings tried | 192 |
| Range of AUC (0.5 = coin flip) | 0.37 to 0.66 |
| Best setting against chance relabelling | p = 0.77 |
| Planned follow-up test in 131 other people | AUC 0.52 (95% CI 0.42 to 0.62) |

## Reproduce it

Needs Python 3.14 (the version tested), `curl` and `shasum`, and about 21 GB of disk.

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
./get_data.sh
cd analysis
../.venv/bin/python test_stability.py   # known-answer checks
../.venv/bin/python run.py              # about 30 minutes; rewrites results/segments.csv
../.venv/bin/python stats.py > results/summary.txt
../.venv/bin/python posthoc.py > results/posthoc.txt
../.venv/bin/python followup.py > results/followup.txt
../.venv/bin/python benchmark.py
```

`results/segments.csv` is included, but `stats.py` also reads the raw recordings (for ages, stride timing and the lab walks).

To rebuild the two pages: `.venv/bin/python paper/build.py` and `.venv/bin/python site/build_page.py`.

## Data

No raw data is stored here. Both sources are public and keep their own licences.

- [Long Term Movement Monitoring Database](https://physionet.org/content/ltmm/1.0.0/), PhysioNet, Open Data Commons Attribution License.
- [Supporting data of Bizovska et al. 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC5944953/), PLOS ONE, CC BY.

The files in `analysis/results/` are derived from these datasets and use their de-identified record codes.

## Limits

The original experiments were not repeated. Sensor position, walking surface and signal processing differ from the 2011 study. Falls were self-reported. The walking detector was not checked against labelled recordings. The analysis plan was written before group comparisons but was not time-stamped by an outside service.

## Licence

Code: MIT. Text and figures: CC BY 4.0. See [LICENSE](LICENSE).

## Preview

A still picture of the summary page. The downloaded version is interactive.

![The plain-language summary page](docs/preview.png)
