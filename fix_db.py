import sqlite3
import os

db_path = os.path.abspath("society_data.db")
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# 1. Delete the ledger payments for Member 10 (Loan Disbursement only)
cursor.execute("DELETE FROM ledger WHERE member_id = 10 AND account_head LIKE '%Disbursement%'")

# 2. Reset the loan status
cursor.execute("UPDATE loans SET status = 'Sanctioned', balance = principal WHERE member_id = 10")

conn.commit()
print("Member 10 cleaned. Ledger entries removed and status reset to Sanctioned.")
conn.close()