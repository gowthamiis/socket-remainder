import streamlit as st
import sqlite3
from datetime import datetime, time

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Socket Reminder",
    page_icon="🔌",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ==========================================
# DATABASE CONNECTION
# ==========================================

conn = sqlite3.connect(
    "socket_reminder.db",
    check_same_thread=False
)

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

# Default reminders
for name, reminder_time in [
    ("Leaving Home", "08:00"),
    ("Bedtime", "22:00")
]:
    cursor.execute(
        "INSERT OR IGNORE INTO reminders VALUES (?, ?)",
        (name, reminder_time)
    )

conn.commit()

# ==========================================
# CUSTOM BLUE AND WHITE DESIGN
# ==========================================

st.markdown("""
<style>

.stApp {
    background-color: #F4F7FC;
}

.block-container {
    max-width: 1100px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

h1, h2, h3 {
    color: #17365D !important;
}

p, label {
    color: #34495E;
}

.metric-card {
    background: white;
    padding: 22px;
    border-radius: 16px;
    border: 1px solid #DCE6F1;
    box-shadow: 0 3px 12px rgba(30, 70, 120, 0.06);
}

.metric-title {
    color: #64748B;
    font-size: 14px;
}

.metric-value {
    color: #174EA6;
    font-size: 30px;
    font-weight: 700;
}

.appliance-card {
    background: white;
    padding: 15px;
    border-radius: 12px;
    border: 1px solid #DCE6F1;
    margin-bottom: 10px;
}

.status-on {
    color: #D97706;
    font-weight: bold;
}

.status-off {
    color: #15803D;
    font-weight: bold;
}

div.stButton > button {
    border-radius: 10px;
    border: 1px solid #2563EB;
    font-weight: 600;
}

div.stButton > button[kind="primary"] {
    background-color: #2563EB;
}

div[data-testid="stMetric"] {
    background: white;
    border: 1px solid #DCE6F1;
    padding: 16px;
    border-radius: 14px;
}

hr {
    border-color: #DCE6F1;
}

</style>
""", unsafe_allow_html=True)

# ==========================================
# HELPER FUNCTIONS
# ==========================================

def get_appliances():
    return cursor.execute(
        "SELECT name, status FROM appliances ORDER BY id"
    ).fetchall()


def save_history():

    appliances = get_appliances()

    checked = [
        name for name, status in appliances
        if status == "OFF"
    ]

    pending = [
        name for name, status in appliances
        if status == "ON"
    ]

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


def get_reminders():
    return cursor.execute(
        "SELECT name, reminder_time FROM reminders ORDER BY rowid"
    ).fetchall()


# ==========================================
# HEADER
# ==========================================

st.markdown(
    "<h1>🔌 Socket Reminder</h1>",
    unsafe_allow_html=True
)

st.markdown(
    "<p style='color:#64748B;font-size:16px;'>"
    "Smart Home Electrical Safety System"
    "</p>",
    unsafe_allow_html=True
)

st.divider()

# ==========================================
# NAVIGATION
# ==========================================

menu = st.radio(
    "Navigate",
    ["🏠 Dashboard", "📋 Checklist", "⏰ Reminders", "📜 History"],
    horizontal=True,
    label_visibility="collapsed"
)

# ==========================================
# DASHBOARD
# ==========================================

if menu == "🏠 Dashboard":

    st.header("Home Dashboard")

    appliances = get_appliances()

    total = len(appliances)

    checked = sum(
        1 for name, status in appliances
        if status == "OFF"
    )

    pending = total - checked

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "🔌 Total Appliances",
            total
        )

    with col2:
        st.metric(
            "✅ Checked OFF",
            checked
        )

    with col3:
        st.metric(
            "⚠️ Pending",
            pending
        )

    st.divider()

    st.subheader("Safety Progress")

    progress = checked / total if total > 0 else 0

    st.progress(progress)

    st.caption(
        f"{checked} out of {total} appliances marked OFF"
    )

    st.divider()

    st.subheader("Appliance Overview")

    if appliances:

        for name, status in appliances:

            col1, col2 = st.columns([3, 1])

            with col1:
                st.write(f"🔌 **{name}**")

            with col2:

                if status == "OFF":
                    st.success("OFF")

                else:
                    st.warning("ON")

    else:
        st.info("No appliances added yet.")

    st.info(
        "💡 Remember to physically check your appliances "
        "before leaving home."
    )

# ==========================================
# CHECKLIST
# ==========================================

elif menu == "📋 Checklist":

    st.header("Appliance Checklist")

    st.write(
        "Update the status after physically checking each appliance."
    )

    appliances = get_appliances()

    if not appliances:
        st.info("Add an appliance to begin.")

    for name, status in appliances:

        col1, col2 = st.columns([3, 2])

        with col1:
            st.markdown(f"### 🔌 {name}")

        with col2:

            new_status = st.selectbox(
                f"Status of {name}",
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

    # Add appliance
    st.subheader("➕ Add New Appliance")

    with st.form("add_appliance_form"):

        new_name = st.text_input(
            "Enter appliance name"
        )

        add_button = st.form_submit_button(
            "Add Appliance",
            use_container_width=True
        )

        if add_button:

            if new_name.strip():

                try:

                    cursor.execute(
                        "INSERT INTO appliances (name, status) VALUES (?, ?)",
                        (new_name.strip(), "ON")
                    )

                    conn.commit()

                    st.success("Appliance added successfully!")
                    st.rerun()

                except sqlite3.IntegrityError:

                    st.error("This appliance already exists.")

            else:

                st.error("Please enter an appliance name.")

    # Remove appliance
    st.divider()

    st.subheader("🗑️ Remove Appliance")

    appliance_names = [
        name for name, status in get_appliances()
    ]

    if appliance_names:

        remove_name = st.selectbox(
            "Select appliance",
            appliance_names,
            key="remove_appliance"
        )

        if st.button("Remove Appliance"):

            cursor.execute(
                "DELETE FROM appliances WHERE name=?",
                (remove_name,)
            )

            conn.commit()

            st.success("Appliance removed!")
            st.rerun()

    # Save check
    st.divider()

    if st.button(
        "💾 Save Safety Check",
        type="primary",
        use_container_width=True
    ):

        save_history()

        st.success("Safety check saved successfully!")

# ==========================================
# REMINDERS
# ==========================================

elif menu == "⏰ Reminders":

    st.header("Safety Reminders")

    st.write(
        "Set preferred times to remember your safety checks."
    )

    reminders = get_reminders()

    for name, saved_time in reminders:

        st.subheader(f"⏰ {name}")

        with st.form(f"form_{name}"):

            selected_time = st.time_input(
                f"Set {name} reminder",
                value=time.fromisoformat(saved_time)
            )

            save_button = st.form_submit_button(
                f"Save {name} Reminder",
                use_container_width=True
            )

            if save_button:

                cursor.execute(
                    "UPDATE reminders SET reminder_time=? WHERE name=?",
                    (
                        selected_time.strftime("%H:%M"),
                        name
                    )
                )

                conn.commit()

                st.success(
                    f"{name} reminder time saved!"
                )

        st.divider()

    st.info(
        "💡 These reminder times are saved preferences. "
        "Automatic phone notifications while the app is closed "
        "are not included in this version."
    )

# ==========================================
# HISTORY
# ==========================================

elif menu == "📜 History":

    st.header("Safety Check History")

    records = cursor.execute("""
        SELECT date, time, checked, pending
        FROM history
        ORDER BY id DESC
    """).fetchall()

    if records:

        st.write(
            f"Total safety checks recorded: {len(records)}"
        )

        for i, record in enumerate(records, 1):

            date_value, time_value, checked, pending = record

            with st.expander(
                f"📅 Check {i} | {date_value} | {time_value}"
            ):

                st.markdown("**✅ Appliances marked OFF**")

                st.write(checked or "None")

                st.markdown("**⚠️ Pending appliances**")

                st.write(pending or "None")

    else:

        st.info(
            "No safety check history available. "
            "Save your first check from the Checklist section."
        )

    st.divider()

    if records:

        if st.button(
            "🗑️ Clear History",
            use_container_width=True
        ):

            cursor.execute("DELETE FROM history")

            conn.commit()

            st.success("History cleared!")
            st.rerun()

# ==========================================
# FOOTER
# ==========================================

st.divider()

st.markdown(
    """
    <div style="text-align:center;color:#64748B;">
        <b>🔌 Socket Reminder</b><br>
        Smart Home Electrical Safety Application<br>
        <small>Software-Based Mini Project</small>
    </div>
    """,
    unsafe_allow_html=True
)

st.caption(
    "Disclaimer: Appliance status is manually entered by the user. "
    "The application does not detect actual electrical power status."
)
