# Quordle Strategy Analysis (Math IA)

A data-driven comparison of two Quordle starting-word strategies:

- **Entropic strategy**: prioritizes information gain (higher entropy).
- **Risky strategy**: prioritizes aggressive guess selection.

The project analyzes simulation outputs for all candidate starting words, compares strategy efficiency, and performs a chi-square test to evaluate statistical significance.

## Visuals

### Static analysis plots

![Static Quordle strategy comparison](math_ia_quordle_analysis_static_plots.png)

### Additional result plot

![Quordle analysis results](quordle_analysis_results.png)

### Interactive scatter plot

Open `math_ia_quordle_analysis_scatter_interactive.html` in a browser for hoverable, word-level comparison between strategies.

## What This Repository Contains

### Core Scripts

- `quordle_analysis.py`
  - Loads strategy result CSVs.
  - Merges per-word results.
  - Builds efficiency bins using a guess threshold.
  - Runs a chi-square test of independence.
  - Generates static and interactive visualizations.
  - Exports a summary CSV with final statistics.

- `avg_guess_adj.py`
  - Recomputes `AvgGuesses` to a wins-adjusted value using:
  
  $$G_{win} = \frac{G_{overall} - (1 - R_w)\cdot G_{loss}}{R_w}$$
  
  where:
  - $G_{overall}$ = original average guesses,
  - $R_w$ = win rate,
  - $G_{loss}$ = fixed guesses assigned to a loss (default: 10).

### Key Data Files

- `quordle_results_entropy.csv`, `quordle_results_risky.csv`
  - Raw strategy outputs.
- `quordle_results_entropy_adj.csv`, `quordle_results_risky_adj.csv`
  - Wins-adjusted outputs used for the main statistical comparison.
- `math_ia_statistical_results.csv`, `math_ia_statistical_results_adj.csv`
  - Analysis summaries for original and adjusted runs.
- `statistical_results_summary.csv`
  - Additional summarized statistics.

### Generated Visual Outputs

- `math_ia_quordle_analysis_static_plots.png`
- `math_ia_quordle_analysis_scatter_interactive.html`
- `math_ia_quordle_analysis.png`
- `quordle_analysis_results.png`

## Methodology (High Level)

1. Load entropic and risky strategy results.
2. Merge both datasets on `Word` for aligned comparison.
3. Define efficiency as `AvgGuesses <= threshold`.
4. Build a 2x2 contingency-style count table (efficient vs inefficient by strategy).
5. Apply **chi-square test for independence**.
6. Compare efficiency rates and average guesses.
7. Visualize distributions and word-level behavior.

## Main Results (Adjusted Dataset)

Values below are taken from `math_ia_statistical_results_adj.csv`:

- Sample size: **12,947** starting words
- Threshold: **7.5 guesses**
- Entropic mean guesses: **7.6711**
- Risky mean guesses: **7.8288**
- Entropic efficiency rate: **6.3412%**
- Risky efficiency rate: **0.2472%**
- Difference: **+6.0941 percentage points** (entropic minus risky)
- Chi-square statistic: **752.7502**
- p-value: **1.01e-165**

Interpretation: the adjusted analysis reports a statistically significant association between strategy choice and efficiency, with the entropic approach outperforming the risky baseline under the chosen threshold definition.

## How To Run

### 1. Create and activate a virtual environment (optional but recommended)

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```bash
pip install pandas numpy scipy matplotlib seaborn plotly
```

### 3. Generate wins-adjusted averages

```bash
python avg_guess_adj.py
```

By default, this script reads `quordle_results_entropy.csv` and writes `quordle_results_entropy_adj.csv`.
To produce the risky adjusted file, update `INPUT_FILE` and `OUTPUT_FILE` in `avg_guess_adj.py` and re-run the script.

### 4. Run the full statistical analysis

```bash
python quordle_analysis.py
```

This produces:
- statistical output in the terminal,
- `math_ia_statistical_results_adj.csv`,
- `math_ia_quordle_analysis_static_plots.png`,
- `math_ia_quordle_analysis_scatter_interactive.html`.

## Notes and Assumptions

- Current script defaults are configured around the adjusted CSV files.
- Efficiency depends on a threshold (`7.5` in the adjusted run); changing it affects rates and test outcomes.
- Several similarly named CSVs (for repeated runs) are included for traceability.

## Possible Next Improvements

- Add a `requirements.txt` file for reproducible environment setup.
- Add command-line arguments for file paths and threshold selection.
- Add automated tests for data-loading, adjustment formula, and chi-square pipeline.
- Add a short data dictionary for each CSV schema.
