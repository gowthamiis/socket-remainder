
import streamlit as st
from streamlit_autorefresh import st_autorefresh
from datetime import datetime, date, time

# Page settings
st.set_page_config(
    page_title="Socket Reminder",
    page_icon="🔌"
)

st.title("🔌 Socket Reminder")
st.write("Stay safe. Remember to switch OFF your sockets!")

# Store reminders
if "reminders" not in st.session_state:
    st.session_state.reminders = []

# Refresh application every 10 seconds
st_autorefresh(
    interval=10000,
    key="refresh"
)

st.subheader("➕ Add a Socket Reminder")

with st.form("reminder_form"):
    socket_name = st.text_input(
        "Socket name",
        placeholder="Example: Iron Box"
    )

    reminder_date = st.date_input(
        "Reminder date",
        value=date.today()
    )

    reminder_time = st.time_input(
        "Reminder time",
        value=time(19, 30)
    )

    submitted = st.form_submit_button(
        "Set Reminder"
    )

    if submitted:
        if socket_name.strip():
            reminder = {
                "name": socket_name,
                "datetime": datetime.combine(
                    reminder_date,
                    reminder_time
                ),
                "notified": False
            }

            st.session_state.reminders.append(reminder)
            st.success("Reminder added successfully!")
        else:
            st.error("Please enter a socket name.")

st.divider()

st.subheader("📋 Scheduled Reminders")

now = datetime.now()

if not st.session_state.reminders:
    st.info("No reminders added yet.")

for reminder in st.session_state.reminders:

    reminder_dt = reminder["datetime"]

    if reminder["notified"]:
        st.caption("Reminder already notified")

    elif now >= reminder_dt:
        st.toast(
            "⚠️ Time to switch OFF: "
            + reminder["name"],
            icon="🔌"
        )

        st.warning(
            "⚠️ Switch OFF " + reminder["name"] + " now!"
        )

        reminder["notified"] = True

    else:
        remaining = reminder_dt - now

        st.info(
            "🔌 " + reminder["name"]
            + " | " + reminder_dt.strftime(
                "%d-%m-%Y %I:%M %p"
            )
        )

        st.caption(
            "Time remaining: " + str(remaining).split(".")[0]
        )

st.divider()

st.caption(
    "Socket Reminder Project | Stay Safe ⚡"
)
