from typing import Any, Text, Dict, List
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
from rasa_sdk.events import SlotSet, ActiveLoop
import pyodbc

class ActionProvideCarPrice(Action):
    def name(self) -> str:
        return "action_provide_car_price"

    def run(self, dispatcher, tracker, domain):
        events = []
        
        latest_intent = tracker.latest_message.get('intent', {}).get('name')
        user_name = tracker.get_slot("user_name")
        
        # Handle user identity confirmation
        if latest_intent == "confirm_identity_yes":
            # User confirmed they are the same person
            dispatcher.utter_message(
                text=f"✅ Thanks {user_name}, we've saved your details. Our team will contact you soon"
            )
            return events
            
        elif latest_intent == "confirm_identity_no":
            # User is different, clear info and ask for new contact
            dispatcher.utter_message(
                text="Would you like to provide your contact information so that we may reach out to you with pricing details?"
            )
            events.extend([
                SlotSet("user_name", None),
                SlotSet("phone_number", None), 
                SlotSet("email", None)
            ])
            return events
        
        # Handle entity extraction and slot setting
        entities = {e['entity']: e['value'] for e in tracker.latest_message.get('entities', [])}
        
        current_car_make = tracker.get_slot('car_make')
        current_car_model = tracker.get_slot('car_model')
        
        new_car_make = entities.get('car_make')
        new_car_model = entities.get('car_model')
        
        if new_car_make and new_car_model:
            events.append(SlotSet("car_make", new_car_make))
            events.append(SlotSet("car_model", new_car_model))
            car_make = new_car_make
            car_model = new_car_model
        
        elif new_car_make and not new_car_model:
            events.append(SlotSet("car_make", new_car_make))
            events.append(SlotSet("car_model", None)) 
            car_make = new_car_make  
            car_model = None
            
        elif not new_car_make and new_car_model:
            events.append(SlotSet("car_model", new_car_model))
            car_make = current_car_make 
            car_model = new_car_model
            
        else:
            car_make = current_car_make
            car_model = current_car_model
        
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

            query = """
                SELECT 
                    p.selling_price AS price,
                    p.currency_id AS currency
                FROM 
                    DBA.vechile_make mk
                JOIN 
                    DBA.vechile_model vm ON mk.make_code = vm.make_code
                JOIN 
                    DBA.ws_Eqpt_Category cat ON vm.model_code = cat.vehicle_model
                JOIN
                    DBA.vehicle_pricing p ON cat.category_id = p.category_id
                WHERE 
                    LOWER(mk.make_description_e) = LOWER(?)
                    AND LOWER(vm.model_description_e) = LOWER(?)
            """
            cursor.execute(query, (car_make, car_model))
            result = cursor.fetchall()

            # Check if user info already exists
            if user_name:
                # User info exists, ask for confirmation
                dispatcher.utter_message(
                    text=f"Are you {user_name}?"
                )
            else:
                # No user info, ask if they want to provide contact details
                dispatcher.utter_message(
                    text="Would you like to provide your contact information so that we may reach out to you with pricing details?"
                )

            cursor.close()
            connection.close()

        except pyodbc.Error as e:
            error_details = str(e).replace('\n', ' ')
            print(f"Database Error: {error_details}")
            dispatcher.utter_message(
                text=f"Sorry, I'm having trouble accessing the database right now. Error: {error_details}"
            )

        return events