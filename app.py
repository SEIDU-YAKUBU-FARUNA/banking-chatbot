# app.py
import streamlit as st
import requests
import pandas as pd

# Backend FastAPI Server Configuration
API_BASE_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="ABC Bank Security Hub",
    page_icon="🛡️",
    layout="wide" if "user_role" in st.session_state and st.session_state["user_role"] == "admin" else "centered"
)

# Initialize Session State Variables for Login Persistence
if "authenticated" not in st.session_state:
    st.session_state["authenticated"] = False
if "username" not in st.session_state:
    st.session_state["username"] = ""
if "user_role" not in st.session_state:
    st.session_state["user_role"] = ""

# =====================================================================
# 1. THE AUTHENTICATION INTERFACE (LOGIN & REGISTRATION SCREEN)
# =====================================================================
if not st.session_state["authenticated"]:
    st.title("🛡️ ABC Bank Security Access Gateway")
    
    # Introduce a selection toggle to switch between Login and Registration modes
    auth_mode = st.radio("Choose an option:", ["Sign In to Existing Account", "Register New Profile Account"], horizontal=True)
    
    # ------------------- MODE: SIGN IN -------------------
    if auth_mode == "Sign In to Existing Account":
        st.subheader("Sign in to access security modules.")
        with st.form("login_form"):
            username_input = st.text_input("Username:", placeholder="customer or admin")
            password_input = st.text_input("Password:", type="password", placeholder="••••••••")
            login_submitted = st.form_submit_button("Sign In Securely", type="primary")
            
            if login_submitted:
                if username_input.strip() and password_input.strip():
                    try:
                        response = requests.post(
                            f"{API_BASE_URL}/api/login",
                            json={"username": username_input.strip(), "password": password_input.strip()}
                        )
                        if response.status_code == 200:
                            login_data = response.json()
                            st.session_state["authenticated"] = True
                            st.session_state["username"] = login_data["username"]
                            st.session_state["user_role"] = login_data["role"]
                            st.success(f"Welcome back, {login_data['username']}!")
                            st.rerun()
                        else:
                            st.error("Authentication failed. Invalid username or password.")
                    except requests.exceptions.ConnectionError:
                        st.error("Authentication backend offline. Ensure FastAPI is running.")
                else:
                    st.warning("Please populate both login credential fields.")

    # ------------------- MODE: REGISTER -------------------
    else:
        st.subheader("Create a new secure member profile.")
        with st.form("registration_form", clear_on_submit=True):
            reg_username = st.text_input("Choose Username:", placeholder="e.g., yanke_dev")
            reg_password = st.text_input("Choose Security Password:", type="password", placeholder="••••••••")
            reg_submitted = st.form_submit_button("Create Account Profile", type="primary")
            
            if reg_submitted:
                if reg_username.strip() and reg_password.strip():
                    try:
                        # Send registration payload to our new backend API endpoint
                        reg_response = requests.post(
                            f"{API_BASE_URL}/api/register",
                            json={"username": reg_username.strip(), "password": reg_password.strip()}
                        )
                        
                        if reg_response.status_code == 200:
                            st.success("🎉 Account created successfully! Select 'Sign In to Existing Account' above to log in.")
                        else:
                            # Catch error details from backend (e.g., username taken)
                            error_detail = reg_response.json().get("detail", "Registration failed.")
                            st.error(f"❌ {error_detail}")
                    except requests.exceptions.ConnectionError:
                        st.error("Registration backend server connection link dropped.")
                else:
                    st.warning("Please fill out both registration parameters.")

# =====================================================================
# 2. THE AUTHENTICATED PORTAL LOBBY
# =====================================================================
else:
    # Sidebar Navigation & Control Panel
    with st.sidebar:
        st.title("User Profile")
        st.write(f"**Logged in as:** {st.session_state['username']}")
        st.write(f"**Access Group:** {st.session_state['user_role'].upper()}")
        
        st.write("---")
        if st.sidebar.button("Sign Out / Lock Session", type="secondary"):
            st.session_state["authenticated"] = False
            st.session_state["username"] = ""
            st.session_state["user_role"] = ""
            st.rerun()

    # -----------------------------------------------------------------
    # ADMIN PORTAL EXECUTION VIEW
    # -----------------------------------------------------------------
    if st.session_state["user_role"] == "admin":
        st.title("📊 Executive Security Command Dashboard (Admin View)")
        st.write("Real-time telemetry, fraud risk vectors, and system database metrics analysis.")
        st.write("---")
        
        try:
            # Pull metrics directly via secure backend pipeline route
            metrics_response = requests.get(f"{API_BASE_URL}/api/admin/metrics?role=admin")
            if metrics_response.status_code == 200:
                metrics = metrics_response.json()
                
                # Render High-Level Metric KPIs
                col1, col2, col3 = st.columns(3)
                col1.metric(label="Total Registered Users", value=metrics["total_users"])
                col2.metric(label="Total Logged Scam Reports", value=metrics["total_reports"])
                col3.metric(label="Official Verified Bank Media", value=metrics["total_bank_media"])
                
                st.write("---")
                
                # Render Risk Distribution Graphs
                st.subheader("⚠️ Fraud Architecture Risk Level Distribution")
                risk_data = metrics["risk_distribution"]
                
                # Map to DataFrame for Streamlit Chart visualization
                df = pd.DataFrame(list(risk_data.items()), columns=["Risk Level", "Total Flashes"])
                st.bar_chart(df.set_index("Risk Level"))
                
                # Render Detailed Table Grid
                st.subheader("📋 System Overview Table Log")
                st.dataframe(df, use_container_width=True)
                
            else:
                st.error("Failed to authenticate secure metrics parsing route.")
        except requests.exceptions.ConnectionError:
            st.error("Backend metrics collection module offline.")

    # -----------------------------------------------------------------
    # STANDARD CUSTOMER PORTAL EXECUTION VIEW
    # -----------------------------------------------------------------
    else:
        st.title("🛡️ ABC Bank Secure Digital Assistant")
        st.write("Protecting your digital assets in real time.")
        
        tab1, tab2, tab3 = st.tabs([
            "🔍 Media Cross-Checker", 
            "🚨 Report Scam / Fraud", 
            "💬 Support Chatbot"
        ])
        
        # TAB 1: USER CROSS-CHECKING HUB
        with tab1:
            st.header("Instant Media Verification")
            st.write("Cross-check suspicious text messaging, calls, email addresses, or payment links below:")
            
            search_query = st.text_input(
                "Enter Identity Signature:", 
                placeholder="e.g., 08001234567, support@abcbank.com, https://www.abcbank.com",
                key="customer_verify_input"
            )
            
            if st.button("Execute Verification Scan", type="primary", key="cust_verify_btn"):
                if search_query.strip():
                    try:
                        res = requests.post(f"{API_BASE_URL}/api/verify", json={"identity_to_check": search_query.strip()})
                        if res.status_code == 200:
                            verdict = res.json()["verification_status"]
                            
                            st.markdown("### **Verification Analysis Status:**")
                            if "Verified Official Bank Media" in verdict:
                                st.success(f"🟢 {verdict}")
                                st.info("This is an official channel. It is fully authenticated and safe for banking activity transactions.")
                            elif "Reported Scam/Fraudulent Media" in verdict:
                                st.error(f"🔴 {verdict}")
                                st.warning("🚨 EMERGENCY ALERT: This identity has been blacklisted as an active fraud threat. Terminate communications instantly!")
                            else:
                                st.warning(f"🟡 {verdict}")
                                st.info("Caution: No baseline history found for this identity in our platform database. Practice high defensive alertness.")
                    except requests.exceptions.ConnectionError:
                        st.error("Verification connection link dropped.")
                else:
                    st.warning("Please specify an input indicator signature.")

        # TAB 2: SUSPICIOUS REPORT SUBMISSION FORM
        with tab2:
            st.header("File an Emergency Fraud Report")
            st.write("Help protect the banking network. Submitting an entry instantly updates our global lookups.")
            
            with st.form("cust_scam_report_form", clear_on_submit=True):
                m_type = st.selectbox("Medium Context:", ["Phone Number", "Website URL", "Email Address", "SMS Sender ID"])
                identity_sig = st.text_input("Identity Signature:", placeholder="e.g., 08099991111 or fakebank-update.xyz")
                msg_body = st.text_area("Suspicious Text Content / Context details:")
                
                submit_report_btn = st.form_submit_button("Submit Secure Report & Lock Database")
                
                if submit_report_btn:
                    if identity_sig.strip() and msg_body.strip():
                        m_type_clean = m_type.lower().replace(" ", "_")
                        try:
                            res = requests.post(
                                f"{API_BASE_URL}/api/report",
                                json={"media_type": m_type_clean, "sender_identity": identity_sig.strip(), "message_content": msg_body.strip()}
                            )
                            if res.status_code == 200:
                                analysis = res.json()["analysis"]
                                st.success("✅ Secure Report Logged Successfully.")
                                st.info(f"🛡️ **System Instant Assessment:** {analysis['risk_level']} (Score: {analysis['risk_score']})")
                            else:
                                st.error("Failed to transmit reporting matrix metadata packets.")
                        except requests.exceptions.ConnectionError:
                            st.error("Reporting sync channel dropped.")
                    else:
                        st.warning("Ensure all verification report attributes are filled.")

        # TAB 3: CUSTOMER CHAT MODULE
        # =====================================================================
        # UPDATED TAB 3: CHATGPT-STYLE CUSTOMER CHAT MODULE
        # =====================================================================
        with tab3:
            st.header("Banking Support Assistant")
            st.write("Talk to our digital assistant about general security guidelines, account inquiries, or system operations.")
            
            # 1. Initialize Chat History Memory inside Session State if it doesn't exist
            if "chat_history" not in st.session_state:
                st.session_state["chat_history"] = [
                    {"role": "assistant", "content": "Welcome to ABC Bank! How can I assist you today? 😊"}
                ]
                
            # 2. Render all past messages from history so they never disappear
            for message in st.session_state["chat_history"]:
                with st.chat_message(message["role"]):
                    st.write(message["content"])
                    
            # 3. Render the ChatGPT-style bottom input box
            user_chat_input = st.chat_input("Message ABC Bank Assistant...", key="chatgpt_input_box")
            
            # 4. Handle logic when the user types a message and hits Enter
            if user_chat_input:
                # Appending user's question to live memory layout instantly
                st.session_state["chat_history"].append({"role": "user", "content": user_chat_input})
                
                # Render the user's new message bubble right away
                with st.chat_message("user"):
                    st.write(user_chat_input)
                    
                # 5. Connect to FastAPI Backend to fetch the response
                try:
                    res = requests.post(
                        f"{API_BASE_URL}/api/chat", 
                        json={"message": user_chat_input.strip()}
                    )
                    
                    if res.status_code == 200:
                        bot_reply = res.json()["reply"]
                        
                        # Render the bot's response bubble
                        with st.chat_message("assistant"):
                            st.write(bot_reply)
                            
                        # Save the bot's reply into history so it stays next time the app loads
                        st.session_state["chat_history"].append({"role": "assistant", "content": bot_reply})
                        
                        # Force a clean rerun to anchor everything perfectly
                        st.rerun()
                    else:
                        st.error("Chat routing engine connection timed out.")
                except requests.exceptions.ConnectionError:
                    st.error("Chat routing engine connection timed out.")