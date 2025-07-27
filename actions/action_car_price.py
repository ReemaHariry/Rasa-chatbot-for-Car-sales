from typing import Any, Text, Dict, List
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
from rasa_sdk.events import SlotSet
import pandas as pd

class ActionProvideCarPrice(Action):
    def name(self) -> str:
        return "action_provide_car_price"
    CAR_DATA= pd.read_csv("actions/car_prices_rasabot.csv")  
    
    def run(self, dispatcher, tracker, domain):
        car_make = tracker.get_slot('car_make')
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
            
            
            return [
                SlotSet("car_make", None),
                SlotSet("car_model", None)
            ]
        else:
            dispatcher.utter_message(text="I need both the car make and model to provide a price. Which car make and model are you interested in?")
            return [] 