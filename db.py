import mysql.connector
import json

#  CONNECTION 

import mysql.connector
import json

def get_conn():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="actowiz",
        database="buyplastic"
    )

#  CREATE TABLE 

# def create_table():

#     query = """
#     CREATE TABLE IF NOT EXISTS product_variants (
#         id INT AUTO_INCREMENT PRIMARY KEY,
#         product_id INT ,
#         variant_id BIGINT UNIQUE,
#         sku VARCHAR(100),
#         color VARCHAR(100),
#         thickness VARCHAR(50),
#         size VARCHAR(100),
#         formatted_price VARCHAR(50),
#         price DECIMAL(10,2),
#         stock INT
#     )
#     """

#     cursor.execute(query)

#     conn.commit()

#     print("TABLE CREATED")

# #  INSERT 

# def insert_product(product_data):

#     query = """
#     INSERT IGNORE INTO product_variants
#     (
#         product_id,
#         variant_id,
#         sku,
#         color,
#         thickness,
#         size,
#         formatted_price,
#         price,
#         stock
#     )

#     VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
#     """

#     values = (

#         product_data["product_id"],

#         product_data["variant_id"],

#         product_data["sku"],

#         product_data["color"],

#         product_data["thickness"],

#         product_data["size"],

#         product_data["formatted_price"],

#         product_data["price"],

#         product_data["stock"]
#     )

#     cursor.execute(query, values)

#     conn.commit()


def create_table():
    conn = get_conn()
    cursor = conn.cursor()
    query = """
    CREATE TABLE IF NOT EXISTS product_variants_1 (

        id INT AUTO_INCREMENT PRIMARY KEY,

        product_id VARCHAR(50),

        variant_id BIGINT UNIQUE,

        sku VARCHAR(100),

        formatted_price VARCHAR(50),

        price DECIMAL(10,2),

        stock INT,

        attributes JSON
    )
    """

    cursor.execute(query)
    conn.commit()

def insert_product(product_data):
    conn = get_conn()
    cursor = conn.cursor()
    query = """
    INSERT IGNORE INTO product_variants_1
    (
        product_id,
        variant_id,
        sku,
        formatted_price,
        price,
        stock,
        attributes
    )
    VALUES (%s,%s,%s,%s,%s,%s,%s)
    """

    values = (

        product_data["product_id"],

        product_data["variant_id"],

        product_data["sku"],

        product_data["formatted_price"],

        product_data["price"],

        product_data["stock"],

        json.dumps(product_data["attributes"])
    )

    cursor.execute(query, values)
    conn.commit()

#  CLOSE 

def close_connection():
    conn = get_conn()
    cursor = conn.cursor()
    cursor.close()
    conn.close()

def create_table_category():
    conn = get_conn()
    cursor = conn.cursor()
    query = """
    CREATE TABLE IF NOT EXISTS categories (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            url TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    conn.commit()
    cursor.execute(query)

    print("table created")

def insert_category(name,url):
    conn = get_conn()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO categories (name, url) VALUES (%s, %s)",
        (name, url)
    )
    conn.commit()


    
def create_table_product_links():
    conn = get_conn()
    cursor = conn.cursor()
    query = """
    CREATE TABLE IF NOT EXISTS products (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255),
    url varchar(500),
    UNIQUE(url)
    )
        """
    conn.commit()
    cursor.execute(query)

    print("table created")




def insert_product(name, url):
    conn = get_conn()
    cursor = conn.cursor()
    query = """
    INSERT IGNORE INTO products (name, url)
    VALUES (%s, %s)
    """

    cursor.execute(query, (name, url))
    conn.commit()



#  CREATE TABLE 
def create_table():
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS product_variants_1 (
            id INT AUTO_INCREMENT PRIMARY KEY,
            product_id VARCHAR(50),
            variant_id BIGINT UNIQUE,
            sku VARCHAR(100),
            formatted_price VARCHAR(50),
            price DECIMAL(10,2),
            stock INT,
            attributes JSON
        )
    """)


    conn.commit()
    print("TABLES READY")



#  TABLES 
def create_tables():
    conn = get_conn()
    cursor = conn.cursor()

    # product variants table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS product_variants_1 (
            id INT AUTO_INCREMENT PRIMARY KEY,
            product_name VARCHAR(255),
            product_url TEXT,
            product_id VARCHAR(50),
            variant_id BIGINT UNIQUE,
            sku VARCHAR(100) unique,
            formatted_price VARCHAR(50),
            price DECIMAL(10,2),
            stock INT,
            attributes JSON
        )
    """)



    conn.commit()
    print("TABLES READY")


#  GET PRODUCTS 
def get_products():
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT name, url 
        FROM products 
        WHERE status='pending'
    """)
    return cursor.fetchall()


#  INSERT VARIANT 
def insert_variant(data):
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT IGNORE INTO product_variants_1
        (product_name, product_url, product_id, variant_id, sku,
         formatted_price, price, stock, attributes)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
    """, (
        data["product_name"],
        data["product_url"],
        data["product_id"],
        data["variant_id"],
        data["sku"],
        data["formatted_price"],
        data["price"],
        data["stock"],
        json.dumps(data["attributes"])
    ))

    conn.commit()


#  UPDATE STATUS 
def mark_done(url):
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE products 
        SET status='done' 
        WHERE url=%s
    """, (url,))
    conn.commit()


#  SAVE HTML PATH 
def save_html_path(url, path):
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE products 
        SET html_path=%s 
        WHERE url=%s
    """, (path, url))
    conn.commit()


#  CLOSE 
def close_db():
    conn = get_conn()
    cursor = conn.cursor()
    cursor.close()
    conn.close()