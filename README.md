# 🤖 AI Programming Assistant for Students

A professional, full-stack AI chatbot designed specifically to help students learn programming. Built with **FastAPI**, **React**, and **Ollama**, featuring a premium glassmorphism UI, secure authentication, and persistent chat history.

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-05998B?style=flat&logo=FastAPI&logoColor=white)
![React](https://img.shields.io/badge/React-20232A?style=flat&logo=react&logoColor=61DAFB)
![SQLite](https://img.shields.io/badge/SQLite-07405E?style=flat&logo=sqlite&logoColor=white)

## ✨ Key Features

### 🎓 Expert Programming Tutor
- **Student-Focused**: Provides concise, beginner-friendly explanations of complex coding concepts.
- **Code First**: Automatically formats code snippets in professional dark-themed markdown blocks.
- **Copy-to-Clipboard**: One-click code copying with visual feedback.
- **Strict Persona**: Focused exclusively on programming assistance to keep students on track.

### 🛡️ Secure User Accounts
- **JWT Authentication**: Secure login and registration system.
- **Password Hashing**: Industry-standard encryption using Bcrypt.
- **Session Management**: Persistent sessions and automatic logout on token expiration.

### 🗄️ Database & History
- **Chat Persistence**: All conversations are stored in a local SQLite database.
- **Multi-Session**: Create, select, and delete multiple chat sessions from the sidebar.
- **Message IDs**: Unique tracking for every message to enable advanced features like feedback.

### 🎨 Premium UI/UX
- **Glassmorphism Design**: Cinematic interface with blurred panels and vibrant gradients.
- **Moving Galaxy Background**: Dynamic, animated starfield background for the auth page.
- **Interactive Feedback**: Thumbs up/down system for rating AI responses.
- **Stop Control**: Interrupt long AI responses instantly with the "Stop Response" button.

### 🌐 Advanced Intelligence
- **Local LLM**: Powered by `qwen2.5:0.5b` via Ollama for fast, private inference.
- **Web Search Integration**: Optionally fetch live documentation and search results via DuckDuckGo.

---

## 🛠️ Tech Stack

- **Backend**: FastAPI (Python)
- **Frontend**: React (JavaScript)
- **Database**: SQLite with SQLAlchemy ORM
- **Auth**: JWT (JSON Web Tokens)
- **LLM**: Ollama (qwen2.5)
- **Styling**: Vanilla CSS (Modern CSS3)

---

## 🚀 Getting Started

### Prerequisites
- [Python 3.8+](https://www.python.org/)
- [Node.js & npm](https://nodejs.org/)
- [Ollama](https://ollama.com/) (installed and running)

### 1. Setup Backend
```bash
cd app
pip install -r requirements.txt
# Ensure Ollama is running and pull the model
ollama pull qwen2.5:0.5b
# Start the server
uvicorn main:app --reload
```

### 2. Setup Frontend
```bash
cd ../chatbot-frontend
npm install
npm run start
```

---

## 📸 UI Preview

- **Login**: Moving Galaxy backgrounds with secure auth form.
- **Chat**: Code blocks with syntax highlighting and copy buttons.
- **Feedback**: 👍/👎 buttons on every response.
- **Sidebar**: Chat history management and User Profile.

---

## 📄 License
This project is licensed under the MIT License - see the LICENSE file for details.

---
Created with ❤️ by **Farooq Azam**
