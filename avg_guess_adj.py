import pandas as pd
import numpy as np
import os

def convert_average_guesses(input_csv_path, output_csv_path, guesses_for_loss=10):
    """
    Reads a CSV file, recalculates the 'AvgGuesses' field to exclude losses
    based on the 'WinRate', and saves the result to a new CSV file.

    The formula used for conversion is:
    G_win = (G_overall - (1 - R_w) * G_loss) / R_w
    Where:
    G_overall = Original AvgGuesses
    R_w = WinRate
    G_loss = Guesses designated for a loss (default is 10)

    Args:
        input_csv_path (str): Path to the original input CSV file.
        output_csv_path (str): Path where the new CSV file will be saved.
        guesses_for_loss (int): The fixed number of guesses assigned to a loss.
    """
    try:
        # 1. Load the data using pandas
        df = pd.read_csv(input_csv_path)

        print(f"Successfully loaded {len(df)} records from '{input_csv_path}'.")
        print("Starting conversion...")

        # 2. Check for required columns
        required_columns = ['AvgGuesses', 'WinRate']
        if not all(col in df.columns for col in required_columns):
            print(f"Error: CSV is missing one or more required columns: {required_columns}")
            return

        # Ensure the columns are numeric for calculation
        df['AvgGuesses'] = pd.to_numeric(df['AvgGuesses'], errors='coerce')
        df['WinRate'] = pd.to_numeric(df['WinRate'], errors='coerce')

        # Drop rows where essential values are missing after conversion
        df.dropna(subset=required_columns, inplace=True)

        # 3. Apply the vectorized conversion formula
        # This calculates the new Wins-Only Average Guesses for every row simultaneously.
        
        # Calculate the numerator: G_overall - (1 - R_w) * G_loss
        numerator = df['AvgGuesses'] - (1 - df['WinRate']) * guesses_for_loss
        
        # Calculate the denominator: R_w. We must handle R_w = 0 to avoid division by zero.
        # Use numpy.where to check for WinRate == 0 and assign a safe value (like NaN or 0)
        # to the new average if the win rate is zero, otherwise, divide normally.
        # Assuming R_w will never be exactly 0.0 in real-world data, but robust code handles it.
        # If WinRate is 0, the result is undefined, so we set it to the loss value (10) 
        # or just keep the original AvgGuesses (which is 10 if R_w=0 and G_overall=10).
        
        # For simplicity and correctness in your context:
        # If R_w is zero, it means every game was a loss (AvgGuesses should be 10), 
        # so the "wins-only" average is irrelevant, or technically still 10 (the loss value).
        # We will set the result to the loss value (10) for rows where WinRate is effectively zero.
        
        df['NewAvgGuesses'] = np.where(
            df['WinRate'] > 0.001,  # Condition: Check if WinRate is greater than a tiny epsilon
            numerator / df['WinRate'], # True: Apply the formula
            guesses_for_loss          # False: Set to the loss value (10)
        )

        # 4. Replace the old column with the new one and drop the temporary column
        df['AvgGuesses'] = df['NewAvgGuesses'].round(4) # Round to 4 decimal places for clean formatting
        df.drop(columns=['NewAvgGuesses'], inplace=True)
        
        print("Conversion complete.")
        
        # 5. Save the modified DataFrame to the output CSV
        df.to_csv(output_csv_path, index=False)
        
        print(f"\nSuccessfully saved the modified data to '{output_csv_path}'.")
        print("The first few rows of the new data:")
        print(df.head())

    except FileNotFoundError:
        print(f"Error: The input file '{input_csv_path}' was not found.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

# --- Configuration ---
# You need to change 'your_quordle_data.csv' to the actual name of your file.
INPUT_FILE = 'quordle_results_entropy.csv'
OUTPUT_FILE = 'quordle_results_entropy_adj.csv'
LOSS_GUESS_COUNT = 10 
# ---------------------

# Example usage:
convert_average_guesses(INPUT_FILE, OUTPUT_FILE, LOSS_GUESS_COUNT)