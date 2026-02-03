#!/usr/bin/env python3
"""
Pokemon GO IV Calculator
Calculates optimal IV spreads for all leagues and evolution lines
Data source: PokeMiners Game Master JSON
"""

import json
import math
import os
import requests
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from pathlib import Path

# Constants
GAME_MASTER_URL = "https://raw.githubusercontent.com/PokeMiners/game_masters/master/latest/latest.json"
TIMESTAMP_URL = "https://raw.githubusercontent.com/PokeMiners/game_masters/master/latest/timestamp.txt"
CACHE_DIR = Path.home() / ".pogo_iv_cache"
GAME_MASTER_FILE = CACHE_DIR / "game_master.json"
TIMESTAMP_FILE = CACHE_DIR / "timestamp.txt"

# CP Multipliers by level
CP_MULTIPLIERS = {
    1: 0.094, 1.5: 0.1351374318, 2: 0.16639787, 2.5: 0.192650919,
    3: 0.21573247, 3.5: 0.2365726613, 4: 0.25572005, 4.5: 0.2735303812,
    5: 0.29024988, 5.5: 0.3060573775, 6: 0.3210876, 6.5: 0.3354450362,
    7: 0.34921268, 7.5: 0.3624577511, 8: 0.3752356, 8.5: 0.387592416,
    9: 0.39956728, 9.5: 0.4111935514, 10: 0.4225, 10.5: 0.4329264091,
    11: 0.44310755, 11.5: 0.4530599591, 12: 0.4627984, 12.5: 0.472336093,
    13: 0.48168495, 13.5: 0.4908558003, 14: 0.49985844, 14.5: 0.508701765,
    15: 0.51739395, 15.5: 0.5259425113, 16: 0.5343543, 16.5: 0.5426357375,
    17: 0.5507927, 17.5: 0.5588305862, 18: 0.5667545, 18.5: 0.5745691333,
    19: 0.5822789, 19.5: 0.5898879072, 20: 0.5974, 20.5: 0.6048236651,
    21: 0.6121573, 21.5: 0.6194041216, 22: 0.6265671, 22.5: 0.6336491432,
    23: 0.64065295, 23.5: 0.6475809666, 24: 0.65443563, 24.5: 0.6612192524,
    25: 0.667934, 25.5: 0.6745818959, 26: 0.6811649, 26.5: 0.6876849038,
    27: 0.69414365, 27.5: 0.70054287, 28: 0.7068842, 28.5: 0.7131691091,
    29: 0.7193991, 29.5: 0.7255756136, 30: 0.7317, 30.5: 0.7347410093,
    31: 0.7377695, 31.5: 0.7407855938, 32: 0.74378943, 32.5: 0.7467812109,
    33: 0.74976104, 33.5: 0.7527290867, 34: 0.7556855, 34.5: 0.7586303683,
    35: 0.76156384, 35.5: 0.7644860647, 36: 0.76739717, 36.5: 0.7702972656,
    37: 0.7731865, 37.5: 0.7760649616, 38: 0.77893275, 38.5: 0.7817900548,
    39: 0.784637, 39.5: 0.7874736075, 40: 0.7903, 40.5: 0.792803968,
    41: 0.79530001, 41.5: 0.797800015, 42: 0.8003, 42.5: 0.802799995,
    43: 0.8053, 43.5: 0.8078, 44: 0.81029999, 44.5: 0.812799985,
    45: 0.81529999, 45.5: 0.81779999, 46: 0.82029999, 46.5: 0.82279999,
    47: 0.82529999, 47.5: 0.82779999, 48: 0.83029999, 48.5: 0.83279999,
    49: 0.83529999, 49.5: 0.83779999, 50: 0.84029999, 50.5: 0.84279999,
    51: 0.84529999
}

# League CP caps
LEAGUES = {
    "little": 500,
    "great": 1500,
    "ultra": 2500,
    "master": None  # No cap
}


class PogoIVCalculator:
    """Pokemon GO IV Calculator with game master data caching"""
    
    def __init__(self):
        """Initialize calculator and ensure cache directory exists"""
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        self.game_data = None
        self.pokemon_data = {}
        
    def refresh_game_data(self, force: bool = False) -> bool:
        """
        Refresh game master data if needed
        
        Args:
            force: Force refresh even if cache is up to date
            
        Returns:
            True if data was refreshed, False if cache was used
        """
        try:
            # Check remote timestamp
            response = requests.get(TIMESTAMP_URL, timeout=10)
            remote_timestamp = response.text.strip()
            
            # Check local timestamp
            local_timestamp = None
            if TIMESTAMP_FILE.exists() and not force:
                with open(TIMESTAMP_FILE, 'r') as f:
                    local_timestamp = f.read().strip()
            
            # Download if needed
            if force or local_timestamp != remote_timestamp:
                print(f"Downloading game master data (timestamp: {remote_timestamp})...")
                response = requests.get(GAME_MASTER_URL, timeout=60)
                response.raise_for_status()
                
                # Save game master
                with open(GAME_MASTER_FILE, 'w') as f:
                    f.write(response.text)
                
                # Save timestamp
                with open(TIMESTAMP_FILE, 'w') as f:
                    f.write(remote_timestamp)
                
                print("✓ Game master data updated")
                self._load_game_data()
                return True
            else:
                print("✓ Game master data is up to date")
                self._load_game_data()
                return False
                
        except Exception as e:
            print(f"Warning: Could not refresh game data: {e}")
            if GAME_MASTER_FILE.exists():
                print("Using cached data...")
                self._load_game_data()
                return False
            else:
                raise Exception("No cached data available and unable to download")
    
    def _load_game_data(self):
        """Load game master data from cache"""
        if not GAME_MASTER_FILE.exists():
            raise Exception("Game master file not found. Run refresh_game_data() first.")
        
        with open(GAME_MASTER_FILE, 'r') as f:
            self.game_data = json.load(f)
        
        # Index Pokemon data
        self._index_pokemon_data()
        print(f"✓ Loaded {len(self.pokemon_data)} Pokemon entries")
    
    def _index_pokemon_data(self):
        """Index Pokemon data for quick lookup"""
        self.pokemon_data = {}
        
        for entry in self.game_data:
            if 'pokemonSettings' in entry.get('data', {}):
                settings = entry['data']['pokemonSettings']
                pokemon_id = settings.get('pokemonId')
                template_id = entry.get('templateId', '')
                
                if pokemon_id:
                    # Determine form
                    form = "normal"
                    if "_ALOLA" in template_id:
                        form = "alolan"
                    elif "_GALARIAN" in template_id:
                        form = "galarian"
                    elif "_HISUIAN" in template_id:
                        form = "hisuian"
                    elif "_PALDEAN" in template_id:
                        form = "paldean"
                    
                    # Store data
                    key = f"{pokemon_id}_{form}"
                    self.pokemon_data[key] = {
                        "pokemon_id": pokemon_id,
                        "form": form,
                        "template_id": template_id,
                        "stats": settings.get('stats', {}),
                        "evolutions": settings.get('evolutionIds', []),
                        "type": settings.get('type'),
                        "type2": settings.get('type2')
                    }
    
    def get_pokemon_stats(self, pokemon_name: str, form: str = "normal") -> Optional[Dict]:
        """
        Get base stats for a Pokemon
        
        Args:
            pokemon_name: Pokemon name (case insensitive)
            form: Form variant (normal, alolan, galarian, etc.)
            
        Returns:
            Dict with base stats or None if not found
        """
        pokemon_id = pokemon_name.upper().replace(" ", "_")
        key = f"{pokemon_id}_{form}"
        
        return self.pokemon_data.get(key)
    
    def calculate_cp(self, base_attack: int, base_defense: int, base_stamina: int,
                     atk_iv: int, def_iv: int, sta_iv: int, level: float) -> int:
        """Calculate CP for given stats and level"""
        cpm = CP_MULTIPLIERS[level]
        attack = (base_attack + atk_iv) * cpm
        defense = (base_defense + def_iv) * cpm
        stamina = (base_stamina + sta_iv) * cpm
        cp = math.floor(attack * math.sqrt(defense) * math.sqrt(stamina) / 10)
        return max(10, cp)
    
    def calculate_stat_product(self, base_attack: int, base_defense: int, base_stamina: int,
                               atk_iv: int, def_iv: int, sta_iv: int, level: float) -> float:
        """Calculate stat product for PvP"""
        cpm = CP_MULTIPLIERS[level]
        attack = (base_attack + atk_iv) * cpm
        defense = (base_defense + def_iv) * cpm
        stamina = (base_stamina + sta_iv) * cpm
        hp = math.floor(stamina)
        return attack * defense * hp
    
    def find_best_iv_spread(self, base_attack: int, base_defense: int, base_stamina: int,
                           cp_cap: Optional[int], max_level: float = 51) -> Dict:
        """
        Find the rank 1 IV spread for a given CP cap
        
        Args:
            base_attack: Base attack stat
            base_defense: Base defense stat
            base_stamina: Base stamina stat
            cp_cap: CP cap for the league (None for Master League)
            max_level: Maximum level to consider
            
        Returns:
            Dict with optimal IV spread and stats
        """
        # For Master League (no CP cap), return 15/15/15 at level 50
        if cp_cap is None:
            level = 50
            atk_iv, def_iv, sta_iv = 15, 15, 15
            cp = self.calculate_cp(base_attack, base_defense, base_stamina, 
                                  atk_iv, def_iv, sta_iv, level)
            stat_product = self.calculate_stat_product(base_attack, base_defense, 
                                                       base_stamina, atk_iv, def_iv, sta_iv, level)
            return {
                "atk_iv": atk_iv,
                "def_iv": def_iv,
                "sta_iv": sta_iv,
                "level": level,
                "cp": cp,
                "stat_product": stat_product,
                "rank": 1
            }
        
        # For capped leagues, iterate through all IV combinations
        results = []
        for atk_iv in range(16):
            for def_iv in range(16):
                for sta_iv in range(16):
                    # Find the maximum level that stays under CP cap
                    best_level = None
                    for level_key in sorted(CP_MULTIPLIERS.keys()):
                        if level_key > max_level:
                            break
                        cp = self.calculate_cp(base_attack, base_defense, base_stamina,
                                              atk_iv, def_iv, sta_iv, level_key)
                        if cp <= cp_cap:
                            best_level = level_key
                        else:
                            break
                    
                    if best_level is not None:
                        cp = self.calculate_cp(base_attack, base_defense, base_stamina,
                                              atk_iv, def_iv, sta_iv, best_level)
                        stat_product = self.calculate_stat_product(base_attack, base_defense,
                                                                   base_stamina, atk_iv, def_iv,
                                                                   sta_iv, best_level)
                        results.append({
                            "atk_iv": atk_iv,
                            "def_iv": def_iv,
                            "sta_iv": sta_iv,
                            "level": best_level,
                            "cp": cp,
                            "stat_product": stat_product
                        })
        
        # Sort by stat product (descending) and return the best
        if results:
            results.sort(key=lambda x: x["stat_product"], reverse=True)
            best = results[0]
            best["rank"] = 1
            return best
        
        return None
    
    def calculate_pokemon_ivs(self, pokemon_name: str, forms: Optional[List[str]] = None,
                             include_evolutions: bool = True) -> Dict:
        """
        Calculate optimal IV spreads for a Pokemon across all leagues
        
        Args:
            pokemon_name: Pokemon name
            forms: List of forms to calculate (None = all available forms)
            include_evolutions: Whether to include evolution lines
            
        Returns:
            Dict with results for all forms and evolutions
        """
        results = {
            "pokemon": pokemon_name,
            "timestamp": datetime.now().isoformat(),
            "forms": {}
        }
        
        # Determine which forms to process
        pokemon_id = pokemon_name.upper().replace(" ", "_")
        available_forms = [form for key, form in 
                          [(k, self.pokemon_data[k]["form"]) for k in self.pokemon_data 
                           if k.startswith(pokemon_id + "_")]]
        
        if forms is None:
            forms = available_forms
        
        # Process each form
        for form in forms:
            if form not in available_forms:
                continue
            
            form_results = self._calculate_form_ivs(pokemon_name, form, include_evolutions)
            if form_results:
                results["forms"][form] = form_results
        
        return results
    
    def _calculate_form_ivs(self, pokemon_name: str, form: str, include_evolutions: bool) -> Dict:
        """Calculate IVs for a specific form and its evolutions"""
        pokemon_data = self.get_pokemon_stats(pokemon_name, form)
        if not pokemon_data:
            return None
        
        stats = pokemon_data["stats"]
        base_attack = stats.get("baseAttack")
        base_defense = stats.get("baseDefense")
        base_stamina = stats.get("baseStamina")
        
        if not all([base_attack, base_defense, base_stamina]):
            return None
        
        form_result = {
            "base_stats": {
                "attack": base_attack,
                "defense": base_defense,
                "stamina": base_stamina
            },
            "types": [pokemon_data.get("type"), pokemon_data.get("type2")],
            "leagues": {}
        }
        
        # Calculate for each league
        for league_name, cp_cap in LEAGUES.items():
            iv_spread = self.find_best_iv_spread(base_attack, base_defense, base_stamina, cp_cap)
            if iv_spread:
                form_result["leagues"][league_name] = iv_spread
        
        # Process evolutions
        if include_evolutions and pokemon_data.get("evolutions"):
            form_result["evolutions"] = {}
            for evo_id in pokemon_data["evolutions"]:
                evo_name = evo_id.lower().replace("_", " ").title()
                evo_data = self._calculate_form_ivs(evo_id, form, False)
                if evo_data:
                    form_result["evolutions"][evo_name] = evo_data
        
        return form_result


def main():
    """Example usage"""
    calc = PogoIVCalculator()
    
    # Refresh game data
    calc.refresh_game_data()
    
    # Calculate IVs for Vulpix (all forms and evolutions)
    print("\n" + "="*80)
    print("Calculating optimal IVs for Vulpix (all forms)")
    print("="*80 + "\n")
    
    results = calc.calculate_pokemon_ivs("Vulpix", include_evolutions=True)
    
    # Pretty print results
    print(json.dumps(results, indent=2))
    
    # Save to file
    output_file = "vulpix_iv_results.json"
    with open(output_file, 'w') as f:
        json.dumps(results, f, indent=2)
    print(f"\n✓ Results saved to {output_file}")


if __name__ == "__main__":
    main()
