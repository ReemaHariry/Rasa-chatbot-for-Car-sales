from typing import Any, Text, Dict, List
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
import pyodbc
from difflib import get_close_matches

class ActionShowAvailableModels(Action):
    def name(self) -> Text:
        return "action_show_available_models"

    def _fuzzy_match_car_make(self, user_input: str, valid_makes: List[str]) -> tuple:
        """
        Fuzzy match user input to valid car makes
        Returns (matched_make, confidence_score, is_corrected)
        """
        user_input = user_input.strip().title()
        
        # Exact match
        if user_input in valid_makes:
            return user_input, 1.0, False
        
        # Fuzzy match
        matches = get_close_matches(user_input, valid_makes, n=1, cutoff=0.6)
        if matches:
            return matches[0], 0.8, True
        
        return None, 0.0, False

    def run(self, 
            dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        car_make = tracker.get_slot("car_make")
        
        if not car_make:
            dispatcher.utter_message(response="utter_ask_car_make")
            return []
        
        # List of valid car makes (from your NLU data)
        valid_car_makes = [
            "Perodua", "Toyota", "Kia", "BMW", "Honda", "Hyundai", "Nissan", 
            "Jetour", "Opel", "Mercedes", "MG", "Chevrolet", "Audi", "Ford"
        ]
        
        # Try fuzzy matching
        matched_make, confidence, is_corrected = self._fuzzy_match_car_make(car_make, valid_car_makes)
        
        if not matched_make:
            # No match found, suggest similar options
            suggestions = get_close_matches(car_make, valid_car_makes, n=3, cutoff=0.3)
            if suggestions:
                suggestion_text = ", ".join(suggestions)
                dispatcher.utter_message(
                    text=f"I couldn't find '{car_make}'. Did you mean one of these: {suggestion_text}?"
                )
            else:
                dispatcher.utter_message(
                    text=f"Sorry, I couldn't find any car make matching '{car_make}'. Please check the spelling and try again."
                )
            return []
        
        # If corrected, inform the user
        if is_corrected:
            dispatcher.utter_message(
                text=f"I found results for '{matched_make}' (did you mean this instead of '{car_make}'?)"
            )
        
        try:
            connection = pyodbc.connect(
                "DRIVER={SQL Anywhere 17};"
                "ServerName=lifedb;"
                "DATABASE=carna2;"
                "UID=dba;"
                "PWD=scw@ch;"
                "LINKS=TCPIP(HOST=38.242.217.245;PORT=2638);"
            )

            cursor = connection.cursor()
            
            query = """
                SELECT DISTINCT
                    vm.model_description_e AS model,
                    cat.description_a AS category
                FROM 
                    DBA.vechile_make mk
                JOIN 
                    DBA.vechile_model vm ON mk.make_code = vm.make_code
                JOIN 
                    DBA.vehicle v ON vm.model_code = v.vehicle_model
                JOIN 
                    DBA.ws_Eqpt_Category cat ON v.category_id = cat.category_id
                WHERE 
                    mk.make_description_e = ?

            """
            
            cursor.execute(query, (matched_make,))
            results = cursor.fetchall()
            
             
            if results:
                models = [f"- {row.model} (Category: {row.category})" for row in results]
                model_list = "\n".join(models)
                dispatcher.utter_message(
                    text=f"The available models for {matched_make} are:\n{model_list}"
                )
            else:
                dispatcher.utter_message(text=f"No models found for {matched_make}.")
            
            cursor.close()
            connection.close()
        
        except pyodbc.Error as e:
            error_msg = str(e).replace('\n', ' ')  
            dispatcher.utter_message(text=f"Database error: {error_msg}")
        
        return []