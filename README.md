![image alt](https://github.com/schizoscar/HashHaven/blob/63df5236cb5a2a9cf040226a52ff0c43dcc03320/HashHavenLogo.png)
<div align="center">

## ๑՞. File Management with Encryption, Logging, and Integrity Checks .՞๑

### List of Features
| Feature         | Description                          |
|----------------|----------------------------------|
| Secure Login System  | Authenticates users with hashed passwords (bcrypt) and strong password rules|
| Auto Logout	 | Automatically logs out users after inactivity to prevent unauthorized access |
| File Encryption | Encrypts files using Fernet symmetric encryption for confidentiality |
| File Decryption | Decrypts files only with valid keys and user permissions |
| User Data Encryption | 	Encrypts and decrypts user data (user.json) automatically |
| Log Management | Logs login attempts, file access, and IP/location data with timestamps |
| Log Integrity Check	 | Detects tampering with log entries using SHA-256 hashing |
| File Integrity Check	 | Verifies if uploaded files have been altered using SHA-256 hashes |
| Upload Restrictions	 | Only allows specific file types and sizes (max 50MB) to be uploaded |
| Input Validation	 | Prevents injection attacks by validating all user inputs |
| Dashboard	 | Central hub for accessing features like encryption, decryption, and logs |
| Export Logs	 | Allows exporting logs in CSV format for audits or backups |
| Responsive GUI	 | User-friendly graphical interface built with Tkinter and custom styling |

## Installation
1. Clone the repository:
```
   git clone https://github.com/schizoscar/HashHaven.git
```
2. Install dependencies:
```
   pip install -r requirements.txt
```
3. Run the application:
```
   python main.py
```

</div>
