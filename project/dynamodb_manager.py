from werkzeug.security import generate_password_hash, check_password_hash
import boto3
from boto3.dynamodb.conditions import Key
import uuid
import datetime

# AWS DynamoDB Manager
class DynamoDBManager:
    def __init__(self):
        # Initialize DynamoDB resource
        self.dynamodb = boto3.resource('dynamodb', region_name='ap-south-1')
        
        # Initialize table definitions
        self.users_table = self.dynamodb.Table('users')
        self.cart_table = self.dynamodb.Table('cart')
        self.orders_table = self.dynamodb.Table('orders')

    # --- User Management ---
    def create_user(self, name, email, password):
        # Check if user already exists
        response = self.users_table.get_item(Key={'email': email})
        if 'Item' in response:
            return False  # User already exists
            
        hashed_password = generate_password_hash(password)
        self.users_table.put_item(
            Item={
                'email': email,
                'name': name,
                'password': hashed_password
            }
        )
        return True

    def authenticate_user(self, email, password):
        response = self.users_table.get_item(Key={'email': email})
        user = response.get('Item')
        
        if user and check_password_hash(user['password'], password):
            return {"email": user["email"], "name": user["name"]}
        return None

    # --- Cart Management ---
    def get_cart(self, user_email):
        response = self.cart_table.query(
            KeyConditionExpression=Key('user_email').eq(user_email)
        )
        items = response.get('Items', [])
        return {"user_email": user_email, "items": items}

    def add_to_cart(self, user_email, product_id, name, price, image, quantity=1):
        target_product_id = str(product_id)
        
        # Check if the item already exists in the cart using get_item
        response = self.cart_table.get_item(
            Key={
                'user_email': user_email,
                'product_id': target_product_id
            }
        )
        existing_item = response.get('Item')
        
        if existing_item:
            # Item exists, update the quantity using update_item
            new_quantity = int(existing_item.get('quantity', 0)) + int(quantity)
            self.cart_table.update_item(
                Key={
                    'user_email': user_email,
                    'product_id': target_product_id
                },
                UpdateExpression="set quantity = :q",
                ExpressionAttributeValues={
                    ':q': new_quantity
                }
            )
        else:
            # Item does not exist, insert it using put_item
            self.cart_table.put_item(
                Item={
                    "user_email": user_email,
                    "product_id": target_product_id,
                    "name": name,
                    # Decimal types might be needed but we can store price as string/number safely in DynamoDB using dynamodb context. 
                    # Python decimal module handles conversions elegantly since boto3 expects it, however, since cart doesn't directly mutate price, normal primitives usually work. 
                    # If issues arise, we can cast to Decimal.
                    # Price is incoming as a float. DynamoDB requires Decimals.
                    "price": str(price), # We convert to string or decimal. Let's use Decimal approach below.
                    "image": image,
                    "quantity": int(quantity)
                }
            )
            
            # Since boto3 requires Decimal for floating point, we will import and cast
            from decimal import Decimal
            self.cart_table.put_item(
                Item={
                    "user_email": user_email,
                    "product_id": target_product_id,
                    "name": name,
                    "price": Decimal(str(price)), 
                    "image": image,
                    "quantity": int(quantity)
                }
            )
            
        return True

    def remove_from_cart(self, user_email, product_id):
        self.cart_table.delete_item(
            Key={
                "user_email": user_email,
                "product_id": str(product_id)
            }
        )

    def clear_cart(self, user_email):
        # In DynamoDB, to clear a user's cart efficiently, we must query their items and delete them individually (or use batch writing).
        cart_data = self.get_cart(user_email)
        items = cart_data.get('items', [])
        
        if items:
            with self.cart_table.batch_writer() as batch:
                for item in items:
                    batch.delete_item(
                        Key={
                            'user_email': user_email,
                            'product_id': item['product_id']
                        }
                    )

    # --- Order Management ---
    def create_order(self, user_email, products_list):
        cart = self.get_cart(user_email)
        if not cart or not cart.get("items"):
            return False, "Cart is empty"
            
        # Validate stock before processing
        for item in cart["items"]:
            product = next((p for p in products_list if str(p['product_id']) == str(item['product_id'])), None)
            if product:
                if int(product.get("stock", 0)) < int(item["quantity"]):
                    return False, f"Not enough stock for {item['name']}"
            else:
                return False, f"Product {item['name']} not found"
                
        # Calculate total and deduct stock
        total = 0
        from decimal import Decimal
        for item in cart["items"]:
            item_price = float(item.get("price", 0))
            item_qty = int(item.get("quantity", 0))
            total += item_price * item_qty
            
            # Update local products list stock
            product = next((p for p in products_list if str(p['product_id']) == str(item['product_id'])), None)
            if product:
                product["stock"] -= item_qty
                
        order_id = str(uuid.uuid4())
        
        # Save order
        self.orders_table.put_item(
            Item={
                "order_id": order_id,
                "user_email": user_email,
                "items": cart["items"],
                "total": Decimal(str(total)),
                "status": "Completed",
                "timestamp": datetime.datetime.utcnow().isoformat()
            }
        )
            
        self.clear_cart(user_email)
        return True, "Order placed successfully"

    # --- Recommendations ---
    def get_recommendations(self, user_email, products_list):
        # We need to scan/query over user's orders
        # In this simplistic design, order table doesn't have an index on user_email by default.
        # However, we can perform a scan based on user_email (or a Global Secondary Index if it existed).
        # We'll use a scan here for simplicity considering it's a small app. A GSI on user_email is recommended in prod.
        """
        Note: If this was a massive DB, an index like "user_email-index" on the orders table would be required.
        """
        response = self.orders_table.scan(
            FilterExpression=Key('user_email').eq(user_email)
        )
        orders = response.get('Items', [])
        
        if not orders:
            return []
            
        purchased_product_ids = set()
        purchased_categories = set()
        
        for order in orders:
            for item in order.get("items", []):
                purchased_product_ids.add(str(item["product_id"]))
                product = next((p for p in products_list if str(p['product_id']) == str(item['product_id'])), None)
                if product:
                    purchased_categories.add(product.get("category"))
                    
        if not purchased_categories:
            return []
            
        recommendations = []
        for product in products_list:
            if product.get("category") in purchased_categories and str(product["product_id"]) not in purchased_product_ids:
                recommendations.append(product)
                
        # If no unpurchased products in similar categories, just recommend other items from those categories
        if not recommendations:
            for product in products_list:
                if product.get("category") in purchased_categories:
                    recommendations.append(product)
                    
        # Remove duplicates while preserving order
        unique_recommendations = []
        seen = set()
        for r in recommendations:
            if r["product_id"] not in seen:
                unique_recommendations.append(r)
                seen.add(r["product_id"])
                
        return unique_recommendations[:4]
