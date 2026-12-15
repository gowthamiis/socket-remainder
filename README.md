
# ⚡ Smart Socket & Appliance Reminder

## About the Project

Smart Socket & Appliance Reminder is a Python-based
application designed to remind users to switch OFF
electrical appliances after a specified duration.

It also estimates electricity consumption and maintains
daily appliance usage history.

## Features

1. Appliance selection.
2. Custom appliance names.
3. Reminder timer in HH:MM:SS format.
4. Live countdown.
5. Browser notifications.
6. Audio alarm.
7. Electricity usage calculator.
8. Estimated electricity cost calculation.
9. Daily usage history.
10. Appliance-wise energy consumption charts.
11. SQLite database storage.

## Technologies Used

- Python
- Streamlit
- SQLite
- Pandas
- HTML
- JavaScript
- Web Audio API
- GitHub

## How to Run

Install dependencies:

pip install -r requirements.txt

Run the application:

streamlit run app.py

## Working Principle

The user selects an appliance and enters its power
rating and reminder duration.

The application starts a countdown and provides an
alert when the timer expires.

After the user switches OFF the appliance and confirms
by pressing the Unplug / Off button, the application
records the usage session.

The electricity calculator estimates energy consumption
and electricity cost.

The daily usage history displays saved sessions,
energy consumption and usage charts.

## Future Scope

- Firebase Android notifications.
- IoT-based socket monitoring.
- Automatic socket switching using suitable
  electrical safety hardware.
- Real-time electricity monitoring.

## Limitations

The application does not physically switch OFF
electrical appliances.

Electricity consumption is estimated using the
entered appliance power rating, not measured directly.

Browser notifications and audio depend on browser
permissions and application availability.

SQLite data on cloud hosting may require persistent
storage configuration.
