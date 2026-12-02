# BusinessPlanAI – AI-Powered Business Plan Generation System

## 1. Project Description

BusinessPlanAI is an AI-powered, full-stack web application designed to help entrepreneurs, students, and individuals transform business ideas into structured business plans.

The system uses Artificial Intelligence to generate business plans based on user-provided business details. It also provides financial analysis, business plan history, and PDF export functionality.

The application provides user registration, login, dashboard management, and secure server-side database connectivity using Supabase PostgreSQL.

## 2. Problem Statement

Creating a professional business plan requires market research, financial planning, industry knowledge, and significant time.

Many students and aspiring entrepreneurs find it difficult to prepare structured business plans.

BusinessPlanAI addresses this problem by using AI to simplify the business planning process and generate organized business plans from user inputs.

## 3. Project Objectives

- Develop an AI-powered business plan generation system.
- Provide user registration and authentication.
- Allow users to submit and manage business ideas.
- Generate structured business plans using an AI API.
- Provide financial analysis and projections.
- Store business plans securely in a PostgreSQL database.
- Allow users to access their previous plans.
- Provide PDF export functionality.

## 4. Main Features

- User registration and login.
- User dashboard.
- Business idea submission.
- AI-powered business plan generation.
- Financial analysis and investment breakdown.
- Revenue and expense projections.
- Profit and loss analysis.
- Break-even analysis.
- Business plan history.
- View previously generated plans.
- Print and export business plans as PDF.
- Supabase PostgreSQL database integration.

## 5. Technology Stack

| Component | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python, Flask |
| Authentication | Flask-Login |
| Database | Supabase PostgreSQL |
| Database Driver | Psycopg 3 |
| AI Integration | OpenAI API |
| Markdown Processing | Python Markdown |
| HTML Sanitization | Bleach |
| PDF Export | Browser Print / Save as PDF |
| Development Environment | Visual Studio Code |
| Version Control | Git and GitHub |

## 6. System Architecture

The application follows a full-stack web application architecture.

### Frontend
- HTML for page structure.
- CSS for styling and responsive layouts.
- JavaScript for client-side interactions.

### Backend
- Python Flask handles application routes and server-side logic.
- Flask-Login manages user authentication and sessions.
- Psycopg connects the Flask backend to Supabase PostgreSQL.
- OpenAI API generates business plans.

### Database
Supabase PostgreSQL stores:
- User accounts.
- Business idea details.
- AI-generated business plans.

### Application Workflow

1. User registers or logs in.
2. User accesses the dashboard.
3. User submits business information.
4. Flask sends the required prompt to the AI API.
5. AI generates a structured business plan.
6. The generated plan is stored in Supabase.
7. User can view the plan, access history, and export it as PDF.

## 7. Database Design

The project uses Supabase PostgreSQL.

### Table: users

| Column | Description |
|---|---|
| id | Primary key |
| name | User name |
| email | Unique email address |
| password | Hashed password |

### Table: business_ideas

| Column | Description |
|---|---|
| id | Primary key |
| user_id | Reference to users |
| business_name | Business name |
| business_type | Business type |
| industry | Industry |
| location | Business location |
| target_customers | Target customer group |
| investment | Initial investment |
| description | Business description |
| created_at | Creation timestamp |

### Table: generated_plans

| Column | Description |
|---|---|
| id | Primary key |
| user_id | Reference to users |
| business_idea_id | Reference to business_ideas |
| plan_text | Generated business plan |
| created_at | Creation timestamp |

### Database Security

- Supabase PostgreSQL is used as the online database.
- Database access is handled by the Flask backend.
- Row Level Security (RLS) is enabled on the tables.
- Database credentials are stored in environment variables.
- API keys and passwords are not included in the source code.

## 8. Authentication

The application uses Flask-Login for user authentication and session management.

Features include:
- User registration.
- Password hashing using Werkzeug.
- User login.
- Session management.
- Logout functionality.

## 9. AI Integration

BusinessPlanAI integrates an online AI API from OpenAI.

**AI Integration Type:** Online AI API

**AI Provider:** OpenAI

**Model:** `gpt-6-luna` (configured in the application)

The backend sends a structured prompt containing the user's business information to the OpenAI API.

The AI response is processed and displayed as a formatted business plan.

The application uses the OpenAI Responses API.

API documentation: https://platform.openai.com/docs

Note: API credentials are stored securely in the `.env` file and must never be uploaded to GitHub.

## 10. Main Application Routes

| Route | Purpose |
|---|---|
| `/` | Homepage |
| `/register` | User registration |
| `/login` | User login |
| `/dashboard` | User dashboard |
| `/business-form` | Business idea submission |
| `/generate-plan/<idea_id>` | Generate AI business plan |
| `/result/<plan_id>` | View generated business plan |
| `/logout` | User logout |

## 11. Project Folder Structure

```text
BusinessPlanAi/
│
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
│
├── templates/
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── business_form.html
│   └── result.html
│
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── main.js
│
└── instance/
```

## 12. Installation and Setup

### Prerequisites

- Python 3.10 or later.
- Visual Studio Code.
- Git.
- Supabase account.
- OpenAI API key.

### Step 1: Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd BusinessPlanAi
```

### Step 2: Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

Create a `.env` file in the project root directory.

Add your own credentials:

```env
OPENAI_API_KEY=your_openai_api_key
DATABASE_URL=your_supabase_postgresql_connection_string
```

Never share or upload the actual `.env` file.

### Step 5: Run the Application

```bash
python app.py
```

### Step 6: Open the Application

Visit:

http://127.0.0.1:5000/

## 13. Environment Variables

| Variable | Purpose |
|---|---|
| OPENAI_API_KEY | OpenAI API authentication |
| DATABASE_URL | Supabase PostgreSQL connection |

## 14. Testing and Verification

The following application features have been tested:

- User registration.
- User login.
- Dashboard access.
- Business idea submission.
- Supabase database storage.
- AI-generated business plans.
- Generated plan history.
- Viewing previously generated plans.
- PDF export.

## 15. Screenshots

Add screenshots of the following application pages:

1. Homepage.
2. Registration page.
3. Login page.
4. Dashboard.
5. Business idea submission form.
6. AI-generated business plan.
7. Financial analysis.
8. Business plan history.
9. PDF export.
10. Supabase database tables.

## 16. GitHub Repository

GitHub Repository: YOUR_GITHUB_REPOSITORY_URL

## 17. Future Enhancements

- Business market research integration.
- Advanced financial forecasting.
- Interactive financial charts.
- Multiple business plan templates.
- Admin dashboard.
- Cloud deployment.
- More AI-powered business analysis features.

## 18. Conclusion

BusinessPlanAI demonstrates the integration of Artificial Intelligence with full-stack web development.

The application simplifies business plan creation by combining Flask, OpenAI API, and Supabase PostgreSQL.

It provides an accessible platform for generating, storing, viewing, and exporting structured business plans.

---

**Project Title:** BusinessPlanAI – AI-Powered Business Plan Generation System

**Project Category:** AI Integration-Based Project

**Project Type:** Full Stack Web-Based Project
