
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

# Single time input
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
        st.error("Enter time in HH:MM:SS format. Example: 01:30:15")
