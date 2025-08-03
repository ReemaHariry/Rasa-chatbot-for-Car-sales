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
        
        car_make = car_make.strip().title()
        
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
                    vm.model_description_e AS model
                FROM 
                    DBA.vechile_make mk
                JOIN 
                    DBA.vechile_model vm ON mk.make_code = vm.make_code
                WHERE 
                    mk.make_description_e = ?
            """
            
            cursor.execute(query, (car_make,))
            results = cursor.fetchall()
            
            if results:
                models = [f"- {row[0]}" for row in results]
                model_list = "\n".join(models[:])
                dispatcher.utter_message(text=f"The available models for {car_make} are:\n{model_list}")
            else:
                dispatcher.utter_message(text=f"No models found for {car_make}.")
            
            cursor.close()
            connection.close()
        
        except pyodbc.Error as e:
            error_msg = str(e).replace('\n', ' ')  
            print(f"Database error: {error_msg}")
            dispatcher.utter_message(text="Sorry, I'm having trouble accessing the database right now.")
        
        return []
