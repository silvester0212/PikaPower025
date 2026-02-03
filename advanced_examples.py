#!/usr/bin/env python3
"""
Advanced examples for Pokemon GO IV Calculator
Demonstrates new features: IV from CP and constrained optimization
"""

import sys
sys.path.insert(0, '/home/ubuntu/pogo_iv_master')

from pogo_iv_calculator import PogoIVCalculator
import json


def example_1_raid_iv_check():
    """Example 1: Check IVs from a raid encounter"""
    print("="*80)
    print("EXAMPLE 1: Checking IVs from Raid Encounter")
    print("="*80)
    print("\nScenario: You just caught a Ninetales from a raid")
    print("CP: 1590 (weather boosted)")
    print("\n")
    
    calc = PogoIVCalculator()
    calc.refresh_game_data()
    
    result = calc.calculate_iv_ranges_from_cp(
        pokemon_name="Ninetales",
        cp=1590,
        form="normal",
        encounter_type="raid",
        weather_boosted=True
    )
    
    print(f"Possible IV combinations: {result['possible_combinations']}")
    print(f"\nTop 5 candidates (sorted by IV%):")
    print(f"{'Rank':<6} {'IV Spread':<12} {'IV%':<8} {'Level':<8} {'Stat Product':<15}")
    print("-"*70)
    
    for i, match in enumerate(result['matches'][:5], 1):
        iv_spread = f"{match['atk_iv']}/{match['def_iv']}/{match['sta_iv']}"
        print(f"{i:<6} {iv_spread:<12} {match['iv_percent']:<8} {match['level']:<8} {match['stat_product']:,.0f}")
    
    print("\n💡 Tip: Use an IV checker app to narrow down which one it is!")


def example_2_shadow_raid():
    """Example 2: Shadow raid encounter"""
    print("\n\n" + "="*80)
    print("EXAMPLE 2: Shadow Raid Encounter")
    print("="*80)
    print("\nScenario: Shadow Ninetales from Shadow Raid")
    print("CP: 513")
    print("Shadow raids have min IV of 6 and fixed levels (8 or 13)\n")
    
    calc = PogoIVCalculator()
    calc.refresh_game_data()
    
    result = calc.calculate_iv_ranges_from_cp(
        pokemon_name="Ninetales",
        cp=513,
        form="normal",
        encounter_type="raid_shadow",
        weather_boosted=False
    )
    
    print(f"Possible IV combinations: {result['possible_combinations']}")
    print(f"\nAll candidates:")
    print(f"{'IV Spread':<12} {'IV%':<8} {'Level':<8} {'Stat Product':<15}")
    print("-"*60)
    
    for match in result['matches'][:10]:  # Show top 10
        iv_spread = f"{match['atk_iv']}/{match['def_iv']}/{match['sta_iv']}"
        print(f"{iv_spread:<12} {match['iv_percent']:<8} {match['level']:<8} {match['stat_product']:,.0f}")


def example_3_best_friend_trade():
    """Example 3: Optimizing for best friend trade"""
    print("\n\n" + "="*80)
    print("EXAMPLE 3: Best Friend Trade Optimization")
    print("="*80)
    print("\nScenario: Planning to trade Vulpix with best friend")
    print("Best friend trades have min IV of 5")
    print("Goal: Find the best IV spread for Great League\n")
    
    calc = PogoIVCalculator()
    calc.refresh_game_data()
    
    # Calculate constrained IVs
    result = calc.calculate_pokemon_ivs_with_constraints(
        pokemon_name="Vulpix",
        form="normal",
        min_iv=5,
        include_evolutions=True
    )
    
    # Show Ninetales Great League results
    ninetales = result['evolutions']['Ninetales']
    gl_data = ninetales['leagues']['great']
    
    print("Ninetales Great League:")
    print("-"*60)
    
    rank1 = gl_data['rank_1']
    print(f"Rank 1 (Best Friend Floor): {rank1['atk_iv']}/{rank1['def_iv']}/{rank1['sta_iv']}")
    print(f"  Level: {rank1['level']}")
    print(f"  CP: {rank1['cp']}")
    print(f"  Stat Product: {rank1['stat_product']:,.0f}")
    print(f"  At CP Cap: {rank1['at_cp_cap']}")
    
    cp_cap_opt = gl_data['cp_cap_optimal']
    print(f"\nCP Cap Optimal: {cp_cap_opt['atk_iv']}/{cp_cap_opt['def_iv']}/{cp_cap_opt['sta_iv']}")
    print(f"  Level: {cp_cap_opt['level']}")
    print(f"  CP: {cp_cap_opt['cp']}")
    print(f"  Stat Product: {cp_cap_opt['stat_product']:,.0f}")
    
    if gl_data['cp_cap_same_as_rank1']:
        print(f"\n✓ Rank 1 already hits the CP cap!")
    else:
        stat_diff = rank1['stat_product'] - cp_cap_opt['stat_product']
        print(f"\n⚠ Rank 1 doesn't hit CP cap (loses {stat_diff:,.0f} stat product)")


def example_4_mythical_research():
    """Example 4: Mythical from research (min IV 10)"""
    print("\n\n" + "="*80)
    print("EXAMPLE 4: Mythical Pokemon from Research")
    print("="*80)
    print("\nScenario: Mewtwo from Special Research")
    print("Research encounters have min IV of 10")
    print("Goal: Find best spreads for all leagues\n")
    
    calc = PogoIVCalculator()
    calc.refresh_game_data()
    
    result = calc.calculate_pokemon_ivs_with_constraints(
        pokemon_name="Mewtwo",
        form="normal",
        min_iv=10,
        include_evolutions=False
    )
    
    print(f"Base Stats: ATK {result['base_stats']['attack']} | "
          f"DEF {result['base_stats']['defense']} | "
          f"STA {result['base_stats']['stamina']}")
    print()
    
    for league_name in ['great', 'ultra', 'master']:
        league_data = result['leagues'][league_name]
        rank1 = league_data['rank_1']
        
        print(f"{league_name.upper()} LEAGUE:")
        print(f"  Rank 1: {rank1['atk_iv']}/{rank1['def_iv']}/{rank1['sta_iv']} @ L{rank1['level']}")
        print(f"  CP: {rank1['cp']}, Stat Product: {rank1['stat_product']:,.0f}")
        
        if league_name != 'master' and not league_data['cp_cap_same_as_rank1']:
            cp_cap_opt = league_data['cp_cap_optimal']
            print(f"  CP Cap: {cp_cap_opt['atk_iv']}/{cp_cap_opt['def_iv']}/{cp_cap_opt['sta_iv']} @ L{cp_cap_opt['level']}")
            print(f"  CP: {cp_cap_opt['cp']}, Stat Product: {cp_cap_opt['stat_product']:,.0f}")
        print()


def example_5_alolan_cp_cap():
    """Example 5: When rank 1 hits CP cap perfectly"""
    print("\n" + "="*80)
    print("EXAMPLE 5: Perfect CP Cap Alignment")
    print("="*80)
    print("\nScenario: Alolan Ninetales for Great League")
    print("Some Pokemon naturally hit the CP cap at rank 1\n")
    
    calc = PogoIVCalculator()
    calc.refresh_game_data()
    
    result = calc.calculate_pokemon_ivs_with_constraints(
        pokemon_name="Ninetales",
        form="alolan",
        min_iv=0,
        include_evolutions=False
    )
    
    gl_data = result['leagues']['great']
    rank1 = gl_data['rank_1']
    
    print("Great League:")
    print(f"  Rank 1: {rank1['atk_iv']}/{rank1['def_iv']}/{rank1['sta_iv']} @ L{rank1['level']}")
    print(f"  CP: {rank1['cp']}")
    print(f"  Stat Product: {rank1['stat_product']:,.0f}")
    print(f"  At CP Cap: {rank1['at_cp_cap']}")
    
    if gl_data['cp_cap_same_as_rank1']:
        print(f"\n✓ Perfect! Rank 1 hits exactly CP 1500!")
        print(f"  This means you get maximum stats AND maximum CP")
        print(f"  No need to compromise!")


def example_6_compare_floors():
    """Example 6: Compare different IV floors"""
    print("\n\n" + "="*80)
    print("EXAMPLE 6: Comparing Different IV Floors")
    print("="*80)
    print("\nScenario: How much do IV floors affect rank 1?")
    print("Comparing Ninetales GL with different floors\n")
    
    calc = PogoIVCalculator()
    calc.refresh_game_data()
    
    floors = [0, 5, 10, 12]  # Wild, Best Friend, Research, Lucky
    floor_names = ["Wild (0)", "Best Friend (5)", "Research (10)", "Lucky (12)"]
    
    print(f"{'Source':<20} {'Rank 1 IV':<15} {'Level':<8} {'CP':<6} {'Stat Product':<15}")
    print("-"*80)
    
    for floor, name in zip(floors, floor_names):
        result = calc.calculate_pokemon_ivs_with_constraints(
            pokemon_name="Ninetales",
            form="normal",
            min_iv=floor,
            include_evolutions=False
        )
        
        rank1 = result['leagues']['great']['rank_1']
        iv_spread = f"{rank1['atk_iv']}/{rank1['def_iv']}/{rank1['sta_iv']}"
        print(f"{name:<20} {iv_spread:<15} {rank1['level']:<8} {rank1['cp']:<6} {rank1['stat_product']:,.0f}")
    
    print("\n💡 Observation: Higher IV floors generally result in lower stat products")
    print("   because you can't reach as high a level before hitting the CP cap.")


if __name__ == "__main__":
    example_1_raid_iv_check()
    example_2_shadow_raid()
    example_3_best_friend_trade()
    example_4_mythical_research()
    example_5_alolan_cp_cap()
    example_6_compare_floors()
    
    print("\n\n" + "="*80)
    print("All examples completed!")
    print("="*80)
