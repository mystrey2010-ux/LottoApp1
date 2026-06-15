# Lotto Number Generator

This project contains two Python scripts for analyzing UK Lotto and Euromillions lottery data to generate number combinations based on historical trends.

## Project Structure

- `lotto.py` - Analyzes UK Lotto historical data and generates tickets based on frequency analysis
- `euromillions.py` - Analyzes Euromillions historical data and generates tickets based on frequency analysis
- `data/` - Directory for storing downloaded lottery data (will be created automatically)

## Features

- Extracts historical lottery results from online sources
- Analyzes number frequency patterns
- Generates multiple ticket combinations based on different strategies:
  1. Most frequently drawn numbers
  2. Pairing frequency analysis
  3. Range balancing for comprehensive coverage
  4. Strategic mix of less common but popular numbers

## Requirements

- Python 3.x
- requests library
- pandas library
- io library (built-in)
- re library (built-in)
- os library (built-in)

## Usage

To run the UK Lotto analysis:
```bash
python lotto.py
```

To run the Euromillions analysis:
```bash
python euromillions.py
```

The scripts will automatically download data, process it, and generate 4 different ticket combinations for each lottery type.

## Data Storage

The scripts will create a `data/` directory to store downloaded CSV files. The data is fetched from external sources and may be updated regularly.