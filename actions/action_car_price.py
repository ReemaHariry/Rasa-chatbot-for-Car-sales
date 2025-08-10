from typing import Any, Text, Dict, List
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
from rasa_sdk.events import SlotSet, ActiveLoop
import pyodbc


class ActionProvideCarPrice(Action):
    def name(self) -> str:
        return "action_provide_car_price"
    
    def run(self, 
            dispatcher: CollectingDispatcher, 
            tracker: Tracker, 
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        events = []
        
        entities = {e['entity']: e['value'] for e in tracker.latest_message.get('entities', [])}

        car_make = entities.get('car_make') or tracker.get_slot('car_make')
        car_model = entities.get('car_model') or tracker.get_slot('car_model')
        car_category = entities.get('car_category') or tracker.get_slot('car_category')

        if 'car_make' in entities:
            events.append(SlotSet("car_make", car_make))
        if 'car_model' in entities:
            events.append(SlotSet("car_model", car_model))
        if 'car_category' in entities:
            events.append(SlotSet("car_category", car_category))


        if 'car_make' in entities and 'car_model' not in entities and 'car_category' not in entities:
            car_model=None
            car_category=None
            events.append(SlotSet("car_model", None))
            events.append(SlotSet("car_category", None))

        elif 'car_model' in entities and 'car_make' not in entities and 'car_category' not in entities:
            car_make=None
            car_category=None
            events.append(SlotSet("car_make", None))
            events.append(SlotSet("car_category", None))

        if not car_make:
            events.append(ActiveLoop("price_form"))
            return events
        if not car_model:
            events.append(ActiveLoop("price_form"))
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
            if car_category:
                query = """
                    SELECT 
                        p.selling_price AS price,
                        p.currency_id AS currency
                    FROM 
                        DBA.vechile_make mk
                    JOIN 
                        DBA.vechile_model vm ON mk.make_code = vm.make_code
                    JOIN 
                        DBA.vehicle v ON vm.model_code = v.vehicle_model
                    JOIN
                        DBA.vehicle_pricing p ON v.category_id = p.category_id
                    JOIN
                        DBA.ws_Eqpt_Category cat ON v.category_id = cat.category_id
                    WHERE 
                        LOWER(mk.make_description_e) = LOWER(?)
                        AND LOWER(vm.model_description_e) = LOWER(?)
                        AND LOWER(cat.CategoryType) = LOWER(?)
                """

                cursor.execute(query, (car_make, car_model , car_category))

            else:
                query = """
                    SELECT 
                        p.selling_price AS price,
                        p.currency_id AS currency
                    FROM 
                        DBA.vechile_make mk
                    JOIN 
                        DBA.vechile_model vm ON mk.make_code = vm.make_code
                    JOIN 
                        DBA.vehicle v ON vm.model_code = v.vehicle_model
                    JOIN
                        DBA.vehicle_pricing p ON v.category_id = p.category_id
                    WHERE 
                        LOWER(mk.make_description_e) = LOWER(?)
                        AND LOWER(vm.model_description_e) = LOWER(?)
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
                    text=f"Sorry, I couldn't find pricing information for {car_make} {car_model} {car_category  }."
                )

            cursor.close()
            connection.close()

        except pyodbc.Error as e:
            error_details = str(e).replace('\n', ' ')
            print(f"Database Error: {error_details}")
            dispatcher.utter_message(text=f"Sorry, I'm having trouble accessing the database right now. Error: {error_details}")

        return events
