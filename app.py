from flask import Flask, render_template, request, send_file, redirect, url_for, session, flash
import io, os

# Try importing WeasyPrint for PDF export
try:
    from weasyprint import HTML, CSS
    weasypack_available = True
except ImportError:
    weasypack_available = False

app = Flask(__name__)
app.secret_key = "your_secret_key"  # Required for session management

# ---------------- Field list ----------------
FIELDS = [
    ('full_name', 'Full Name'),
    ('email', 'Email'),
    ('phone', 'Phone'),
    ('location', 'Location'),
    ('linkedin', 'LinkedIn URL'),
    ('github', 'GitHub URL'),
    ('position', 'Position / Role applying for'),
    ('company', 'Company Name'),
    ('intro', 'Short professional summary (1-3 lines)'),
    ('skills', 'Key skills (comma separated)'),
    ('experience', 'Experience summary / highlights (short paragraph)'),
    ('education', 'Education summary'),
    ('additional', 'Additional notes (optional)')
]

# ---------------- User Storage (In-memory) ----------------
USERS = {}

# ---------------- Routes ----------------

@app.route('/')
def home():
    return redirect(url_for('login'))

# ---------- Dashboard ----------
@app.route('/dashboard')
def dashboard():
    if "user" not in session:
        return redirect(url_for('login'))
    return render_template('dashboard.html', user=session['user'])

# ---------- Resume form ----------
@app.route('/resume', methods=['GET', 'POST'])
def resume():
    if "user" not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        data = {k: request.form.get(k, '') for k, _ in FIELDS}
        template = request.form.get('template', 'template1')
        return render_pdf_from_template(template, data)

    return render_template('index.html', fields=FIELDS)

# ---------- Signup ----------
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '').strip()
        name = request.form.get('name', '').strip()

        # Validation
        if not email or not password or not name:
            return render_template('signup.html', error="All fields are required.")

        if email in USERS:
            return render_template('signup.html', error="Email already registered. Please login.")

        # Store user
        USERS[email] = {'password': password, 'name': name}
        flash("Signup successful! Please login with your credentials.", "success")

        return redirect(url_for('login', email=email))

    return render_template('signup.html')

# ---------- Login ----------
@app.route('/login', methods=['GET', 'POST'])
def login():
    prefilled_email = request.args.get('email', '')  # for prefill after signup

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '').strip()

        if email in USERS and USERS[email]['password'] == password:
            session['user'] = {'email': email, 'name': USERS[email]['name']}
            return redirect(url_for('dashboard'))
        else:
            return render_template('login.html', error="Invalid email or password", email=email)

    return render_template('login.html', email=prefilled_email)

# ---------- Logout ----------
@app.route('/logout')
def logout():
    session.pop('user', None)
    flash("You have been logged out.", "info")
    return redirect(url_for('login'))

# ---------- PDF Rendering ----------
def render_pdf_from_template(template_name, data):
    if not weasypack_available:
        return ("WeasyPrint not installed on the server. "
                "Use your browser's Print → Save as PDF option."), 500

    html = render_template(f'{template_name}.html', data=data)
    css_path = os.path.join('static', 'css', f'{template_name}.css')
    css = CSS(filename=css_path) if os.path.exists(css_path) else None

    pdf_io = io.BytesIO()
    HTML(string=html, base_url=os.path.join(os.getcwd(), 'templates')).write_pdf(
        pdf_io, stylesheets=[css] if css else None
    )
    pdf_io.seek(0)
    filename = f'profile_{data.get("full_name","user")}.pdf'.replace(' ', '_')
    return send_file(pdf_io, mimetype='application/pdf', as_attachment=True, download_name=filename)

# ---------- Run App ----------
if __name__ == '__main__':
    app.run(debug=True)
