from typing import Any, Text, Dict, List
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
from rasa_sdk.events import SlotSet, ActiveLoop, FollowupAction
import pyodbc

class ActionHandlePriceInquiry(Action):
    def name(self) -> Text:
        return "action_handle_price_inquiry"

    def run(self, 
            dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        events = []
        
        car_make = tracker.get_slot("car_make")
        car_model = tracker.get_slot("car_model")
        
        user_name = tracker.get_slot("user_name")
        phone_number = tracker.get_slot("phone_number")
        email = tracker.get_slot("email")
        
        previous_car_make = tracker.get_slot("previous_car_make")
        previous_car_model = tracker.get_slot("previous_car_model")
        
        events.append(SlotSet("previous_car_make", car_make))
        events.append(SlotSet("previous_car_model", car_model))
        
        if not user_name and not phone_number and not email:
            dispatcher.utter_message(response="utter_ask_contact_info")
            return events
        
        elif (user_name or phone_number or email) and (car_make != previous_car_make or car_model != previous_car_model):
            events.append(SlotSet("awaiting_user_confirmation", True))
            dispatcher.utter_message(response="utter_ask_same_person")
            return events
        
        else:
            events.append(FollowupAction("action_provide_car_price"))
            return events

class ActionHandleUserConfirmation(Action):
    def name(self) -> Text:
        return "action_handle_user_confirmation"

    def run(self, 
            dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        events = []
        
        user_intent = tracker.latest_message.get('intent', {}).get('name', '')
        
        awaiting_confirmation = tracker.get_slot("awaiting_user_confirmation")
        
        if user_intent == 'confirm_identity_yes':
            events.append(SlotSet("awaiting_user_confirmation", False))
            events.append(FollowupAction("action_update_user_car_info"))
        elif user_intent in ['confirm_identity_no', 'deny'] and awaiting_confirmation:
            events.append(SlotSet("awaiting_user_confirmation", False))
            events.append(SlotSet("user_name", None))
            events.append(SlotSet("phone_number", None))
            events.append(SlotSet("email", None))
            dispatcher.utter_message(response="utter_ask_contact_info")
        elif user_intent == 'deny' and not awaiting_confirmation:
            dispatcher.utter_message(response="utter_no_problem")
        else:
            dispatcher.utter_message(response="utter_ask_contact_info")
        
        return events

class ActionUpdateUserCarInfo(Action):
    def name(self) -> Text:
        return "action_update_user_car_info"

    def run(self, 
            dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        user_name = tracker.get_slot("user_name")
        phone = tracker.get_slot("phone_number")
        email = tracker.get_slot("email")
        car_make = tracker.get_slot("car_make")
        car_model = tracker.get_slot("car_model")
        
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
            
            where_conditions = []
            params = [car_make, car_model]
            
            if user_name:
                where_conditions.append("name = ?")
                params.append(user_name)
            if phone:
                where_conditions.append("phone = ?")
                params.append(phone)
            if email:
                where_conditions.append("email = ?")
                params.append(email)
            
            if where_conditions:
                where_clause = " OR ".join(where_conditions)
                cursor.execute(
                    f"""
                    UPDATE user_info 
                    SET car_make = ?, car_model = ?, updated_at = CURRENT TIMESTAMP
                    WHERE {where_clause}
                    """,
                    params
                )
            else:
                cursor.rowcount = 0
            
            if cursor.rowcount > 0:
                dispatcher.utter_message(
                    text=f"✅ Thanks {user_name}, we've updated your inquiry with the new car information. Our team will contact you soon."
                )
            else:
                cursor.execute(
                    """
                    INSERT INTO user_info
                    (name, phone, email, car_make, car_model, inquiry_type, source)
                    VALUES (?, ?, ?, ?, ?, 'pricing', 'chatbot')
                    """,
                    (user_name, phone, email, car_make, car_model)
                )
                dispatcher.utter_message(
                    text=f"✅ Thanks {user_name}, we've saved your new inquiry. Our team will contact you soon."
                )
            
            connection.commit()
            cursor.close()
            connection.close()
            
        except Exception as e:
            dispatcher.utter_message(
                text=f"⚠ Sorry, something went wrong while updating your info. ({str(e)})"
            )
        
        events = []
        events.append(SlotSet("awaiting_user_confirmation", False))
        return events
