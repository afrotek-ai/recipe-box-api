import sqlite3

def count_users(db_path):
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM users;")
    (count,) = cur.fetchone()
    conn.close()
    return count

def main():
    dev_db = "recipes.db"
    test_db = "test_recipes.db"

    print("Dev DB path:", dev_db)
    print("Test DB path:", test_db)

    print("Dev users:", count_users(dev_db))
    print("Test users:", count_users(test_db))

if __name__ == "__main__":
    main()