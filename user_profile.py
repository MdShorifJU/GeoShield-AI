import streamlit as st


def show_user_profile():
    # ======================================
    # MODERN PROFILE CSS
    # ======================================
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }

    /* Profile Hero Banner */
    .profile-hero {
        background: radial-gradient(circle at 88% 20%, rgba(56, 189, 248, 0.25) 0%, transparent 45%),
                    linear-gradient(135deg, #071324 0%, #0F294A 55%, #164272 100%);
        border: 1px solid rgba(125, 211, 252, 0.2);
        border-radius: 22px;
        padding: 28px 32px;
        margin-bottom: 24px;
        display: flex;
        align-items: center;
        gap: 24px;
        box-shadow: 0 18px 36px -16px rgba(7, 19, 36, 0.6);
    }

    .profile-avatar {
        width: 82px;
        height: 82px;
        min-width: 82px;
        border-radius: 20px;
        background: linear-gradient(135deg, #0284C7 0%, #2563EB 100%);
        border: 2px solid rgba(125, 211, 252, 0.45);
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 32px;
        font-weight: 800;
        color: #FFFFFF;
        box-shadow: 0 10px 22px -6px rgba(37, 99, 235, 0.55);
    }

    .profile-meta {
        flex: 1;
    }

    .profile-name {
        font-size: 26px;
        font-weight: 800;
        color: #FFFFFF;
        margin: 0 0 4px 0;
        letter-spacing: -0.02em;
    }

    .profile-email {
        font-size: 14px;
        color: #CBD5E1;
        margin: 0 0 12px 0;
    }

    .profile-badges {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
    }

    .p-badge {
        font-size: 12px;
        font-weight: 700;
        padding: 4px 12px;
        border-radius: 999px;
        background: rgba(56, 189, 248, 0.14);
        border: 1px solid rgba(56, 189, 248, 0.35);
        color: #7DD3FC;
    }

    .p-badge-success {
        background: rgba(16, 185, 129, 0.16);
        border-color: rgba(16, 185, 129, 0.4);
        color: #34D399;
    }

    .p-badge-warn {
        background: rgba(245, 158, 11, 0.16);
        border-color: rgba(245, 158, 11, 0.4);
        color: #FBBF24;
    }

    /* Section Card Heading */
    .section-title-box {
        margin: 10px 0 14px 0;
    }

    .section-title-box h3 {
        font-size: 19px;
        font-weight: 700;
        margin: 0 0 3px 0;
    }

    .section-title-box p {
        font-size: 13.5px;
        color: #94A3B8;
        margin: 0;
    }

    /* Form Box */
    div[data-testid="stForm"] {
        border: 1px solid rgba(148, 163, 184, 0.22);
        border-radius: 18px;
        padding: 24px;
        background: rgba(148, 163, 184, 0.04);
    }

    /* Form Submit Button */
    div[data-testid="stFormSubmitButton"] > button {
        background: linear-gradient(135deg, #0284C7 0%, #2563EB 100%) !important;
        color: #FFFFFF !important;
        border: none !important;
        height: 48px !important;
        border-radius: 12px !important;
        font-weight: 700 !important;
        font-size: 15px !important;
        margin-top: 8px !important;
        transition: all 0.2s ease !important;
    }

    div[data-testid="stFormSubmitButton"] > button:hover {
        transform: translateY(-1px) !important;
        box-shadow: 0 10px 22px -8px rgba(37, 99, 235, 0.6) !important;
    }

    /* Account Info Cards */
    .acc-card {
        background: rgba(148, 163, 184, 0.05);
        border: 1px solid rgba(148, 163, 184, 0.2);
        border-radius: 16px;
        padding: 18px 20px;
    }

    .acc-label {
        font-size: 11.5px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: #94A3B8;
        margin-bottom: 6px;
    }

    .acc-value {
        font-size: 19px;
        font-weight: 800;
    }
    </style>
    """, unsafe_allow_html=True)

    # ======================================
    # DEFAULT PROFILE DATA
    # ======================================
    if "user_profile" not in st.session_state:
        st.session_state.user_profile = {
            "name": "",
            "email": "",
            "phone": "",
            "location": "Dhaka",
            "role": "User"
        }

    profile = st.session_state.user_profile
    is_complete = bool(profile["name"] and profile["email"])

    display_name = profile["name"] if profile["name"] else "New User"
    display_email = profile["email"] if profile["email"] else "Complete your profile to receive regional alerts"
    initials = (
        "".join([part[0].upper() for part in profile["name"].split()[:2]])
        if profile["name"].strip()
        else "👤"
    )

    status_badge = (
        '<span class="p-badge p-badge-success">✓ Profile Completed</span>'
        if is_complete else
        '<span class="p-badge p-badge-warn">● Incomplete Profile</span>'
    )

    # ======================================
    # PROFILE HERO CARD
    # ======================================
    st.markdown(f"""
    <div class="profile-hero">
        <div class="profile-avatar">{initials}</div>
        <div class="profile-meta">
            <h1 class="profile-name">{display_name}</h1>
            <p class="profile-email">{display_email}</p>
            <div class="profile-badges">
                <span class="p-badge">🛡️ {profile["role"]}</span>
                <span class="p-badge">📍 {profile["location"]} Division</span>
                {status_badge}
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ======================================
    # EDIT PROFILE FORM (2-COLUMN GRID)
    # ======================================
    st.markdown("""
    <div class="section-title-box">
        <h3>📝 Personal Information</h3>
        <p>Update your contact details and primary monitoring division.</p>
    </div>
    """, unsafe_allow_html=True)

    locations = [
        "Dhaka", "Chattogram", "Sylhet",
        "Rajshahi", "Khulna", "Barishal",
        "Rangpur", "Mymensingh", "Other"
    ]
    current_loc_idx = locations.index(profile["location"]) if profile["location"] in locations else 0

    with st.form("user_profile_form"):
        col_left, col_right = st.columns(2)

        with col_left:
            name = st.text_input(
                "Full Name",
                value=profile["name"],
                placeholder="Enter your full name"
            )
            phone = st.text_input(
                "Phone Number",
                value=profile["phone"],
                placeholder="+8801XXXXXXXXX"
            )

        with col_right:
            email = st.text_input(
                "Email Address",
                value=profile["email"],
                placeholder="example@gmail.com"
            )
            location = st.selectbox(
                "Primary Division / Location",
                locations,
                index=current_loc_idx
            )

        submitted = st.form_submit_button(
            "💾 Save Profile Changes",
            use_container_width=True
        )

        if submitted:
            if not name.strip():
                st.warning("⚠️ Please enter your full name.")
            elif not email.strip() or "@" not in email:
                st.warning("⚠️ Please enter a valid email address.")
            else:
                st.session_state.user_profile = {
                    "name": name.strip(),
                    "email": email.strip(),
                    "phone": phone.strip(),
                    "location": location,
                    "role": profile.get("role", "User")
                }
                st.success("✅ Profile updated successfully!")
                st.rerun()

    st.write("")

    # ======================================
    # ACCOUNT OVERVIEW CARDS
    # ======================================
    st.markdown("""
    <div class="section-title-box">
        <h3>⚙️ Account Summary</h3>
        <p>Current workspace status and alert coverage details.</p>
    </div>
    """, unsafe_allow_html=True)

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(f"""
        <div class="acc-card">
            <div class="acc-label">Account Role</div>
            <div class="acc-value">🛡️ {profile["role"]}</div>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown(f"""
        <div class="acc-card">
            <div class="acc-label">Alert Region</div>
            <div class="acc-value">📍 {profile["location"]}</div>
        </div>
        """, unsafe_allow_html=True)

    with c3:
        status_text = "🟢 Completed" if is_complete else "🟡 Incomplete"
        st.markdown(f"""
        <div class="acc-card">
            <div class="acc-label">Profile Status</div>
            <div class="acc-value">{status_text}</div>
        </div>
        """, unsafe_allow_html=True)