
# STEP 0: Import libraries and connect to database
import sqlite3
import pandas as pd

conn = sqlite3.connect("data.sqlite")

# View database tables
pd.read_sql("""
    SELECT * FROM sqlite_master
""", conn)


# STEP 1: Find employees working in Boston
df_boston = pd.read_sql("""
    SELECT
        employees.firstName,
        employees.lastName
    FROM employees
    INNER JOIN offices
        ON employees.officeCode = offices.officeCode
    WHERE offices.city = 'Boston'
""", conn)


# STEP 2: Find offices with zero employees
df_zero_emp = pd.read_sql("""
    SELECT offices.*
    FROM offices
    LEFT JOIN employees
        ON offices.officeCode = employees.officeCode
    WHERE employees.employeeNumber IS NULL
""", conn)


# STEP 3: Return all employees and their office locations
df_employee = pd.read_sql("""
    SELECT
        employees.firstName,
        employees.lastName,
        offices.city,
        offices.state
    FROM employees
    LEFT JOIN offices
        ON employees.officeCode = offices.officeCode
    ORDER BY employees.firstName, employees.lastName
""", conn)


# STEP 4: Find customers who have never placed an order
df_contacts = pd.read_sql("""
    SELECT
        customers.contactFirstName,
        customers.contactLastName,
        customers.phone,
        customers.salesRepEmployeeNumber
    FROM customers
    LEFT JOIN orders
        ON customers.customerNumber = orders.customerNumber
    WHERE orders.orderNumber IS NULL
    ORDER BY customers.contactLastName
""", conn)


# STEP 5: Return customer contacts and their payment details
df_payment = pd.read_sql("""
    SELECT
        customers.contactFirstName,
        customers.contactLastName,
        payments.amount,
        payments.paymentDate
    FROM customers
    INNER JOIN payments
        ON customers.customerNumber = payments.customerNumber
    ORDER BY CAST(payments.amount AS REAL) DESC
""", conn)


# STEP 6: Find employees whose customers have an average
# credit limit greater than 90,000
df_credit = pd.read_sql("""
    SELECT
        employees.employeeNumber,
        employees.firstName,
        employees.lastName,
        COUNT(customers.customerNumber) AS num_customers
    FROM employees
    INNER JOIN customers
        ON employees.employeeNumber = customers.salesRepEmployeeNumber
    GROUP BY
        employees.employeeNumber,
        employees.firstName,
        employees.lastName
    HAVING AVG(customers.creditLimit) > 90000
    ORDER BY num_customers DESC
""", conn)


# STEP 7: Find the number of orders and total units sold
# for each product
df_product_sold = pd.read_sql("""
    SELECT
        products.productName,
        COUNT(orderDetails.orderNumber) AS numorders,
        SUM(orderDetails.quantityOrdered) AS totalunits
    FROM products
    INNER JOIN orderDetails
        ON products.productCode = orderDetails.productCode
    GROUP BY products.productCode, products.productName
    ORDER BY totalunits DESC
""", conn)


# STEP 8: Count the number of different customers
# who purchased each product
df_total_customers = pd.read_sql("""
    SELECT
        products.productName,
        products.productCode,
        COUNT(DISTINCT orders.customerNumber) AS numpurchasers
    FROM products
    INNER JOIN orderDetails
        ON products.productCode = orderDetails.productCode
    INNER JOIN orders
        ON orderDetails.orderNumber = orders.orderNumber
    GROUP BY products.productCode, products.productName
    ORDER BY numpurchasers DESC
""", conn)


# STEP 9: Count the number of customers per office
df_customers = pd.read_sql("""
    SELECT
        COUNT(customers.customerNumber) AS n_customers,
        offices.officeCode,
        offices.city
    FROM offices
    LEFT JOIN employees
        ON offices.officeCode = employees.officeCode
    LEFT JOIN customers
        ON employees.employeeNumber = customers.salesRepEmployeeNumber
    GROUP BY offices.officeCode, offices.city
""", conn)


# STEP 10: Find employees who sold products
# purchased by fewer than 20 different customers

df_under_20 = pd.read_sql("""
    WITH low_purchaser_products AS (
        SELECT
            orderDetails.productCode
        FROM orderDetails
        INNER JOIN orders
            ON orderDetails.orderNumber = orders.orderNumber
        GROUP BY orderDetails.productCode
        HAVING COUNT(DISTINCT orders.customerNumber) < 20
    )

    SELECT DISTINCT
        employees.employeeNumber,
        employees.firstName,
        employees.lastName,
        offices.city,
        offices.officeCode

    FROM employees

    INNER JOIN offices
        ON employees.officeCode = offices.officeCode

    INNER JOIN customers
        ON employees.employeeNumber = customers.salesRepEmployeeNumber

    INNER JOIN orders
        ON customers.customerNumber = orders.customerNumber

    INNER JOIN orderDetails
        ON orders.orderNumber = orderDetails.orderNumber

    WHERE orderDetails.productCode IN (
        SELECT productCode
        FROM low_purchaser_products
    )

    ORDER BY employees.employeeNumber
""", conn)


# STEP 11: Close the connection
conn.close()
