from typing import Any, Text, Dict, List
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
import pandas as pd
from rasa_sdk.events import SlotSet

class ActionScheduleTestDrive(Action):
    def name(self) -> Text:
        return "action_schedule_test_drive"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        car_model = next((entity.get('value') for entity in tracker.latest_message.get('entities', []) 
                         if entity.get('entity') == 'car_model'), None)
        test_drive_time = next((entity.get('value') for entity in tracker.latest_message.get('entities', []) 
                               if entity.get('entity') == 'test_drive_time'), None)
        if not car_model:
            car_model = tracker.get_slot('car_model')
        if not test_drive_time:
            test_drive_time = tracker.get_slot('test_drive_time')
        # Load availability from CSV
        df = pd.read_csv("actions/car_test_drive_availability.csv")
        available_times = df[df['Car Model'].str.lower() == str(car_model).lower()]['Available Time'].tolist()
        if not car_model:
            dispatcher.utter_message(text="Which car model are you interested in?")
            return []
        if not test_drive_time:
            if available_times:
                dispatcher.utter_message(text=f"Available times for {car_model}: {', '.join(available_times)}")
            else:
                dispatcher.utter_message(text=f"No availability found for {car_model}.")
            return []
        if test_drive_time in available_times:
            dispatcher.utter_message(text=f"Your test drive for the {car_model} at {test_drive_time} is booked!")
            # Optionally, remove this time from the CSV to prevent double booking
        else:
            dispatcher.utter_message(text=f"{car_model} is not available at {test_drive_time}. Available times: {', '.join(available_times)}")
        return [] 