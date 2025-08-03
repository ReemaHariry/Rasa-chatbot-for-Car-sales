
from typing import Any, Text, Dict, List
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
from rasa_sdk.events import SlotSet, ActiveLoop
import pyodbc
import logging
import traceback

logger = logging.getLogger(__name__)

class ActionProvideCarPrice(Action):
    def name(self) -> str:
        return "action_provide_car_price"
    
    def run(self, 
            dispatcher:CollectingDispatcher, 
            tracker: Tracker, 
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
    
        car_make = tracker.get_slot('car_make')
        car_model = tracker.get_slot('car_model')

        prev_value = {e['entity']: e['value'] for e in tracker.latest_message.get('entities', [])}
        events = []

        car_make = prev_value.get("car_make", tracker.get_slot("car_make"))
        car_model = prev_value.get("car_model", tracker.get_slot("car_model"))

        if 'car_make' in prev_value and 'car_model' not in prev_value:
            events.append(SlotSet("car_model", None))
            car_model = None
        
        if 'car_model' in prev_value and 'car_make' not in prev_value:
            events.append(SlotSet("car_make", None))
            car_make = None

        if 'car_make' in prev_value:
            events.append(SlotSet("car_make", car_make))
        if 'car_model' in prev_value:
            events.append(SlotSet("car_model", car_model))

            
        if not car_make:
            events.append(SlotSet("car_make", None))
            events.append(ActiveLoop("price_form"))
            return events
        if not car_model:
            events.append(SlotSet("car_model", None))
            events.append(ActiveLoop("price_form"))
            return events

        try:
            print(f"car_make: '{car_make}', car_model: '{car_model}'")  # Debug

            connection = pyodbc.connect(
                "DRIVER={SQL Anywhere 17};"
                "ServerName=lifedb;"
                "DATABASE=carna2;"
                "UID=dba;"
                "PWD=scw@ch;"
                "LINKS=TCPIP(HOST=38.242.217.245;PORT=2638);"
            )
            cursor = connection.cursor()

            query = """
                SELECT 
                    p.selling_price AS price,
                    p.currency_id AS currency
                FROM 
                    DBA.vechile_make mk
                JOIN 
                    DBA.vechile_model vm ON mk.make_code = vm.make_code
                JOIN 
                    DBA.vehicle_pricing p ON vm.model_code = p.vehicle_model
                WHERE 
                    mk.make_description_e = ?
                    AND vm.model_description_e = ?
            """

            cursor.execute(query, (car_make, car_model))
            result = cursor.fetchall()

            if result:
                price = result[0][0]
                currency = result[0][1]
                dispatcher.utter_message(
                    text=f"The price of the {car_make} {car_model} is {price} {currency}."
                )
            else:
                dispatcher.utter_message(
                    text=f"Sorry, I couldn't find pricing information for {car_make} {car_model}."
                )

            cursor.close()
            connection.close()

        except pyodbc.Error as e:
            error_message = f"Database connection failed: {str(e)}"
            dispatcher.utter_message(text="Sorry, I'm having trouble accessing the database right now.")

            print("\n--- DATABASE CONNECTION ERROR ---")
            print(error_message)
            traceback.print_exc()
            print("--- END OF ERROR ---\n")

            logger.error(error_message)

        return events