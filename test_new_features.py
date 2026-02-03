#!/usr/bin/env python3
"""
Test script for new IV calculator features
"""

import sys
sys.path.insert(0, '/home/ubuntu/pogo_iv_master')

from pogo_iv_calculator import PogoIVCalculator
import json

def test_iv_from_cp():
    """Test IV range calculation from CP"""
    print("="*80)
    print("TEST 1: Calculate IV ranges from CP")
    print("="*80)
    
    calc = PogoIVCalculator()
    calc.refresh_game_data()
    
    # Test 1: Raid encounter
    print("\n--- Scenario: Ninetales from Raid (CP 1590, weather boosted) ---")
    result = calc.calculate_iv_ranges_from_cp(
        pokemon_name="Ninetales",
        cp=1590,
        form="normal",
        encounter_type="raid",
        weather_boosted=True
    )
    
    print(f"Pokemon: {result['pokemon']} ({result['form']})")
    print(f"CP: {result['cp']}")
    print(f"Encounter: {result['encounter_type']} (Weather Boosted: {result['weather_boosted']})")
    print(f"Min IV Floor: {result['min_iv']}")
    print(f"Possible combinations: {result['possible_combinations']}")
    
    if result['matches']:
        print(f"\nTop 5 possibilities:")
        print(f"{'IV Spread':<12} {'Level':<8} {'IV%':<8} {'Stat Product':<15}")
        print("-"*60)
        for match in result['matches'][:5]:
            iv_spread = f"{match['atk_iv']}/{match['def_iv']}/{match['sta_iv']}"
            print(f"{iv_spread:<12} {match['level']:<8} {match['iv_percent']:<8} {match['stat_product']:,.0f}")
    
    # Test 2: Shadow raid
    print("\n--- Scenario: Shadow Ninetales (CP 513, Level 8) ---")
    result = calc.calculate_iv_ranges_from_cp(
        pokemon_name="Ninetales",
        cp=513,
        form="normal",
        encounter_type="raid_shadow",
        weather_boosted=False
    )
    
    print(f"Pokemon: {result['pokemon']} ({result['form']})")
    print(f"CP: {result['cp']}")
    print(f"Encounter: {result['encounter_type']}")
    print(f"Min IV Floor: {result['min_iv']}")
    print(f"Possible combinations: {result['possible_combinations']}")
    
    if result['matches']:
        print(f"\nAll possibilities:")
        print(f"{'IV Spread':<12} {'Level':<8} {'IV%':<8} {'Stat Product':<15}")
        print("-"*60)
        for match in result['matches']:
            iv_spread = f"{match['atk_iv']}/{match['def_iv']}/{match['sta_iv']}"
            print(f"{iv_spread:<12} {match['level']:<8} {match['iv_percent']:<8} {match['stat_product']:,.0f}")
    
    # Test 3: Trade with best friend
    print("\n--- Scenario: Traded Vulpix (CP 450, best friend) ---")
    result = calc.calculate_iv_ranges_from_cp(
        pokemon_name="Vulpix",
        cp=450,
        form="normal",
        encounter_type="trade",
        friendship_level="best"
    )
    
    print(f"Pokemon: {result['pokemon']} ({result['form']})")
    print(f"CP: {result['cp']}")
    print(f"Encounter: {result['encounter_type']} (Best Friend)")
    print(f"Min IV Floor: {result['min_iv']}")
    print(f"Possible combinations: {result['possible_combinations']}")
    
    if result['matches']:
        print(f"\nTop 10 possibilities:")
        print(f"{'IV Spread':<12} {'Level':<8} {'IV%':<8} {'Stat Product':<15}")
        print("-"*60)
        for match in result['matches'][:10]:
            iv_spread = f"{match['atk_iv']}/{match['def_iv']}/{match['sta_iv']}"
            print(f"{iv_spread:<12} {match['level']:<8} {match['iv_percent']:<8} {match['stat_product']:,.0f}")


def test_constrained_ivs():
    """Test constrained IV optimization"""
    print("\n\n" + "="*80)
    print("TEST 2: Constrained IV Optimization")
    print("="*80)
    
    calc = PogoIVCalculator()
    calc.refresh_game_data()
    
    # Test with best friend trade floor (min IV 5)
    print("\n--- Scenario: Ninetales with Best Friend IV Floor (5) ---")
    result = calc.calculate_pokemon_ivs_with_constraints(
        pokemon_name="Ninetales",
        form="normal",
        min_iv=5,
        include_evolutions=False
    )
    
    print(f"\nPokemon: {result['pokemon']} ({result['form']})")
    print(f"Min IV Floor: {result['min_iv']}")
    print(f"Base Stats: ATK {result['base_stats']['attack']} | DEF {result['base_stats']['defense']} | STA {result['base_stats']['stamina']}")
    
    for league_name, league_data in result['leagues'].items():
        if league_name in ['great', 'ultra']:  # Focus on these
            print(f"\n{league_name.upper()} LEAGUE:")
            print("-"*60)
            
            rank1 = league_data['rank_1']
            if rank1:
                iv_spread = f"{rank1['atk_iv']}/{rank1['def_iv']}/{rank1['sta_iv']}"
                print(f"Rank 1: {iv_spread} @ L{rank1['level']} (CP {rank1['cp']}, Stat Product: {rank1['stat_product']:,.0f})")
                print(f"  At CP Cap: {rank1['at_cp_cap']}")
            
            cp_cap_opt = league_data['cp_cap_optimal']
            if cp_cap_opt:
                iv_spread = f"{cp_cap_opt['atk_iv']}/{cp_cap_opt['def_iv']}/{cp_cap_opt['sta_iv']}"
                print(f"CP Cap Optimal: {iv_spread} @ L{cp_cap_opt['level']} (CP {cp_cap_opt['cp']}, Stat Product: {cp_cap_opt['stat_product']:,.0f})")
                
                if league_data['cp_cap_same_as_rank1']:
                    print(f"  ✓ SAME AS RANK 1 - Already at CP cap!")
                else:
                    print(f"  Different from Rank 1")
    
    # Test with Alolan Ninetales (should hit cap at rank 1)
    print("\n\n--- Scenario: Alolan Ninetales (Regular, no IV floor) ---")
    result = calc.calculate_pokemon_ivs_with_constraints(
        pokemon_name="Ninetales",
        form="alolan",
        min_iv=0,
        include_evolutions=False
    )
    
    print(f"\nPokemon: {result['pokemon']} ({result['form']})")
    print(f"Min IV Floor: {result['min_iv']}")
    print(f"Base Stats: ATK {result['base_stats']['attack']} | DEF {result['base_stats']['defense']} | STA {result['base_stats']['stamina']}")
    
    for league_name, league_data in result['leagues'].items():
        if league_name in ['great', 'ultra']:
            print(f"\n{league_name.upper()} LEAGUE:")
            print("-"*60)
            
            rank1 = league_data['rank_1']
            if rank1:
                iv_spread = f"{rank1['atk_iv']}/{rank1['def_iv']}/{rank1['sta_iv']}"
                print(f"Rank 1: {iv_spread} @ L{rank1['level']} (CP {rank1['cp']}, Stat Product: {rank1['stat_product']:,.0f})")
                print(f"  At CP Cap: {rank1['at_cp_cap']}")
            
            cp_cap_opt = league_data['cp_cap_optimal']
            if cp_cap_opt:
                iv_spread = f"{cp_cap_opt['atk_iv']}/{cp_cap_opt['def_iv']}/{cp_cap_opt['sta_iv']}"
                print(f"CP Cap Optimal: {iv_spread} @ L{cp_cap_opt['level']} (CP {cp_cap_opt['cp']}, Stat Product: {cp_cap_opt['stat_product']:,.0f})")
                
                if league_data['cp_cap_same_as_rank1']:
                    print(f"  ✓ SAME AS RANK 1 - Already at CP cap!")
                else:
                    print(f"  Different from Rank 1")


def test_mythical_floor():
    """Test with mythical IV floor (10)"""
    print("\n\n" + "="*80)
    print("TEST 3: Mythical Pokemon (Min IV 10)")
    print("="*80)
    
    calc = PogoIVCalculator()
    calc.refresh_game_data()
    
    print("\n--- Scenario: Mewtwo from Research (Min IV 10) ---")
    result = calc.calculate_pokemon_ivs_with_constraints(
        pokemon_name="Mewtwo",
        form="normal",
        min_iv=10,
        include_evolutions=False
    )
    
    print(f"\nPokemon: {result['pokemon']} ({result['form']})")
    print(f"Min IV Floor: {result['min_iv']}")
    print(f"Base Stats: ATK {result['base_stats']['attack']} | DEF {result['base_stats']['defense']} | STA {result['base_stats']['stamina']}")
    
    for league_name, league_data in result['leagues'].items():
        print(f"\n{league_name.upper()} LEAGUE:")
        print("-"*60)
        
        rank1 = league_data['rank_1']
        if rank1:
            iv_spread = f"{rank1['atk_iv']}/{rank1['def_iv']}/{rank1['sta_iv']}"
            print(f"Rank 1: {iv_spread} @ L{rank1['level']} (CP {rank1['cp']}, Stat Product: {rank1['stat_product']:,.0f})")
            if 'at_cp_cap' in rank1:
                print(f"  At CP Cap: {rank1['at_cp_cap']}")


if __name__ == "__main__":
    test_iv_from_cp()
    test_constrained_ivs()
    test_mythical_floor()
    
    print("\n\n" + "="*80)
    print("All tests completed!")
    print("="*80)
