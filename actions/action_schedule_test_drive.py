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


        user_name = tracker.get_slot("user_name")
        phone_number = tracker.get_slot("phone_number")
        car_make = tracker.get_slot("car_make")
        car_model = tracker.get_slot("car_model")
        test_drive_date = tracker.get_slot("test_drive_date")

        missing_slots = []
        if not user_name:
            missing_slots.append("user_name")
        if not phone_number:
            missing_slots.append("phone_number")
        if not car_make:
            missing_slots.append("car_make")
        if not car_model:
            missing_slots.append("car_model")
        if not test_drive_date:
            missing_slots.append("test_drive_date")

        if missing_slots:
            
            slot = missing_slots[0]
            dispatcher.utter_message(response=f"utter_ask_{slot}")
            return [SlotSet(slot, None)]


        data = {
            "user_name": user_name,
            "phone_number": phone_number,
            "car_make": car_make,
            "car_model": car_model,
            "test_drive_date": test_drive_date
        }

        file_path = "test_drive_data.json"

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
                f" Your test drive for the {car_make} {car_model} "
                f"on {test_drive_date} has been scheduled. We will contact you at {phone_number}."
            )
        )
        
        return []
