
from typing import Any,Text ,Dict , List
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
from rasa_sdk.events import SlotSet 
import pandas as pd

class ActionCarFeatures(Action):
    def name(self) -> str:
        return "action_provide_car_features"
    CAR_DATA= pd.read_csv("actions/uae_used_cars_10k.csv") 

    def run(self, dispatcher: CollectingDispatcher, tracker: Tracker, domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        make = tracker.get_slot("car_make")
        model = tracker.get_slot("car_model")
        year = tracker.get_slot("year")

        if not (make and model and year):
            dispatcher.utter_message(text="I need the car make, model, and year to provide features. Please provide all three details.")
            return []

        filtered = self.CAR_DATA[
            (self.CAR_DATA['Make'].str.lower() == str(make).lower()) &
            (self.CAR_DATA['Model'].str.lower() == str(model).lower()) &
            (self.CAR_DATA['Year'].astype(str) == str(year))
        ]

        if filtered.empty:
            dispatcher.utter_message(text=f"Sorry, I couldn't find features for a {year} {make} {model} in our database. Please check with our sales team for current specifications.")
            # Clear slots even if no features found
            return [
                SlotSet("car_make", None),
                SlotSet("car_model", None),
                SlotSet("year", None)
            ]

        car = filtered.iloc[0]
        features = (
            f"Here are the features for the {year} {make} {model}:\n"
            f"• Mileage: {car['Mileage']}\n"
            f"• Body Type: {car['Body Type']}\n"
            f"• Cylinders: {car['Cylinders']}\n"
            f"• Transmission: {car['Transmission']}\n"
            f"• Fuel Type: {car['Fuel Type']}\n"
            f"• Color: {car['Color']}\n"
            f"• Description: {car['Description']}"
        )
        dispatcher.utter_message(text=features)
        
        # Clear slots after providing features
        return [
            SlotSet("car_make", None),
            SlotSet("car_model", None),
            SlotSet("year", None)
        ] 
