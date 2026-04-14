import sys
from config import get_metals, add_ticker, remove_ticker, save_metals


def list_tickers():
    metals = get_metals()
    print(f"\n{'='*50}")
    print(f"TICKER MANAGER ({len(metals)} tickers)")
    print(f"{'='*50}\n")
    
    print("Current tickers:")
    print("-" * 40)
    for i, (name, symbol) in enumerate(metals.items(), 1):
        print(f"{i:3}. {name:20} -> {symbol}")
    print("-" * 40)
    
    return metals


def add_new_ticker():
    print("\n--- Add New Ticker ---")
    name = input("Display name (e.g., Copper): ").strip()
    symbol = input("Yahoo symbol (e.g., HG=F): ").strip()
    
    if not name or not symbol:
        print("Both name and symbol required!")
        return False
    
    if add_ticker(name, symbol):
        print(f"✓ Added: {name} ({symbol})")
        return True
    else:
        print(f"✗ Failed: {name} or {symbol} already exists")
        return False


def remove_existing_ticker():
    metals = get_metals()
    
    if not metals:
        print("No tickers to remove")
        return False
    
    print("\n--- Remove Ticker ---")
    print("Available tickers:")
    for i, name in enumerate(metals.keys(), 1):
        print(f"  {i}. {name}")
    
    try:
        choice = input("\nEnter name to remove (or 'q' to quit): ").strip()
        if choice.lower() == 'q':
            return False
        
        if choice in metals:
            symbol = metals[choice]
            if remove_ticker(choice):
                print(f"✓ Removed: {choice} ({symbol})")
                return True
        else:
            print(f"✗ '{choice}' not found")
    except (ValueError, KeyError) as e:
        print(f"✗ Error: {e}")
    
    return False


def batch_add():
    print("\n--- Batch Add Tickers ---")
    print("Enter ticker pairs (name,symbol) one per line.")
    print("Example: Copper,HG=F")
    print("Press Enter on empty line to finish.\n")
    
    added = []
    errors = []
    
    while True:
        line = input("> ").strip()
        if not line:
            break
        
        parts = line.split(',')
        if len(parts) == 2:
            name, symbol = parts[0].strip(), parts[1].strip()
            if add_ticker(name, symbol):
                added.append(f"{name} ({symbol})")
            else:
                errors.append(f"{name}")
        else:
            errors.append(f"Invalid: {line}")
    
    print(f"\n✓ Added: {len(added)} tickers")
    for a in added:
        print(f"  - {a}")
    
    if errors:
        print(f"\n✗ Skipped: {len(errors)} tickers")
        for e in errors:
            print(f"  - {e}")
    
    return len(added) > 0


def main():
    if len(sys.argv) < 2:
        list_tickers()
        print("\nUsage:")
        print("  python ticker_manager.py list")
        print("  python ticker_manager.py add")
        print("  python ticker_manager.py remove")
        print("  python ticker_manager.py batch")
        return
    
    action = sys.argv[1].lower()
    
    if action == 'list':
        list_tickers()
    elif action == 'add':
        add_new_ticker()
    elif action == 'remove':
        remove_existing_ticker()
    elif action == 'batch':
        batch_add()
    else:
        print(f"Unknown action: {action}")
        print("Valid actions: list, add, remove, batch")


if __name__ == "__main__":
    main()
