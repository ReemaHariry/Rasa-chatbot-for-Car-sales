from typing import Any, Text, Dict, List
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
import requests
from rasa_sdk.events import SlotSet

class ActionShowAvailableModels(Action):
    def name(self) -> Text:
        return "action_show_available_models"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        car_make = tracker.get_slot("car_make") 

        if not car_make:
            dispatcher.utter_message(response="utter_ask_car_make") 
            return []
        url = f"https://vpic.nhtsa.dot.gov/api/vehicles/getmodelsformake/{car_make}?format=json"
        try:
            response = requests.get(url)
            if response.status_code == 200:
                data = response.json()
                models_data = data.get("Results", [])
                if models_data:
                    models = [model["Model_Name"] for model in models_data]
                    model_list = "\n- " + "\n- ".join(models[:15])  
                    dispatcher.utter_message(text=f"The available models for {car_make} are:\n{model_list}")
                else:
                    dispatcher.utter_message(text=f"No models found for {car_make}.")
            else:
                dispatcher.utter_message(text="Couldn't fetch the car models from the API.")
        except Exception as e:
            dispatcher.utter_message(text="Something went wrong while fetching car models.")
        return [] 