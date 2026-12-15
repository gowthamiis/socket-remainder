
# ⚡ Smart Socket & Appliance Reminder

## 1. Introduction

Smart Socket & Appliance Reminder is a Python-based application developed using Streamlit. It helps users remember to switch OFF electrical appliances after a specified time.

The application allows users to set reminders for different appliances, monitor countdown timers, estimate electricity consumption, and maintain daily usage history.

## 2. Problem Statement

People sometimes forget to switch OFF electrical appliances such as chargers, electric irons, geysers, kettles, and room heaters.

This may lead to unnecessary electricity consumption and potential safety risks.

Our project provides a simple reminder system to encourage users to switch OFF appliances on time.

## 3. Objectives

- To remind users to switch OFF electrical appliances.
- To provide countdown timers for different appliances.
- To estimate electricity consumption and cost.
- To maintain daily appliance usage history.
- To create a simple and user-friendly application.

## 4. Technologies Used

- **Python:** Main programming language.
- **Streamlit:** Used to develop the web application.
- **HTML and JavaScript:** Used for browser notifications and audio alerts.
- **SQLite:** Used to store appliance usage history.
- **Pandas:** Used to organize and analyze usage data.
- **Plotly:** Used to display the daily energy usage trend graph.
- **GitHub:** Used to store and manage project code.
- **Streamlit Community Cloud:** Used to deploy the application.

## 5. Main Features

### 5.1 Appliance Reminder

- Select an appliance from the available list.
- Enter the reminder time in HH:MM:SS format.
- Enter the appliance power rating.
- Start the appliance timer.
- Monitor the remaining time.

### 5.2 Countdown and Alert System

- Displays a live countdown.
- Shows a warning when the timer reaches zero.
- Provides a browser notification when permission is granted.
- Attempts to play an audio alert.
- Allows the user to stop the reminder and confirm switching OFF the appliance.

### 5.3 Electricity Usage Calculator

- Enter the appliance power rating in watts.
- Enter the usage duration in hours.
- Enter the electricity price per unit.
- Calculate estimated energy consumption in kWh.
- Calculate the estimated electricity cost in rupees.

**Formula:**

Energy Consumption (kWh) = (Power × Usage Hours) / 1000

Electricity Cost = Energy Consumption × Electricity Rate

### 5.4 Daily Usage History

- Stores completed appliance usage records using SQLite.
- Displays appliance name, power rating, duration, energy consumption, and estimated cost.
- Allows users to select a date.
- Displays the total number of usage sessions.
- Shows total daily energy consumption and estimated cost.

### 5.5 Graphical Representation

- Displays appliance-wise energy consumption using a bar chart.
- Displays daily energy usage trends using a line graph.
- Uses thin connecting lines and small markers to represent data points.
- Helps users understand changes in electricity consumption over time.

## 6. Working Principle

1. The user opens the Smart Socket & Appliance Reminder application.
2. The user selects an electrical appliance.
3. The user enters the reminder time and power rating.
4. The timer starts and displays the remaining time.
5. When the timer reaches zero, an alert is displayed.
6. The user manually switches OFF or unplugs the appliance.
7. The completed usage session is stored in the database.
8. The electricity calculator estimates energy consumption and cost.
9. The daily usage history displays stored records and graphical reports.

## 7. Advantages

- Easy to use.
- Helps users remember to switch OFF appliances.
- Supports multiple appliance reminders.
- Provides electricity consumption estimates.
- Maintains daily usage records.
- Displays information using graphs.
- Encourages electricity-saving habits.

## 8. Limitations

- The application does not physically switch OFF electrical appliances.
- The user must manually unplug or switch OFF the appliance.
- Browser notifications and audio alerts depend on browser permissions and activity.
- The application estimates electricity consumption using the entered power rating.
- It does not measure actual electricity consumption.

## 9. Future Scope

- Develop a dedicated Android application.
- Add actual push notifications.
- Integrate IoT devices such as ESP32.
- Introduce automatic switching using suitable, professionally designed hardware.
- Add actual electricity monitoring sensors.
- Improve long-term data storage.

## 10. Conclusion

The Smart Socket & Appliance Reminder is a useful application designed to remind users to switch OFF electrical appliances on time.

It combines appliance reminders, countdown timers, electricity usage calculation, and daily usage history in one application.

The project encourages responsible electricity usage and improves awareness about appliance management.

## 11. How to Run the Project

Install the required libraries:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
streamlit run app.py
```

## 12. Requirements

The project requires:

- Python
- Streamlit
- Pandas
- Plotly

The SQLite database is created automatically when the application runs.
