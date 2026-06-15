import requests
import pandas as pd
from io import StringIO
import re
import os

def extract_euromillions_data():
    """Extract Euromillions historic results from the web and save to CSV"""
    
    # URL for the Euro Millions historic results
    url = "https://lottery.merseyworld.com/cgi-bin/lottery?days=20&Machine=Z&Ballset=0&order=0&show=1&year=0&display=CSV"

    # Fetch the CSV data
    response = requests.get(url)
    response.raise_for_status()

    # Extract just the table data by finding the PRE section
    content = response.text

    # Find the PRE tag which contains our data
    pre_match = re.search(r'<PRE>(.*?)</PRE>', content, re.DOTALL)
    if pre_match:
        pre_content = pre_match.group(1)
        
        # Split into lines and filter out empty lines
        lines = [line.strip() for line in pre_content.split('\n') if line.strip()]
        
        # Find the header line (should be first non-comment line with column names)
        header_line = None
        data_lines = []
        
        for line in lines:
            if line.startswith('#') or not line or line.startswith('<'):
                continue  # Skip comments and HTML tags
            elif 'No., Day,' in line:
                header_line = line
                continue
            else:
                if header_line:
                    # This is a data row - but we need to filter out footer lines
                    if not line.startswith('This page shows') and not line.startswith('Data obtained from'):
                        data_lines.append(line)
        
        if header_line and data_lines:
            # Create a DataFrame from the extracted data
            try:
                # Combine cleaned header and data to create CSV-like string
                csv_content = header_line + '\n' + '\n'.join(data_lines)
                
                df = pd.read_csv(StringIO(csv_content))
                
                # Trim all string columns and remove extra whitespace
                for col in df.columns:
                    if df[col].dtype == 'object':  # Only process string columns
                        df[col] = df[col].astype(str).str.strip()
                
                # Save to file
                os.makedirs('data', exist_ok=True)
                df.to_csv('data/euromillions_data.csv', index=False)
                
                return df
                
            except Exception as e:
                print(f"Error creating DataFrame: {e}")
                return None
        else:
            print("Could not extract header and data lines properly")
            return None
    else:
        print("Could not find PRE section in HTML content")
        return None

def count_euromillions_wins(df, ticket_numbers):
    """Count how many times each EuroMillions ticket has won at different tiers"""
    
    # Initialize counters for each winning tier (Euromillions has different tiers)
    wins = {
        'tier_1': 0,  # 5 main + 2 stars (Jackpot)
        'tier_2': 0,   # 5 main + 1 star
        'tier_3': 0,    # 5 main 
        'tier_4': 0,    # 4 main + 2 stars
        'tier_5': 0,    # 4 main + 1 star
        'tier_6': 0,    # 4 main
        'tier_7': 0,    # 3 main + 2 stars
        'tier_8': 0,    # 3 main + 1 star
        'tier_9': 0,    # 3 main
        'tier_10': 0,   # 2 main + 2 stars
        'tier_11': 0,   # 2 main + 1 star
        'tier_12': 0,   # 2 main
        'tier_13': 0,   # 1 main + 2 stars
        'tier_14': 0,   # 1 main + 1 star
        'tier_15': 0    # 1 main
    }
    
    # Process each draw
    for index, row in df.iterrows():
        # Extract the main numbers from this draw (N1 to N5)
        draw_main = []
        for j in range(1, 6):  # N1 to N5
            col_name = f'N{j}'
            if col_name in df.columns:
                draw_main.append(row[col_name])
        
        # Extract the lucky stars from this draw (L1, L2)
        draw_stars = []
        for j in range(1, 3):  # L1, L2
            col_name = f'L{j}'
            if col_name in df.columns:
                draw_stars.append(row[col_name])
        
        # Count main number matches
        main_matches = len(set(draw_main) & set(ticket_numbers[:5]))
        
        # Count star matches
        star_matches = len(set(draw_stars) & set(ticket_numbers[5:]))
        
        # Determine which tier (if any) this ticket would have won
        if main_matches == 5 and star_matches == 2:
            wins['tier_1'] += 1
        elif main_matches == 5 and star_matches == 1:
            wins['tier_2'] += 1
        elif main_matches == 5:
            wins['tier_3'] += 1
        elif main_matches == 4 and star_matches == 2:
            wins['tier_4'] += 1
        elif main_matches == 4 and star_matches == 1:
            wins['tier_5'] += 1
        elif main_matches == 4:
            wins['tier_6'] += 1
        elif main_matches == 3 and star_matches == 2:
            wins['tier_7'] += 1
        elif main_matches == 3 and star_matches == 1:
            wins['tier_8'] += 1
        elif main_matches == 3:
            wins['tier_9'] += 1
        elif main_matches == 2 and star_matches == 2:
            wins['tier_10'] += 1
        elif main_matches == 2 and star_matches == 1:
            wins['tier_11'] += 1
        elif main_matches == 2:
            wins['tier_12'] += 1
        elif main_matches == 1 and star_matches == 2:
            wins['tier_13'] += 1
        elif main_matches == 1 and star_matches == 1:
            wins['tier_14'] += 1
        elif main_matches == 1:
            wins['tier_15'] += 1
    
    return wins

def generate_euromillions_tickets(df):
    """Generate 4 different ticket sets based on Euromillions historical analysis"""
    
    # Extract all main numbers (N1 to N5) and lucky stars (L1, L2)
    main_numbers = []
    lucky_stars = []
    
    for i in range(len(df)):
        for j in range(1, 6):  # N1 to N5
            col_name = f'N{j}'
            if col_name in df.columns:
                main_numbers.append(df.iloc[i][col_name])
        for j in range(1, 3):  # L1, L2
            col_name = f'L{j}'
            if col_name in df.columns:
                lucky_stars.append(df.iloc[i][col_name])

    # Count frequency of each number
    from collections import Counter
    main_counts = Counter(main_numbers)
    star_counts = Counter(lucky_stars)

    print("\nEUROMILLIONS TICKET GENERATION")
    print("=" * 40)
    
    # Get the most frequently drawn numbers (top 15 for main, top 10 for stars)
    top_main = [num for num, count in main_counts.most_common(15)]
    top_stars = [num for num, count in star_counts.most_common(10)]
    
    # Generate 4 different tickets based on analysis
    
    # Ticket 1: Uses the absolute most frequently drawn numbers
    ticket1_main = top_main[:5]  # Top 5 main numbers
    ticket1_stars = [top_stars[0], top_stars[1]] if len(top_stars) >= 2 else [1, 2]  # Top 2 stars
    
    print("\nTicket 1 (Most Frequent):")
    print(f"Numbers: {', '.join(map(str, sorted(ticket1_main)))}, Stars: {', '.join(map(str, sorted(ticket1_stars)))}")
    
    # Count wins for this ticket
    ticket1_numbers = ticket1_main + ticket1_stars
    wins1 = count_euromillions_wins(df, ticket1_numbers)
    print("\nHistorical Winning Analysis:")
    if wins1['tier_1'] > 0:
        print(f"- Tier 1 (5 main + 2 stars): {wins1['tier_1']} times")
    if wins1['tier_2'] > 0:
        print(f"- Tier 2 (5 main + 1 star): {wins1['tier_2']} times") 
    if wins1['tier_3'] > 0:
        print(f"- Tier 3 (5 main): {wins1['tier_3']} times")
    if wins1['tier_4'] > 0:
        print(f"- Tier 4 (4 main + 2 stars): {wins1['tier_4']} times")
    if wins1['tier_5'] > 0:
        print(f"- Tier 5 (4 main + 1 star): {wins1['tier_5']} times")
    if wins1['tier_6'] > 0:
        print(f"- Tier 6 (4 main): {wins1['tier_6']} times")
    if wins1['tier_7'] > 0:
        print(f"- Tier 7 (3 main + 2 stars): {wins1['tier_7']} times")
    if wins1['tier_8'] > 0:
        print(f"- Tier 8 (3 main + 1 star): {wins1['tier_8']} times")
    if wins1['tier_9'] > 0:
        print(f"- Tier 9 (3 main): {wins1['tier_9']} times")
    if wins1['tier_10'] > 0:
        print(f"- Tier 10 (2 main + 2 stars): {wins1['tier_10']} times")
    if wins1['tier_11'] > 0:
        print(f"- Tier 11 (2 main + 1 star): {wins1['tier_11']} times")
    if wins1['tier_12'] > 0:
        print(f"- Tier 12 (2 main): {wins1['tier_12']} times")
    if wins1['tier_13'] > 0:
        print(f"- Tier 13 (1 main + 2 stars): {wins1['tier_13']} times")
    if wins1['tier_14'] > 0:
        print(f"- Tier 14 (1 main + 1 star): {wins1['tier_14']} times")
    if wins1['tier_15'] > 0:
        print(f"- Tier 15 (1 main): {wins1['tier_15']} times")
    
    # Ticket 2: Leverages top pairing frequencies for better coverage
    ticket2_main = [top_main[0], top_main[2], top_main[4], top_main[6], top_main[8]]
    ticket2_stars = [top_stars[2], top_stars[3]] if len(top_stars) >= 4 else [3, 4]
    
    print("\nTicket 2 (Pair Analysis):")
    print(f"Numbers: {', '.join(map(str, sorted(ticket2_main)))}, Stars: {', '.join(map(str, sorted(ticket2_stars)))}")
    
    # Count wins for this ticket
    ticket2_numbers = ticket2_main + ticket2_stars
    wins2 = count_euromillions_wins(df, ticket2_numbers)
    print("\nHistorical Winning Analysis:")
    if wins2['tier_1'] > 0:
        print(f"- Tier 1 (5 main + 2 stars): {wins2['tier_1']} times")
    if wins2['tier_2'] > 0:
        print(f"- Tier 2 (5 main + 1 star): {wins2['tier_2']} times") 
    if wins2['tier_3'] > 0:
        print(f"- Tier 3 (5 main): {wins2['tier_3']} times")
    if wins2['tier_4'] > 0:
        print(f"- Tier 4 (4 main + 2 stars): {wins2['tier_4']} times")
    if wins2['tier_5'] > 0:
        print(f"- Tier 5 (4 main + 1 star): {wins2['tier_5']} times")
    if wins2['tier_6'] > 0:
        print(f"- Tier 6 (4 main): {wins2['tier_6']} times")
    if wins2['tier_7'] > 0:
        print(f"- Tier 7 (3 main + 2 stars): {wins2['tier_7']} times")
    if wins2['tier_8'] > 0:
        print(f"- Tier 8 (3 main + 1 star): {wins2['tier_8']} times")
    if wins2['tier_9'] > 0:
        print(f"- Tier 9 (3 main): {wins2['tier_9']} times")
    if wins2['tier_10'] > 0:
        print(f"- Tier 10 (2 main + 2 stars): {wins2['tier_10']} times")
    if wins2['tier_11'] > 0:
        print(f"- Tier 11 (2 main + 1 star): {wins2['tier_11']} times")
    if wins2['tier_12'] > 0:
        print(f"- Tier 12 (2 main): {wins2['tier_12']} times")
    if wins2['tier_13'] > 0:
        print(f"- Tier 13 (1 main + 2 stars): {wins2['tier_13']} times")
    if wins2['tier_14'] > 0:
        print(f"- Tier 14 (1 main + 1 star): {wins2['tier_14']} times")
    if wins2['tier_15'] > 0:
        print(f"- Tier 15 (1 main): {wins2['tier_15']} times")
    
    # Ticket 3: Balances number ranges for comprehensive coverage
    low_numbers = [num for num in top_main if 1 <= num <= 25]
    mid_numbers = [num for num in top_main if 26 <= num <= 40]
    high_numbers = [num for num in top_main if 41 <= num <= 50]
    
    # Take some from each range to balance
    ticket3_main = []
    if len(low_numbers) >= 2:
        ticket3_main.extend(low_numbers[:2])
    if len(mid_numbers) >= 2:
        ticket3_main.extend(mid_numbers[:2])
    elif len(mid_numbers) >= 1 and len(ticket3_main) < 5:
        ticket3_main.extend(mid_numbers[:5-len(ticket3_main)])
    
    # Fill up with remaining low numbers if needed
    if len(ticket3_main) < 5:
        remaining_count = 5 - len(ticket3_main)
        if len(low_numbers) > 2 and len(ticket3_main) < 5:
            ticket3_main.extend(low_numbers[2:2+remaining_count])
            
    ticket3_stars = [top_stars[4], top_stars[5]] if len(top_stars) >= 6 else [5, 6]
    
    print("\nTicket 3 (Range Balance):")
    print(f"Numbers: {', '.join(map(str, sorted(ticket3_main)))}, Stars: {', '.join(map(str, sorted(ticket3_stars)))}")
    
    # Count wins for this ticket
    ticket3_numbers = ticket3_main + ticket3_stars
    wins3 = count_euromillions_wins(df, ticket3_numbers)
    print("\nHistorical Winning Analysis:")
    if wins3['tier_1'] > 0:
        print(f"- Tier 1 (5 main + 2 stars): {wins3['tier_1']} times")
    if wins3['tier_2'] > 0:
        print(f"- Tier 2 (5 main + 1 star): {wins3['tier_2']} times") 
    if wins3['tier_3'] > 0:
        print(f"- Tier 3 (5 main): {wins3['tier_3']} times")
    if wins3['tier_4'] > 0:
        print(f"- Tier 4 (4 main + 2 stars): {wins3['tier_4']} times")
    if wins3['tier_5'] > 0:
        print(f"- Tier 5 (4 main + 1 star): {wins3['tier_5']} times")
    if wins3['tier_6'] > 0:
        print(f"- Tier 6 (4 main): {wins3['tier_6']} times")
    if wins3['tier_7'] > 0:
        print(f"- Tier 7 (3 main + 2 stars): {wins3['tier_7']} times")
    if wins3['tier_8'] > 0:
        print(f"- Tier 8 (3 main + 1 star): {wins3['tier_8']} times")
    if wins3['tier_9'] > 0:
        print(f"- Tier 9 (3 main): {wins3['tier_9']} times")
    if wins3['tier_10'] > 0:
        print(f"- Tier 10 (2 main + 2 stars): {wins3['tier_10']} times")
    if wins3['tier_11'] > 0:
        print(f"- Tier 11 (2 main + 1 star): {wins3['tier_11']} times")
    if wins3['tier_12'] > 0:
        print(f"- Tier 12 (2 main): {wins3['tier_12']} times")
    if wins3['tier_13'] > 0:
        print(f"- Tier 13 (1 main + 2 stars): {wins3['tier_13']} times")
    if wins3['tier_14'] > 0:
        print(f"- Tier 14 (1 main + 1 star): {wins3['tier_14']} times")
    if wins3['tier_15'] > 0:
        print(f"- Tier 15 (1 main): {wins3['tier_15']} times")
    
    # Ticket 4: Includes a mix of less common but still popular numbers
    # Take some from the middle range to get variety
    ticket4_main = top_main[6:12]  # Numbers from the middle range
    ticket4_stars = [top_stars[6], top_stars[7]] if len(top_stars) >= 8 else [7, 8]
    
    print("\nTicket 4 (Strategic Mix):")
    print(f"Numbers: {', '.join(map(str, sorted(ticket4_main)))}, Stars: {', '.join(map(str, sorted(ticket4_stars)))}")
    
    # Count wins for this ticket
    ticket4_numbers = ticket4_main + ticket4_stars
    wins4 = count_euromillions_wins(df, ticket4_numbers)
    print("\nHistorical Winning Analysis:")
    if wins4['tier_1'] > 0:
        print(f"- Tier 1 (5 main + 2 stars): {wins4['tier_1']} times")
    if wins4['tier_2'] > 0:
        print(f"- Tier 2 (5 main + 1 star): {wins4['tier_2']} times") 
    if wins4['tier_3'] > 0:
        print(f"- Tier 3 (5 main): {wins4['tier_3']} times")
    if wins4['tier_4'] > 0:
        print(f"- Tier 4 (4 main + 2 stars): {wins4['tier_4']} times")
    if wins4['tier_5'] > 0:
        print(f"- Tier 5 (4 main + 1 star): {wins4['tier_5']} times")
    if wins4['tier_6'] > 0:
        print(f"- Tier 6 (4 main): {wins4['tier_6']} times")
    if wins4['tier_7'] > 0:
        print(f"- Tier 7 (3 main + 2 stars): {wins4['tier_7']} times")
    if wins4['tier_8'] > 0:
        print(f"- Tier 8 (3 main + 1 star): {wins4['tier_8']} times")
    if wins4['tier_9'] > 0:
        print(f"- Tier 9 (3 main): {wins4['tier_9']} times")
    if wins4['tier_10'] > 0:
        print(f"- Tier 10 (2 main + 2 stars): {wins4['tier_10']} times")
    if wins4['tier_11'] > 0:
        print(f"- Tier 11 (2 main + 1 star): {wins4['tier_11']} times")
    if wins4['tier_12'] > 0:
        print(f"- Tier 12 (2 main): {wins4['tier_12']} times")
    if wins4['tier_13'] > 0:
        print(f"- Tier 13 (1 main + 2 stars): {wins4['tier_13']} times")
    if wins4['tier_14'] > 0:
        print(f"- Tier 14 (1 main + 1 star): {wins4['tier_14']} times")
    if wins4['tier_15'] > 0:
        print(f"- Tier 15 (1 main): {wins4['tier_15']} times")
    
    print("\n" + "=" * 40)
    print("ANALYSIS COMPLETE")
    print("=" * 40)

def main():
    """Main function to run euromillions analysis"""
    print("Euromillions Analysis and Ticket Generation")
    
    # Extract data
    df = extract_euromillions_data()
    
    if df is not None:
        # Generate tickets based on the extracted data
        generate_euromillions_tickets(df)
        
        print("\nData saved to data/euromillions_data.csv")
        print("Tickets generated successfully!")

if __name__ == "__main__":
    main()