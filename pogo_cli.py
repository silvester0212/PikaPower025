#!/usr/bin/env python3
"""
Command-line interface for Pokemon GO IV Calculator
"""

import argparse
import json
import sys
from pogo_iv_calculator import PogoIVCalculator


def main():
    parser = argparse.ArgumentParser(
        description="Pokemon GO IV Calculator - Find optimal IV spreads for PvP",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Calculate IVs for Vulpix (all forms and evolutions)
  python3 pogo_cli.py Vulpix
  
  # Calculate for specific form only
  python3 pogo_cli.py Ninetales --forms alolan
  
  # Calculate without evolutions
  python3 pogo_cli.py Pikachu --no-evolutions
  
  # Force refresh game data
  python3 pogo_cli.py Mewtwo --refresh
  
  # Save results to file
  python3 pogo_cli.py Vulpix --output vulpix_ivs.json
        """
    )
    
    parser.add_argument("pokemon", help="Pokemon name")
    parser.add_argument("--forms", nargs="+", 
                       help="Specific forms to calculate (e.g., normal alolan galarian)")
    parser.add_argument("--no-evolutions", action="store_true",
                       help="Don't include evolution lines")
    parser.add_argument("--refresh", action="store_true",
                       help="Force refresh game master data")
    parser.add_argument("--output", "-o", 
                       help="Save results to JSON file")
    parser.add_argument("--quiet", "-q", action="store_true",
                       help="Minimal output (JSON only)")
    
    args = parser.parse_args()
    
    # Initialize calculator
    calc = PogoIVCalculator()
    
    # Refresh data
    if not args.quiet:
        print("Checking for game master updates...")
    calc.refresh_game_data(force=args.refresh)
    
    # Calculate IVs
    if not args.quiet:
        print(f"\nCalculating optimal IVs for {args.pokemon}...")
    
    try:
        results = calc.calculate_pokemon_ivs(
            args.pokemon,
            forms=args.forms,
            include_evolutions=not args.no_evolutions
        )
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    
    # Output results
    if args.output:
        with open(args.output, 'w') as f:
            json.dump(results, f, indent=2)
        if not args.quiet:
            print(f"✓ Results saved to {args.output}")
    
    if args.quiet:
        print(json.dumps(results, indent=2))
    else:
        print_results(results)


def print_results(results):
    """Pretty print results to console"""
    print(f"\n{'='*80}")
    print(f"Pokemon: {results['pokemon']}")
    print(f"{'='*80}\n")
    
    for form_name, form_data in results['forms'].items():
        print(f"{'─'*80}")
        print(f"Form: {form_name.upper()}")
        print(f"{'─'*80}")
        
        stats = form_data['base_stats']
        print(f"\nBase Stats: ATK {stats['attack']} | DEF {stats['defense']} | STA {stats['stamina']}")
        
        print(f"\n{'League':<12} {'IV Spread':<12} {'Level':<8} {'CP':<6} {'Stat Product':<15}")
        print(f"{'-'*80}")
        
        for league_name, league_data in form_data['leagues'].items():
            iv_spread = f"{league_data['atk_iv']}/{league_data['def_iv']}/{league_data['sta_iv']}"
            stat_prod = f"{league_data['stat_product']:,.0f}"
            print(f"{league_name.capitalize():<12} {iv_spread:<12} {league_data['level']:<8} {league_data['cp']:<6} {stat_prod:<15}")
        
        if 'evolutions' in form_data:
            print(f"\n{'─'*80}")
            print(f"Evolutions:")
            print(f"{'─'*80}")
            
            for evo_name, evo_data in form_data['evolutions'].items():
                print(f"\n  → {evo_name}")
                evo_stats = evo_data['base_stats']
                print(f"     Base Stats: ATK {evo_stats['attack']} | DEF {evo_stats['defense']} | STA {evo_stats['stamina']}")
                
                print(f"\n     {'League':<12} {'IV Spread':<12} {'Level':<8} {'CP':<6} {'Stat Product':<15}")
                print(f"     {'-'*76}")
                
                for league_name, league_data in evo_data['leagues'].items():
                    iv_spread = f"{league_data['atk_iv']}/{league_data['def_iv']}/{league_data['sta_iv']}"
                    stat_prod = f"{league_data['stat_product']:,.0f}"
                    print(f"     {league_name.capitalize():<12} {iv_spread:<12} {league_data['level']:<8} {league_data['cp']:<6} {stat_prod:<15}")
        
        print()


if __name__ == "__main__":
    main()
