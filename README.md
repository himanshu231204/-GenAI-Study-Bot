
# 📚 GenAI Study Bot — AI Powered Study Assistant

<p align="center">
  <img src="assets/logo.png" width="180"/>
</p>

<h1 align="center">GenAI Study Bot</h1>


### Built with **Gemini API, Streamlit, Python, and PIL**

GenAI Study Bot is your all-in-one study assistant that uses Google Gemini (2.0) to generate study plans, summarize PDFs, create flashcards, export them as PNGs, and even quiz you interactively.
The app helps students prepare faster and smarter through AI-powered tools—all running locally with a clean and modern UI.

---

## ✨ Features

### 🧠 **AI Flashcards (Quiz Mode)**

* Automatically generate flashcards from PDFs
* Manually create your own flashcards
* Flip animation (3D) flashcard UI
* Quiz mode → sees **one card at a time** (fastest)
* Mark **“I knew it”** / **“I didn’t know”**
* Auto-shuffle
* Tracks correctness
* Download **PNG flashcards** individually
* Download **all flashcards as ZIP** (PNG)

---
📸 App Screenshots
🏠 Home + Planner
<p align="center"> <img src="assets/screenshot_home.png" width="85%" style="border-radius:12px;box-shadow:0 4px 18px rgba(0,0,0,0.4);"> </p>
📄 PDF Summarizer
<p align="center"> <img src="assets/screenshot_pdf.png" width="85%" style="border-radius:12px;box-shadow:0 4px 18px rgba(0,0,0,0.4);"> </p>
🧠 Flashcards — Quiz Mode
<p align="center"> <img src="assets/screenshot_flashcards.png" width="85%" style="border-radius:12px;box-shadow:0 4px 18px rgba(0,0,0,0.4);"> </p>
💬 Chat with Gemini
<p align="center"> <img src="assets/screenshot_chat.png" width="85%" style="border-radius:12px;box-shadow:0 4px 18px rgba(0,0,0,0.4);"> </p>
⏱️ Pomodoro Timer
<p align="center"> <img src="assets/screenshot_pomodoro.png" width="85%" style="border-radius:12px;box-shadow:0 4px 18px rgba(0,0,0,0.4);"> </p>
📊 Analytics Dashboard
<p align="center"> <img src="assets/screenshot_analytics.png" width="85%" style="border-radius:12px;box-shadow:0 4px 18px rgba(0,0,0,0.4);"> </p>

---

### 📄 **AI PDF Summarizer**

* Upload any PDF (notes, books, PYQs)
* Extracts the text
* Gemini generates:

  * Short summaries
  * Bullet points
  * Key concepts
* Also able to create flashcards from PDFs

---

### 🗓 **7-Day AI Study Planner**

Give your:

* Subjects
* Hours / day
* Weak topics

→ AI generates a **detailed 7-day study plan** using Gemini.

---

### 💬 **Chat With Gemini**

Built-in mini chat box to:

* ask doubts
* get explanations
* get code help
* or clarify any topic

Works like a simple ChatGPT inside the app.

---

### 🎨 **Beautiful Dark / Light Theme Toggle**

* Smooth, instant UI theme switch
* Flip cards, navbar, buttons adapt instantly

---

### ⏱ **Pomodoro Timer**

* Set study duration
* Real-time countdown
* Auto-save session
* Confetti animation on completion 🎉

---

### 📊 **Study Analytics**

Shows:

* Total pomodoro sessions
* Total minutes
* Timeline (DataFrame)
* Tracks your study progress

---

## 🛠️ Tech Stack

| Component           | Technology                     |
| ------------------- | ------------------------------ |
| Frontend            | Streamlit                      |
| AI Model            | Google Gemini API              |
| Database            | SQLite (very fast, local)      |
| Flashcard Export    | PIL / Pillow                   |
| PDF Text Extraction | PyPDF / pdfminer               |
| Layout              | Custom CSS (Dark/Light Themes) |

---

## 📁 Project Structure

```
genai_study_bot/
│
├── backend/
│   ├── db.py               # SQLite operations
│   ├── gemini_client.py    # Gemini API calls (text + embeddings)
│   ├── pdf_reader.py       # PDF extraction
│   ├── prompts.py          # Planner & summary prompts
│   └── __init__.py
│
├── frontend/
│   └── app.py              # Main Streamlit application
│
├── README.md
└── requirements.txt
```

---

## 🚀 How to Run Locally

### **1. Create Virtual Environment**

```bash
python -m venv venv
```

### **2. Activate venv**

Windows:

```bash
venv\Scripts\activate
```

Linux/Mac:

```bash
source venv/bin/activate
```

### **3. Install Dependencies**

```bash
pip install -r requirements.txt
```

### **4. Add your Gemini API key**

Create a `.env` file:

```
GEMINI_API_KEY=your_api_key_here
```

### **5. Run the App**

```bash
streamlit run frontend/app.py
```

---



## 🧩 Future Enhancements

* Voice Chat with Gemini (Jarvis Mode)
* MCQ Generator
* Daily streak and leaderboard
* Deck tagging system
* Cloud sync (Supabase / Firebase)

---

## 🤝 Contributing

Pull requests are welcome.
Open an issue if you want a new feature.

---

## ⭐ Show Some Love

If you found this useful, give the repo a **star ⭐**—it motivates development!

---


