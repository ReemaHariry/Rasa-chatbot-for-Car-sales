# Rasa-Car-sales-Chatbot

A simple AI chatbot built using Rasa for handling car sales conversations — including greeting users, showing available car models, answering FAQs, checking prices, providing car features/specs, and scheduling test drives.

---

## 📁 Project Structure

This project was created using `rasa init`. The key folders/files include:

- `data/nlu.yml` – Intent examples for training the NLU, including robust examples for car makes, models, years, and slot-filling
- `data/rules.yml` and `data/stories.yml` – Define the dialogue flows, including slot-filling for car features
- `domain.yml` – Contains intents, responses, entities, slots, and actions (with correct slot/entity names: `car_make`, `car_model`, `year`)
- `actions/` – Folder for custom Python actions (each action in its own file)
- `models/` – Stores trained models
- `config.yml` – ML pipeline and policy configuration

---
## 🚀 Commands Cheat Sheet

| Command               | Purpose                                       |
|----------------------|-----------------------------------------------|
| `rasa init`          | Creates the project and trains initial model   |
| `rasa train`         | Retrains the model after changes               |
| `rasa shell`         | Talk to the bot in the terminal                |
| `rasa shell nlu`     | Test NLU understanding of intents/entities     |
| `rasa run actions --debug`| To start the action server                |


## 🛠️ Setup Instructions (Using Anaconda)

> ⚠️ Rasa works best with Python 3.7–3.10. Higher versions like Python 3.12 may not be supported.

### ✅ 1. Open Anaconda Prompt

Create a virtual environment with Python 3.8:

```bash
conda create -n rasa_bot python=3.8
```
### ✅ 2. Activate the environment
```bash
conda activate rasa_bot
```
### ✅ 3. Install Rasa
```bash
pip install rasa
```
### ✅ 4. Initialize the Rasa project
```bash
rasa init
```
This will:
- Generate the folder structure
- Create training data and responses
- Train an initial model
- Launch an optional interactive test

---
### ✅ 5. Open the project in VS Code

After initializing:
- Open **VS Code**
- Go to `File > Open Folder` and select the chatbot project folder
- Open the **Command Palette** (`Ctrl + Shift + P`)
- Select: `Python: Select Interpreter`
- Choose the interpreter from `rasa_bot` environment (e.g., `conda-env:rasa_bot`)

---
### ✅ 6. Train the bot

Use this command anytime you modify intents, entities, slots, or stories:
```bash
rasa train
```
### ✅ 7. To have a conversation with the bot in cmd
```bash
rasa shell
```
to exit the conversation `CTRL+C`

---

## 🔄 Project Updates Summary

### 📄 nlu.yml

#### Intents Added:
  - greet
  - goodbye
  - affirm
  - deny
  - mood_great
  - mood_unhappy
  - bot_challenge
  - ask_price
  - inquire_model
  - schedule_test_drive
  - ask_features
  - ask_dealership
  - ask_warranty
  - ask_maintenance
  - ask_availability



### 📄 domain.yml – Bot Configuration
- **Entities:**
  - `car_make`
  - `car_model`
  - `year`
- **Slots:**
  - `car_make`
  - `car_model`
  - `year`
- **Responses:**
  - Added `utter_ask_car_make`, `utter_ask_car_model`, `utter_ask_year` for slot-filling.
- **Actions:**
  - `action_show_available_models` 
  - `action_schedule_test_drive`
  - `action_provide_car_features` 


### 📄 stories.yml
- Added stories for all slot-filling scenarios:
  - User provides all info (make, model, year)
  - User provides only some info (bot asks for missing info)
  - User provides info in follow-up turns


---

## Requirements

- Python 3.8
- Rasa (latest version compatible)
- Anaconda
- Visual Studio Code (recommended for editing or any IDE)

---
### 📄 actions/
- Each custom action is in its own file for clarity and maintainability.
- **`action_show_available_models.py`**: Fetches and displays available car models for a given make using the NHTSA vehicle API.
- **`action_provide_car_price.py`**: Looks up and provides the price of a car based on make and model from a CSV file (`car_prices_rasabot.csv`).
- **`action_schedule_test_drive.py`**: Schedules a test drive for a specific car model and requested time, checking availability dynamically from a CSV file (`car_test_drive_availability.csv`).
- **`action_provide_car_features.py`**: Reads from a CSV (`uae_used_cars_10k.csv`) and provides features/specs (mileage, body type, cylinders, transmission, fuel type, color, description) for a given make, model, and year.