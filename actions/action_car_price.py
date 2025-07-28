
from typing import Any, Text, Dict, List
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
from rasa_sdk.events import SlotSet, ActiveLoop
import pandas as pd

class ActionProvideCarPrice(Action):
    def name(self) -> str:
        return "action_provide_car_price"
    CAR_DATA= pd.read_csv("actions/car_prices_rasabot.csv")  
    
    def run(self, dispatcher, tracker, domain):
        car_make = tracker.get_slot('car_make')
        car_model = tracker.get_slot('car_model')
        latest_entities = {e['entity']: e['value'] for e in tracker.latest_message.get('entities', [])}
        events = []

        # If user provided a new make but not a new model, reset model
        if 'car_make' in latest_entities and 'car_model' not in latest_entities:
            events.append(SlotSet("car_model", None))
            car_model = None
        # If user provided a new model but not a new make, reset make
        if 'car_model' in latest_entities and 'car_make' not in latest_entities:
            events.append(SlotSet("car_make", None))
            car_make = None

        if not car_make:
            events.append(SlotSet("car_make", None))
            events.append(ActiveLoop("price_form"))
            return events
        if not car_model:
            events.append(SlotSet("car_model", None))
            events.append(ActiveLoop("price_form"))
            return events

        match = self.CAR_DATA[
            (self.CAR_DATA['Car Make'].str.lower() == car_make.lower()) &
            (self.CAR_DATA['Car Model'].str.lower() == car_model.lower())
        ]
        if not match.empty:
            price = match.iloc[0]['Price (in USD)']
            dispatcher.utter_message(text=f"The price of the {car_make} {car_model} is {price}.")
        else:
            dispatcher.utter_message(text=f"Sorry, I couldn't find the price for {car_make} {car_model}.")
        return events 
