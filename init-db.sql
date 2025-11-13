-- ===========================================
-- Database Initialization Script
-- Create databases for each microservice
-- ===========================================

-- Create User Service Database
CREATE DATABASE user_db;
GRANT ALL PRIVILEGES ON DATABASE user_db TO postgres;

-- Create Product Service Database
CREATE DATABASE product_db;
GRANT ALL PRIVILEGES ON DATABASE product_db TO postgres;

-- Create Order Service Database
CREATE DATABASE order_db;
GRANT ALL PRIVILEGES ON DATABASE order_db TO postgres;

-- Connect to user_db and create uuid extension
\c user_db;
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Connect to product_db and create uuid extension
\c product_db;
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Connect to order_db and create uuid extension
\c order_db;
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Log success
\echo 'Successfully created databases: user_db, product_db, order_db'

