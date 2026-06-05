import mysql.connector

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="gaurav@2K04",
    database="healthcore"
)

print("Connected successfully!")
conn.close()
