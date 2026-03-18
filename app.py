from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///marketplace.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Database Models
class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    items = db.relationship('Item', backref='category', lazy=True)

class Item(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    price = db.Column(db.Float, nullable=False)
    image = db.Column(db.String(500))  # Image filename
    seller_name = db.Column(db.String(100), nullable=False)
    seller_whatsapp = db.Column(db.String(20), nullable=False)  # For WhatsApp button
    seller_email = db.Column(db.String(100), nullable=False)    # For contact form
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'), nullable=False)
    sold = db.Column(db.Boolean, default=False)  # Track sold items
    date_posted = db.Column(db.DateTime, default=datetime.utcnow)

# Routes
@app.route('/')
def index():
    categories = Category.query.all()
    recent_items = Item.query.filter_by(sold=False).order_by(Item.date_posted.desc()).limit(10).all()
    return render_template('index.html', categories=categories, recent_items=recent_items)

@app.route('/category/<int:category_id>')
def category_view(category_id):
    category = Category.query.get_or_404(category_id)
    items = Item.query.filter_by(category_id=category_id, sold=False).all()
    return render_template('category.html', category=category, items=items)

@app.route('/item/<int:item_id>')
def item_view(item_id):
    item = Item.query.get_or_404(item_id)
    return render_template('product.html', item=item)

@app.route('/dashboard/<seller_name>')
def dashboard(seller_name):
    # Track revenue: sum of sold items
    sold_items = Item.query.filter_by(seller_name=seller_name, sold=True).all()
    total_revenue = sum(item.price for item in sold_items)
    active_items = Item.query.filter_by(seller_name=seller_name, sold=False).all()
    return render_template('dashboard.html',
                         sold_items=sold_items,
                         active_items=active_items,
                         total_revenue=total_revenue)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()  # Create database tables
    app.run(debug=True)