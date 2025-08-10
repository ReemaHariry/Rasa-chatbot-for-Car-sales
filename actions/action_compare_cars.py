from typing import Any, Text, Dict, List
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
from rasa_sdk.events import SlotSet, ActiveLoop
import pyodbc

class ActionCompareCars(Action):
    def name(self) -> str:
        return "action_compare_cars"

    def run(self, dispatcher: CollectingDispatcher, tracker: Tracker, domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        events = []

        car_make = tracker.get_slot("car_make")
        car_model = tracker.get_slot("car_model")
        car_make2 = tracker.get_slot("car_make2")
        car_model2 = tracker.get_slot("car_model2")

        entities = {e['entity']: e['value'] for e in tracker.latest_message.get('entities', [])}


        car_make = (entities.get("car_make") or tracker.get_slot("car_make")).lower()
        car_model =( entities.get("car_model") or tracker.get_slot("car_model")).lower()
        car_make2 = (entities.get("car_make2") or tracker.get_slot("car_make2")).lower()
        car_model2 = (entities.get("car_model2") or tracker.get_slot("car_model2")).lower()
        

        if 'car_make' in entities and 'car_model' not in entities:
            car_model = None
            events.append(SlotSet("car_model", None))
            
        
        if 'car_model' in entities and 'car_make' not in entities:
            car_make = None
            events.append(SlotSet("car_make", None))
            

        if 'car_make2' in entities and 'car_model2' not in entities:
            car_model2 = None
            events.append(SlotSet("car_model2", None))
            
        
        if 'car_model2' in entities and 'car_make2' not in entities:
            car_make2 = None
            events.append(SlotSet("car_make2", None))

        if 'car_make' in entities:
            car_make = entities['car_make'].strip().lower()
            events.append(SlotSet("car_make", car_make))
        if 'car_model' in entities:
            car_model = entities['car_model'].strip().lower()
            events.append(SlotSet("car_model", car_model))
        if 'car_make2' in entities:
            car_make2 = entities['car_make2'].strip().lower()
            events.append(SlotSet("car_make2", car_make2))
        if 'car_model2' in entities:
            car_model2 = entities['car_model2'].strip().lower()
            events.append(SlotSet("car_model2", car_model2))


        if not car_make:
            events.append(ActiveLoop("compare_cars_form"))
            return events
        if not car_model:
            events.append(ActiveLoop("compare_cars_form"))
            return events
        if not car_make2:
            events.append(ActiveLoop("compare_cars_form"))
            return events
        if not car_model2:
            events.append(ActiveLoop("compare_cars_form"))
            return events
        
        try:
            connection = pyodbc.connect(
                "DRIVER={SQL Anywhere 17};"
                "ServerName=lifedb;"
                "DATABASE=carna2;"
                "UID=dba;"
                "PWD=scw@ch;"
                "LINKS=TCPIP(HOST=38.242.217.245;PORT=2638);"
            )

            cursor = connection.cursor()

            print(f"DEBUG: Comparing cars - Make1: {car_make}, Model1: {car_model}, Make2: {car_make2}, Model2: {car_model2}")
        
            query = '''
                SELECT 
                    mk.make_code AS make,
                    vm.model_code AS model,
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
                    s.air_conditioning,
                    p.selling_price
                FROM 
                    DBA.vechile_make mk
                JOIN
                    DBA.vechile_model vm ON mk.make_code = vm.make_code
                JOIN 
                    DBA.vehicle v ON vm.model_code = v.vehicle_model
                JOIN 
                    DBA.car_category_specs s ON v.category_id = s.category_id
                JOIN 
                    DBA.vehicle_pricing p ON vm.model_code = p.vehicle_model

                WHERE mk.make_code = ? AND vm.model_code = ?
            '''

            
            cursor.execute(query, (car_make, car_model))
            results1 = cursor.fetchall()
            
            
            cursor.execute(query, (car_make2, car_model2))
            results2 = cursor.fetchall()

            results = results1 + results2

            if not results:
                dispatcher.utter_message(text="Sorry, I couldn't find data for these cars.")
                return []

            messages = []
            for i, row in enumerate(results, 1):
                car_info = (
                    f"Car {i}: {row.make} {row.model}\n"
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
                    f"- Air Conditioning: {row.air_conditioning}\n"
                    f"- Price: {row.selling_price}"
                )
                messages.append(car_info)

            comparison_text = "\n\n".join(messages)
            dispatcher.utter_message(text=f"Here's a comparison of the two cars:\n\n{comparison_text}")

            connection.close()

        except pyodbc.Error as e:
            error_details = str(e).replace('\n', ' ')
            print(f"Database Error: {error_details}")
            dispatcher.utter_message(text=f"Sorry, I'm having trouble accessing the database right now. Error: {error_details}")

        return []
