import requests
import pandas as pd
from io import StringIO
import re
import os

def extract_lotto_data():
    """Extract UK Lotto historic results from the web and save to CSV"""
    
    # URL for the UK Lotto historic results
    url = "https://lottery.merseyworld.com/cgi-bin/lottery?days=2&Machine=Z&Ballset=0&order=0&show=1&year=0&display=CSV"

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
                df.to_csv('data/uk_lotto_data.csv', index=False)
                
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

def count_ticket_wins(df, ticket_numbers):
    """Count how many times each ticket has won at different tiers"""
    
    # Initialize counters for each winning tier
    wins = {
        'tier_1': 0,  # 6 main numbers (Jackpot)
        'tier_2': 0,  # 5 main + bonus 
        'tier_3': 0,  # 5 main numbers
        'tier_4': 0,  # 4 main + bonus
        'tier_5': 0,  # 4 main numbers
        'tier_6': 0,  # 3 main + bonus
        'tier_7': 0,  # 3 main numbers
        'tier_8': 0,  # 2 main + bonus
        'tier_9': 0,  # 2 main numbers
        'tier_10': 0,  # 1 main + bonus
        'tier_11': 0   # 1 main number
    }
    
    # Process each draw
    for index, row in df.iterrows():
        # Extract the main numbers from this draw (N1 to N6)
        draw_numbers = []
        for j in range(1, 7):  # N1 to N6
            col_name = f'N{j}'
            if col_name in df.columns:
                draw_numbers.append(row[col_name])
        
        # Count matches
        matches = len(set(draw_numbers) & set(ticket_numbers))
        
        # Determine which tier (if any) this ticket would have won
        if matches == 6:
            wins['tier_1'] += 1
        elif matches == 5:
            # Bonus ball check - get the bonus number (BN)
            bonus_ball = row.get('BN', None)
            if bonus_ball and bonus_ball in ticket_numbers:  # Matched 5 main + bonus
                wins['tier_2'] += 1
            else:  # Matched 5 main only
                wins['tier_3'] += 1
        elif matches == 4:
            # Bonus ball check - get the bonus number (BN)
            bonus_ball = row.get('BN', None)
            if bonus_ball and bonus_ball in ticket_numbers:  # Matched 4 main + bonus
                wins['tier_4'] += 1
            else:  # Matched 4 main only
                wins['tier_5'] += 1
        elif matches == 3:
            # Bonus ball check - get the bonus number (BN)
            bonus_ball = row.get('BN', None)
            if bonus_ball and bonus_ball in ticket_numbers:  # Matched 3 main + bonus
                wins['tier_6'] += 1
            else:  # Matched 3 main only
                wins['tier_7'] += 1
        elif matches == 2:
            # Bonus ball check - get the bonus number (BN)
            bonus_ball = row.get('BN', None)
            if bonus_ball and bonus_ball in ticket_numbers:  # Matched 2 main + bonus
                wins['tier_8'] += 1
            else:  # Matched 2 main only
                wins['tier_9'] += 1
        elif matches == 1:
            # Bonus ball check - get the bonus number (BN)
            bonus_ball = row.get('BN', None)
            if bonus_ball and bonus_ball in ticket_numbers:  # Matched 1 main + bonus
                wins['tier_10'] += 1
            else:  # Matched 1 main only
                wins['tier_11'] += 1
    
    return wins

def generate_lotto_tickets(df):
    """Generate 4 different ticket sets based on UK Lotto historical analysis"""
    
    # Extract all main numbers (N1 to N6) - convert to list first
    main_numbers = []
    for i in range(len(df)):
        for j in range(1, 7):  # N1 to N6
            col_name = f'N{j}'
            if col_name in df.columns:
                main_numbers.append(df.iloc[i][col_name])

    # Count frequency of each number
    from collections import Counter
    number_counts = Counter(main_numbers)

    print("\nUK LOTTO TICKET GENERATION")
    print("=" * 40)
    
    # Get the most frequently drawn numbers (top 12 for variety)
    top_main = [num for num, count in number_counts.most_common(12)]
    
    # Generate 4 different tickets based on analysis
    
    # Ticket 1: Uses the absolute most frequently drawn numbers
    ticket1_main = top_main[:6]  # Top 6 main numbers
    
    print("\nTicket 1 (Most Frequent):")
    print(f"Numbers: {', '.join(map(str, sorted(ticket1_main)))}")
    
    # Count wins for this ticket
    wins1 = count_ticket_wins(df, ticket1_main)
    print("\nHistorical Winning Analysis:")
    if wins1['tier_1'] > 0:
        print(f"- Tier 1 (6 main): {wins1['tier_1']} times")
    if wins1['tier_2'] > 0:
        print(f"- Tier 2 (5 main + bonus): {wins1['tier_2']} times") 
    if wins1['tier_3'] > 0:
        print(f"- Tier 3 (5 main): {wins1['tier_3']} times")
    if wins1['tier_4'] > 0:
        print(f"- Tier 4 (4 main + bonus): {wins1['tier_4']} times")
    if wins1['tier_5'] > 0:
        print(f"- Tier 5 (4 main): {wins1['tier_5']} times")
    if wins1['tier_6'] > 0:
        print(f"- Tier 6 (3 main + bonus): {wins1['tier_6']} times")
    if wins1['tier_7'] > 0:
        print(f"- Tier 7 (3 main): {wins1['tier_7']} times")
    if wins1['tier_8'] > 0:
        print(f"- Tier 8 (2 main + bonus): {wins1['tier_8']} times")
    if wins1['tier_9'] > 0:
        print(f"- Tier 9 (2 main): {wins1['tier_9']} times")
    if wins1['tier_10'] > 0:
        print(f"- Tier 10 (1 main + bonus): {wins1['tier_10']} times")
    if wins1['tier_11'] > 0:
        print(f"- Tier 11 (1 main): {wins1['tier_11']} times")
    
    # Ticket 2: Leverages top pairing frequencies for better coverage
    ticket2_main = [top_main[0], top_main[2], top_main[4], top_main[6], top_main[8], top_main[10]]
    
    print("\nTicket 2 (Pair Analysis):")
    print(f"Numbers: {', '.join(map(str, sorted(ticket2_main)))}")
    
    # Count wins for this ticket
    wins2 = count_ticket_wins(df, ticket2_main)
    print("\nHistorical Winning Analysis:")
    if wins2['tier_1'] > 0:
        print(f"- Tier 1 (6 main): {wins2['tier_1']} times")
    if wins2['tier_2'] > 0:
        print(f"- Tier 2 (5 main + bonus): {wins2['tier_2']} times") 
    if wins2['tier_3'] > 0:
        print(f"- Tier 3 (5 main): {wins2['tier_3']} times")
    if wins2['tier_4'] > 0:
        print(f"- Tier 4 (4 main + bonus): {wins2['tier_4']} times")
    if wins2['tier_5'] > 0:
        print(f"- Tier 5 (4 main): {wins2['tier_5']} times")
    if wins2['tier_6'] > 0:
        print(f"- Tier 6 (3 main + bonus): {wins2['tier_6']} times")
    if wins2['tier_7'] > 0:
        print(f"- Tier 7 (3 main): {wins2['tier_7']} times")
    if wins2['tier_8'] > 0:
        print(f"- Tier 8 (2 main + bonus): {wins2['tier_8']} times")
    if wins2['tier_9'] > 0:
        print(f"- Tier 9 (2 main): {wins2['tier_9']} times")
    if wins2['tier_10'] > 0:
        print(f"- Tier 10 (1 main + bonus): {wins2['tier_10']} times")
    if wins2['tier_11'] > 0:
        print(f"- Tier 11 (1 main): {wins2['tier_11']} times")
    
    # Ticket 3: Balances number ranges for comprehensive coverage
    low_numbers = [num for num in top_main if 1 <= num <= 29]
    high_numbers = [num for num in top_main if 30 <= num <= 59]
    
    # Take some from each range to balance
    ticket3_main = []
    if len(low_numbers) >= 3:
        ticket3_main.extend(low_numbers[:3])
    if len(high_numbers) >= 3:
        ticket3_main.extend(high_numbers[:3])
    
    print("\nTicket 3 (Range Balance):")
    print(f"Numbers: {', '.join(map(str, sorted(ticket3_main)))}")
    
    # Count wins for this ticket
    wins3 = count_ticket_wins(df, ticket3_main)
    print("\nHistorical Winning Analysis:")
    if wins3['tier_1'] > 0:
        print(f"- Tier 1 (6 main): {wins3['tier_1']} times")
    if wins3['tier_2'] > 0:
        print(f"- Tier 2 (5 main + bonus): {wins3['tier_2']} times") 
    if wins3['tier_3'] > 0:
        print(f"- Tier 3 (5 main): {wins3['tier_3']} times")
    if wins3['tier_4'] > 0:
        print(f"- Tier 4 (4 main + bonus): {wins3['tier_4']} times")
    if wins3['tier_5'] > 0:
        print(f"- Tier 5 (4 main): {wins3['tier_5']} times")
    if wins3['tier_6'] > 0:
        print(f"- Tier 6 (3 main + bonus): {wins3['tier_6']} times")
    if wins3['tier_7'] > 0:
        print(f"- Tier 7 (3 main): {wins3['tier_7']} times")
    if wins3['tier_8'] > 0:
        print(f"- Tier 8 (2 main + bonus): {wins3['tier_8']} times")
    if wins3['tier_9'] > 0:
        print(f"- Tier 9 (2 main): {wins3['tier_9']} times")
    if wins3['tier_10'] > 0:
        print(f"- Tier 10 (1 main + bonus): {wins3['tier_10']} times")
    if wins3['tier_11'] > 0:
        print(f"- Tier 11 (1 main): {wins3['tier_11']} times")
    
    # Ticket 4: Includes a mix of less common but still popular numbers
    # Take some from the middle range to get variety
    ticket4_main = top_main[6:12]  # Numbers from the middle range
    
    print("\nTicket 4 (Strategic Mix):")
    print(f"Numbers: {', '.join(map(str, sorted(ticket4_main)))}")
    
    # Count wins for this ticket
    wins4 = count_ticket_wins(df, ticket4_main)
    print("\nHistorical Winning Analysis:")
    if wins4['tier_1'] > 0:
        print(f"- Tier 1 (6 main): {wins4['tier_1']} times")
    if wins4['tier_2'] > 0:
        print(f"- Tier 2 (5 main + bonus): {wins4['tier_2']} times") 
    if wins4['tier_3'] > 0:
        print(f"- Tier 3 (5 main): {wins4['tier_3']} times")
    if wins4['tier_4'] > 0:
        print(f"- Tier 4 (4 main + bonus): {wins4['tier_4']} times")
    if wins4['tier_5'] > 0:
        print(f"- Tier 5 (4 main): {wins4['tier_5']} times")
    if wins4['tier_6'] > 0:
        print(f"- Tier 6 (3 main + bonus): {wins4['tier_6']} times")
    if wins4['tier_7'] > 0:
        print(f"- Tier 7 (3 main): {wins4['tier_7']} times")
    if wins4['tier_8'] > 0:
        print(f"- Tier 8 (2 main + bonus): {wins4['tier_8']} times")
    if wins4['tier_9'] > 0:
        print(f"- Tier 9 (2 main): {wins4['tier_9']} times")
    if wins4['tier_10'] > 0:
        print(f"- Tier 10 (1 main + bonus): {wins4['tier_10']} times")
    if wins4['tier_11'] > 0:
        print(f"- Tier 11 (1 main): {wins4['tier_11']} times")
    
    print("\n" + "=" * 40)
    print("ANALYSIS COMPLETE")
    print("=" * 40)

def main():
    """Main function to run lotto analysis"""
    print("UK Lotto Analysis and Ticket Generation")
    
    # Extract data
    df = extract_lotto_data()
    
    if df is not None:
        # Generate tickets based on the extracted data
        generate_lotto_tickets(df)
        
        print("\nData saved to data/uk_lotto_data.csv")
        print("Tickets generated successfully!")

if __name__ == "__main__":
    main()