# ⚡ Smart Socket & Appliance Reminder System

A real-time web application built using **Python** and **Streamlit** that helps users track active electrical sockets and prevent leaving chargers behind or forgetting high-power appliances turned ON.

---

## 📌 Problem Statement
In daily routines at college, offices, and home, people frequently forget phone chargers in public wall sockets or leave high-energy appliances (such as electric irons, water heaters/geysers, kettles, and room heaters) switched ON longer than intended. This leads to lost chargers, wasted electricity, and potential safety hazards.

## 💡 Solution Overview
This application provides a centralized **Smart Socket & Appliance Reminder Dashboard** where users can log active sockets with custom or preset countdown timers. Once a timer expires, the system triggers a **mandatory loud audio siren** and a **browser pop-up notification** until the user manually acknowledges and turns off the socket.

---

## ✨ Key Features
* **Multi-Appliance Support:** Pre-configured presets for Phone Chargers, Electric Irons, Water Heaters/Geysers, Electric Kettles, Room Heaters, and Custom Appliances.
* **Real-Time Live Tracking:** Individual countdown timers and visual progress bars for multiple active sockets simultaneously.
* **Mandatory Audio Siren:** Uses the HTML5 Web Audio API to sound a continuous alert tone when any appliance timer expires.
* **Desktop/Mobile Notifications:** Sends instant browser push notifications alerting the user which specific appliance needs to be unplugged.
* **Zero Hardware Dependency:** Fully browser-based software prototype accessible on both laptops and smartphones.

---

## 🛠️ Tech Stack
* **Frontend & Backend Framework:** Python, Streamlit
* **Alert & Notification Engine:** HTML5 Web Audio API & Browser Notification API
* **Version Control & Hosting:** GitHub & Streamlit Community Cloud

---

## 📂 Repository Structure
```text
├── app.py               # Main Streamlit application source code
├── requirements.txt     # Python dependencies (streamlit)
└── README.md            # Project documentation
```

---

## 🚀 How to Run Locally
1. Clone this repository:
   ```bash
   git clone https://github.com
   cd your-repo-name
   ```
2. Install the required dependency:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the Streamlit app:
   ```bash
   streamlit run app.py
   ```

---

## 🎯 Future Scope
* **IoT Hardware Integration:** Connecting ESP32/relay smart plugs to automatically cut off AC power supply when the alarm triggers.
* **Energy Consumption Analytics:** Calculating estimated kWh usage and electricity cost per appliance session.
* **Mobile SMS / WhatsApp Alerts:** Integrating cloud messaging APIs for remote alerts when away from the browser.
*
