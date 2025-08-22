# 🌾 AgriSense: Smart Agriculture Data Monitoring & Crop Advisory

AgriSense is an **interactive Streamlit dashboard** designed to help farmers make **data-driven decisions** about crop selection, yield optimization, and profitability — powered by real-time weather insights.

---

## ✨ Features
- 🔐 **Login System** (Admin & Farmer roles)
- 🌐 **Live Weather Info** (OpenWeatherMap API)
- 🌱 **Crop Advisory** (Top crop recommendations + risk alerts)
- 📊 **Agricultural Insights** (yields, fertilizer efficiency, humidity)
- 💰 **Profit Estimator** (costs, revenue, profit with charts)
- 📚 **Crop Encyclopedia** (descriptions + images)
- 📥 **Download Recommendations as CSV**

---

## 📂 Project Structure
```
AgriSense/
│── app.py                         # Main Streamlit app
│── agrisense_crop_data_final.csv  # Dataset
│── requirements.txt               # Dependencies
│── .gitignore                     # Ignore secrets
│── README.md                      # Documentation
```

---

## ⚙️ Setup & Installation

### 1️⃣ Clone Repository
```bash
git clone https://github.com/devcode702/agrisense.git
cd agrisense
```

### 2️⃣ Create Virtual Environment (Optional but recommended)
```bash
python -m venv venv
source venv/bin/activate   # Mac/Linux
venv\Scripts\activate      # Windows
```

### 3️⃣ Install Dependencies
```bash
pip install -r requirements.txt
```

### 4️⃣ Run App
```bash
streamlit run app.py
```

---

## 🔑 API Key Setup
This project uses **OpenWeatherMap API**.  
In **Streamlit Cloud** or locally, set your API key securely:

- **Local Setup**: Create a `secrets.toml` file (not included in repo):
  ```toml
  WEATHER_API_KEY = "your_api_key_here"
  ```

- **Streamlit Cloud**: Go to **App Settings → Secrets** and paste:
  ```toml
  WEATHER_API_KEY="your_api_key_here"
  ```

---

## 👩‍💻 Developers
- **Nisha Kumari** – [GitHub](https://github.com/devcode702) | Email: nisakumari1105@gmail.com  
- **Astha Kashyap** – [GitHub](https://github.com/asthakashyap) | Email:asthakth@gmail.com
🎓 College: Dr. A.P.J. Abdul Kalam Women’s Institute of Technology, Bihar  

---

## 📝 License
MIT License – free to use & modify with credit.
