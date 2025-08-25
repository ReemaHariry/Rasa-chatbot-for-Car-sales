# Car Sales Chatbot

## 1. Introduction

### Purpose
This chatbot is designed to assist users with car sales inquiries, including:

- Greeting users  
- Showing available car models  
- Providing car prices and features  
- Scheduling test drives  
- Answering dealership-related questions 
- Providing comparison of different car models

---

## 2. Features

- Users can interact in natural language to find cars by make, model, and category—just like talking to a human sales agent.
- Instantly provides the price of a specific car (make, model , category).
- Collects user details (name, phone, preferred date) and books a test drive for any car in the inventory.
- Gives detailed specifications and features for any car, such as mileage, body type, transmission, fuel type, color, and more.
- Remembers user-provided information and asks only for missing details, making conversations smooth and efficient.

---

## 3. Intents

| Intent               | Description                                           |
|----------------------|-------------------------------------------------------|
| `greet`              | User says hello or greets the bot                     |
| `ask_price`          | User asks for the price of a car                      |
| `available_models`   | User asks about models available for a specific brand |
| `schedule_test_drive`| User wants to book a test drive                       |
| `ask_features`       | User asks about car specifications/features           |
| `ask_dealership`     | User wants details about dealership location/timing   |
| `inform`             | User provides information (make/model/year or personal info) |
| `car_comparison`     | User wants to compare different car models            |

---

## 4. Actions

| Action                      | Function                                             |
|-----------------------------|------------------------------------------------------|
| `utter_greet`               | Sends a welcome message                              |
| `action_show_available_models` | Lists models available for a given make           |
| `action_car_price`          | Fetches and returns car price info                  |
| `action_schedule_test_drive`| Schedules test drive using user info                |
| `action_car_features`       | Gives detailed car features/specs                   |
| `action_compare_cars`       | Compares features of different car models            |



---

## 5. Entities

- `car_make` – Brand name (e.g., Toyota, Honda)  
- `car_model` – Specific model (e.g., Yaris, Accord)  
- `category` - Car category (e.g., sedan, SUV)
- `user_name` – Customer’s name  
- `phone_number` – Customer’s contact number  
- `test_drive_date` – Preferred test drive appointment date  

---

## 6. Forms

Three forms are used in the chatbot to collect necessary information from users and complete their requests efficiently.

### `test_drive_form`  
Used to schedule a test drive  
**Slots:** `car_make`, `car_model`, `user_name`, `phone_number`

### `price_form`  
Used to provide the price of a specific car  
**Slots:** `car_make`, `car_model`

### `features_form`  
Used to give detailed specifications of a car  
**Slots:** `car_make`, `car_model`, `year`

### `compare_cars_form`
Used to compare features of different car models
**Slots:** `car_make`, `car_model`, `category`, `car_make2`, `car_model2`, `category2`

---

## 7. User Interaction Examples

### Greeting
**User:** Hi!  
**Bot:** Hello! Welcome to our car dealership. I'm here to help you find the perfect car. What can I assist you with today?

### Ask for Car Price
**User:** What is the price of Toyota Camry 2020?  
**Bot:** The price of the Toyota Camry 2020 is $130,000.

### Schedule Test Drive
**User:** I want to schedule a test drive for Toyota Yaris 2020. My name is Reema, phone is 01123456789.  
**Bot:** Thank you Reema! Your test drive has been scheduled. We’ll contact you at 01123456789.

### Available Models
**User:** What models does Toyota have?  
**Bot:** The available models for Toyota are:  
- Scion xA  
- Scion tC  
- Corolla  
- Prius  
- Scion xB  
- Land Cruiser  

### Ask for Features
**User:** What are the features of Honda Accord 2019?  
**Bot:** It includes: automatic transmission, 30 MPG mileage, 5-seater, etc.

### Compare Cars
**User:**  Compare Honda Accord 2019 and Toyota Camry 2020. What are the differences
**Bot:** Honda Accord 2019 and Toyota Camry 2020 have the following differences:
- Honda Accord 2019 has a 2.4L engine while Toyota Camry 202,etc.

---

## 8. Getting Started

1. **Install Rasa**  
   Make sure Python 3.8 and pip are installed  
`Run:  pip install rasa `

2. **Create a new project**
 `Run: rasa init`

3. **Train the model**
`Run: rasa train`

4. **Start the action server**
`Run: rasa run actions`

5. **Start the model server**
`Run: rasa run shell`

6. **Run the interface using socketio**
`rasa run --enable-api --cors "*" --debug --connector socketio --port 5005`