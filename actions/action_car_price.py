from typing import Any, Text, Dict, List
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
import pandas as pd
from rasa_sdk.events import SlotSet

class ActionProvideCarPrice(Action):
    def name(self) -> str:
        return "action_provide_car_price"
    CAR_DATA= pd.read_csv("actions/car_prices_rasabot.csv")  
    
    def run(self, dispatcher, tracker, domain):
        car_make = next((e['value'] for e in tracker.latest_message.get('entities', []) if e['entity'] == 'car_make'), None)
        car_model = next((e['value'] for e in tracker.latest_message.get('entities', []) if e['entity'] == 'car_model'), None)
        if not car_make:
            car_make = tracker.get_slot('car_make')
        if not car_model:
            car_model = tracker.get_slot('car_model')
        if car_make and car_model:
            match = self.CAR_DATA[
                (self.CAR_DATA['Car Make'].str.lower() == car_make.lower()) &
                (self.CAR_DATA['Car Model'].str.lower() == car_model.lower())
            ]
            if not match.empty:
                price = match.iloc[0]['Price (in USD)']
                dispatcher.utter_message(text=f"The price of the {car_make} {car_model} is {price}.")
            else:
                dispatcher.utter_message(text=f"Sorry, I couldn't find the price for {car_make} {car_model}.")
            return []
        elif car_make and not car_model:
            dispatcher.utter_message(response="utter_ask_car_model")
            return [SlotSet("car_model", None)]
        elif car_model and not car_make:
            dispatcher.utter_message(response="utter_ask_car_make")
            return [SlotSet("car_make", None)]
        else:
            dispatcher.utter_message(text="I need both the car make and model to provide a price. Which car make and model are you interested in?")
            return [] 