from flask import Flask, render_template, request, redirect, url_for, jsonify, flash
import json
import os
import datetime
import requests
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'pet_care_secret_key'

# Data storage paths
DATA_DIR = 'data'
os.makedirs(DATA_DIR, exist_ok=True)
HEALTH_RECORDS_FILE = os.path.join(DATA_DIR, 'health_records.json')
REMINDERS_FILE = os.path.join(DATA_DIR, 'reminders.json')
ACTIVITIES_FILE = os.path.join(DATA_DIR, 'activities.json')
EXERCISE_GOAL_FILE = os.path.join(DATA_DIR, 'exercise_goal.json')
PET_INFO_FILE = os.path.join(DATA_DIR, 'pet_info.json')

# Initialize data files if they don't exist
def initialize_data_files():
    if not os.path.exists(HEALTH_RECORDS_FILE):
        with open(HEALTH_RECORDS_FILE, 'w') as f:
            json.dump([], f)
    
    if not os.path.exists(REMINDERS_FILE):
        with open(REMINDERS_FILE, 'w') as f:
            json.dump([], f)
    
    if not os.path.exists(ACTIVITIES_FILE):
        with open(ACTIVITIES_FILE, 'w') as f:
            json.dump([], f)
    
    if not os.path.exists(EXERCISE_GOAL_FILE):
        with open(EXERCISE_GOAL_FILE, 'w') as f:
            json.dump({"goal_minutes": 30}, f)
    
    if not os.path.exists(PET_INFO_FILE):
        with open(PET_INFO_FILE, 'w') as f:
            json.dump({"name": "Cookie", "owner": "Yuvaan"}, f)

initialize_data_files()

# Helper functions for data operations
def load_data(file_path):
    try:
        with open(file_path, 'r') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

def save_data(file_path, data):
    with open(file_path, 'w') as f:
        json.dump(data, f, indent=4)

def get_weather_data():
    # Replace with your actual API key and location
    try:
        api_key = "YOUR_API_KEY"  # Replace with your OpenWeatherMap API key
        city = "New York"  # Default city, can be made dynamic
        url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"
        
        # For demo purposes, return mock data if API key is not set
        if api_key == "YOUR_API_KEY":
            return {
                "main": {"temp": 22},
                "weather": [{"main": "Clear", "description": "clear sky"}]
            }
            
        response = requests.get(url)
        return response.json()
    except Exception as e:
        print(f"Weather API error: {e}")
        return {"main": {"temp": 20}, "weather": [{"main": "Unknown", "description": "weather data unavailable"}]}

# Routes
@app.route('/')
def index():
    pet_info = load_data(PET_INFO_FILE)
    reminders = load_data(REMINDERS_FILE)
    activities = load_data(ACTIVITIES_FILE)
    
    # Categorize reminders by status
    categorized_reminders = {
        "done": [],
        "pending": [],
        "not_started": []
    }
    
    for reminder in reminders:
        status = reminder.get("status", "").lower()
        if status in categorized_reminders:
            categorized_reminders[status].append(reminder)
    
    # Get weather data
    weather = get_weather_data()
    
    return render_template('index.html', 
                           pet_info=pet_info,
                           categorized_reminders=categorized_reminders,
                           activities=activities,
                           weather=weather)

# Calendar routes
@app.route('/calendar')
def calendar():
    reminders = load_data(REMINDERS_FILE)
    return render_template('calendar.html', reminders=reminders)

@app.route('/calendar/add', methods=['POST'])
def add_reminder():
    if request.method == 'POST':
        new_reminder = {
            "id": str(datetime.now().timestamp()),
            "title": request.form.get('title'),
            "status": request.form.get('status', 'not_started'),
            "time": request.form.get('time'),
            "date": request.form.get('date'),
            "recurring": request.form.get('recurring', 'none'),
            "description": request.form.get('description', '')
        }
        
        reminders = load_data(REMINDERS_FILE)
        reminders.append(new_reminder)
        save_data(REMINDERS_FILE, reminders)
        flash("New reminder saved!")
        
        return redirect(url_for('calendar'))

@app.route('/calendar/edit/<reminder_id>', methods=['GET', 'POST'])
def edit_reminder(reminder_id):
    reminders = load_data(REMINDERS_FILE)
    
    if request.method == 'POST':
        for i, reminder in enumerate(reminders):
            if reminder.get('id') == reminder_id:
                reminders[i] = {
                    "id": reminder_id,
                    "title": request.form.get('title'),
                    "status": request.form.get('status'),
                    "time": request.form.get('time'),
                    "date": request.form.get('date'),
                    "recurring": request.form.get('recurring'),
                    "description": request.form.get('description')
                }
                save_data(REMINDERS_FILE, reminders)
                flash("Reminder updated!")
                break
        return redirect(url_for('calendar'))
    
    # GET request - find the reminder to edit
    for reminder in reminders:
        if reminder.get('id') == reminder_id:
            return render_template('edit_reminder.html', reminder=reminder)
    
    flash("Reminder not found!")
    return redirect(url_for('calendar'))

@app.route('/calendar/delete/<reminder_id>')
def delete_reminder(reminder_id):
    reminders = load_data(REMINDERS_FILE)
    reminders = [r for r in reminders if r.get('id') != reminder_id]
    save_data(REMINDERS_FILE, reminders)
    flash("Reminder deleted!")
    return redirect(url_for('calendar'))

# Health record routes
@app.route('/health')
def health_records():
    records = load_data(HEALTH_RECORDS_FILE)
    return render_template('health.html', records=records)

@app.route('/health/new', methods=['GET', 'POST'])
def new_health_record():
    if request.method == 'POST':
        new_record = {
            "id": str(datetime.now().timestamp()),
            "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "name": request.form.get('name'),
            "breed": request.form.get('breed'),
            "weight": request.form.get('weight'),
            "age": request.form.get('age'),
            "medical_notes": request.form.get('medical_notes')
        }
        
        records = load_data(HEALTH_RECORDS_FILE)
        records.append(new_record)
        save_data(HEALTH_RECORDS_FILE, records)
        flash("New health record saved!")
        
        return redirect(url_for('health_records'))
    
    return render_template('new_health_record.html')

@app.route('/health/view/<record_id>')
def view_health_record(record_id):
    records = load_data(HEALTH_RECORDS_FILE)
    for record in records:
        if record.get('id') == record_id:
            return render_template('view_health_record.html', record=record)
    
    flash("Record not found!")
    return redirect(url_for('health_records'))

@app.route('/health/edit/<record_id>', methods=['GET', 'POST'])
def edit_health_record(record_id):
    records = load_data(HEALTH_RECORDS_FILE)
    
    if request.method == 'POST':
        for i, record in enumerate(records):
            if record.get('id') == record_id:
                records[i] = {
                    "id": record_id,
                    "date": record.get('date'),  # Preserve original date
                    "name": request.form.get('name'),
                    "breed": request.form.get('breed'),
                    "weight": request.form.get('weight'),
                    "age": request.form.get('age'),
                    "medical_notes": request.form.get('medical_notes')
                }
                save_data(HEALTH_RECORDS_FILE, records)
                flash("Health record updated!")
                break
        return redirect(url_for('health_records'))
    
    # GET request - find the record to edit
    for record in records:
        if record.get('id') == record_id:
            return render_template('edit_health_record.html', record=record)
    
    flash("Record not found!")
    return redirect(url_for('health_records'))

# Activity logging routes
@app.route('/activities')
def activities():
    activity_logs = load_data(ACTIVITIES_FILE)
    exercise_goal = load_data(EXERCISE_GOAL_FILE)
    
    # Calculate today's exercise minutes
    today = datetime.now().strftime("%Y-%m-%d")
    today_minutes = 0
    
    for activity in activity_logs:
        if activity.get('date') == today:
            try:
                start_time = datetime.strptime(activity.get('start_time', '00:00'), "%I:%M %p")
                end_time = datetime.strptime(activity.get('end_time', '00:00'), "%I:%M %p")
                duration = (end_time - start_time).seconds // 60
                today_minutes += duration
            except ValueError:
                # Handle time parsing errors
                pass
    
    return render_template('activities.html', 
                           activities=activity_logs, 
                           exercise_goal=exercise_goal,
                           today_minutes=today_minutes)

@app.route('/activities/log', methods=['GET', 'POST'])
def log_activity():
    if request.method == 'POST':
        new_activity = {
            "id": str(datetime.now().timestamp()),
            "activity_name": request.form.get('activity_name'),
            "date": request.form.get('date'),
            "start_time": request.form.get('start_time'),
            "end_time": request.form.get('end_time'),
            "notes": request.form.get('notes', '')
        }
        
        activities = load_data(ACTIVITIES_FILE)
        activities.append(new_activity)
        save_data(ACTIVITIES_FILE, activities)
        flash("New activity logged!")
        
        return redirect(url_for('activities'))
    
    return render_template('log_activity.html')

@app.route('/activities/view/<activity_id>')
def view_activity(activity_id):
    activities = load_data(ACTIVITIES_FILE)
    for activity in activities:
        if activity.get('id') == activity_id:
            return render_template('view_activity.html', activity=activity)
    
    flash("Activity not found!")
    return redirect(url_for('activities'))

@app.route('/activities/set_goal', methods=['POST'])
def set_exercise_goal():
    goal_minutes = request.form.get('goal_minutes', 30)
    try:
        goal_minutes = int(goal_minutes)
    except ValueError:
        goal_minutes = 30
    
    save_data(EXERCISE_GOAL_FILE, {"goal_minutes": goal_minutes})
    flash("Exercise goal updated!")
    
    return redirect(url_for('activities'))

# API endpoints for AJAX calls
@app.route('/api/reminders', methods=['GET'])
def api_get_reminders():
    reminders = load_data(REMINDERS_FILE)
    return jsonify(reminders)

@app.route('/api/activities', methods=['GET'])
def api_get_activities():
    activities = load_data(ACTIVITIES_FILE)
    return jsonify(activities)

@app.route('/api/weather', methods=['GET'])
def api_get_weather():
    weather = get_weather_data()
    return jsonify(weather)

if __name__ == '__main__':
    app.run(debug=True)