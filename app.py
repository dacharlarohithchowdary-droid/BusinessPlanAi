
import os

import bleach
import markdown
import psycopg

from psycopg.rows import dict_row
from psycopg.errors import UniqueViolation

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from flask_login import (
    LoginManager,
    UserMixin,
    login_user,
    login_required,
    logout_user,
    current_user
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from dotenv import load_dotenv
from openai import OpenAI


# ==========================================
# 1. LOAD ENVIRONMENT VARIABLES
# ==========================================

load_dotenv(override=True)

DATABASE_URL = os.environ.get("DATABASE_URL")


# ==========================================
# 2. FLASK APPLICATION SETUP
# ==========================================

app = Flask(__name__)

app.config["SECRET_KEY"] = os.environ.get(
    "SECRET_KEY",
    "change-this-to-a-random-secret"
)


# ==========================================
# 3. DATABASE CONNECTION - SUPABASE
# ==========================================

def get_db():
    if not DATABASE_URL:
        raise RuntimeError(
            "DATABASE_URL is missing from your .env file."
        )

    return psycopg.connect(
        DATABASE_URL,
        row_factory=dict_row,
        connect_timeout=10,
        sslmode="require"
    )


# Check that the Supabase tables exist
def init_db():
    with get_db() as db:
      tables = db.execute("""
        SELECT
            to_regclass('public.users') AS users,
            to_regclass('public.business_ideas') AS business_ideas,
            to_regclass('public.generated_plans') AS generated_plans
    """).fetchone()

    if not all(tables.values()):
            raise RuntimeError(
                "One or more required Supabase tables are missing."
            )

    print("Supabase PostgreSQL connection successful!")
    print("BusinessPlanAI database tables verified.")


# ==========================================
# 4. FLASK LOGIN SETUP
# ==========================================

login_manager = LoginManager()

login_manager.init_app(app)

login_manager.login_view = "login"


# ==========================================
# 5. USER CLASS
# ==========================================

class User(UserMixin):

    def __init__(self, user_id, name, email):
        self.id = user_id
        self.name = name
        self.email = email


# ==========================================
# 6. LOAD LOGGED-IN USER
# ==========================================

@login_manager.user_loader
def load_user(user_id):

    with get_db() as db:
        user = db.execute(
            """
            SELECT *
            FROM users
            WHERE id = %s
            """,
            (user_id,)
        ).fetchone()

    if user:
        return User(
            user["id"],
            user["name"],
            user["email"]
        )

    return None


# ==========================================
# 7. HOMEPAGE
# ==========================================

@app.route("/")
def home():
    return render_template("index.html")


# ==========================================
# 8. REGISTRATION
# ==========================================

@app.route("/register", methods=["GET", "POST"])
def register():

    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    if request.method == "POST":

        name = request.form.get("name", "").strip()

        email = request.form.get(
            "email", ""
        ).strip().lower()

        password = request.form.get("password", "")

        if not name or not email or not password:
            flash("Please fill in all fields.", "error")
            return redirect(url_for("register"))

        if len(password) < 8:
            flash(
                "Password must be at least 8 characters.",
                "error"
            )
            return redirect(url_for("register"))

        try:
            with get_db() as db:

                db.execute(
                    """
                    INSERT INTO users (name, email, password)
                    VALUES (%s, %s, %s)
                    """,
                    (
                        name,
                        email,
                        generate_password_hash(password)
                    )
                )

            flash(
                "Registration successful! Please log in.",
                "success"
            )

            return redirect(url_for("login"))

        except UniqueViolation:
            flash(
                "This email is already registered.",
                "error"
            )

    return render_template("register.html")


# ==========================================
# 9. LOGIN
# ==========================================

@app.route("/login", methods=["GET", "POST"])
def login():

    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    if request.method == "POST":

        email = request.form.get(
            "email", ""
        ).strip().lower()

        password = request.form.get("password", "")

        with get_db() as db:

            user = db.execute(
                """
                SELECT *
                FROM users
                WHERE email = %s
                """,
                (email,)
            ).fetchone()

        if user and check_password_hash(
            user["password"],
            password
        ):

            login_user(
                User(
                    user["id"],
                    user["name"],
                    user["email"]
                )
            )

            return redirect(url_for("dashboard"))

        flash("Invalid email or password.", "error")

    return render_template("login.html")


# ==========================================
# 10. DASHBOARD AND BUSINESS PLAN HISTORY
# ==========================================

@app.route("/dashboard")
@login_required
def dashboard():

    with get_db() as db:

        plans = db.execute(
            """
            SELECT
                generated_plans.id,
                generated_plans.created_at,
                business_ideas.business_name

            FROM generated_plans

            JOIN business_ideas
                ON generated_plans.business_idea_id =
                   business_ideas.id

            WHERE generated_plans.user_id = %s

            ORDER BY generated_plans.created_at DESC
            """,
            (current_user.id,)
        ).fetchall()

    return render_template(
        "dashboard.html",
        user=current_user,
        plans=plans
    )


# ==========================================
# 11. BUSINESS IDEA FORM
# ==========================================

@app.route("/business-form", methods=["GET", "POST"])
@login_required
def business_form():

    if request.method == "POST":

        business_name = request.form.get(
            "business_name", ""
        ).strip()

        business_type = request.form.get(
            "business_type", ""
        ).strip()

        industry = request.form.get(
            "industry", ""
        ).strip()

        location = request.form.get(
            "location", ""
        ).strip()

        target_customers = request.form.get(
            "target_customers", ""
        ).strip()

        investment = request.form.get(
            "investment", ""
        ).strip()

        description = request.form.get(
            "description", ""
        ).strip()

        if not all([
            business_name,
            business_type,
            industry,
            location,
            target_customers,
            investment,
            description
        ]):

            flash("Please fill in all fields.", "error")

            return redirect(url_for("business_form"))

        try:

            investment = float(investment)

            if investment < 0:
                raise ValueError

        except ValueError:

            flash(
                "Please enter a valid investment amount.",
                "error"
            )

            return redirect(url_for("business_form"))

        # Save business idea in Supabase

        with get_db() as db:

            cursor = db.execute(
                """
                INSERT INTO business_ideas (
                    user_id,
                    business_name,
                    business_type,
                    industry,
                    location,
                    target_customers,
                    investment,
                    description
                )

                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)

                RETURNING id
                """,
                (
                    current_user.id,
                    business_name,
                    business_type,
                    industry,
                    location,
                    target_customers,
                    investment,
                    description
                )
            )

            idea_id = cursor.fetchone()["id"]

        flash(
            "Your idea was saved. AI is preparing your business plan.",
            "success"
        )

        return redirect(
            url_for("generate_plan", idea_id=idea_id)
        )

    return render_template("business_form.html")


# ==========================================
# 12. GENERATE BUSINESS PLAN USING OPENAI
# ==========================================

@app.route("/generate-plan/<int:idea_id>")
@login_required
def generate_plan(idea_id):

    # Find business idea belonging to logged-in user

    with get_db() as db:

        idea = db.execute(
            """
            SELECT *
            FROM business_ideas
            WHERE id = %s AND user_id = %s
            """,
            (idea_id, current_user.id)
        ).fetchone()

    if not idea:

        flash("Business idea not found.", "error")

        return redirect(url_for("dashboard"))

    # Check OpenAI API key

    if not os.environ.get("OPENAI_API_KEY"):

        flash(
            "OpenAI API key is missing. Please check your .env file.",
            "error"
        )

        return redirect(url_for("business_form"))

    # Prepare AI prompt

    prompt = f"""
You are a professional business consultant, financial analyst,
market researcher and startup advisor.

Create a comprehensive, realistic and professional business plan
based on the following business information.

BUSINESS DETAILS:

Business Name: {idea['business_name']}
Business Type: {idea['business_type']}
Industry: {idea['industry']}
Location: {idea['location']}
Target Customers: {idea['target_customers']}
Available Investment: {idea['investment']}
Business Description: {idea['description']}

Prepare the business plan using the following sections:

# 1. EXECUTIVE SUMMARY

- Business overview
- Business objectives
- Unique selling proposition
- Investment requirement
- Expected business potential

# 2. BUSINESS DESCRIPTION

- Business concept
- Mission and vision
- Business objectives
- Ownership and business structure

# 3. PRODUCTS OR SERVICES

- Products or services offered
- Main features and benefits
- Pricing strategy
- Competitive advantages

# 4. MARKET ANALYSIS

- Industry overview
- Local market opportunities
- Market trends
- Customer demand
- Market challenges

# 5. TARGET CUSTOMER ANALYSIS

- Customer demographics
- Customer needs
- Buying behaviour
- Target customer segments

# 6. COMPETITOR ANALYSIS

- Direct competitors
- Indirect competitors
- Competitor strengths and weaknesses
- Competitive advantages
- Market positioning

# 7. MARKETING AND SALES STRATEGY

- Branding strategy
- Digital marketing
- Social media promotion
- Customer acquisition
- Sales strategy
- Customer retention

# 8. OPERATIONS PLAN

- Daily business activities
- Required equipment and resources
- Staffing requirements
- Suppliers
- Location and infrastructure

# 9. DETAILED FINANCIAL ANALYSIS

Include the following:

A. Initial Investment Breakdown

- Equipment costs
- Infrastructure costs
- Registration and legal costs
- Marketing expenses
- Initial inventory
- Working capital

B. Monthly Operating Expenses

- Rent
- Salaries
- Electricity and utilities
- Marketing
- Maintenance
- Other expenses

C. Revenue Estimation

- Expected monthly sales
- Estimated selling price
- Expected number of customers
- Monthly revenue

D. Profit and Loss Estimation

- Monthly revenue
- Monthly expenses
- Estimated monthly profit
- Estimated annual profit

E. Break-even Analysis

- Fixed costs
- Variable costs
- Break-even sales estimate
- Expected time to reach break-even

F. Financial Recommendations

- Budget management
- Cost reduction
- Cash flow management
- Future investment requirements

Present financial estimates in clear Markdown tables.
Ensure all calculations are internally consistent.
Do not guarantee profits or returns.

# 10. SWOT ANALYSIS

Prepare a detailed SWOT analysis with:

- Strengths
- Weaknesses
- Opportunities
- Threats

Explain each point in relation to this business.

# 11. RISK ANALYSIS

- Financial risks
- Operational risks
- Market risks
- Competition risks
- Risk prevention strategies

# 12. FUTURE GROWTH STRATEGY

- Short-term goals
- Long-term goals
- Expansion opportunities
- New products or services
- Technology improvements

# 13. CONCLUSION

Provide a professional conclusion about the business's
feasibility, opportunities and challenges.

IMPORTANT INSTRUCTIONS:

- Make every section specific to the supplied business.
- Use the available investment as the financial budget constraint.
- Use the currency appropriate to the stated location.
- Clearly identify all financial figures as estimates.
- Explain assumptions behind financial projections.
- Do not invent verified market statistics.
- If reliable market data is unavailable, say so.
- Ensure estimated expenses do not exceed the available budget
  without explaining the funding assumption.
- Use professional language suitable for a BTech final-year project.
- Use Markdown headings, bullet points and tables.
- Avoid unnecessarily repetitive content.
- Return a detailed, well-structured business plan.
"""

    try:

        # Connect to OpenAI

        client = OpenAI()

        response = client.responses.create(
            model="gpt-6-luna",
            input=prompt
        )

        plan_text = response.output_text

        if not plan_text:
            raise ValueError(
                "The AI returned an empty business plan."
            )

        # Save generated plan in Supabase

        with get_db() as db:

            cursor = db.execute(
                """
                INSERT INTO generated_plans (
                    user_id,
                    business_idea_id,
                    plan_text
                )

                VALUES (%s, %s, %s)

                RETURNING id
                """,
                (
                    current_user.id,
                    idea_id,
                    plan_text
                )
            )

            plan_id = cursor.fetchone()["id"]

        return redirect(
            url_for("view_plan", plan_id=plan_id)
        )

    except Exception:

        app.logger.exception(
            "AI business plan generation failed."
        )

        flash(
            "AI could not generate the plan. Check your API key, "
            "billing and terminal error.",
            "error"
        )

        return redirect(url_for("business_form"))


# ==========================================
# 13. DISPLAY GENERATED BUSINESS PLAN
# ==========================================

@app.route("/result/<int:plan_id>")
@login_required
def view_plan(plan_id):

    with get_db() as db:

        plan = db.execute(
            """
            SELECT
                generated_plans.*,
                business_ideas.business_name

            FROM generated_plans

            JOIN business_ideas
                ON generated_plans.business_idea_id =
                   business_ideas.id

            WHERE generated_plans.id = %s
              AND generated_plans.user_id = %s
            """,
            (plan_id, current_user.id)
        ).fetchone()

    if not plan:

        flash("Business plan not found.", "error")

        return redirect(url_for("dashboard"))

    # Convert AI Markdown into HTML

    raw_html = markdown.markdown(
        plan["plan_text"],
        extensions=["tables", "fenced_code"]
    )

    # Sanitize generated HTML

    allowed_tags = set(
        bleach.sanitizer.ALLOWED_TAGS
    ) | {
        "h1", "h2", "h3", "h4", "h5", "h6",
        "p", "br", "hr",
        "ul", "ol", "li",
        "table", "thead", "tbody", "tr", "th", "td",
        "blockquote", "pre", "code"
    }

    plan_html = bleach.clean(
        raw_html,
        tags=allowed_tags,
        attributes={},
        strip=True
    )

    return render_template(
        "result.html",
        plan=plan,
        plan_html=plan_html
    )


# ==========================================
# 14. LOGOUT
# ==========================================

@app.route("/logout")
@login_required
def logout():

    logout_user()

    flash(
        "You have logged out successfully.",
        "success"
    )

    return redirect(url_for("home"))


# ==========================================
# 15. RUN APPLICATION
# ==========================================

if __name__ == "__main__":

    init_db()

    app.run(debug=True)
