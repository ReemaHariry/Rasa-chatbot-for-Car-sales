from typing import Any, Text, Dict, List
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
from rasa_sdk.events import SlotSet, FollowupAction
import pyodbc


class ActionStartCarComparison(Action):
    
    def name(self) -> Text:
        return "action_start_car_comparison"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        return [
            SlotSet("car_make", None),
            SlotSet("car_model", None), 
            SlotSet("car_category", None),
            SlotSet("car_make2", None),
            SlotSet("car_model2", None),
            SlotSet("car_category2", None),
            SlotSet("comparison_step", "car1"),
            FollowupAction("car1_form")
        ]


class ActionSubmitCar1Form(Action):
    
    def name(self) -> Text:
        return "action_submit_car1_form"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        car_make = tracker.get_slot("car_make")
        car_model = tracker.get_slot("car_model")
        car_category = tracker.get_slot("car_category")
        
        print(f"DEBUG: Car 1 submitted - Make: {car_make}, Model: {car_model}, Category: {car_category}")
        
        dispatcher.utter_message(text=f"Great! I have the first car: {car_make} {car_model} ({car_category}). Now let's get the second car details.")
        
        return [
            SlotSet("comparison_step", "car2"),
            SlotSet("car_make2", None),
            SlotSet("car_model2", None),
            SlotSet("car_category2", None),
            FollowupAction("car2_form")
        ]


class ActionSubmitCar2Form(Action):
    
    def name(self) -> Text:
        return "action_submit_car2_form"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        car_make2 = tracker.get_slot("car_make2")
        car_model2 = tracker.get_slot("car_model2")
        car_category2 = tracker.get_slot("car_category2")
        
        car_make1 = tracker.get_slot("car_make")
        car_model1 = tracker.get_slot("car_model")
        car_category1 = tracker.get_slot("car_category")
        
        print(f"DEBUG: Car 1 slots - Make: {car_make1}, Model: {car_model1}, Category: {car_category1}")
        print(f"DEBUG: Car 2 submitted - Make: {car_make2}, Model: {car_model2}, Category: {car_category2}")
        
        dispatcher.utter_message(text=f"Perfect! Second car: {car_make2} {car_model2} ({car_category2}). Let me compare these cars for you.")
        
        return [
            SlotSet("comparison_step", "compare"),
            FollowupAction("action_compare_cars")
        ]


class ActionCompareCars(Action):
    
    def name(self) -> Text:
        return "action_compare_cars"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        car_make = tracker.get_slot("car_make")
        car_model = tracker.get_slot("car_model")
        car_category = tracker.get_slot("car_category")
        car_make2 = tracker.get_slot("car_make2")
        car_model2 = tracker.get_slot("car_model2")
        car_category2 = tracker.get_slot("car_category2")
        
        print(f"DEBUG: SLOTS - Car 1: {car_make} {car_model} {car_category}")
        print(f"DEBUG: SLOTS - Car 2: {car_make2} {car_model2} {car_category2}")
        
        connection = None
        try:
            connection = pyodbc.connect(
                "DRIVER={SQL Anywhere 17};"
                "ServerName=lifedb;"
                "DATABASE=carna2;"
                "UID=dba;"
                "PWD=scw@ch;"
                "LINKS=TCPIP(HOST=38.242.217.245;PORT=2638);"
            )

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
                    mk.make_description_e AS make,
                    vm.model_description_e AS model
                FROM 
                    DBA.vechile_make mk
                JOIN 
                    DBA.vechile_model vm ON mk.make_code = vm.make_code
                JOIN
                    DBA.ws_Eqpt_Category cat ON vm.model_code = cat.vehicle_model
                JOIN
                    DBA.car_category_specs s ON cat.category_id = s.category_id
                WHERE 
                    LOWER(mk.make_description_e) LIKE LOWER(?)
                    AND LOWER(vm.model_description_e) LIKE LOWER(?)
                    AND LOWER(cat.CategoryType) LIKE LOWER(?)
            '''

            cursor1 = connection.cursor()
            cursor2 = connection.cursor()

            print(f"DEBUG: Searching Car 1 with: {car_make}, {car_model}, {car_category}")
            cursor1.execute(query, (f"%{car_make}%", f"%{car_model}%", f"%{car_category}%"))
            car1_data = cursor1.fetchone()
            
            print(f"DEBUG: Searching Car 2 with: {car_make2}, {car_model2}, {car_category2}")
            cursor2.execute(query, (f"%{car_make2}%", f"%{car_model2}%", f"%{car_category2}%"))
            car2_data = cursor2.fetchone()
            
            if car1_data:
                print(f"DEBUG: Car 1 found: {car1_data[12]} {car1_data[13]} ({car1_data[11]})")
            else:
                print("DEBUG: Car 1 NOT found")
                
            if car2_data:
                print(f"DEBUG: Car 2 found: {car2_data[12]} {car2_data[13]} ({car2_data[11]})")
            else:
                print("DEBUG: Car 2 NOT found")
            
            if not car1_data:
                dispatcher.utter_message(text=f"Sorry, I couldn't find {car_make} {car_model} {car_category} in our database.")
                return [SlotSet("comparison_step", None)]
                
            if not car2_data:
                dispatcher.utter_message(text=f"Sorry, I couldn't find {car_make2} {car_model2} {car_category2} in our database.")
                return [SlotSet("comparison_step", None)]

            table_message = f"""
🚗 **CAR COMPARISON TABLE**

| Specification | {car1_data[12]} {car1_data[13]} | {car2_data[12]} {car2_data[13]} |
|---------------|---------------------|---------------------|
| **Category** | {car1_data[11]} | {car2_data[11]} |
| **Engine Capacity** | {car1_data[0]}L | {car2_data[0]}L |
| **Cylinders** | {car1_data[1]} | {car2_data[1]} |
| **Valves** | {car1_data[2]} | {car2_data[2]} |
| **Horse Power** | {car1_data[3]} HP | {car2_data[3]} HP |
| **Fuel Type** | {car1_data[4]} | {car2_data[4]} |
| **Transmission** | {car1_data[5]} | {car2_data[5]} |
| **Forward Gears** | {car1_data[6]} | {car2_data[6]} |
| **Max Speed** | {car1_data[7]} km/h | {car2_data[7]} km/h |
| **Acceleration (0-100)** | {car1_data[8]}s | {car2_data[8]}s |
| **Passengers** | {car1_data[9]} | {car2_data[9]} |
| **Max Load** | {car1_data[10]}kg | {car2_data[10]}kg |

**Summary:**
• Better Performance: {self._compare_performance(car1_data, car2_data)}
• Better Efficiency: {self._compare_efficiency(car1_data, car2_data)}
            """
            
            dispatcher.utter_message(text=table_message.strip())
            
            cursor1.close()
            cursor2.close()
            
        except Exception as e:
            print(f"Database error: {e}")
            dispatcher.utter_message(text="Sorry, I'm having trouble accessing the car database right now. Please try again later.")
            
        finally:
            if connection:
                connection.close()
        
        return [SlotSet("comparison_step", None)]

    def _compare_performance(self, car1_data, car2_data):
        car1_hp = float(car1_data[3] or 0)
        car2_hp = float(car2_data[3] or 0)
        car1_speed = float(car1_data[7] or 0)
        car2_speed = float(car2_data[7] or 0)
        
        if car1_hp > car2_hp and car1_speed > car2_speed:
            return f"{car1_data[12]} {car1_data[13]}"
        elif car2_hp > car1_hp and car2_speed > car1_speed:
            return f"{car2_data[12]} {car2_data[13]}"
        else:
            return "Similar performance"

    def _compare_efficiency(self, car1_data, car2_data):
        car1_engine = float(car1_data[0] or 0)
        car2_engine = float(car2_data[0] or 0)
        
        if car1_engine < car2_engine:
            return f"{car1_data[12]} {car1_data[13]} (smaller engine)"
        elif car2_engine < car1_engine:
            return f"{car2_data[12]} {car2_data[13]} (smaller engine)"
        else:
            return "Similar efficiency"
