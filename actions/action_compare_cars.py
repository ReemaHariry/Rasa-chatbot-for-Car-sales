from typing import Any, Text, Dict, List
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
from rasa_sdk.events import SlotSet , ActiveLoop
import pandas as pd

class ActionCompareCars(Action):
    def name(self) -> str:
        return "action_compare_cars"

    def run(self, dispatcher: CollectingDispatcher, tracker: Tracker, domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        car_make = tracker.get_slot("car_make")
        car_model = tracker.get_slot("car_model")
        year = tracker.get_slot("year")
        car_make2 = tracker.get_slot("car_make2")
        car_model2 = tracker.get_slot("car_model2")
        year2 = tracker.get_slot("year2")

        df = pd.read_csv("actions/uae_used_cars_10k.csv")

        df["Make"] = df["Make"].astype(str).str.strip().str.lower()
        df["Model"] = df["Model"].astype(str).str.strip().str.lower()
        df["Year"] = df["Year"].astype(str).str.strip()

        prev_value = {e['entity']: e['value'] for e in tracker.latest_message.get('entities', [])}
        events = []

        if 'car_make' in prev_value and 'car_model' not in prev_value:
            events.append(SlotSet("car_model", None))
            events.append(SlotSet("year", None))
            model = None
            year = None

        if 'car_model' in prev_value and 'year' not in prev_value:
            events.append(SlotSet("year", None))
            events.append(SlotSet("car_make", None))
            make = None
            year = None
                    
        if not make:
            events.append(SlotSet("car_make", None))
            events.append(ActiveLoop("compare_cars_form"))
            return events
        if not model:
            events.append(SlotSet("car_model", None))
            events.append(ActiveLoop("compare_cars_form"))
            return events
        if not year:
            events.append(SlotSet("year", None))
            events.append(ActiveLoop("compare_cars_form"))
            return events

        car_make = str(car_make).strip().lower() if car_make else ""
        car_model = str(car_model).strip().lower() if car_model else ""
        year = str(year).strip() if year else ""
        car_make2 = str(car_make2).strip().lower() if car_make2 else ""
        car_model2 = str(car_model2).strip().lower() if car_model2 else ""
        year2 = str(year2).strip() if year2 else ""

        
        car1 = df[(df["Make"] == car_make) & (df["Model"] == car_model) & (df["Year"] == year)]
        car2 = df[(df["Make"] == car_make2) & (df["Model"] == car_model2) & (df["Year"] == year2)]

        if car1.empty:
            dispatcher.utter_message(text=f"Sorry, I couldn't find a {car_make.title()} {car_model.title()} {year} in the database.")
            return []

        if car2.empty:
            dispatcher.utter_message(text=f"Sorry, I couldn't find a {car_make2.title()} {car_model2.title()} {year2} in the database.")
            return []

        
        def compare_cars(c1_df, c2_df):
            c1 = c1_df.iloc[0]
            c2 = c2_df.iloc[0]

            make_model_1 = f"{c1['Make'].title()} {c1['Model'].title()} {c1['Year']}"
            make_model_2 = f"{c2['Make'].title()} {c2['Model'].title()} {c2['Year']}"

            features = ['Price', 'Mileage', 'Body Type', 'Cylinders', 'Transmission', 'Fuel Type', 'Color']

            msg = f"Here’s a comparison between {make_model_1} and {make_model_2}:\n\n"

            for feature in features:
                value1 = c1.get(feature, 'N/A')
                value2 = c2.get(feature, 'N/A')
                msg += (
                    f"{feature}:\n"
                    f"- {make_model_1}: {value1}\n"
                    f"- {make_model_2}: {value2}\n\n"
                )

            return msg

        msg = compare_cars(car1, car2)
        dispatcher.utter_message(text=msg)
        return []
