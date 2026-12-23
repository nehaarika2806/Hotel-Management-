HOTEL MANAGEMENT SYSTEM - GUI VERSION

FILES
- hotel_management_gui.py : graphical desktop application
- hotel_logo.png           : sunset and ocean logo

SETUP
1. Keep both files in the same folder.
2. Open hotel_management_gui.py in VS Code.
3. In the code, replace YOUR_MYSQL_PASSWORD with your actual MySQL root password.
   Keep the password inside the quotation marks.
4. Make sure MySQL Server is running.
5. Install the connector if needed:
   python -m pip install mysql-connector-python
6. Run:
   python hotel_management_gui.py

LOGIN
Username: admin
Password: admin123

IMPORTANT
This GUI version uses the same database name and table structure as the
console version: hotel_management. It does not delete your existing records.
Keep your old hotel_management.py file as a backup.
