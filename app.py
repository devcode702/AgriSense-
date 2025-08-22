import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import requests

# --- LOGIN PAGE SETUP ---
def check_login():
    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False
    if "username" not in st.session_state:
        st.session_state.username = ""

    if not st.session_state.logged_in:
        with st.form("login_form"):
            st.title("🔐 AgriSense Login")
            username = st.text_input("Username").strip().lower()
            password = st.text_input("Password", type="password").strip()
            submitted = st.form_submit_button("Login")

            # 🔐 Valid usernames and passwords
            valid_users = {
                "nisha": {"password": "agrisense25", "role": "admin"},
                "astha": {"password": "team2025", "role": "admin"},
                "farmer": {"password": "agri123", "role": "user"}
            }

            if submitted:
                if username in valid_users and password == valid_users[username]["password"]:
                    st.session_state.logged_in = True
                    st.session_state.username = username
                    st.session_state.role = valid_users[username]["role"]
                    st.success(f"✅ Welcome, {username.title()}!")
                    st.rerun()
                else:
                    st.error("❌ Invalid username or password.")
        return False
    return True


# Load dataset
df = pd.read_csv("agrisense_crop_data_final.csv")

# App config
st.set_page_config(page_title="AgriSense - Smart Agriculture Advisory", layout="wide")

# Check login before running the rest of the app
if not check_login():
    st.stop()

# Title
st.markdown("<h1 style='background: linear-gradient(90deg, #00c896, #0fffc1); -webkit-background-clip: text; color: transparent; text-transform:uppercase;'>🌾 AGRISENSE: SMART AGRICULTURE DATA MONITORING & CROP ADVISORY</h1>", unsafe_allow_html=True)

# Styling
st.markdown("""
<style>
    .stApp {
        background: linear-gradient(135deg, #0e1117, #1c1f27);
        color: white;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: #242b35;
        border: none;
        border-radius: 6px;
        padding: 10px 16px;
        margin: 0 4px;
        font-weight: 600;
        color: white;
    }
    .stTabs [data-baseweb="tab"]:hover {
        background-color: #39424f;
        box-shadow: 0 0 6px #00c896;
    }
    h2, h3, h4, h5 {
        color: #00ccff;
    }
    section[data-testid="stSidebar"] {
        background-color: #161a23;
        color: white;
    }
</style>
""", unsafe_allow_html=True)


# Sidebar
st.sidebar.header("📥 Farmer Input")
region = st.sidebar.selectbox("Select Region", sorted(df['Region'].unique()))
soil = st.sidebar.selectbox("Select Soil Type", sorted(df['Soil_Type'].unique()))
st.sidebar.markdown("### 🌦️ Enter Approximate Local Conditions")
temp = st.sidebar.slider("Avg. Temperature (°C)", 10, 45, 30)
rain = st.sidebar.slider("Avg. Rainfall (mm)", 200, 2500, 1000)

# Logout option
st.sidebar.markdown("---")
st.sidebar.markdown(f"👤 Logged in as: **{st.session_state.username.title()}** ({st.session_state.role})")
if st.sidebar.button("🔓 Logout"):
    st.session_state.logged_in = False
    st.session_state.username = ""
    st.rerun()


# Crop scoring
def score_crops(data, temp, rain):
    data["Score"] = 100 - (
        abs(data["Avg_Temperature_C"] - temp) * 1.5 +
        abs(data["Avg_Rainfall_mm"] - rain) * 0.05
    )
    return data.sort_values(by="Score", ascending=False)


# Tabs
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "🌐 Live Weather",
    "🌱 Crop Advisory",
    "📊 Insights",
    "💰 Profit Estimator",
    "📚 Crop Encyclopedia",
    "📌 Credits"
])

# ---------------- TAB 1 ----------------
with tab1:
    st.subheader("🌐 Live Weather Info")

    # Safe API key handling
    try:
        api_key = st.secrets["WEATHER_API_KEY"]
    except Exception:
        api_key = None

    if not api_key:
        st.warning("⚠️ Weather API key not found. Please add it in `.streamlit/secrets.toml` (locally) or in Streamlit Cloud Secrets.")
    else:
        def get_weather(city):
            base_url = "https://api.openweathermap.org/data/2.5/weather"
            params = {'q': city, 'appid': api_key, 'units': 'metric'}
            try:
                response = requests.get(base_url, params=params)
                response.raise_for_status()
                return response.json()
            except requests.exceptions.RequestException as e:
                st.error(f"❌ Weather API Error: {str(e)}")
                return None

        city = st.text_input("Enter City", "Darbhanga")
        if city:
            weather_data = get_weather(city)
            if weather_data:
                st.success(f"""
                **Current Weather in {city.title()}:**
                - 🌡️ Temperature: {weather_data['main']['temp']}°C  
                - 💧 Humidity: {weather_data['main']['humidity']}%  
                - 🌬️ Wind: {weather_data['wind']['speed']} m/s  
                - ☁️ Conditions: {weather_data['weather'][0]['description'].title()}
                """)
            else:
                st.warning("No weather data returned. Check API key or city name.")
        else:
            st.info("Please enter a city name")

# ---------------- TAB 2 ----------------
with tab2:
    df_filtered = df[(df['Region'] == region) & (df['Soil_Type'] == soil)].copy()
    recommended = score_crops(df_filtered, temp, rain).head(3)

    if not recommended.empty:
        st.subheader("🌱 Recommended Crops Based on Your Input")
        st.table(recommended[['Crop', 'Yield_tons_per_hectare', 'Recommended_Month', 'Score']])
    else:
        st.warning("No crops matched your selection. Try different inputs.")

    st.markdown("---")

    st.subheader("⚠️ Environmental Risk Alerts")
    if temp > 30 and df_filtered['Humidity_percent'].mean() > 80:
        st.error("High temperature + humidity detected — ⚠️ Risk of fungal diseases!")
    elif rain > df_filtered['Flood_Risk_mm'].mean():
        st.warning("Excessive rainfall detected — ⚠️ Flood risk for some crops.")
    else:
        st.success("Conditions seem stable for cultivation.")

# ---------------- TAB 3 ----------------
with tab3:
    st.subheader("📊 Agricultural Insights")
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**Average Yield per Crop (tons/hectare)**")
        fig, ax = plt.subplots()
        df.groupby('Crop')['Yield_tons_per_hectare'].mean().sort_values().plot(kind='barh', color='green', ax=ax)
        st.pyplot(fig)

        st.markdown("**Top 5 Crops by Fertilizer Efficiency (Yield/Fertilizer)**")
        df['Efficiency'] = df['Yield_tons_per_hectare'] / df['Fertilizer_kg_per_hectare']
        top_eff = df[['Crop', 'Efficiency']].drop_duplicates().sort_values(by='Efficiency', ascending=False).head(5)
        st.table(top_eff.set_index('Crop'))

    with col2:
        st.markdown("**Fertilizer Usage vs. Yield**")
        fig2, ax2 = plt.subplots()
        ax2.scatter(df['Fertilizer_kg_per_hectare'], df['Yield_tons_per_hectare'], color='orange')
        ax2.set_xlabel("Fertilizer (kg/hectare)")
        ax2.set_ylabel("Yield (tons/hectare)")
        ax2.set_title("Efficiency Chart")
        st.pyplot(fig2)

        st.markdown("**Average Humidity by Region**")
        fig3, ax3 = plt.subplots()
        df.groupby('Region')['Humidity_percent'].mean().sort_values().plot(kind='barh', color='skyblue', ax=ax3)
        ax3.set_xlabel("Humidity (%)")
        st.pyplot(fig3)

# ---------------- TAB 4 ----------------
with tab4:
    if 'recommended' in locals() and not recommended.empty:
        st.subheader("💰 Crop Cost & Profit Estimator")

        selected_crop = st.selectbox("Select a recommended crop to estimate profit", recommended['Crop'].values)
        market_price = st.number_input("Market Price per ton (₹)", min_value=1000, max_value=50000, value=15000)
        seed = st.number_input("Seed Cost (₹)", min_value=0, value=3000)
        fert = st.number_input("Fertilizer Cost (₹)", min_value=0, value=2500)
        labor = st.number_input("Labor + Equipment Cost (₹)", min_value=0, value=4000)

        selected_yield = recommended[recommended['Crop'] == selected_crop]['Yield_tons_per_hectare'].values[0]
        revenue = selected_yield * market_price
        cost = seed + fert + labor
        profit = revenue - cost

        st.markdown(f"**📈 Expected Yield:** {selected_yield:.2f} tons/hectare")
        st.markdown(f"**💵 Revenue:** ₹{revenue:,.0f}")
        st.markdown(f"**🧾 Cost:** ₹{cost:,.0f}")
        st.markdown(f"**✅ Profit:** ₹{profit:,.0f}")

        month = recommended[recommended['Crop'] == selected_crop]['Recommended_Month'].values[0]
        st.info(f"💡 Tip: Consider sowing {selected_crop} between {month} in {region} for best results.")

        st.markdown("**📊 Cost Distribution Pie Chart**")
        labels = ['Seeds', 'Fertilizer', 'Labor']
        sizes = [seed, fert, labor]
        fig4, ax4 = plt.subplots()
        ax4.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90)
        ax4.axis('equal')
        st.pyplot(fig4)

# ---------------- TAB 5 ----------------
with tab5:
    st.subheader("📚 Crop Encyclopedia")
    crop_info = {
        "Wheat": {"desc": "Best grown in alluvial soil with moderate temperature. Needs 20–25 °C.", "img": "https://images.pexels.com/photos/701305/pexels-photo-701305.jpeg"},
        "Rice": {"desc": "Requires high rainfall and loamy soil. Water-intensive.", "img": "https://as1.ftcdn.net/v2/jpg/02/28/76/20/1000_F_228762020_md5J7oyDKx8ydqrGyN4Pe173n9j51dQe.jpg"},
        "Cotton": {"desc": "Grows well in black soil. Needs dry and sunny weather.", "img": "https://as1.ftcdn.net/v2/jpg/06/84/31/80/1000_F_684318013_1AeWQiVaehxuRi8xf7gylr93qf7xzixW.jpg"},
        "Sugarcane": {"desc": "Needs clay or alluvial soil, high water, and warm temperatures.", "img": "https://as2.ftcdn.net/v2/jpg/13/23/11/11/1000_F_1323111136_VYLY4SemDG4Koq9ICcdlUZs0nwAKtyFt.jpg"},
        "Maize": {"desc": "Prefers well-drained fertile soil and moderate climate.", "img": "https://as1.ftcdn.net/v2/jpg/05/43/33/90/1000_F_543339060_47tywFrfEyj9NdrZEw0DVxDSnBPHw5Jn.jpg"},
        "Barley": {"desc": "Cold-resistant crop. Needs cool dry weather.", "img": "https://as2.ftcdn.net/v2/jpg/12/48/20/49/1000_F_1248204907_hNspxvrmFYGZ7Wupavz69l8Nk0iwOgkt.jpg"},
        "Tea": {"desc": "Grows in laterite or acidic soils with heavy rainfall. Shade-friendly.", "img": "https://as1.ftcdn.net/v2/jpg/01/85/79/02/1000_F_185790201_U7TqzJNdZHOf7cYGf7lR8PN5MfaIWYMr.jpg"},
        "Pulses": {"desc": "Grow in varied conditions. Improve soil fertility.", "img": "https://as1.ftcdn.net/v2/jpg/06/31/78/26/1000_F_631782624_PjYLLKiGaRopj2ppVC1zujT5Dnm9hi8i.jpg"}
    }

    search_crop = st.text_input("🔍 Search for a crop (e.g. Wheat, Rice)", placeholder="Start typing...")
    filtered_info = {crop: data for crop, data in crop_info.items() if search_crop.lower() in crop.lower()} if search_crop else crop_info

    for crop, data in filtered_info.items():
        with st.expander(f"ℹ️ {crop}"):
            st.image(data["img"], width=400, caption=f"{crop}")
            st.markdown(f"**Description:** {data['desc']}")

    st.markdown("---")
    st.markdown("**⬇️ Download Recommended Crops as CSV**")
    if 'recommended' in locals() and not recommended.empty:
        csv_data = recommended[['Crop', 'Yield_tons_per_hectare', 'Recommended_Month', 'Score']].to_csv(index=False).encode('utf-8')
        st.download_button("📥 Download CSV", data=csv_data, file_name="recommended_crops.csv", mime="text/csv")

# ---------------- TAB 6 ----------------
with tab6:
    st.markdown("### 📌 Credits")
    st.success("This dashboard was proudly designed and developed by **Nisha Kumari** & **Astha Kashyap** as part of their Final Year Project 2025.")

    st.markdown("""
    #### 👩‍🌾 Project Theme
    _AgriSense: Smart Agriculture Data Monitoring & Advisory_  
    Aimed at empowering farmers through intuitive data visualization, crop recommendations, and profit estimators tailored for diverse soil and climate conditions.

    #### 💡 Technologies Used
    - Python 🐍  
    - Streamlit 💻  
    - Pandas & Matplotlib 📊  
    - OpenWeatherMap API ☁️  
    - Custom CSS for styling 🎨

    #### 🎯 Vision
    _To bridge the gap between accessible data and informed farming decisions by combining technology with regional agricultural expertise._

    #### 📬 Contact
    - **Nisha Kumari**
        - Email: nisakumari1105@gmail.com  
        - GitHub: [github.com/devcode702](https://github.com/devcode702)  
    - **Astha Kashyap**
        - Email: asthakashyap@example.com  
        - GitHub: [github.com/asthakashyap](https://github.com/asthakashyap)  
    - 🎓 College: Dr. A.P.J. Abdul Kalam Women's Institute of Technology, Bihar
    """)

    st.markdown("🔖 *Thank you for using AgriSense. We hope it grows alongside your fields!* 🌾")

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #bbbbbb; font-size: 14px;'>
    © 2025 AgriSense Dashboard | Developed with ❤️ by <strong>Nisha Kumari</strong> & <strong>Astha Kashyap</strong><br>
    Helping farmers grow smarter, one insight at a time 🌱
</div>
""", unsafe_allow_html=True)
