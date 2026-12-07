# 🍔 Zomato - Food Delivery Application

A full-stack food delivery application inspired by Zomato, with a Python Flask backend and HTML/CSS/JavaScript frontend.

## Features

- 🏪 Browse restaurants
- 🍽️ View restaurant menus
- 🛒 Place orders
- 📱 Responsive design
- 🔄 Real-time order status
- 📍 Delivery tracking

## Project Structure

```
Restaurant/
├── app/
│   ├── app.py              # Flask backend application
│   └── __init__.py
├── frontend/
│   ├── index.html          # Main page
│   ├── style.css           # Styling
│   └── app.js              # Frontend logic
├── tests/
│   └── test_api.py         # API tests
├── knowledge_base/         # Documentation
├── screenshots/            # App screenshots
├── requirements.txt        # Python dependencies
├── package.json           # Project metadata
├── pytest.ini             # Pytest configuration
├── .env.example           # Environment variables template
├── .gitignore             # Git ignore file
└── README.md              # This file
```

## Prerequisites

- Python 3.8+
- pip (Python package manager)
- A modern web browser

## Installation

1. **Clone or navigate to the project directory:**
   ```bash
   cd /Users/papalle/Desktop/Restaurant
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables:**
   ```bash
   cp .env.example .env
   # Edit .env if needed
   ```

## Running the Application

### Option 1: Run Backend and Frontend Separately

**Terminal 1 - Start the Backend (Flask API):**
```bash
cd /Users/papalle/Desktop/Restaurant/app
python app.py
```
The API will run on `http://localhost:5000`

**Terminal 2 - Start the Frontend (HTTP Server):**
```bash
cd /Users/papalle/Desktop/Restaurant/frontend
python -m http.server 8000
```
Access the app at `http://localhost:8000`

### Option 2: Use npm scripts (if Node.js is available)

```bash
# In one terminal, run backend
npm run dev

# In another terminal, run frontend
npm run serve
```

## API Endpoints

### Health Check
- `GET /api/health` - Check if API is running

### Restaurants
- `GET /api/restaurants` - Get all restaurants
- `POST /api/restaurants` - Create a new restaurant
- `GET /api/restaurants/<id>` - Get restaurant details
- `GET /api/restaurants/<id>/menu` - Get restaurant menu

### Menu Items
- `POST /api/menu-items` - Add menu item

### Orders
- `POST /api/orders` - Create new order
- `GET /api/orders/<id>` - Get order details
- `PUT /api/orders/<id>/status` - Update order status

## Testing

Run the test suite:
```bash
pytest tests/
```

## Sample Data

The application includes sample restaurants:
- **Burger Palace** - American cuisine
- **Spice Garden** - Indian cuisine
- **Pasta House** - Italian cuisine

## Database

SQLite database is used for local development. Database file: `zomato.db`

## Troubleshooting

### CORS Issues
Make sure the frontend is making requests to `http://localhost:5000` correctly. CORS is enabled in the Flask app.

### Port Already in Use
- Backend: Change port in `app.py` (default: 5000)
- Frontend: Use different port: `python -m http.server 9000`

### Module Not Found
Make sure you've activated the virtual environment and installed requirements:
```bash
source venv/bin/activate
pip install -r requirements.txt
```

## Contributing

1. Create a new branch for features
2. Make your changes
3. Test your changes
4. Submit a pull request

## License

ISC

## Support

For issues or questions, please open an issue in the project repository.

---

**Happy Food Ordering! 🍕🍜🍱**
