const API_BASE_URL = 'http://localhost:5000/api';

// Initialize app
document.addEventListener('DOMContentLoaded', () => {
    checkAPIHealth();
    loadRestaurants();
});

// Check API Health
async function checkAPIHealth() {
    try {
        const response = await fetch(`${API_BASE_URL}/health`);
        const data = await response.json();
        const statusElement = document.getElementById('api-status');
        if (response.ok) {
            statusElement.textContent = '✓ Online';
            statusElement.classList.remove('error');
        } else {
            statusElement.textContent = '✗ Offline';
            statusElement.classList.add('error');
        }
    } catch (error) {
        const statusElement = document.getElementById('api-status');
        statusElement.textContent = '✗ Offline';
        statusElement.classList.add('error');
        console.error('Health check failed:', error);
    }
}

// Load Restaurants
async function loadRestaurants() {
    try {
        const response = await fetch(`${API_BASE_URL}/restaurants`);
        const restaurants = await response.json();
        displayRestaurants(restaurants);
    } catch (error) {
        console.error('Error loading restaurants:', error);
        document.getElementById('restaurants-list').innerHTML = '<p>Error loading restaurants</p>';
    }
}

// Display Restaurants
function displayRestaurants(restaurants) {
    const container = document.getElementById('restaurants-list');
    if (restaurants.length === 0) {
        container.innerHTML = '<p>No restaurants available</p>';
        return;
    }

    container.innerHTML = restaurants.map(restaurant => `
        <div class="restaurant-card" onclick="viewRestaurant(${restaurant.id})">
            <div class="restaurant-card-header">
                <div class="restaurant-name">${restaurant.name}</div>
                <div class="restaurant-cuisine">${restaurant.cuisine}</div>
                <div class="restaurant-rating">⭐ ${restaurant.rating}</div>
            </div>
            <div class="restaurant-card-body">
                <div class="restaurant-info">
                    <div>📍 ${restaurant.address}</div>
                    <div>⏱️ ${restaurant.delivery_time} mins</div>
                    <div>💰 Delivery: $${restaurant.delivery_fee.toFixed(2)}</div>
                </div>
                <button class="btn" onclick="event.stopPropagation(); orderFromRestaurant(${restaurant.id})">
                    Order Now
                </button>
            </div>
        </div>
    `).join('');
}

// View Restaurant Details
async function viewRestaurant(restaurantId) {
    try {
        const response = await fetch(`${API_BASE_URL}/restaurants/${restaurantId}/menu`);
        const menu = await response.json();
        alert(`Menu items: ${menu.length > 0 ? menu.map(m => `${m.name} ($${m.price})`).join(', ') : 'No items available'}`);
    } catch (error) {
        console.error('Error loading menu:', error);
    }
}

// Order from Restaurant
async function orderFromRestaurant(restaurantId) {
    try {
        const totalPrice = (Math.random() * 50 + 10).toFixed(2);
        const response = await fetch(`${API_BASE_URL}/orders`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                restaurant_id: restaurantId,
                total_price: parseFloat(totalPrice)
            })
        });

        if (response.ok) {
            const order = await response.json();
            alert(`Order placed successfully! Order ID: ${order.id}`);
            loadOrders();
        } else {
            alert('Failed to place order');
        }
    } catch (error) {
        console.error('Error placing order:', error);
        alert('Error placing order');
    }
}

// Load Orders (placeholder - would need user session)
async function loadOrders() {
    // This is a placeholder - in a real app, you'd fetch user's orders
    const ordersList = document.getElementById('orders-list');
    ordersList.innerHTML = '<p>Orders will appear here</p>';
}
