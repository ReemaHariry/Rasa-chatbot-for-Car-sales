from typing import Any, Text, Dict, List
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
from rasa_sdk.events import SlotSet, ActiveLoop
import pyodbc
import logging

logger = logging.getLogger(__name__)

class ActionCompareCars(Action):
    def name(self) -> str:
        return "action_compare_cars"

    def run(self, dispatcher: CollectingDispatcher, tracker: Tracker, domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        events = []

        # Get entities from current message
        entities = {e['entity']: e['value'] for e in tracker.latest_message.get('entities', [])}

        current_make = tracker.get_slot("car_make")
        current_model = tracker.get_slot("car_model")
        current_category = tracker.get_slot("car_category")

        current_make2 = tracker.get_slot("car_make2")
        current_model2 = tracker.get_slot("car_model2")
        current_category2 = tracker.get_slot("car_category2")

        new_make = entities.get("car_make")
        new_model = entities.get("car_model")
        new_category = entities.get("car_category")

        new_make2 = entities.get("car_make2")
        new_model2 = entities.get("car_model2")
        new_category2 = entities.get("car_category2")

        logger.info(f"Entities found: {entities}")
        logger.info(f"Current slots - Make: {current_make}, Model: {current_model}, Category: {current_category}")
        logger.info(f"Current slots - Make2: {current_make2}, Model2: {current_model2}, Category2: {current_category2}")

        # FIRST CAR
        if new_make and new_model and new_category:
            events.append(SlotSet("car_make", new_make))
            events.append(SlotSet("car_model", new_model))
            events.append(SlotSet("car_category", new_category))
            car_make = new_make
            car_model = new_model
            car_category = new_category

        elif new_make and not new_model and not new_category:
            events.append(SlotSet("car_make", new_make))
            events.append(SlotSet("car_model", None))
            events.append(SlotSet("car_category", None))
            car_make = new_make
            car_model = None
            car_category = None

        elif new_model and not new_make and not new_category:
            events.append(SlotSet("car_model", new_model))
            events.append(SlotSet("car_category", None))
            car_make = current_make
            car_model = new_model
            car_category = None

        else:
            car_make, car_model, car_category = current_make, current_model, current_category

        # SECOND CAR
        if new_make2 and new_model2 and new_category2:
            events.append(SlotSet("car_make2", new_make2))
            events.append(SlotSet("car_model2", new_model2))
            events.append(SlotSet("car_category2", new_category2))
            car_make2 = new_make2
            car_model2 = new_model2
            car_category2 = new_category2

        elif new_make2 and not new_model2 and not new_category2:
            events.append(SlotSet("car_make2", new_make2))
            events.append(SlotSet("car_model2", None))
            events.append(SlotSet("car_category2", None))
            car_make2 = new_make2
            car_model2 = None
            car_category2 = None

        elif new_model2 and not new_make2 and not new_category2:
            events.append(SlotSet("car_model2", new_model2))
            events.append(SlotSet("car_category2", None))
            car_make2, car_model2, car_category2 = current_make2, new_model2, None

        else:
            car_make2, car_model2, car_category2 = current_make2, current_model2, current_category2

        # Missing slot checks
        if not car_make or not car_model or not car_category:
            events.append(ActiveLoop("compare_cars_form"))
            return events
        if not car_make2 or not car_model2 or not car_category2:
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
                    s.engine_capacity,
                    s.no_cylinders,
                    s.no_valves,
                    s.horse_power,
                    s.fuel_type,
                    s.gearbox_type,
                    s.no_forward_gear,
                    s.maximum_speed,
                    s.acceleration,
                    s.passenger_no,
                    s.max_load,
                FROM 
                    DBA.vechile_make mk
                JOIN 
                    DBA.vechile_model vm ON mk.make_code = vm.make_code
                JOIN 
                    DBA.vehicle v ON vm.model_code = v.vehicle_model
                JOIN
                    DBA.ws_Eqpt_Category cat ON v.category_id = cat.category_id
                JOIN
                    DBA.car_category_specs s ON cat.category_id = s.category_id
                WHERE 
                    LOWER(mk.make_description_e) LIKE LOWER(?)
                    AND LOWER(vm.model_description_e) LIKE LOWER(?)
                    AND LOWER(cat.CategoryType) LIKE LOWER(?)
            '''

            cursor.execute(query, (car_make, car_model,car_category))
            results1 = cursor.fetchall()

            cursor.execute(query, (car_make2, car_model2,car_category2))
            results2 = cursor.fetchall()

            results = results1 + results2

            if not results:
                dispatcher.utter_message(text="Sorry, I couldn't find data for these cars.")
                return []

            def features_of_car(value, unit="", default="Not specified"):
                return f"{value}{unit}" if value not in [None, '', 'NULL', 0] else default

            messages = []
            for i, row in enumerate(results, 1):
                car_info = (
                    f"Car {i}: {row.make} {row.model}\n"
                    f"- Engine Capacity: {features_of_car(row.engine_capacity)}\n"
                    f"- Cylinders: {features_of_car(row.no_cylinders)}\n"
                    f"- Valves: {features_of_car(row.no_valves)}\n"
                    f"- Horse Power: {features_of_car(row.horse_power)}\n"
                    f"- Injection Type: {features_of_car(row.injection_type)}\n"
                    f"- Fuel Type: {features_of_car(row.fuel_type)}\n"
                    f"- Gearbox Type: {features_of_car(row.gearbox_type)}\n"
                    f"- Max Speed: {features_of_car(row.maximum_speed)}\n"
                    f"- Acceleration: {features_of_car(row.acceleration)}\n"
                    f"- Dimensions: {features_of_car(row.lenght_width_hight)}\n"
                    f"- Power Steering: {features_of_car(row.power_steering)}\n"
                    f"- Air Conditioning: {features_of_car(row.air_conditioning)}\n"
                    f"- Price: {features_of_car(row.selling_price, ' RM')}"
                )
                messages.append(car_info)

            comparison_text = "\n\n".join(messages)
            dispatcher.utter_message(text=f"Here's a comparison of the two cars:\n\n{comparison_text}")

            connection.close()

        except pyodbc.Error as e:
            error_details = str(e).replace('\n', ' ')
            logger.error(f"Database Error: {error_details}")
            dispatcher.utter_message(
                text="Sorry, I'm having trouble accessing the vehicle information right now. Please try again later."
            )
        except Exception as e:
            logger.error(f"Unexpected error: {str(e)}")
            dispatcher.utter_message(
                text="Sorry, something went wrong while retrieving the vehicle features. Please try again."
            )


        return events
