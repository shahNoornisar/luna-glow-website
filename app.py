import os, sqlite3
from datetime import datetime
from functools import wraps
from flask import Flask, render_template, request, jsonify, redirect, url_for, session, flash
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET_KEY', 'dev-only-change-this-before-deploying')
DB = os.getenv('DATABASE_PATH', 'salon.db')

SERVICES = [
    {'name':'Signature Blowout','price':'$55','duration':'45 min','desc':'A polished, long-lasting salon finish.'},
    {'name':'Haircut & Style','price':'$85','duration':'60 min','desc':'A personalized cut and finished style.'},
    {'name':'Makeup Session','price':'$110','duration':'75 min','desc':'Soft glam or a polished event look.'},
    {'name':'Bridal Preview','price':'$150','duration':'90 min','desc':'Plan your wedding-day beauty look.'},
    {'name':'Hydrating Facial','price':'$95','duration':'60 min','desc':'A relaxing facial focused on hydration.'},
]

def db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with db() as con:
        con.execute('''CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, email TEXT NOT NULL,
            phone TEXT, service TEXT NOT NULL, date TEXT NOT NULL, time TEXT NOT NULL,
            notes TEXT, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)''')

init_db()

def admin_required(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        if not session.get('admin'):
            return redirect(url_for('admin_login'))
        return fn(*args, **kwargs)
    return wrapped

@app.get('/')
def home():
    return render_template('index.html', services=SERVICES)

@app.post('/api/book')
def book():
    data = request.get_json(silent=True) or request.form
    required = ['name','email','service','date','time']
    if any(not str(data.get(k,'')).strip() for k in required):
        return jsonify(ok=False, message='Please complete all required fields.'), 400
    if data.get('service') not in [s['name'] for s in SERVICES]:
        return jsonify(ok=False, message='Please choose a listed service.'), 400
    try:
        datetime.strptime(data['date'], '%Y-%m-%d')
    except ValueError:
        return jsonify(ok=False, message='Please choose a valid date.'), 400
    with db() as con:
        con.execute('INSERT INTO bookings(name,email,phone,service,date,time,notes) VALUES(?,?,?,?,?,?,?)',
                    (data['name'].strip()[:100], data['email'].strip()[:160], str(data.get('phone',''))[:40],
                     data['service'], data['date'], data['time'], str(data.get('notes',''))[:1000]))
    return jsonify(ok=True, message='Your request has been received. The salon will contact you to confirm the appointment.')

@app.post('/api/chat')
def chat():
    data = request.get_json(silent=True) or {}
    message = str(data.get('message','')).strip()[:1500]
    if not message:
        return jsonify(reply='Please type a question.'), 400
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        return jsonify(reply='Thanks for your message! I can answer basic questions about our listed services. For a personal recommendation or appointment confirmation, please use the booking form. (The salon owner still needs to connect an AI API key to enable the full AI assistant.)')
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        prompt = ('You are the friendly website assistant for Luna Glow Studio, a fictional demo salon in Austin, Texas. '
                  'Use only these services and prices: ' + '; '.join(f"{s['name']} {s['price']} ({s['duration']})" for s in SERVICES) + '. '
                  'Answer briefly and warmly. Never claim an appointment is confirmed; direct customers to the booking form. '
                  'Do not invent opening hours, address, availability, policies, or services. If asked, say the owner must confirm.')
        response = client.responses.create(model=os.getenv('OPENAI_MODEL','gpt-6.3-astra'), instructions=prompt, input=message)
        return jsonify(reply=response.output_text)
    except Exception:
        app.logger.exception('AI chat failed')
        return jsonify(reply='Sorry, the assistant is temporarily unavailable. Please use the booking form or contact the salon directly.'), 503

@app.route('/admin/login', methods=['GET','POST'])
def admin_login():
    if request.method == 'POST':
        if os.getenv('ADMIN_PASSWORD') and request.form.get('password') == os.getenv('ADMIN_PASSWORD'):
            session['admin'] = True
            return redirect(url_for('admin'))
        flash('Incorrect password.')
    return render_template('login.html')

@app.get('/admin/logout')
def admin_logout():
    session.clear()
    return redirect(url_for('home'))

@app.get('/admin')
@admin_required
def admin():
    with db() as con:
        bookings = con.execute('SELECT * FROM bookings ORDER BY created_at DESC').fetchall()
    return render_template('admin.html', bookings=bookings)

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=int(os.getenv('PORT','5000')), debug=False)
