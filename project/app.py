from flask import Flask, render_template, request, redirect, url_for, session, flash
import os
import secrets
from dynamodb_manager import DynamoDBManager

app = Flask(__name__, static_folder="static")
# Generate a random secret key for session management
app.secret_key = os.environ.get("FLASK_SECRET_KEY", secrets.token_hex(16))

# Initialize Database Manager
db = DynamoDBManager()

PRODUCTS = [
    {
        "product_id": 1,
        "name": "Mango Pickle",
        "category": "Veg Pickles",
        "price": 150.0,
        "image": "mango_pickle.jpg",
        "description": "Authentic, tangy, and spicy homemade mango pickle.",
        "stock": 20
    },
    {
        "product_id": 2,
        "name": "Lemon Pickle",
        "category": "Veg Pickles",
        "price": 120.0,
        "image": "lemon_pickle.jpg",
        "description": "Zesty and flavorful lemon pickle aged to perfection.",
        "stock": 15
    },
    {
        "product_id": 3,
        "name": "Garlic Pickle",
        "category": "Veg Pickles",
        "price": 140.0,
        "image": "garlic_pickle.jpg",
        "description": "Pungent, delicious, and healthy garlic pickle.",
        "stock": 25
    },
    {
        "product_id": 4,
        "name": "Chicken Pickle",
        "category": "Non Veg Pickles",
        "price": 250.0,
        "image": "chicken_pickle.jpg",
        "description": "Spicy and tender chicken pickle crafted for meat lovers.",
        "stock": 10
    },
    {
        "product_id": 5,
        "name": "Prawn Pickle",
        "category": "Non Veg Pickles",
        "price": 300.0,
        "image": "prawn_pickle.jpg",
        "description": "Rich and flavorful prawn pickle made with coastal spices.",
        "stock": 8
    },
    {
        "product_id": 6,
        "name": "Murukku Snack",
        "category": "Snacks",
        "price": 80.0,
        "image": "murukku_snack.jpg",
        "description": "Crispy and crunchy traditional murukku.",
        "stock": 50
    },
    {
        "product_id": 7,
        "name": "Mixture Snack",
        "category": "Snacks",
        "price": 90.0,
        "image": "mixture_snack.jpg",
        "description": "Spicy, savory, and irresistible mixture snack.",
        "stock": 40
    }
]

# --- Context Processors ---
@app.context_processor
def inject_user():
    user = session.get('user')
    cart_count = 0
    if user:
        cart_data = db.get_cart(user['email'])
        items = cart_data.get('items', []) if cart_data else []
        cart_count = sum(item.get('quantity', 1) for item in items)
    return dict(user=user, cart_count=cart_count)


# --- Authentication Routes ---
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = db.authenticate_user(email, password)
        if user:
            session['user'] = user
            flash("Login successful!", "success")
            return redirect(url_for('home'))
        else:
            flash("Invalid email or password", "error")
            
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        if password != confirm_password:
            flash("Passwords do not match", "error")
            return render_template('signup.html')
            
        success = db.create_user(name, email, password)
        if success:
            flash("Account created! Please log in.", "success")
            return redirect(url_for('login'))
        else:
            flash("Email already registered", "error")
            
    return render_template('signup.html')

@app.route('/logout')
def logout():
    session.pop('user', None)
    flash("You have been logged out.", "success")
    return redirect(url_for('index'))


# --- Main Application Routes ---
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/home')
def home():
    # Show a few items from each category for the dashboard
    veg_pickles = [p for p in PRODUCTS if p.get('category') == 'Veg Pickles'][:4]
    non_veg_pickles = [p for p in PRODUCTS if p.get('category') == 'Non Veg Pickles'][:4]
    snacks = [p for p in PRODUCTS if p.get('category') == 'Snacks'][:4]
    
    recommended_products = []
    user_email = session.get('user', {}).get('email')
    if user_email:
        recommended_products = db.get_recommendations(user_email, PRODUCTS)
    
    return render_template('home.html', 
                           veg_pickles=veg_pickles,
                           non_veg_pickles=non_veg_pickles, 
                           snacks=snacks,
                           recommended_products=recommended_products)

@app.route('/veg_pickles')
def veg_pickles():
    products = [p for p in PRODUCTS if p.get('category') == 'Veg Pickles']
    return render_template('veg_pickles.html', products=products)

@app.route('/nonveg_pickles')
def non_veg_pickles():
    products = [p for p in PRODUCTS if p.get('category') == 'Non Veg Pickles']
    return render_template('non_veg_pickles.html', products=products)

@app.route('/snacks')
def snacks():
    products = [p for p in PRODUCTS if p.get('category') == 'Snacks']
    return render_template('snacks.html', products=products)

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/contact')
@app.route('/contact_us')
def contact():
    return render_template('contact_us.html')


# --- Product Routes ---
@app.route('/product/<product_id>')
def product_detail(product_id):
    product = next((p for p in PRODUCTS if str(p['product_id']) == str(product_id)), None)
    if not product:
        flash("Product not found", "error")
        return redirect(url_for('home'))
    return render_template('product_detail.html', product=product)


# --- Cart & Checkout Routes ---
@app.route('/cart/add/<product_id>', methods=['POST'])
def add_to_cart(product_id):
    if 'user' not in session:
        flash("Please log in to add items to your cart.", "warning")
        return redirect(url_for('login'))
        
    quantity = int(request.form.get('quantity', 1))
    user_email = session['user']['email']
    
    product = next((p for p in PRODUCTS if str(p['product_id']) == str(product_id)), None)
    
    if product:
        if product.get('stock', 0) < quantity:
            flash("Product out of stock", "error")
            return redirect(request.referrer or url_for('home'))
            
        db.add_to_cart(
            user_email=user_email,
            product_id=str(product['product_id']),
            name=product['name'],
            price=product['price'],
            image=product['image'],
            quantity=quantity
        )
        flash("Item added to cart!", "success")
    else:
        flash("Product not found.", "error")
        
    return redirect(request.referrer or url_for('home'))

@app.route('/cart/remove/<product_id>')
def remove_from_cart(product_id):
    if 'user' not in session:
        return redirect(url_for('login'))
        
    user_email = session['user']['email']
    db.remove_from_cart(user_email, str(product_id))
    flash("Item removed from cart.", "success")
    return redirect(url_for('cart'))

@app.route('/cart')
def cart():
    if 'user' not in session:
        flash("Please log in to view your cart.", "warning")
        return redirect(url_for('login'))
        
    user_email = session['user']['email']
    cart_data = db.get_cart(user_email).get('items', [])
    total = sum(item['price'] * item['quantity'] for item in cart_data) if cart_data else 0
        
    return render_template('cart.html', cart=cart_data, total=total)

@app.route('/checkout', methods=['GET', 'POST'])
def checkout():
    if 'user' not in session:
        flash("Please log in to checkout.", "warning")
        return redirect(url_for('login'))
        
    user_email = session['user']['email']
    cart_data = db.get_cart(user_email).get('items', [])
    
    if not cart_data:
        flash("Your cart is empty!", "warning")
        return redirect(url_for('home'))
        
    total = sum(item['price'] * item['quantity'] for item in cart_data)
        
    if request.method == 'POST':
        success, message = db.create_order(user_email, PRODUCTS)
        
        if success:
            flash("Order placed successfully", "success")
            return redirect(url_for('success'))
        else:
            flash(message, "error")
            
    return render_template('checkout.html', cart=cart_data, total=total)

@app.route('/success')
def success():
    if 'user' not in session:
        return redirect(url_for('index'))
    return render_template('success.html')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
