from typing import Any, Text, Dict, List
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
from rasa_sdk.events import SlotSet, EventType
import os
import json

class ActionScheduleTestDrive(Action):
    def name(self) -> Text:
        return "action_schedule_test_drive"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: Dict[Text, Any]) -> List[EventType]:

        car_make = tracker.get_slot("car_make")
        car_model = tracker.get_slot("car_model")
        user_name = tracker.get_slot("user_name")
        phone_number = tracker.get_slot("phone_number")

        data = {
            "user_name": user_name,
            "phone_number": phone_number,
            "car_make": car_make,
            "car_model": car_model,
        }

        file_path = "data.json"

        if os.path.exists(file_path):
            with open(file_path, "r+", encoding="utf-8") as file:
                existing_data = json.load(file)
                existing_data.append(data)
                file.seek(0)
                json.dump(existing_data, file, indent=4)
        else:
            with open(file_path, "w", encoding="utf-8") as file:
                json.dump([data], file, indent=4)

        dispatcher.utter_message(
            text=(
                f"Your test drive for the {car_make} {car_model} has been scheduled."
            )
        )
        
        return [
            SlotSet("car_make", None),
            SlotSet("car_model", None),
            SlotSet("user_name", None),
            SlotSet("phone_number", None)
        ]
