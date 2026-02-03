#!/usr/bin/env python3
"""
Example usage of the Pokemon GO IV Calculator
"""

from pogo_iv_calculator import PogoIVCalculator
import json

def print_iv_results(results):
    """Pretty print IV calculation results"""
    print(f"\n{'='*80}")
    print(f"Pokemon: {results['pokemon']}")
    print(f"Calculated at: {results['timestamp']}")
    print(f"{'='*80}\n")
    
    for form_name, form_data in results['forms'].items():
        print(f"{'─'*80}")
        print(f"Form: {form_name.upper()}")
        print(f"{'─'*80}")
        
        # Base stats
        stats = form_data['base_stats']
        print(f"\nBase Stats: ATK {stats['attack']} | DEF {stats['defense']} | STA {stats['stamina']}")
        
        # League results
        print(f"\n{'League':<12} {'IV Spread':<12} {'Level':<8} {'CP':<6} {'Stat Product':<15}")
        print(f"{'-'*80}")
        
        for league_name, league_data in form_data['leagues'].items():
            iv_spread = f"{league_data['atk_iv']}/{league_data['def_iv']}/{league_data['sta_iv']}"
            stat_prod = f"{league_data['stat_product']:,.0f}"
            print(f"{league_name.capitalize():<12} {iv_spread:<12} {league_data['level']:<8} {league_data['cp']:<6} {stat_prod:<15}")
        
        # Evolutions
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


def main():
    """Example usage scenarios"""
    
    # Initialize calculator
    calc = PogoIVCalculator()
    
    # Refresh game data (checks for updates)
    print("Checking for game master updates...")
    calc.refresh_game_data()
    
    # Example 1: Calculate IVs for Vulpix (all forms and evolutions)
    print("\n" + "="*80)
    print("EXAMPLE 1: Vulpix (all forms with evolutions)")
    print("="*80)
    
    results = calc.calculate_pokemon_ivs("Vulpix", include_evolutions=True)
    print_iv_results(results)
    
    # Save results
    with open("vulpix_complete.json", 'w') as f:
        json.dump(results, f, indent=2)
    print("✓ Full results saved to vulpix_complete.json\n")
    
    # Example 2: Calculate IVs for a specific Pokemon without evolutions
    print("\n" + "="*80)
    print("EXAMPLE 2: Pikachu (no evolutions)")
    print("="*80)
    
    results = calc.calculate_pokemon_ivs("Pikachu", include_evolutions=False)
    print_iv_results(results)
    
    # Example 3: Get stats for a specific Pokemon
    print("\n" + "="*80)
    print("EXAMPLE 3: Get base stats only")
    print("="*80)
    
    stats = calc.get_pokemon_stats("Mewtwo")
    if stats:
        print(f"\nMewtwo Base Stats:")
        print(f"  Attack:  {stats['stats']['baseAttack']}")
        print(f"  Defense: {stats['stats']['baseDefense']}")
        print(f"  Stamina: {stats['stats']['baseStamina']}")
    
    # Example 4: Calculate for a specific form only
    print("\n" + "="*80)
    print("EXAMPLE 4: Alolan Ninetales only")
    print("="*80)
    
    results = calc.calculate_pokemon_ivs("Ninetales", forms=["alolan"], include_evolutions=False)
    print_iv_results(results)
    
    print("\n" + "="*80)
    print("Examples complete!")
    print("="*80)


if __name__ == "__main__":
    main()
