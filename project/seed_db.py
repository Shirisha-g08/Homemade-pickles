from werkzeug.security import generate_password_hash
from db_manager import db

# Clear existing rows using MongoDB
db.products.delete_many({})
db.users.delete_many({})

sample_products = [
    {
        "product_id": "P001",
        "name": "Spicy Mango Pickle",
        "category": "Veg Pickles",
        "price": 150.00,
        "description": "Traditional homemade spicy mango pickle made with farm-fresh raw mangoes and authentic spices.",
        "image": "mango_pickle.jpg",
        "stock": 50
    },
    {
        "product_id": "P002",
        "name": "Classic Lemon Pickle",
        "category": "Veg Pickles",
        "price": 120.00,
        "description": "Tangy and sweet lemon pickle, aged to perfection. A perfect accompaniment to Indian meals.",
        "image": "lemon_pickle.jpg",
        "stock": 40
    },
    {
        "product_id": "P003",
        "name": "Garlic Delight Pickle",
        "category": "Veg Pickles",
        "price": 160.00,
        "description": "Pungent and flavorful garlic cloves completely soaked in traditional spices and mustard oil.",
        "image": "garlic_pickle.jpg",
        "stock": 35
    },
    {
        "product_id": "P004",
        "name": "Andhra Chicken Pickle",
        "category": "Non Veg Pickles",
        "price": 280.00,
        "description": "Authentic spicy Andhra style boneless chicken pickle. A feast for meat lovers.",
        "image": "chicken_pickle.jpg",
        "stock": 25
    },
    {
        "product_id": "P005",
        "name": "Prawns Masala Pickle",
        "category": "Non Veg Pickles",
        "price": 320.00,
        "description": "Premium prawns marinated in coastal spices. Gives an exquisite burst of flavors.",
        "image": "prawns_pickle.jpg",
        "stock": 15
    },
    {
        "product_id": "P006",
        "name": "Mutton Keema Pickle",
        "category": "Non Veg Pickles",
        "price": 350.00,
        "description": "Finely minced mutton cooked with traditional dry spices and preserved naturally.",
        "image": "mutton_pickle.jpg",
        "stock": 20
    },
    {
        "product_id": "P007",
        "name": "Crispy Murukku",
        "category": "Snacks",
        "price": 80.00,
        "description": "Crunchy South Indian savory snack made from rice flour and urad dal.",
        "image": "murukku.jpg",
        "stock": 100
    },
    {
        "product_id": "P008",
        "name": "Spicy Mixture",
        "category": "Snacks",
        "price": 90.00,
        "description": "A delightful blend of roasted nuts, sev, boondi, and spices. Perfect tea-time companion.",
        "image": "mixture.jpg",
        "stock": 80
    },
    {
        "product_id": "P009",
        "name": "Sweet Banana Chips",
        "category": "Snacks",
        "price": 110.00,
        "description": "Authentic Kerala style sweet and crispy banana chips fried in pure coconut oil.",
        "image": "banana_chips.jpg",
        "stock": 60
    }
]

db.products.insert_many(sample_products)
print("Demo products added to the MongoDB database.")

# Add a test user
db.create_user("Test User", "test@example.com", "password123")
print("Test user created: email 'test@example.com', password 'password123'")
