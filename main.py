
import streamlit as st
import streamlit.components.v1 as components
import time
import json

# Page Configuration
st.set_page_config(
    page_title="Smart Socket & Appliance Reminder",
    page_icon="⚡",
    layout="centered"
)

st.title("⚡ Smart Socket & Appliance Reminder")

st.write(
    "Track active wall sockets for chargers, irons, "
    "geysers, and heaters with alarm & desktop notifications."
)

# Initialize Session State
if "sockets" not in st.session_state:
    st.session_state.sockets = {}

# Appliance Presets
APPLIANCE_PRESETS = {
    "📱 Phone Charger (Left-Behind)": {"icon": "📱", "default_sec": 5},
    "👔 Electric Iron": {"icon": "👔", "default_sec": 10},
    "🚿 Water Heater / Geyser": {"icon": "🚿", "default_sec": 15},
    "🫖 Electric Kettle": {"icon": "🫖", "default_sec": 10},
    "🔥 Room Heater": {"icon": "🔥", "default_sec": 20},
    "🔌 Custom Appliance": {"icon": "🔌", "default_sec": 10},
}

# --- SECTION 1: ADD & ACTIVATE A SOCKET ---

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

# Single time input box
default_display = f"00:00:{default_time:02d}"

duration_input = st.text_input(
    "Reminder Time (HH:MM:SS)",
    value=default_display,
    placeholder="01:30:00"
)

st.caption("Enter time in Hours:Minutes:Seconds format.")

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

        if hours < 0 or not (0 <= minutes <= 59) or not (0 <= seconds <= 59):
            raise ValueError

        timer_seconds = hours * 3600 + minutes * 60 + seconds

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
                "icon": APPLIANCE_PRESETS[selected_preset]["icon"],
                "duration": timer_seconds,
                "start_time": time.time(),
                "status": "ACTIVE",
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
            "Enter time in HH:MM:SS format. Example: 01:30:15"
        )

st.divider()

# --- SECTION 2: LIVE SOCKET MONITOR ---

st.subheader("2. Active Wall Sockets Monitor")

if not st.session_state.sockets:

    st.info(
        "No appliances currently plugged in. "
        "Select an appliance above and click Turn ON Socket."
    )

else:

    any_active = False
    any_alarm = False

    for sock_id, data in list(st.session_state.sockets.items()):

        elapsed = time.time() - data["start_time"]

        remaining = max(
            0,
            int(data["duration"] - elapsed)
        )

        # Check timer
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

                    st.progress(progress)

                with c2:

                    if st.button(
                        "✅ Unplug / Off",
                        key=f"off_{sock_id}",
                        use_container_width=True
                    ):

                        del st.session_state.sockets[sock_id]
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

                        del st.session_state.sockets[sock_id]
                        st.rerun()

    # --- AUDIO ALARM + BROWSER NOTIFICATION ---

    if any_alarm:

        for data in st.session_state.sockets.values():

            if data["status"] == "ALARM" and not data["alert_sent"]:

                alert_text = json.dumps(data["name"])

                alarm_script = f"""
                <script>

                // Browser Notification
                if ("Notification" in window &&
                    Notification.permission === "granted") {{

                    new Notification("⚡ SMART SOCKET ALARM!", {{
                        body: "Turn off or unplug: " + {alert_text}
                    }});
                }}

                // Audio Alarm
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

    # Auto Refresh
    if any_active or any_alarm:

        time.sleep(0.5)
        st.rerun()

st.divider()

st.caption(
    "Socket Reminder Project | Stay Safe ⚡"
)
