
import streamlit as st
import streamlit.components.v1 as components
import time
import json
import sqlite3
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime, date
from zoneinfo import ZoneInfo

# Indian Standard Time
IST = ZoneInfo("Asia/Kolkata")

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Smart Socket & Appliance Reminder",
    page_icon="⚡",
    layout="centered"
)

st.title("⚡ Smart Socket & Appliance Reminder")

st.write(
    "Monitor electrical appliances, receive reminders, "
    "and estimate electricity consumption."
)

# --------------------------------------------------
# DATABASE SETUP
# --------------------------------------------------

conn = sqlite3.connect("socket_history.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS usage_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    appliance TEXT,
    power INTEGER,
    duration REAL,
    energy REAL,
    cost REAL,
    date TEXT,
    start_time TEXT
)
""")

conn.commit()

# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "sockets" not in st.session_state:
    st.session_state.sockets = {}

# --------------------------------------------------
# APPLIANCE PRESETS
# --------------------------------------------------

APPLIANCE_PRESETS = {
    "📱 Phone Charger (Left-Behind)": {
        "icon": "📱",
        "default_sec": 5,
        "power": 10
    },
    "👔 Electric Iron": {
        "icon": "👔",
        "default_sec": 10,
        "power": 1000
    },
    "🚿 Water Heater / Geyser": {
        "icon": "🚿",
        "default_sec": 15,
        "power": 2000
    },
    "🫖 Electric Kettle": {
        "icon": "🫖",
        "default_sec": 10,
        "power": 1500
    },
    "🔥 Room Heater": {
        "icon": "🔥",
        "default_sec": 20,
        "power": 1500
    },
    "🔌 Custom Appliance": {
        "icon": "🔌",
        "default_sec": 10,
        "power": 100
    }
}

# --------------------------------------------------
# HELPER FUNCTION: SAVE USAGE HISTORY
# --------------------------------------------------

def save_history(data):

    end_time = time.time()

    duration = max(
        0,
        end_time - data["start_time"]
    )

    power = data["power"]

    # Energy in kWh
    energy = (power * duration) / 3600000

    # Electricity cost
    cost = energy * data["rate"]

    # Get current Indian date and time
    now = datetime.now(IST)

    cursor.execute("""
        INSERT INTO usage_history
        (appliance, power, duration, energy, cost, date, start_time)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        data["name"],
        power,
        duration,
        energy,
        cost,
        now.strftime("%Y-%m-%d"),
        datetime.fromtimestamp(
            data["start_time"], IST
        ).strftime("%I:%M:%S %p")
    ))

    conn.commit()

    return duration, energy, cost


# --------------------------------------------------
# HELPER FUNCTION: STOP SOCKET AND SAVE
# --------------------------------------------------

def stop_socket(sock_id):

    data = st.session_state.sockets[sock_id]

    duration, energy, cost = save_history(data)

    del st.session_state.sockets[sock_id]

    st.session_state.last_saved = {
        "name": data["name"],
        "duration": duration,
        "energy": energy,
        "cost": cost
    }


# --------------------------------------------------
# SECTION 1: ADD AND ACTIVATE SOCKET
# --------------------------------------------------

st.subheader("1. Plug In & Start Appliance Timer")

selected_preset = st.selectbox(
    "Select Appliance Type",
    list(APPLIANCE_PRESETS.keys())
)

custom_name = st.text_input(
    "Label / Socket Location (Optional)",
    placeholder="e.g., Library Desk, Bathroom Geyser"
)

default_time = APPLIANCE_PRESETS[selected_preset]["default_sec"]

col1, col2 = st.columns(2)

with col1:

    duration_input = st.text_input(
        "Reminder Time (HH:MM:SS)",
        value=f"00:00:{default_time:02d}",
        placeholder="01:30:00"
    )

with col2:

    appliance_power = st.number_input(
        "Power Rating (Watts)",
        min_value=1,
        max_value=10000,
        value=APPLIANCE_PRESETS[selected_preset]["power"],
        step=10
    )

electricity_rate = st.number_input(
    "Electricity Rate (₹ per unit / kWh)",
    min_value=0.0,
    value=8.0,
    step=0.5
)

st.caption(
    "Enter reminder time in Hours:Minutes:Seconds format."
)

if st.button(
    "🔌 Turn ON Socket & Arm Reminder",
    type="primary",
    use_container_width=True
):

    try:

        parts = duration_input.strip().split(":")

        if len(parts) != 3:
            raise ValueError

        hours, minutes, seconds = map(int, parts)

        if (
            hours < 0
            or not (0 <= minutes <= 59)
            or not (0 <= seconds <= 59)
        ):
            raise ValueError

        timer_seconds = (
            hours * 3600
            + minutes * 60
            + seconds
        )

        if timer_seconds <= 0:

            st.error("Please enter a valid reminder time.")

        else:

            appliance_label = (
                custom_name.strip()
                if custom_name.strip()
                else selected_preset
            )

            socket_id = f"sock_{int(time.time() * 1000)}"

            st.session_state.sockets[socket_id] = {

                "name": appliance_label,

                "icon": APPLIANCE_PRESETS[
                    selected_preset
                ]["icon"],

                "duration": timer_seconds,

                "start_time": time.time(),

                "status": "ACTIVE",

                "power": appliance_power,

                "rate": electricity_rate,

                "alert_sent": False
            }

            # Request browser notification permission
            components.html(
                """
                <script>
                if ("Notification" in window &&
                    Notification.permission !== "granted") {
                    Notification.requestPermission();
                }
                </script>
                """,
                height=0
            )

            st.rerun()

    except ValueError:

        st.error(
            "Enter valid time in HH:MM:SS format. "
            "Example: 01:30:15"
        )

# Show last saved session
if "last_saved" in st.session_state:

    saved = st.session_state.last_saved

    st.success(
        f"Saved {saved['name']} usage history! "
        f"Energy: {saved['energy']:.5f} kWh | "
        f"Cost: ₹{saved['cost']:.2f}"
    )

    del st.session_state.last_saved

st.divider()

# --------------------------------------------------
# SECTION 2: LIVE SOCKET MONITOR
# --------------------------------------------------

st.subheader("2. Active Wall Sockets Monitor")

if not st.session_state.sockets:

    st.info("No appliances currently plugged in.")

else:

    any_active = False
    any_alarm = False

    for sock_id, data in list(
        st.session_state.sockets.items()
    ):

        elapsed = time.time() - data["start_time"]

        remaining = max(
            0,
            int(data["duration"] - elapsed)
        )

        if elapsed >= data["duration"]:
            data["status"] = "ALARM"

        with st.container(border=True):

            c1, c2 = st.columns([3, 1])

            if data["status"] == "ACTIVE":

                any_active = True

                progress = min(
                    1.0,
                    elapsed / data["duration"]
                )

                hh = remaining // 3600
                mm = (remaining % 3600) // 60
                ss = remaining % 60

                with c1:

                    st.markdown(
                        f"### {data['icon']} {data['name']}"
                    )

                    st.write(
                        f"⏳ **ON** — Reminder in "
                        f"**{hh:02d}:{mm:02d}:{ss:02d}**"
                    )

                    st.caption(
                        f"Power: {data['power']} W"
                    )

                    st.progress(progress)

                with c2:

                    if st.button(
                        "✅ Unplug / Off",
                        key=f"off_{sock_id}",
                        use_container_width=True
                    ):

                        stop_socket(sock_id)
                        st.rerun()

            elif data["status"] == "ALARM":

                any_alarm = True

                with c1:

                    st.error(
                        f"🚨 TIME UP! UNPLUG / TURN OFF: "
                        f"{data['name']}"
                    )

                with c2:

                    if st.button(
                        "🛑 Stop & Unplug",
                        key=f"stop_{sock_id}",
                        type="primary",
                        use_container_width=True
                    ):

                        stop_socket(sock_id)
                        st.rerun()

    # --------------------------------------------------
    # AUDIO ALARM AND BROWSER NOTIFICATION
    # --------------------------------------------------

    if any_alarm:

        for data in st.session_state.sockets.values():

            if (
                data["status"] == "ALARM"
                and not data["alert_sent"]
            ):

                alert_text = json.dumps(data["name"])

                alarm_script = f"""
                <script>

                if ("Notification" in window &&
                    Notification.permission === "granted") {{

                    new Notification(
                        "⚡ SMART SOCKET ALARM!",
                        {{
                            body: "Turn off or unplug: " + {alert_text}
                        }}
                    );
                }}

                const ctx = new (
                    window.AudioContext ||
                    window.webkitAudioContext
                )();

                function triggerSiren() {{

                    const osc = ctx.createOscillator();
                    const gain = ctx.createGain();

                    osc.type = 'sawtooth';

                    osc.frequency.setValueAtTime(
                        880, ctx.currentTime
                    );

                    osc.frequency.exponentialRampToValueAtTime(
                        440, ctx.currentTime + 0.35
                    );

                    gain.gain.setValueAtTime(
                        0.6, ctx.currentTime
                    );

                    osc.connect(gain);
                    gain.connect(ctx.destination);

                    osc.start();
                    osc.stop(ctx.currentTime + 0.4);
                }}

                triggerSiren();

                window.socketAlarm = setInterval(
                    triggerSiren, 700
                );

                </script>
                """

                components.html(
                    alarm_script,
                    height=0
                )

                data["alert_sent"] = True

    # Refresh application
    if any_active or any_alarm:

        time.sleep(0.5)
        st.rerun()

st.divider()

# --------------------------------------------------
# SECTION 3: ELECTRICITY USAGE CALCULATOR
# --------------------------------------------------

st.subheader("3. ⚡ Electricity Usage Calculator")

st.write(
    "Calculate the estimated electricity consumption "
    "and cost of an appliance."
)

calc_col1, calc_col2 = st.columns(2)

with calc_col1:

    calc_power = st.number_input(
        "Appliance Power (Watts)",
        min_value=1,
        max_value=10000,
        value=1000,
        key="calc_power"
    )

with calc_col2:

    calc_hours = st.number_input(
        "Usage Duration (Hours)",
        min_value=0.0,
        max_value=1000.0,
        value=1.0,
        step=0.5
    )

calc_rate = st.number_input(
    "Electricity Price (₹ per unit)",
    min_value=0.0,
    value=8.0,
    step=0.5,
    key="calc_rate"
)

if st.button(
    "Calculate Electricity Usage",
    use_container_width=True
):

    energy = (
        calc_power * calc_hours
    ) / 1000

    cost = energy * calc_rate

    st.success("Calculation Completed!")

    result1, result2 = st.columns(2)

    result1.metric(
        "Energy Consumption",
        f"{energy:.3f} kWh"
    )

    result2.metric(
        "Estimated Cost",
        f"₹{cost:.2f}"
    )

st.caption(
    "1 electricity unit = 1 kWh. "
    "Results are estimates based on the entered power rating."
)

st.divider()

# --------------------------------------------------
# SECTION 4: DAILY USAGE HISTORY
# --------------------------------------------------

st.subheader("4. 📊 Daily Usage History")

# Fetch history including unique record ID
history = pd.read_sql_query(
    """
    SELECT
        id,
        appliance,
        power,
        duration,
        energy,
        cost,
        date,
        start_time
    FROM usage_history
    ORDER BY id DESC
    """,
    conn
)

if history.empty:

    st.info(
        "No usage history available yet. "
        "Complete an appliance session to see its history."
    )

else:

    # Convert duration into readable format
    history["Duration"] = history["duration"].apply(
        lambda x: (
            f"{int(x // 3600):02d}:"
            f"{int((x % 3600) // 60):02d}:"
            f"{int(x % 60):02d}"
        )
    )

    # Select date
    available_dates = sorted(
        history["date"].unique(),
        reverse=True
    )

    selected_date = st.selectbox(
        "Select Date",
        available_dates
    )

    daily_history = history[
        history["date"] == selected_date
    ].copy()

    # Daily summary
    total_energy = daily_history["energy"].sum()
    total_cost = daily_history["cost"].sum()
    total_sessions = len(daily_history)

    m1, m2, m3 = st.columns(3)

    m1.metric(
        "Sessions",
        total_sessions
    )

    m2.metric(
        "Energy",
        f"{total_energy:.4f} kWh"
    )

    m3.metric(
        "Estimated Cost",
        f"₹{total_cost:.2f}"
    )

    st.divider()

    # --------------------------------------------------
    # APPLIANCE USAGE DETAILS WITH DELETE OPTION
    # --------------------------------------------------

    st.write("**Appliance Usage Details**")

    header = st.columns([2.5, 1, 1.2, 1.2, 1, 1.5, 0.8])

    header[0].markdown("**Appliance**")
    header[1].markdown("**Power (W)**")
    header[2].markdown("**Duration**")
    header[3].markdown("**Energy**")
    header[4].markdown("**Cost (₹)**")
    header[5].markdown("**Start Time**")
    header[6].markdown("**Delete**")

    st.divider()

    for _, row in daily_history.iterrows():

        col = st.columns([2.5, 1, 1.2, 1.2, 1, 1.5, 0.8])

        duration_text = (
            f"{int(row['duration'] // 3600):02d}:"
            f"{int((row['duration'] % 3600) // 60):02d}:"
            f"{int(row['duration'] % 60):02d}"
        )

        col[0].write(row["appliance"])
        col[1].write(row["power"])
        col[2].write(duration_text)
        col[3].write(f"{row['energy']:.5f}")
        col[4].write(f"{row['cost']:.4f}")
        col[5].write(row["start_time"])

        if col[6].button(
            "🗑️",
            key=f"delete_{int(row['id'])}"
        ):

            cursor.execute(
                "DELETE FROM usage_history WHERE id = ?",
                (int(row["id"]),)
            )

            conn.commit()

            st.success("Usage record deleted!")

            st.rerun()

    st.divider()

    # --------------------------------------------------
    # APPLIANCE-WISE ENERGY CHART
    # --------------------------------------------------

    st.write("**Energy Consumption by Appliance**")

    appliance_energy = (
        daily_history.groupby("appliance")["energy"]
        .sum()
        .sort_values(ascending=False)
    )

    st.bar_chart(appliance_energy)

    # --------------------------------------------------
    # DAILY ENERGY TREND GRAPH
    # --------------------------------------------------

    st.write("**Daily Energy Usage Trend**")

    daily_trend = (
        history.groupby("date", as_index=False)["energy"]
        .sum()
        .sort_values("date")
    )

    # Convert date strings into readable date labels
    daily_trend["date"] = pd.to_datetime(
        daily_trend["date"]
    ).dt.strftime("%d %b %Y")

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=daily_trend["date"],
            y=daily_trend["energy"],
            mode="lines+markers",
            line=dict(width=1),
            marker=dict(size=5),
            name="Energy Usage"
        )
    )

    fig.update_layout(
        xaxis_title="Date",
        yaxis_title="Energy Consumption (kWh)",
        height=300,
        margin=dict(l=20, r=20, t=20, b=20)
    )

    # Display date labels as categories, not time values
    fig.update_xaxes(
        type="category",
        tickangle=0
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

st.divider()

st.caption(
    "Smart Socket & Appliance Reminder | Stay Safe ⚡"
)

conn.close()
