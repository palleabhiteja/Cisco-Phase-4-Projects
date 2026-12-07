from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

# Database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///zomato.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key')

db = SQLAlchemy(app)

# Models
class Restaurant(db.Model):
    __tablename__ = 'restaurants'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    cuisine = db.Column(db.String(100), nullable=False)
    rating = db.Column(db.Float, default=4.5)
    delivery_time = db.Column(db.Integer, default=30)
    delivery_fee = db.Column(db.Float, default=2.0)
    address = db.Column(db.String(255), nullable=False)
    menu_items = db.relationship('MenuItem', backref='restaurant', lazy=True, cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'cuisine': self.cuisine,
            'rating': self.rating,
            'delivery_time': self.delivery_time,
            'delivery_fee': self.delivery_fee,
            'address': self.address
        }

class MenuItem(db.Model):
    __tablename__ = 'menu_items'
    id = db.Column(db.Integer, primary_key=True)
    restaurant_id = db.Column(db.Integer, db.ForeignKey('restaurants.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(255))
    price = db.Column(db.Float, nullable=False)
    category = db.Column(db.String(50))

    def to_dict(self):
        return {
            'id': self.id,
            'restaurant_id': self.restaurant_id,
            'name': self.name,
            'description': self.description,
            'price': self.price,
            'category': self.category
        }

class Order(db.Model):
    __tablename__ = 'orders'
    id = db.Column(db.Integer, primary_key=True)
    restaurant_id = db.Column(db.Integer, db.ForeignKey('restaurants.id'), nullable=False)
    total_price = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default='pending')
    created_at = db.Column(db.DateTime, default=db.func.now())

    def to_dict(self):
        return {
            'id': self.id,
            'restaurant_id': self.restaurant_id,
            'total_price': self.total_price,
            'status': self.status,
            'created_at': str(self.created_at)
        }

# Routes
@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'Zomato API is running!', 'message': 'Welcome to Zomato'}), 200

@app.route('/api/restaurants', methods=['GET'])
def get_restaurants():
    restaurants = Restaurant.query.all()
    return jsonify([r.to_dict() for r in restaurants]), 200

@app.route('/api/restaurants', methods=['POST'])
def create_restaurant():
    data = request.json
    restaurant = Restaurant(
        name=data.get('name'),
        cuisine=data.get('cuisine'),
        rating=data.get('rating', 4.5),
        delivery_time=data.get('delivery_time', 30),
        delivery_fee=data.get('delivery_fee', 2.0),
        address=data.get('address')
    )
    db.session.add(restaurant)
    db.session.commit()
    return jsonify(restaurant.to_dict()), 201

@app.route('/api/restaurants/<int:restaurant_id>', methods=['GET'])
def get_restaurant(restaurant_id):
    restaurant = Restaurant.query.get(restaurant_id)
    if not restaurant:
        return jsonify({'error': 'Restaurant not found'}), 404
    return jsonify(restaurant.to_dict()), 200

@app.route('/api/restaurants/<int:restaurant_id>/menu', methods=['GET'])
def get_menu(restaurant_id):
    menu_items = MenuItem.query.filter_by(restaurant_id=restaurant_id).all()
    return jsonify([item.to_dict() for item in menu_items]), 200

@app.route('/api/menu-items', methods=['POST'])
def create_menu_item():
    data = request.json
    menu_item = MenuItem(
        restaurant_id=data.get('restaurant_id'),
        name=data.get('name'),
        description=data.get('description'),
        price=data.get('price'),
        category=data.get('category')
    )
    db.session.add(menu_item)
    db.session.commit()
    return jsonify(menu_item.to_dict()), 201

@app.route('/api/orders', methods=['POST'])
def create_order():
    data = request.json
    order = Order(
        restaurant_id=data.get('restaurant_id'),
        total_price=data.get('total_price'),
        status='pending'
    )
    db.session.add(order)
    db.session.commit()
    return jsonify(order.to_dict()), 201

@app.route('/api/orders/<int:order_id>', methods=['GET'])
def get_order(order_id):
    order = Order.query.get(order_id)
    if not order:
        return jsonify({'error': 'Order not found'}), 404
    return jsonify(order.to_dict()), 200

@app.route('/api/orders/<int:order_id>/status', methods=['PUT'])
def update_order_status(order_id):
    order = Order.query.get(order_id)
    if not order:
        return jsonify({'error': 'Order not found'}), 404
    data = request.json
    order.status = data.get('status')
    db.session.commit()
    return jsonify(order.to_dict()), 200

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        # Add sample data
        if Restaurant.query.count() == 0:
            sample_restaurants = [
                Restaurant(
                    name='Burger Palace',
                    cuisine='American',
                    rating=4.5,
                    delivery_time=30,
                    delivery_fee=2.0,
                    address='123 Main St, Downtown'
                ),
                Restaurant(
                    name='Spice Garden',
                    cuisine='Indian',
                    rating=4.7,
                    delivery_time=25,
                    delivery_fee=1.5,
                    address='456 Oak Ave, Midtown'
                ),
                Restaurant(
                    name='Pasta House',
                    cuisine='Italian',
                    rating=4.4,
                    delivery_time=35,
                    delivery_fee=2.5,
                    address='789 Pine Rd, Uptown'
                )
            ]
            db.session.add_all(sample_restaurants)
            db.session.commit()

    app.run(debug=True, host='0.0.0.0', port=5000)
