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
        
        # Get current car information
        car_make = tracker.get_slot("car_make")
        car_model = tracker.get_slot("car_model")
        
        # Check if user has provided contact info before
        user_name = tracker.get_slot("user_name")
        phone_number = tracker.get_slot("phone_number")
        email = tracker.get_slot("email")
        
        # Check if this is a new car inquiry (different from previous)
        previous_car_make = tracker.get_slot("previous_car_make")
        previous_car_model = tracker.get_slot("previous_car_model")
        
        # Store current car info for next comparison
        events.append(SlotSet("previous_car_make", car_make))
        events.append(SlotSet("previous_car_model", car_model))
        
        # First condition: New user (no contact info)
        if not user_name and not phone_number and not email:
            dispatcher.utter_message(response="utter_ask_contact_info")
            return events
        
        # Second condition: User has contact info but asking about different car
        elif (user_name or phone_number or email) and (car_make != previous_car_make or car_model != previous_car_model):
            # Set a flag to indicate we're in identity confirmation context
            events.append(SlotSet("awaiting_user_confirmation", True))
            dispatcher.utter_message(response="utter_ask_same_person")
            return events
        
        # Same car inquiry - just provide price info
        else:
            # Call the original price action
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
        
        # Get user's intent
        user_intent = tracker.latest_message.get('intent', {}).get('name', '')
        
        # Check if we're in identity confirmation context
        awaiting_confirmation = tracker.get_slot("awaiting_user_confirmation")
        
        if user_intent == 'confirm_identity_yes':
            # User confirms they are the same person
            # Update the database with new car info
            events.append(SlotSet("awaiting_user_confirmation", False))
            events.append(FollowupAction("action_update_user_car_info"))
        elif user_intent in ['confirm_identity_no', 'deny'] and awaiting_confirmation:
            # User is different person or doesn't want to confirm (in identity context)
            events.append(SlotSet("awaiting_user_confirmation", False))
            # Clear the previous user's information to collect new info
            events.append(SlotSet("user_name", None))
            events.append(SlotSet("phone_number", None))
            events.append(SlotSet("email", None))
            dispatcher.utter_message(response="utter_ask_contact_info")
        elif user_intent == 'deny' and not awaiting_confirmation:
            # User denies providing contact info (general context)
            dispatcher.utter_message(response="utter_no_problem")
        else:
            # Default fallback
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
            
            # Update existing record with new car info
            # Handle NULL values properly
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
                # If no record found, create new one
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
        
        # Reset the confirmation flag
        events = []
        events.append(SlotSet("awaiting_user_confirmation", False))
        return events
