from typing import Any, Text, Dict, List
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
import pyodbc

class ActionShowAvailableModels(Action):
    def name(self) -> Text:
        return "action_show_available_models"

    def run(self, 
            dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        car_make = tracker.get_slot("car_make")
        
        if not car_make:
            dispatcher.utter_message(response="utter_ask_car_make")
            return []
        
        valid_car_makes = [
            "Perodua", "Toyota", "Kia", "BMW", "Honda", "Hyundai", "Nissan", 
            "Jetour", "Opel", "Mercedes", "MG", "Chevrolet", "Audi", "Ford"
        ]
        
        car_make = car_make.strip().title()
        
        if car_make not in valid_car_makes:
            dispatcher.utter_message(
                text=f"Sorry, I couldn't find '{car_make}' in our database. Please check the spelling and try again."
            )
            return []
        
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
                SELECT DISTINCT
                    vm.model_description_e AS model,
                    cat.description_a AS category
                FROM 
                    DBA.vechile_make mk
                JOIN 
                    DBA.vechile_model vm ON mk.make_code = vm.make_code
                JOIN 
                    DBA.vehicle v ON vm.model_code = v.vehicle_model
                JOIN 
                    DBA.ws_Eqpt_Category cat ON v.category_id = cat.category_id
                WHERE 
                    mk.make_description_e = ?

            """
            
            cursor.execute(query, (car_make,))
            results = cursor.fetchall()
            
             
            if results:
                models = [f"- {row.model} (Category: {row.category})" for row in results]
                model_list = "\n".join(models)
                dispatcher.utter_message(
                    text=f"The available models for {car_make} are:\n{model_list}"
                )
            else:
                dispatcher.utter_message(text=f"No models found for {car_make}.")
            
            cursor.close()
            connection.close()
        
        except pyodbc.Error as e:
            error_msg = str(e).replace('\n', ' ')  
            dispatcher.utter_message(text=f"Database error: {error_msg}")
        
        return []