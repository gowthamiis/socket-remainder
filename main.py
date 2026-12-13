import streamlit as st
import sqlite3
from datetime import datetime, time

# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="Socket Reminder",
    page_icon="🔌",
    layout="centered"
)

# ---------------- DATABASE ----------------

conn = sqlite3.connect("socket_reminder.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS appliances (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE,
    status TEXT DEFAULT 'ON'
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT,
    time TEXT,
    checked TEXT,
    pending TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS reminders (
    name TEXT PRIMARY KEY,
    reminder_time TEXT
)
""")

conn.commit()

# Default appliances
defaults = [
    "Fan", "Lights", "Television",
    "Iron Box", "Charger", "Refrigerator"
]

for appliance in defaults:
    cursor.execute(
        "INSERT OR IGNORE INTO appliances (name, status) VALUES (?, ?)",
        (appliance, "ON")
    )

for name, reminder_time in [
    ("Leaving Home", "08:00"),
    ("Bedtime", "22:00")
]:
    cursor.execute(
        "INSERT OR IGNORE INTO reminders VALUES (?, ?)",
        (name, reminder_time)
    )

conn.commit()

# ---------------- DESIGN ----------------

st.markdown("""
<style>
.stApp {
    background-color: #f4f7fb;
}
h1, h2, h3 {
    color: #16324f;
}
div.stButton > button {
    border-radius: 10px;
    font-weight: 600;
}
</style>
""", unsafe_allow_html=True)

# ---------------- FUNCTIONS ----------------

def get_appliances():
    return cursor.execute(
        "SELECT name, status FROM appliances ORDER BY id"
    ).fetchall()


def save_history():
    appliances = get_appliances()

    checked = [n for n, s in appliances if s == "OFF"]
    pending = [n for n, s in appliances if s == "ON"]

    cursor.execute("""
        INSERT INTO history (date, time, checked, pending)
        VALUES (?, ?, ?, ?)
    """, (
        datetime.now().strftime("%d-%m-%Y"),
        datetime.now().strftime("%I:%M %p"),
        ", ".join(checked),
        ", ".join(pending)
    ))

    conn.commit()


# ---------------- TITLE ----------------

st.title("🔌 Socket Reminder")
st.caption("Smart Home Electrical Safety Application")

st.divider()

menu = st.radio(
    "Navigation",
    ["Dashboard", "Checklist", "Reminders", "History"],
    horizontal=True
)

# ---------------- DASHBOARD ----------------

if menu == "Dashboard":

    st.header("🏠 Home Dashboard")

    appliances = get_appliances()

    total = len(appliances)
    checked = sum(1 for n, s in appliances if s == "OFF")
    pending = total - checked

    c1, c2, c3 = st.columns(3)

    c1.metric("Total", total)
    c2.metric("Checked OFF", checked)
    c3.metric("Pending", pending)

    st.divider()
    st.subheader("Appliance Overview")

    for name, status in appliances:
        if status == "OFF":
            st.success(f"✅ {name} - Marked OFF")
        else:
            st.warning(f"⚠️ {name} - Marked ON")

    st.info("Always physically verify appliances before leaving.")

# ---------------- CHECKLIST ----------------

elif menu == "Checklist":

    st.header("📋 Appliance Checklist")
    st.write("Update the status after physically checking each appliance.")

    appliances = get_appliances()

    for name, status in appliances:

        new_status = st.selectbox(
            name,
            ["ON", "OFF"],
            index=0 if status == "ON" else 1,
            key=f"status_{name}"
        )

        if new_status != status:
            cursor.execute(
                "UPDATE appliances SET status=? WHERE name=?",
                (new_status, name)
            )
            conn.commit()

    st.divider()
    st.subheader("Add Appliance")

    new_name = st.text_input("Appliance Name")

    if st.button("➕ Add Appliance"):

        if new_name.strip():
            try:
                cursor.execute(
                    "INSERT INTO appliances (name, status) VALUES (?, ?)",
                    (new_name.strip(), "ON")
                )
                conn.commit()
                st.success("Appliance added!")
                st.rerun()
            except sqlite3.IntegrityError:
                st.error("Appliance already exists.")
        else:
            st.error("Enter an appliance name.")

    st.divider()
    st.subheader("Save Safety Check")

    if st.button("💾 Save Check"):
        save_history()
        st.success("Safety check saved to history!")

    remove_name = st.selectbox(
        "Select appliance to remove",
        [n for n, s in get_appliances()]
    )

    if st.button("🗑️ Remove Appliance"):
        cursor.execute(
            "DELETE FROM appliances WHERE name=?",
            (remove_name,)
        )
        conn.commit()
        st.success("Appliance removed.")
        st.rerun()

# ---------------- REMINDERS ----------------

elif menu == "Reminders":

    st.header("⏰ Safety Reminders")

    reminders = cursor.execute(
        "SELECT name, reminder_time FROM reminders"
    ).fetchall()

    for name, saved_time in reminders:

        st.subheader(name)

        selected_time = st.time_input(
            f"Set {name} reminder",
            value=time.fromisoformat(saved_time),
            key=f"reminder_{name}"
        )

        if st.button(f"Save {name} Time"):
            cursor.execute(
                "UPDATE reminders SET reminder_time=? WHERE name=?",
                (selected_time.strftime("%H:%M"), name)
            )
            conn.commit()
            st.success("Reminder time saved!")

    st.info(
        "Reminder times are stored as preferences. "
        "Automatic notifications when the app is closed "
        "are not included in this version."
    )

# ---------------- HISTORY ----------------

elif menu == "History":

    st.header("📜 Safety Check History")

    records = cursor.execute(
        "SELECT date, time, checked, pending FROM history ORDER BY id DESC"
    ).fetchall()

    if records:

        for i, record in enumerate(records, 1):

            with st.expander(f"Check {i} - {record[0]} {record[1]}"):

                st.write("**Appliances marked OFF:**")
                st.write(record[2] or "None")

                st.write("**Pending appliances:**")
                st.write(record[3] or "None")

    else:
        st.info("No history available yet.")

    if st.button("Clear History"):
        cursor.execute("DELETE FROM history")
        conn.commit()
        st.success("History cleared!")
        st.rerun()

# ---------------- FOOTER ----------------

st.divider()

st.caption("Socket Reminder | Software-Based Mini Project")
st.caption(
    "This application records user-entered appliance status. "
    "It does not detect actual electrical status."
)
