import streamlit as st
from datetime import datetime, time
from streamlit_autorefresh import st_autorefresh

st.set_page_config(page_title="Socket Reminder")

st.title("🔌 Socket Reminder App")
st.write("Never forget to switch off your sockets!")

# Refresh app every 10 seconds
st_autorefresh(interval=10000, key="refresh")

# Store reminders
if "reminders" not in st.session_state:
    st.session_state.reminders = []

st.subheader("Add New Reminder")

socket_name = st.text_input("Socket Name")

reminder_time = st.time_input(
    "Set Reminder Time",
    value=time(18, 0)
)

if st.button("Add Reminder"):
    if socket_name:
        st.session_state.reminders.append({
            "name": socket_name,
            "time": reminder_time,
            "alerted": False
        })
        st.success("Reminder added successfully!")
    else:
        st.warning("Please enter socket name.")

st.divider()

st.subheader("⏰ Your Reminders")

now = datetime.now().time()

for reminder in st.session_state.reminders:

    st.write("🔌", reminder["name"])
    st.write("Reminder Time:", reminder["time"])

    if now >= reminder["time"] and not reminder["alerted"]:

        st.warning(
            "⚠️ Reminder! Check your "
            + reminder["name"]
        )

        st.toast(
            "Check your " + reminder["name"] + "!"
        )

        reminder["alerted"] = True

    elif reminder["alerted"]:
        st.success("Reminder delivered")

    else:
        st.info("Waiting for reminder...")

    st.divider()
