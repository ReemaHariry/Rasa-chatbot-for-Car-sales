
from typing import Any,Text ,Dict , List
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
from rasa_sdk.events import SlotSet, ActiveLoop
import pandas as pd

class ActionCarFeatures(Action):
    def name(self) -> str:
        return "action_provide_car_features"
    CAR_DATA= pd.read_csv("actions/uae_used_cars_10k.csv") 

    def run(self, dispatcher: CollectingDispatcher, tracker: Tracker, domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        make = tracker.get_slot("car_make")
        model = tracker.get_slot("car_model")
        year = tracker.get_slot("year")
        prev_value = {e['entity']: e['value'] for e in tracker.latest_message.get('entities', [])}
        events = []

        if 'car_make' in prev_value and 'car_model' not in prev_value:
            events.append(SlotSet("car_model", None))
            events.append(SlotSet("year", None))
            model = None
            year = None

        if 'car_model' in prev_value and 'year' not in prev_value:
            events.append(SlotSet("year", None))
            year = None
        
        if 'car_model' in prev_value and 'car_make' not in prev_value:
            events.append(SlotSet("car_make", None))
            make = None

        if not make:
            events.append(SlotSet("car_make", None))
            events.append(ActiveLoop("features_form"))
            return events
        if not model:
            events.append(SlotSet("car_model", None))
            events.append(ActiveLoop("features_form"))
            return events
        if not year:
            events.append(SlotSet("year", None))
            events.append(ActiveLoop("features_form"))
            return events

        filtered = self.CAR_DATA[
            (self.CAR_DATA['Make'].str.lower() == str(make).lower()) &
            (self.CAR_DATA['Model'].str.lower() == str(model).lower()) &
            (self.CAR_DATA['Year'].astype(str) == str(year))
        ]

        if filtered.empty:
            dispatcher.utter_message(text=f"Sorry, I couldn't find features for a {year} {make} {model} in our database. Please check with our sales team for current specifications.")
            return events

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
        return events 