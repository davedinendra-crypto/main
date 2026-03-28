from PyQt6.QtWidgets import QMessageBox
def admin_reset_2026_interest(self):
    # Admin confirmation
    if QMessageBox.warning(self, "Reset Data", "This will delete 2026 interest entries and unlock the year. Proceed?",
                           QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No) == QMessageBox.StandardButton.Yes:
        cursor = self.db.conn.cursor()

        # A. Delete old interest entries (assuming they were tagged with 'Interest on Member Subscription')
        cursor.execute(
            "DELETE FROM ledger WHERE account_head = 'Interest on Member Subscription' AND date LIKE '2026%'")

        # B. Unlock the Safety Flag for 2026
        cursor.execute(
            "UPDATE system_locks SET is_locked=0 WHERE process_name='subscription_interest' AND last_run_year=2026")

        self.db.conn.commit()
        QMessageBox.information(self, "Ready", "2026 Interest entries deleted. You can now run the process again.")