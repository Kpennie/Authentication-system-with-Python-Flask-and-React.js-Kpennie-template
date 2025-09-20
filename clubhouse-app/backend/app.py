from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
import jwt
import datetime
from functools import wraps
import os

# Create our Flask app (like building the foundation of our clubhouse)
app = Flask(__name__)
CORS(app)  # This lets our React app talk to our Flask app

# Configuration (like setting up the rules for our clubhouse)
app.config['SECRET_KEY'] = 'your-secret-key-here'  # This is like a master key
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'  # Where we store member info
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize our database (like setting up a filing cabinet for member cards)
db = SQLAlchemy(app)

# User Model (This is like the template for member cards)
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)  # Each member gets a unique number
    email = db.Column(db.String(120), unique=True, nullable=False)  # Their email address
    password_hash = db.Column(db.String(128))  # Their secret password (scrambled for safety)
    
    def set_password(self, password):
        """Scramble the password so nobody can read it"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Check if the password they gave us matches"""
        return check_password_hash(self.password_hash, password)

# Token helper functions (These handle the membership cards)
def token_required(f):
    """This is like a guard that checks membership cards"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        
        if not token:
            return jsonify({'message': 'Token is missing!'}), 401
        
        try:
            # Remove 'Bearer ' from the token
            if token.startswith('Bearer '):
                token = token[7:]
            
            # Decode the token (check if the membership card is real)
            data = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
            current_user = User.query.get(data['user_id'])
        except:
            return jsonify({'message': 'Token is invalid!'}), 401
        
        return f(current_user, *args, **kwargs)
    return decorated

# Routes (These are like different doors in our clubhouse)

@app.route('/')
def home():
    """Welcome message for our clubhouse"""
    return jsonify({
        'message': '🏠 Welcome to the Cool Clubhouse Backend!',
        'available_endpoints': [
            'POST /api/signup - Create new account',
            'POST /api/login - Login to account', 
            'GET /api/validate-token - Check if token is valid',
            'GET /api/protected - Access VIP content'
        ]
    })

@app.route('/api/signup', methods=['POST'])
def signup():
    """This is where new people get their membership cards"""
    try:
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')
        
        # Check if someone already has this email
        if User.query.filter_by(email=email).first():
            return jsonify({'message': 'Email already exists!'}), 400
        
        # Create a new member
        new_user = User(email=email)
        new_user.set_password(password)
        
        # Add them to our member list
        db.session.add(new_user)
        db.session.commit()
        
        return jsonify({'message': 'User created successfully!'}), 201
        
    except Exception as e:
        return jsonify({'message': 'Error creating user'}), 500

@app.route('/api/login', methods=['POST'])
def login():
    """This is where members show their cards to get in"""
    try:
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')
        
        # Find the member in our list
        user = User.query.filter_by(email=email).first()
        
        # Check if they exist and if their password is right
        if user and user.check_password(password):
            # Give them a special membership token (valid for 24 hours)
            token = jwt.encode({
                'user_id': user.id,
                'email': user.email,
                'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)
            }, app.config['SECRET_KEY'], algorithm='HS256')
            
            return jsonify({
                'token': token,
                'message': 'Login successful!'
            }), 200
        else:
            return jsonify({'message': 'Invalid credentials!'}), 401
            
    except Exception as e:
        return jsonify({'message': 'Error during login'}), 500

@app.route('/api/validate-token', methods=['GET'])
@token_required
def validate_token(current_user):
    """This checks if someone's membership card is still valid"""
    return jsonify({
        'valid': True,
        'user': {
            'id': current_user.id,
            'email': current_user.email
        }
    }), 200

@app.route('/api/protected', methods=['GET'])
@token_required
def protected_route(current_user):
    """This is a special room only for members"""
    return jsonify({
        'message': f'Hello {current_user.email}! Welcome to the private area!',
        'user_id': current_user.id
    }), 200

if __name__ == '__main__':
    # Create the database tables when we start our clubhouse
    with app.app_context():
        db.create_all()
        print("🏗️ Database tables created successfully!")
    
    # Start our clubhouse!
    print("🏠 Starting the Cool Clubhouse backend...")
    app.run(debug=True, port=5000, host='127.0.0.1')