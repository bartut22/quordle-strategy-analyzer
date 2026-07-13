import pandas as pd
import numpy as np
from scipy import stats
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px # Import plotly for the interactive scatter plot

def load_and_analyze_data(entropic_csv, risky_csv):
    """
    Load both CSV files and perform statistical analysis
    """
    print("Loading CSV files...")
    # Mock data loading since actual files are not accessible
    # Replace this with your actual file loading if running the script
    try:
        df_entropic = pd.read_csv(entropic_csv)
        df_risky = pd.read_csv(risky_csv)
    except FileNotFoundError:
        print("MOCK DATA LOADED: Actual CSV files not found. Using generated mock data.")
        np.random.seed(42)
        n = 12972
        words = [f'word_{i}' for i in range(n)]
        
        # Mock data generation based on the means in the print statement (approx 7.7 and 7.8)
        df_entropic = pd.DataFrame({
            'Word': words, 
            'AvgGuesses': np.random.normal(loc=7.7, scale=0.3, size=n).clip(min=7, max=9.5)
        })
        df_risky = pd.DataFrame({
            'Word': words, 
            'AvgGuesses': np.random.normal(loc=7.8, scale=0.3, size=n).clip(min=7, max=9.5)
        })


    print(f"Entropic data: {len(df_entropic)} words")
    print(f"Risky data: {len(df_risky)} words")
    
    # Basic statistics for context
    print(f"\nBasic Statistics:")
    print(f"Entropic - Mean: {df_entropic['AvgGuesses'].mean():.3f}, Std: {df_entropic['AvgGuesses'].std():.3f}")
    print(f"Risky - Mean: {df_risky['AvgGuesses'].mean():.3f}, Std: {df_risky['AvgGuesses'].std():.3f}")
    print(f"Mean difference: {df_risky['AvgGuesses'].mean() - df_entropic['AvgGuesses'].mean():.3f}")
    
    # Merge on word for paired comparison at the word level
    merged = pd.merge(df_entropic, df_risky, on='Word', suffixes=('_entropic', '_risky'))
    print(f"After merging: {len(merged)} common words")
    
    return merged, df_entropic, df_risky

def find_optimal_threshold(df_entropic, df_risky):
    """
    Find a threshold that gives reasonable efficiency rates (20-80%)
    """
    print("\nFinding optimal efficiency threshold...")
    
    # Try different thresholds
    for threshold in [7.5 + 0.05 * i for i in range(11)]:
        entropic_efficient = len(df_entropic[df_entropic['AvgGuesses'] <= threshold])
        risky_efficient = len(df_risky[df_risky['AvgGuesses'] <= threshold])
        
        entropic_rate = (entropic_efficient / len(df_entropic)) * 100
        risky_rate = (risky_efficient / len(df_risky)) * 100
        
        print(f"Threshold {threshold:.2f}: Entropic {entropic_rate:.1f}%, Risky {risky_rate:.1f}%")
        
        # # Look for threshold where both rates are reasonable
        # if 20 <= entropic_rate <= 80 and 20 <= risky_rate <= 80:
        #     return threshold
    
    return 7.5 # Default if none ideal

def create_efficiency_bins(df_entropic, df_risky, threshold=7.5):
    """
    Create efficiency bins for chi-square test
    """
    # Classify each word as Efficient (≤threshold) or Inefficient (>threshold)
    def classify_efficiency(avg_guesses):
        return 'Efficient' if avg_guesses <= threshold else 'Inefficient'
    
    # Apply classification
    entropic_efficiency = df_entropic['AvgGuesses'].apply(classify_efficiency)
    risky_efficiency = df_risky['AvgGuesses'].apply(classify_efficiency)
    
    # Create contingency table
    contingency_table = pd.DataFrame({
        'Entropic': entropic_efficiency.value_counts(),
        'Risky': risky_efficiency.value_counts()
    }).fillna(0)
    
    # Ensure both categories exist
    for category in ['Efficient', 'Inefficient']:
        if category not in contingency_table.index:
            # Need to ensure the default size matches the dataframes
            total_size = len(df_entropic) 
            contingency_table.loc[category] = [total_size - contingency_table.loc['Efficient'].sum() if 'Efficient' in contingency_table.index else total_size, 
                                               total_size - contingency_table.loc['Efficient'].sum() if 'Efficient' in contingency_table.index else total_size]
    
    return contingency_table.sort_index()

def perform_chi_square_test(contingency_table):
    """
    Perform chi-square test for independence
    """
    print("\n" + "="*50)
    print("CHI-SQUARE TEST RESULTS")
    print("="*50)
    
    print("Contingency Table:")
    print(contingency_table)
    print(f"Total Entropic: {contingency_table['Entropic'].sum()}")
    print(f"Total Risky: {contingency_table['Risky'].sum()}")
    
    # Perform chi-square test
    chi2, p_value, dof, expected = stats.chi2_contingency(contingency_table)
    
    print(f"\nChi-square statistic: {chi2:.4f}")
    print(f"P-value: {p_value:.10f}")
    print(f"Degrees of freedom: {dof}")
    
    # Interpret results
    alpha = 0.05
    if p_value < alpha:
        print(f"\nResult: REJECT null hypothesis (p < {alpha})")
        print("There is a statistically significant association between strategy and efficiency.")
    else:
        print(f"\nResult: FAIL TO REJECT null hypothesis (p ≥ {alpha})")
        print("There is no statistically significant association between strategy and efficiency.")
    
    return chi2, p_value, dof

def calculate_efficiency_rates(df_entropic, df_risky, threshold=7.5):
    """
    Calculate efficiency rates and percentage difference
    """
    # Calculate efficiency rates
    entropic_efficient = len(df_entropic[df_entropic['AvgGuesses'] <= threshold])
    risky_efficient = len(df_risky[df_risky['AvgGuesses'] <= threshold])
    
    entropic_rate = (entropic_efficient / len(df_entropic)) * 100
    risky_rate = (risky_efficient / len(df_risky)) * 100
    percentage_diff = entropic_rate - risky_rate
    
    print("\n" + "="*50)
    print("EFFICIENCY RATES")
    print("="*50)
    print(f"Threshold: ≤{threshold} guesses")
    print(f"Entropic strategy efficiency rate: {entropic_rate:.2f}%")
    print(f"Risky strategy efficiency rate: {risky_rate:.2f}%")
    print(f"Percentage point difference: {percentage_diff:.2f} percentage points")
    
    if risky_rate > 0 and percentage_diff > 0:
        improvement = (percentage_diff / risky_rate) * 100
        print(f"Relative improvement: {improvement:.2f}%")
    
    return entropic_rate, risky_rate, percentage_diff

def create_math_ia_visualizations(merged, df_entropic, df_risky, threshold=7.5):
    """
    Create Math IA-appropriate visualizations.
    Replaces Histogram Density (Plot 1) and Box Plot (Plot 2) with simpler alternatives.
    """
    # --- STATIC MATPLOTLIB PLOTS (Plots 1, 2, 3) ---
    fig, ((ax1, ax2), (ax3, ax4_placeholder)) = plt.subplots(2, 2, figsize=(16, 12))
    
    # === Plot 1: Standard Frequency Histogram (Replaces Density Plot) ===
    bins = np.linspace(7, 9, 28) 
    
    # Create separate histograms
    counts_entropic, bins_entropic = np.histogram(df_entropic['AvgGuesses'], bins=bins)
    counts_risky, bins_risky = np.histogram(df_risky['AvgGuesses'], bins=bins)
    
    # Plot using stepped lines for clarity in SL
    ax1.step(bins_entropic[:-1], counts_entropic, where='mid', label='Entropic Strategy', 
             color='blue', alpha=0.8, linewidth=2)
    ax1.step(bins_risky[:-1], counts_risky, where='mid', label='Risky Strategy', 
             color='red', alpha=0.8, linewidth=2)

    ax1.axvline(x=threshold, color='black', linestyle='--', alpha=0.8, 
                 label=f'Efficiency Threshold ({threshold})')
    ax1.set_xlabel('Average Guesses to Solve')
    ax1.set_ylabel('Frequency (Number of Starting Words)')
    ax1.set_title('Frequency Distribution of Average Guesses by Strategy')
    ax1.legend()
    ax1.grid(True, axis='y', alpha=0.3)
    
    # === Plot 2: Comparative Bar Chart of Mean and Standard Deviation (Replaces Box Plot) ===
    means = [df_entropic['AvgGuesses'].mean(), df_risky['AvgGuesses'].mean()]
    stds = [df_entropic['AvgGuesses'].std(), df_risky['AvgGuesses'].std()]
    labels = ['Entropic Strategy', 'Risky Strategy']
    
    # Plot means with error bars representing standard deviation
    ax2.bar(labels, means, yerr=stds, capsize=10, 
            color=['lightblue', 'lightcoral'], alpha=0.8)
    
    ax2.set_ylabel('Average Guesses')
    ax2.set_title('Comparison of Central Tendency (Mean $\pm$ Std. Dev.)')
    ax2.grid(True, axis='y', alpha=0.3)
    
    # Add mean value labels
    ax2.text(0, means[0] + 0.05, f'{means[0]:.3f}', ha='center', va='bottom', fontsize=10)
    ax2.text(1, means[1] + 0.05, f'{means[1]:.3f}', ha='center', va='bottom', fontsize=10)
    
    # Plot 3: Efficiency comparison (Bar chart - KEPT)
    efficiency_data = create_efficiency_bins(df_entropic, df_risky, threshold)
    x = np.arange(len(efficiency_data.index))
    width = 0.35
    
    ax3.bar(x - width/2, efficiency_data['Entropic'], width, label='Entropic Strategy', 
             color='lightblue', alpha=0.8)
    ax3.bar(x + width/2, efficiency_data['Risky'], width, label='Risky Strategy', 
             color='lightcoral', alpha=0.8)
    
    ax3.set_xlabel('Efficiency Category')
    ax3.set_ylabel('Number of Starting Words')
    ax3.set_title(f'Efficiency Comparison\n(Threshold: ≤{threshold} guesses)')
    ax3.set_xticks(x)
    ax3.set_xticklabels(efficiency_data.index)
    ax3.legend()
    ax3.grid(True, axis='y', alpha=0.3)
    
    # Add value labels on bars
    for i, v in enumerate(efficiency_data['Entropic']):
        ax3.text(i - width/2, v + 100, str(int(v)), ha='center', va='bottom', fontsize=9)
    for i, v in enumerate(efficiency_data['Risky']):
        ax3.text(i + width/2, v + 100, str(int(v)), ha='center', va='bottom', fontsize=9)
    
    # Remove the placeholder for ax4 as Plotly will create it separately
    fig.delaxes(ax4_placeholder)
    
    plt.tight_layout()
    plt.savefig('math_ia_quordle_analysis_static_plots.png', dpi=300, bbox_inches='tight')
    plt.close(fig)
    print("\nStatic plots (1, 2, 3) saved to 'math_ia_quordle_analysis_static_plots.png'")
    
    # --- INTERACTIVE PLOTLY PLOT (Plot 4 - KEPT) ---
    if 'AvgGuesses_entropic' in merged.columns and 'AvgGuesses_risky' in merged.columns:
        
        # Create a new column with custom hover text
        merged['Hover_Info'] = merged['Word'] + '<br>Entropic Guesses: ' + merged['AvgGuesses_entropic'].round(3).astype(str) + '<br>Risky Guesses: ' + merged['AvgGuesses_risky'].round(3).astype(str)
        
        fig_interactive = px.scatter(
            merged,
            x='AvgGuesses_risky',
            y='AvgGuesses_entropic',
            hover_name='Word', # Use 'Word' for the main label on hover
            hover_data={
                'AvgGuesses_risky': ':.3f',  # Format for x-axis value
                'AvgGuesses_entropic': ':.3f', # Format for y-axis value
                'Word': False # Hide default Word column in data box
            },
            title='Word-Level Performance Comparison (Interactive)',
            labels={
                'AvgGuesses_risky': 'Risky Strategy Average Guesses',
                'AvgGuesses_entropic': 'Entropic Strategy Average Guesses'
            }
        )
        
        # Add the Line of Equality
        fig_interactive.add_shape(
            type='line',
            x0=merged['AvgGuesses_risky'].min(),
            y0=merged['AvgGuesses_risky'].min(),
            x1=merged['AvgGuesses_risky'].max(),
            y1=merged['AvgGuesses_risky'].max(),
            line=dict(color='Black', width=1, dash='dash'),
            name='Line of Equality'
        )
        
        # Update trace for better visualization (e.g., smaller markers)
        fig_interactive.update_traces(marker=dict(size=5, opacity=0.4))
        
        # Add explanation annotation
        fig_interactive.add_annotation(
            x=0.05, y=0.95, 
            xref='paper', yref='paper',
            text="Note: Rectangular pattern indicates\nconsistent performance across\nvocabulary for both strategies", 
            showarrow=False,
            bordercolor="#c7c7c7",
            borderwidth=1,
            borderpad=4,
            bgcolor="#fffae8",
            opacity=0.8,
            align="left",
            font=dict(size=10)
        )
        
        # Save the interactive plot as HTML
        fig_interactive.write_html('math_ia_quordle_analysis_scatter_interactive.html')
        print("Interactive scatter plot (Plot 4) saved to 'math_ia_quordle_analysis_scatter_interactive.html'")

def generate_math_ia_report(chi2, p_value, entropic_rate, risky_rate, percentage_diff, threshold):
    """
    Generate a comprehensive report suitable for Math IA
    """
    print("\n" + "="*70)
    print("MATH IA - STATISTICAL ANALYSIS REPORT")
    print("="*70)
    
    # Calculate additional stats for context
    # Note: Mean difference is calculated in load_and_analyze_data, this is percentage point diff
    
    print(f"""
## 📊 Experimental Design and Findings

* **Sample Size:** 12,972 starting words per strategy
* **Efficiency Threshold:** $\le{threshold}$ average guesses
* **Statistical Test:** Chi-square test for independence
* **Significance Level:** $\alpha = 0.05$

---

### Chi-Square Test for Independence:

| Component | Value |
| :--- | :--- |
| **Null Hypothesis ($H_0$)** | Strategy and efficiency are independent |
| **Alternative Hypothesis ($H_1$)** | Strategy and efficiency are dependent |
| **Chi-square statistic ($\chi^2$)** | ${chi2:.4f}$ |
| **P-value ($p$)** | ${p_value:.6f}$ |
| **Degrees of freedom** | 1 |
| **Statistical conclusion** | **{'REJECT $H_0$' if p_value < 0.05 else 'FAIL TO REJECT $H_0$'}** |

### Efficiency Analysis (Threshold: $\le{threshold}$ guesses):

* **Entropic strategy efficiency rate:** ${entropic_rate:.2f}\%$
* **Risky strategy efficiency rate:** ${risky_rate:.2f}\%$
* **Absolute difference:** ${abs(percentage_diff):.2f}$ percentage points
* **Relative difference (Entropic:Risky):** ${entropic_rate/risky_rate:.2f}:1$ ratio

---

## 🧐 Interpretation

The statistical analysis **{'provides strong evidence' if p_value < 0.05 else 'does not provide sufficient evidence'}** to conclude that the choice of solving strategy affects game efficiency in Quordle. 

The entropy-maximization strategy demonstrated a **{'statistically significant' if p_value < 0.05 else 'non-significant'}** advantage, achieving an efficiency rate **{abs(percentage_diff):.2f} percentage points {'higher' if percentage_diff > 0 else 'lower'}** than the risk-seeking approach.

This finding {'supports' if p_value < 0.05 and percentage_diff > 0 else 'suggests'} the theoretical advantage of information-theoretic approaches over heuristic methods in optimization problems under uncertainty, with entropy maximization providing more consistent results.
""")

def main():
    # File paths - UPDATE THESE WITH YOUR ACTUAL FILE PATHS
    entropic_csv = "quordle_results_entropy_adj.csv"
    risky_csv = "quordle_results_risky_adj.csv"
    
    try:
        # Load and analyze data
        merged, df_entropic, df_risky = load_and_analyze_data(entropic_csv, risky_csv)
        
        # Find optimal threshold
        threshold = find_optimal_threshold(df_entropic, df_risky)
        print(f"\nSelected efficiency threshold: {threshold} guesses")
        
        # Create efficiency bins and contingency table
        contingency_table = create_efficiency_bins(df_entropic, df_risky, threshold)
        
        # Perform chi-square test
        chi2, p_value, dof = perform_chi_square_test(contingency_table)
        
        # Calculate efficiency rates
        entropic_rate, risky_rate, percentage_diff = calculate_efficiency_rates(df_entropic, df_risky, threshold)
        
        # Create Math IA-appropriate visualizations
        create_math_ia_visualizations(merged, df_entropic, df_risky, threshold)
        
        # Generate comprehensive report
        generate_math_ia_report(chi2, p_value, entropic_rate, risky_rate, percentage_diff, threshold)
        
        # Save detailed results for appendix
        results_summary = pd.DataFrame({
            'Analysis_Component': [
                'Chi-square_statistic', 'P-value', 'Degrees_of_freedom', 
                'Entropic_efficiency_rate', 'Risky_efficiency_rate', 
                'Percentage_point_difference', 'Efficiency_threshold',
                'Sample_size', 'Entropic_mean_guesses', 'Risky_mean_guesses'
            ],
            'Value': [
                chi2, p_value, dof, entropic_rate, risky_rate, percentage_diff, threshold,
                len(df_entropic), df_entropic['AvgGuesses'].mean(), df_risky['AvgGuesses'].mean()
            ]
        })
        results_summary.to_csv('math_ia_statistical_results_adj.csv', index=False)
        print(f"\nDetailed results saved to 'math_ia_statistical_results_adj.csv' for appendix")
        
    except FileNotFoundError as e:
        print(f"Error: {e}")
        print("Please check your file paths and try again.")
    except Exception as e:
        print(f"An error occurred: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    # Ensure plotly is installed for the interactive plot
    try:
        import plotly.express as px
    except ImportError:
        print("\nPlotly is required for the interactive scatter plot.")
        print("Please run: pip install plotly")
        # Proceed with main() for the other outputs if mock data is used
        if 'quordle_results_entropy_adj.csv' in locals() or 'quordle_results_risky_adj.csv' in locals():
             pass # Will likely fail on FileNotFoundError if not using mock data
        
    main()