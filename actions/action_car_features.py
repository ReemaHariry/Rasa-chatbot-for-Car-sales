from typing import Any, Text, Dict, List
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
from rasa_sdk.events import SlotSet, ActiveLoop
import pyodbc
import logging

logger = logging.getLogger(__name__)

class ActionCarFeatures(Action):
    def name(self) -> str:
        return "action_provide_car_features"

    def run(self, dispatcher: CollectingDispatcher, tracker: Tracker, domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        events = []

        # Get entities from current message
        entities = {e['entity']: e['value'] for e in tracker.latest_message.get('entities', [])}

        current_make=tracker.get_slot("car_make")
        current_model=tracker.get_slot("car_model")
        current_category=tracker.get_slot("car_category")

        new_make=entities.get("car_make")
        new_model=entities.get("car_model")
        new_category=entities.get("car_category")

        #User provides car make,model and category
        if new_make and new_model and new_category:
            events.append(SlotSet("car_make", new_make))
            events.append(SlotSet("car_model", new_model))
            events.append(SlotSet("car_category", new_category))
            car_make=new_make
            car_model=new_model
            car_category=new_category

        #User provides new car make
        elif new_make and not new_model and not new_category:
            events.append(SlotSet("car_make", new_make))
            events.append(SlotSet("car_model",None))
            events.append(SlotSet("car_category",None))
            car_make=new_make
            car_model=None
            car_category=None

        #User provides new car model (keep the existing make)
        elif new_model and not new_make and not new_category:
            events.append(SlotSet("car_model", new_model))
            events.append(SlotSet("car_make",car_make))
            events.append(SlotSet("car_category",None))
            car_model=new_model
            car_make=car_make
            car_category=None

        # didn't provide new car make,model or category (keep the existing values)
        else: 
            car_make=current_make
            car_model=current_model
            car_category=current_category

        if not car_make:
            events.append(ActiveLoop("features_form"))
            return events
        if not car_model:
            events.append(ActiveLoop("features_form"))
            return events
        if not car_category:    
            events.append(ActiveLoop("features_form"))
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
                    cat.CategoryType, 
                    mk.make_description_e,
                    vm.model_description_e 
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
            
            cursor.execute(query, (car_make, car_model, car_category))
            results = cursor.fetchall()

            if results:
            # Display all results found
                for i, row in enumerate(results, 1):
                    actual_make = row[12]  # make_description_e
                    actual_model = row[13]  # model_description_e
                    actual_category = row[11]  # CategoryType
                    
                    # Format features message inline
                    def features_of_car(value, unit="", default="Not specified"):
                        return f"{value}{unit}" if value not in [None, '', 'NULL', 0] else default
                    
                    message = (
                        f"Here are the features for the {actual_make} {actual_model} ({actual_category}):\n\n"
                        f"Engine Specifications:\n"
                        f"   • Engine Capacity: {features_of_car(row[0])}\n"
                        f"   • Cylinders: {features_of_car(row[1])}\n"
                        f"   • Valves: {features_of_car(row[2])}\n"
                        f"   • Horse Power: {features_of_car(row[3])}\n"
                        f"   • Fuel Type: {features_of_car(row[4])}\n\n"
                        f"Transmission:\n"
                        f"   • Gearbox Type: {features_of_car(row[5])}\n"
                        f"   • Forward Gears: {features_of_car(row[6])}\n\n"
                        f"Performance:\n"
                        f"   • Maximum Speed: {features_of_car(row[7])}\n"
                        f"   • Acceleration: {features_of_car(row[8])}\n\n"
                        f"Capacity:\n"
                        f"   • Passenger Capacity: {features_of_car(row[9])}\n"
                        f"   • Maximum Load: {features_of_car(row[10])}"
                    )
                    
                    dispatcher.utter_message(text=message)
            else:
                
                dispatcher.utter_message(text=f"Sorry, I couldn't find features for {car_make} {car_model} ({car_category}). Please check the information and try again.")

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