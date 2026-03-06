# HomeMade Pickles & Snacks

An e-commerce platform for selling homemade pickles and snacks. Built with Python, Flask, and MongoDB.

## Features
- User Authentication (Signup, Login, Logout)
- Browse Products (Veg Pickles, Non-Veg Pickles, Snacks)
- Shopping Cart functionality
- Order Processing
- Modular DB design for future AWS DynamoDB migration

## Prerequisites
- Python 3.x
- MongoDB (running locally on port 27017)

## Setup and Run Locally

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run MongoDB:**
   Ensure MongoDB provides an endpoint at `mongodb://localhost:27017`.

3. **Populate demo data (Optional):**
   You can add documents to the `products` collection under the `pickle_store` database to display items on the frontend.

4. **Run the Flask application:**
   ```bash
   python app.py
   ```
   
5. **Access the application:**
   Open `http://127.0.0.1:5000` in your browser.

## Future AWS Deployment

To deploy this application to AWS in the future, follow these high-level steps:

1. **EC2 Deployment:**
   - Launch an AWS EC2 instance (e.g., using Amazon Linux 2 or Ubuntu).
   - Set up Python and required packages on the instance.
   - Use `gunicorn` and `nginx` as a production server for the Flask application.

2. **DynamoDB Migration:**
   - The database interactions are abstracted in `db_manager.py`.
   - Implement boto3 logic within `db_manager.py` to target AWS DynamoDB instead of PyMongo.
   - Create tables in DynamoDB (users, products, orders, cart) matching the required attributes.

3. **IAM Roles:**
   - Assign an IAM role to the EC2 instance granting specifically scoped permissions (e.g., `AmazonDynamoDBFullAccess` or a Custom Policy) to access DynamoDB securely without hardcoded credentials.

4. **CloudWatch Monitoring:**
   - Set up CloudWatch Agent on the EC2 instance for tracking application logs.
   - Configure Flask to stream logs using Python's `logging` module configured for AWS CloudWatch.
