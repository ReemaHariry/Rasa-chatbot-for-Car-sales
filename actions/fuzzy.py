# actions/fuzzy_service.py
from typing import List, Optional, Tuple
from rapidfuzz import fuzz, process
import re
import pyodbc


class FuzzyMatchingService:
    
    def __init__(self):
        self._car_makes_cache = None
        self._car_models_cache = {}
        self._car_categories_cache = None
    
    def calculate_similarity(self, text1: str, text2: str) -> float:
        """
        Calculate similarity using RapidFuzz (much more accurate than difflib)
        Returns score from 0-100, normalized to 0.0-1.0 for consistency
        """
        if not text1 or not text2:
            return 0.0
        
        score = fuzz.ratio(text1.lower(), text2.lower())
        return score / 100.0  
    
    def calculate_partial_similarity(self, text1: str, text2: str) -> float:
       
        if not text1 or not text2:
            return 0.0
            
        score = fuzz.partial_ratio(text1.lower(), text2.lower())
        return score / 100.0
    
    def calculate_token_similarity(self, text1: str, text2: str) -> float:
        if not text1 or not text2:
            return 0.0
            
        score = fuzz.token_sort_ratio(text1.lower(), text2.lower())
        return score / 100.0
    
    def normalize_text(self, text: str) -> str:
        if not text:
            return ""
        normalized = re.sub(r'[^a-zA-Z0-9\s]', '', text.lower())
        normalized = ' '.join(normalized.split())
        return normalized
    
    def check_abbreviations(self, user_input: str, target: str) -> float:
        variations = {
            # Car makes - common abbreviations and typos
            'beemer': 'bmw', 'bimmer': 'bmw', 'bmq': 'bmw', 'bmv': 'bmw',
            'merc': 'mercedes', 'benz': 'mercedes', 'mercedess': 'mercedes', 
            'mercedes-benz': 'mercedes', 'mercedesbenz': 'mercedes',
            'vw': 'volkswagen', 'volks': 'volkswagen', 'volkswagon': 'volkswagen',
            'chevy': 'chevrolet', 'chev': 'chevrolet', 'chevrolett': 'chevrolet',
            'cadi': 'cadillac', 'caddy': 'cadillac', 'cadilac': 'cadillac',
            'lex': 'lexus', 'lexis': 'lexus', 'lexuss': 'lexus',
            'infi': 'infiniti', 'infinty': 'infiniti', 'infinti': 'infiniti',
            
            # Toyota variations (very common typos)
            'toyta': 'toyota', 'toyot': 'toyota', 'tyota': 'toyota',
            'toyata': 'toyota', 'totoya': 'toyota',
            
            # Honda variations
            'hondda': 'honda', 'hondam': 'honda', 'hodna': 'honda',
            'hunda': 'honda',
            
            # Nissan variations
            'nisssan': 'nissan', 'nisan': 'nissan', 'nisaan': 'nissan',
            'nisssn': 'nissan',
            
            # Hyundai variations (commonly misspelled)
            'hyunday': 'hyundai', 'hyundai': 'hyundai', 'hunday': 'hyundai',
            'hyundae': 'hyundai', 'hundai': 'hyundai',
            
            # Other makes
            'kiak': 'kia', 'kiaa': 'kia',
            'ford': 'ford', 'forde': 'ford',
            'mazada': 'mazda', 'masda': 'mazda',
            'suburu': 'subaru', 'subaru': 'subaru',
            
            # Car categories
            'seadan': 'sedan', 'seden': 'sedan', 'sedaan': 'sedan',
            'suuv': 'suv', 'svu': 'suv',
            'crosss': 'crossover', 'cross': 'crossover', 'crosss-over': 'crossover',
            'luxry': 'luxury', 'luxary': 'luxury', 'luxery': 'luxury',
            'compct': 'compact', 'compakt': 'compact',
            'covertible': 'convertible', 'convrtible': 'convertible',
            'hatchbck': 'hatchback', 'hatch': 'hatchback',
        }
        
        user_normalized = self.normalize_text(user_input)
        target_normalized = self.normalize_text(target)
        
        if user_normalized in variations:
            if variations[user_normalized] in target_normalized:
                return 0.95  
        
        for abbrev, full_name in variations.items():
            if abbrev == user_normalized and full_name in target_normalized:
                return 0.95
        
        return 0.0
    
    def find_best_match(self, user_input: str, options: List[str], 
                       threshold: float = 0.6) -> Optional[Tuple[str, float]]:
        
        if not user_input or not options:
            return None
        
        best_match = None
        best_score = 0.0
        
        for option in options:
            if not option:
                continue
            
            exact_score = self.calculate_similarity(user_input, option)
            partial_score = self.calculate_partial_similarity(user_input, option)
            token_score = self.calculate_token_similarity(user_input, option)
            abbreviation_score = self.check_abbreviations(user_input, option)
            
            user_clean = self.normalize_text(user_input)
            option_clean = self.normalize_text(option)
            substring_score = 0.0
            if user_clean in option_clean or option_clean in user_clean:
                substring_score = 0.85
            
            final_score = max(exact_score, partial_score, token_score, 
                            abbreviation_score, substring_score)
            
            if final_score > best_score and final_score >= threshold:
                best_score = final_score
                best_match = option
        
        return (best_match, best_score) if best_match else None
    

    
    def get_database_connection(self):
        return pyodbc.connect(
            "DRIVER={SQL Anywhere 17};"
            "ServerName=lifedb;"
            "DATABASE=carna2;"
            "UID=dba;"
            "PWD=scw@ch;"
            "LINKS=TCPIP(HOST=38.242.217.245;PORT=2638);"
        )
    
    def get_car_makes(self, force_refresh: bool = False) -> List[str]:
        if self._car_makes_cache is None or force_refresh:
            try:
                connection = self.get_database_connection()
                cursor = connection.cursor()
                query = """
                    SELECT DISTINCT make_description_e 
                    FROM DBA.vechile_make 
                    WHERE make_description_e IS NOT NULL 
                    ORDER BY make_description_e
                """
                cursor.execute(query)
                results = cursor.fetchall()
                self._car_makes_cache = [row[0].strip() for row in results if row[0] and row[0].strip()]
                cursor.close()
                connection.close()
            except Exception as e:
                print(f"Error fetching car makes: {e}")
                return []
        
        return self._car_makes_cache or []
    
    def get_car_models(self, car_make: str, force_refresh: bool = False) -> List[str]:
        cache_key = car_make.lower()
        
        if cache_key not in self._car_models_cache or force_refresh:
            try:
                connection = self.get_database_connection()
                cursor = connection.cursor()
                query = """
                    SELECT DISTINCT vm.model_description_e 
                    FROM DBA.vechile_make mk
                    JOIN DBA.vechile_model vm ON mk.make_code = vm.make_code
                    WHERE LOWER(mk.make_description_e) = LOWER(?) 
                    AND vm.model_description_e IS NOT NULL
                    ORDER BY vm.model_description_e
                """
                cursor.execute(query, (car_make,))
                results = cursor.fetchall()
                self._car_models_cache[cache_key] = [row[0].strip() for row in results if row[0] and row[0].strip()]
                cursor.close()
                connection.close()
            except Exception as e:
                print(f"Error fetching car models for {car_make}: {e}")
                return []
        
        return self._car_models_cache.get(cache_key, [])
    
    def get_car_categories(self, force_refresh: bool = False) -> List[str]:
        if self._car_categories_cache is None or force_refresh:
            try:
                connection = self.get_database_connection()
                cursor = connection.cursor()
                query = """
                    SELECT DISTINCT descr_a 
                    FROM DBA.ws_Eqpt_Category 
                    WHERE descr_a IS NOT NULL
                    ORDER BY descr_a
                """
                cursor.execute(query)
                results = cursor.fetchall()
                self._car_categories_cache = [row[0].strip() for row in results if row[0] and row[0].strip()]
                cursor.close()
                connection.close()
            except Exception as e:
                print(f"Error fetching car categories: {e}")
                return []
        
        return self._car_categories_cache or []
    

    
    def clear_cache(self):
        self._car_makes_cache = None
        self._car_models_cache.clear()
        self._car_categories_cache = None
        print("All caches cleared")


if __name__ == "__main__":
    fuzzy = FuzzyMatchingService()
    
