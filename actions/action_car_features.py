
from typing import Any,Text ,Dict , List
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
from rasa_sdk.events import SlotSet, ActiveLoop
import pyodbc

class ActionCarFeatures(Action):
    def name(self) -> str:
        return "action_provide_car_features"

    def run(self, dispatcher: CollectingDispatcher, tracker: Tracker, domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        events = []

        entities = {e['entity']: e['value'] for e in tracker.latest_message.get('entities', [])}

        car_make = entities.get("car_make") or tracker.get_slot('car_make')
        car_model = entities.get("car_model") or tracker.get_slot('car_model')

        if 'car_make' in entities:
            events.append(SlotSet("car_make", car_make))
        if 'car_model' in entities:
            events.append(SlotSet("car_model", car_model))


        if 'car_make' in entities and 'car_model' not in entities:
            car_model = None
            events.append(SlotSet("car_model", None))
        elif 'car_model' in entities and 'car_make' not in entities:
            car_make = None
            events.append(SlotSet("car_make", None))


        if not car_make:
            events.append(ActiveLoop("features_form"))
            return events
        if not car_model:
            events.append(ActiveLoop("features_form"))
            return events

        
        try:
            connection=pyodbc.connect(
                "DRIVER={SQL Anywhere 17};"
                "ServerName=lifedb;"
                "DATABASE=carna2;"
                "UID=dba;"
                "PWD=scw@ch;"
                "LINKS=TCPIP(HOST=38.242.217.245;PORT=2638);"
            )

            cursor=connection.cursor()

            query='''
                SELECT 
                    s.engine_capacity,
                    s.no_cylinders,
                    s.no_valves,
                    s.horse_power,
                    s.injection_type,
                    s.fuel_type,
                    s.gearbox_type,
                    s.maximum_speed,
                    s.acceleration,
                    s.lenght_width_hight,
                    s.power_steering,
                    s.air_conditioning
                FROM
                    DBA.vechile_make mk
                JOIN
                    DBA.vechile_model vm ON mk.make_code = vm.make_code
                JOIN
                    DBA.ws_Eqpt_Category cat ON vm.model_code = cat.vehicle_model
                JOIN 
                    DBA.car_category_specs s ON cat.category_id = s.category_id
                WHERE
                    mk.make_code = ? 
                    AND vm.model_code = ?
            '''

            cursor.execute(query,(car_make,car_model))
            results=cursor.fetchall()

            if results:
                for row in results:
                    message = (
                        f"Here are the features for the selected car:\n"
                        f"- Engine Capacity: {row.engine_capacity}\n"
                        f"- Cylinders: {row.no_cylinders}\n"
                        f"- Valves: {row.no_valves}\n"
                        f"- Horse Power: {row.horse_power}\n"
                        f"- Injection Type: {row.injection_type}\n"
                        f"- Fuel Type: {row.fuel_type}\n"
                        f"- Gearbox Type: {row.gearbox_type}\n"
                        f"- Max Speed: {row.maximum_speed}\n"
                        f"- Acceleration: {row.acceleration}\n"
                        f"- Dimensions: {row.lenght_width_hight}\n"
                        f"- Power Steering: {row.power_steering}\n"
                        f"- Air Conditioning: {row.air_conditioning}"
                    )
                    dispatcher.utter_message(text=message)
            else:
                dispatcher.utter_message(text=f"Sorry, I couldn't find any features for {car_make} {car_model}. Please make sure the make and model are correct.")

            connection.close()

        except pyodbc.Error as e:
            error_details = str(e).replace('\n', ' ')
            print(f"Database Error: {error_details}")
            dispatcher.utter_message(text=f"Sorry, I'm having trouble accessing the database right now. Error: {error_details}")
        return events
