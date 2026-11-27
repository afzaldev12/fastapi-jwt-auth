# FastAPI JWT Authentication System

A backend authentication project developed using **Python and FastAPI**. This project implements user registration, secure password hashing, login authentication, and JWT-based authentication. It uses SQLite for database management and demonstrates the fundamentals of building secure backend applications.

## 🚀 Features

- User Registration
- Secure Password Hashing
- User Login Authentication
- Input Validation using Pydantic
- SQLite Database Integration
- JWT Access Token Generation
- Protected API Endpoints
- Error Handling and Credential Validation

## 🛠️ Technologies Used

- **Python** – Backend programming language
- **FastAPI** – Modern Python web framework
- **SQLite** – Database management
- **Pydantic** – Data validation
- **JWT** – Token-based authentication
- **Uvicorn** – ASGI server
- **Passlib / Password Hashing** – Secure password storage

## 📁 Project Structure

```text
fastapi-jwt-auth/
│
├── main.py
├── users.db
├── requirements.txt
├── .env
└── README.md
```

*Note: Update the project structure above to match your actual repository files.*

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/afzalamin/fastapi-jwt-auth.git
```

### 2. Navigate to the Project Directory

```bash
cd fastapi-jwt-auth
```

### 3. Create a Virtual Environment

```bash
python -m venv .venv
```

### 4. Activate the Virtual Environment

**Windows:**
```bash
.venv\Scripts\activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the Application

```bash
uvicorn main:app --reload
```

## 🌐 API Documentation

Once the application is running, access the interactive API documentation:

- **Swagger UI:** http://127.0.0.1:8000/docs
- **ReDoc:** http://127.0.0.1:8000/redoc

## 🔐 Authentication Workflow

1. Register a new user.
2. Store the user's credentials securely.
3. Hash the password before saving it.
4. Authenticate users through login.
5. Generate a JWT access token.
6. Use the token to access protected endpoints.

## 🎯 Project Objectives

- Understand FastAPI application development.
- Learn secure password storage and authentication.
- Implement JWT-based authorization.
- Work with SQLite database integration.
- Develop practical backend development skills.

## 👨‍💻 Author

**Afzal Amin**

BS Information Technology Student | Python & FastAPI Developer

GitHub: [@afzalamin](https://github.com/afzalamin)

---

⭐ If you find this project useful, consider giving it a star!
