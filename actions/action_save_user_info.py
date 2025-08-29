from typing import Any, Text, Dict, List
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
import pyodbc

class ActionSaveInfo(Action):

    def name(self) -> Text:
        return "action_save_user_info"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: Dict[Text, Any]
    ) -> List[Dict[Text, Any]]:

        
        user_name = tracker.get_slot("user_name")
        phone = tracker.get_slot("phone_number")
        email = tracker.get_slot("email")
        car_make = tracker.get_slot("car_make")
        car_model = tracker.get_slot("car_model")

        inquiry_type = "pricing"
        source = "chatbot"

        try:
            # Connect to your SQL Anywhere database
            conn = pyodbc.connect(
                "DRIVER={SQL Anywhere 17};"
                "ServerName=lifedb;"
                "DATABASE=carna2;"
                "UID=dba;"
                "PWD=scw@ch;"
                "LINKS=TCPIP(HOST=38.242.217.245;PORT=2638);"
            )
            cursor = conn.cursor()

            # Insert user info
            cursor.execute(
                """
                INSERT INTO user_info
                (name, phone, email, car_make, car_model, inquiry_type, source)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (user_name, phone, email, car_make, car_model, inquiry_type, source)
            )

            conn.commit()
            cursor.close()
            conn.close()

            dispatcher.utter_message(
                text=f"✅ Thanks {user_name}, we’ve saved your details. Our team will contact you soon"
            )

        except Exception as e:
            dispatcher.utter_message(
                text=f"⚠️ Sorry, something went wrong while saving your info. ({str(e)})"
            )

        return []
