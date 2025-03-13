import tkinter as tk
from tkinter import messagebox, ttk, filedialog, PhotoImage, font
import json
import bcrypt
import requests
import os
import hashlib
import sys
from datetime import datetime
import csv
from cryptography.fernet import Fernet
from PIL import Image, ImageTk
import re  

# Constants
DATA_DIR = "data"
USER_FILE = os.path.join(DATA_DIR, "users.json")
KEY_FILE = os.path.join(DATA_DIR, "secret.key")  # File to store the encryption key
LOGS_FILE = os.path.join(DATA_DIR, "logs.json")
INACTIVITY_TIMEOUT = 5 * 60 * 1000  # 5 minutes in milliseconds

# Define allowed file types and maximum file size (in bytes)
ALLOWED_FILE_TYPES = [".txt", ".pdf", ".docx", ".xlsx", ".pptx", ".jpg", ".png", ".gif", ".mp3", ".mp4", ".zip", ".encrypted"]
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50 MB

# Ensure data directory exists
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

# Initialize window
root = tk.Tk()
# apply_global_styles(root)
root.title("HashHaven")
root.geometry("800x600")

# Global variables
current_user = None
inactivity_timer = None

# Set global styles
def apply_global_styles(root):
    # Background color
    root.configure(bg="#FAF9F6")  # Cream/off-white background

    # Fonts
    button_font = ("System", 14)  # Modern font for buttons
    label_font = ("System",12)   # Modern font for labels
    entry_font = ("System", 12)   # Modern font for text boxes

    # Colors
    accent_blue = "#A2D5F2"        # Pastel blue
    hover_color = "#D6EAF8"        # Light pastel hover color
    accent_purple = "#C3B1E1"      # Pastel purple
    unseen_logs_color = "#FF6F61"  # Red for unseen logs
    entry_bg = "#FAF9F6"           # Cream background for text boxes
    entry_fg = "black"             # Text color for text boxes
    label_fg = "#1F3B4D"
    entry_border = "#A2D5F2"       # Border color for text boxes

    # Global button styles
    root.option_add("*Button.Font", button_font)
    root.option_add("*Button.Background", accent_blue)
    root.option_add("*Button.Foreground", "#1F3B4D")
    root.option_add("*Button.activeBackground", hover_color)  # Click effect
    root.option_add("*Button.activeForeground", "#FAF9F6")
    root.option_add("*Button.relief", "raised")               # Soft relief for a rounded effect
    root.option_add("*Button.borderWidth", 2)
    root.option_add("*Button.padX", 10)                       # Add padding for a spacious feel
    root.option_add("*Button.padY", 5)

    # Global label styles
    root.option_add("*Label.Font", label_font)
    root.option_add("*Label.Background", "#FAF9F6")          # Match the background
    #root.option_add("*Label.Foreground", "black")
    root.option_add("*Label.Foreground", label_fg)   

    # Global text box (Entry) styles
    root.option_add("*Entry.Font", entry_font)
    root.option_add("*Entry.Background", entry_bg)           # Cream background
    root.option_add("*Entry.Foreground", entry_fg)           # Black text
    root.option_add("*Entry.borderWidth", 1)                 # Border width
    root.option_add("*Entry.highlightThickness", 1)          # Border thickness
    root.option_add("*Entry.highlightBackground", entry_border)  # Border color
    root.option_add("*Entry.highlightColor", entry_border)   # Border color when focused

    # Apply consistent padding and text alignment
    root.option_add("*Button.anchor", "center")
    root.option_add("*Label.anchor", "w")                    # Left-align labels

    # Hover effect functions
    def on_hover(event):
        if event.widget.cget("bg") != unseen_logs_color:  # Don't override red color
            event.widget.config(bg=hover_color)

    def on_leave(event):
        if event.widget.cget("bg") != unseen_logs_color:  # Don't override red color
            event.widget.config(bg=accent_blue)

    def on_click(event):
        if event.widget.cget("bg") != unseen_logs_color:  # Don't override red color
            event.widget.config(bg=accent_purple)
        event.widget.invoke()  # Trigger the button's command

    # Bind hover effects globally to all buttons
    root.bind_class("Button", "<Enter>", on_hover)
    root.bind_class("Button", "<Leave>", on_leave)
    root.bind_class("Button", "<Button-1>", on_click)

apply_global_styles(root)

'''
def generate_and_save_key():
    if not os.path.exists(KEY_FILE):
        key = Fernet.generate_key()
        with open(KEY_FILE, "wb") as key_file:
            key_file.write(key)
        print("Key generated and saved to:", KEY_FILE)
    else:
        print("Key already exists at:", KEY_FILE)

# Run this once to generate the key
generate_and_save_key()
'''

def load_key():
    if not os.path.exists(KEY_FILE):
        raise FileNotFoundError("Encryption key not found. Please generate the key first.")
    with open(KEY_FILE, "rb") as key_file:
        return key_file.read()

'''
    # Function to encrypt the users file
def encrypt_users_file():
    key = load_key()
    cipher = Fernet(key)

    # Load plaintext data
    with open(USER_FILE, "r") as f:
        plaintext_data = f.read()

    # Encrypt the data
    encrypted_data = cipher.encrypt(plaintext_data.encode("utf-8"))

    # Save the encrypted data
    with open(USER_FILE, "wb") as f:
        f.write(encrypted_data)

# Run this once to encrypt the users file
encrypt_users_file()
'''

# Clear frame function
def clear_frame():
    for widget in root.winfo_children():
        widget.destroy()

# Exit program
def exit_program():
    root.destroy()

# Get external IP address
def get_ip_address():
    try:
        response = requests.get("https://api.ipify.org?format=json")
        return response.json().get("ip", "Unknown IP")
    except requests.exceptions.RequestException:
        return "Unknown IP"

# Get location from IP
def get_location(ip):
    try:
        response = requests.get(f"http://ip-api.com/json/{ip}")
        data = response.json()
        if data["status"] == "success":
            return {
                "country": data.get("country", "Unknown"),
                "state": data.get("regionName", "Unknown"),
                "city": data.get("city", "Unknown")
            }
        else:
            return {"country": "Unknown", "state": "Unknown", "city": "Unknown"}
    except requests.exceptions.RequestException:
        return {"country": "Unknown", "state": "Unknown", "city": "Unknown"}

# Function to load users (with decryption)
def load_users():
    key = load_key()
    if not os.path.exists(USER_FILE):
        return {}  # Return an empty dict if the file doesn't exist
    with open(USER_FILE, "rb") as f:
        encrypted_data = f.read()
    cipher = Fernet(key)
    decrypted_data = cipher.decrypt(encrypted_data)
    return json.loads(decrypted_data)

# Function to save users (with encryption)
def save_users(users_data):
    key = load_key()
    cipher = Fernet(key)
    encrypted_data = cipher.encrypt(json.dumps(users_data).encode("utf-8"))
    with open(USER_FILE, "wb") as f:
        f.write(encrypted_data)

# Wrapper function to automatically handle user data
def with_user_data(func):
    """
    A decorator to automatically handle loading and saving user data with encryption.
    """
    def wrapper(*args, **kwargs):
        # Load and decrypt users
        users = load_users()
        
        # Call the original function with the decrypted users
        result = func(users, *args, **kwargs)
        
        # Save and encrypt users after the function completes
        save_users(users)
        
        return result
    return wrapper

# Calculate hash of a log entry
def calculate_log_hash(log_entry):
    # Convert log entry to a JSON string and hash it
    log_string = json.dumps(log_entry, sort_keys=True)  # Ensure consistent order
    return hashlib.sha256(log_string.encode()).hexdigest()

# Log failed login attempt
@with_user_data
def log_failed_attempt(users, username):
    #users = load_users()
    ip_address = get_ip_address()
    location = get_location(ip_address)
    timestamp_utc = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")
    timestamp_local = datetime.now().strftime("%Y-%m-%d %H:%M:%S Local")
    
    if username in users:
        log_entry = {
            "keyword": "Failed Login",
            "date": datetime.now().strftime("%Y-%m-%d"),
            "time_utc": timestamp_utc,
            "time_local": timestamp_local,
            "ip_address": ip_address,
            "location": location
        }
        # Add hash to the log entry
        log_entry["hash"] = calculate_log_hash(log_entry)
        users[username]['logs'].append(log_entry)
        # Mark logs as unseen
        users[username]['logs_unseen'] = True
        save_users(users)

# Reset failed login attempts
@with_user_data
def reset_failed_attempts(users, username):
    #users = load_users()
    if username in users:
        users[username]['logs'] = [log for log in users[username]['logs'] if log['keyword'] != "Failed Login"]
        save_users(users)

@with_user_data
def log_successful_login(users, username):
    #users = load_users()
    ip_address = get_ip_address()
    location = get_location(ip_address)
    timestamp_utc = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")
    timestamp_local = datetime.now().strftime("%Y-%m-%d %H:%M:%S Local")
    
    if username in users:
        log_entry = {
            "keyword": "Successful Login",
            "date": datetime.now().strftime("%Y-%m-%d"),
            "time_utc": timestamp_utc,
            "time_local": timestamp_local,
            "ip_address": ip_address,
            "location": location
        }
        # Add hash to the log entry
        log_entry["hash"] = calculate_log_hash(log_entry)
        users[username]['logs'].append(log_entry)
        save_users(users)

# Verify log integrity
@with_user_data
def verify_log_integrity(users, username):
    #users = load_users()
    tampered_logs = []
    
    if username in users:
        for log_entry in users[username]['logs']:
            # Skip if the log entry doesn't have a "hash" field
            if "hash" not in log_entry:
                # Calculate the hash and add it to the log entry
                log_entry["hash"] = calculate_log_hash(log_entry)
                continue
            
            # Verify the hash
            original_hash = log_entry.pop("hash")  # Remove hash for recalculation
            calculated_hash = calculate_log_hash(log_entry)
            if original_hash != calculated_hash:
                tampered_logs.append(log_entry)  # Add tampered log to the list
            log_entry["hash"] = original_hash  # Restore hash
    
    return tampered_logs if tampered_logs else None

# Handle user login
@with_user_data
def handle_login(users, username, password):
    global current_user, inactivity_timer

    # Debug: Print input username and password
    print(f"Input username: {username}")
    print(f"Input password: {password}")

    # Validate username format
    if not re.match(r'^\w{3,20}$', username):  # Alphanumeric and underscores, 3-20 characters
        print("Username validation failed.")  # Debug statement
        messagebox.showerror(
            "Error",
            "Username must be 3-20 characters long and contain only letters, numbers, and underscores."
        )
        return

    # Validate password format
    if not re.match(r'^(?=.*[A-Z])(?=.*[a-z])(?=.*\d)(?=.*[\W_]).{5,}$', password):
        print("Password validation failed.")  # Debug statement
        messagebox.showerror(
            "Error",
            "Password must be at least 8 characters long and contain at least one uppercase letter, one lowercase letter, one digit, and one special character."
        )
        return

    # Check if username exists
    if username not in users:
        print("Username not found in users.")  # Debug statement
        log_failed_attempt(username)
        messagebox.showerror("Error", "Invalid login credentials.")
        return

    # Verify password
    user_data = users[username]
    if bcrypt.checkpw(password.encode('utf-8'), user_data['password'].encode('utf-8')):
        print("Password verification successful.")  # Debug statement
        current_user = username
        
        # Check for log tampering
        tampered_logs = verify_log_integrity(username)
        if tampered_logs:
            # Mark tampered logs with the 'tampered' flag
            for log in users[username]['logs']:
                if log in tampered_logs:
                    log['tampered'] = True
            # Store tampered logs for display on the dashboard
            users[username]['tampered_logs'] = tampered_logs
            save_users(users)
        
        # Log successful login
        log_successful_login(username)
        reset_inactivity_timer()
        dashboard_page()  # Redirect to dashboard
    else:
        print("Password verification failed.")  # Debug statement
        # Log failed login attempt
        log_failed_attempt(username)
        messagebox.showerror("Error", "Invalid login credentials.")

# Reset inactivity timer
def reset_inactivity_timer():
    global inactivity_timer
    if inactivity_timer:
        root.after_cancel(inactivity_timer)
    inactivity_timer = root.after(INACTIVITY_TIMEOUT, auto_logout)

# Auto-logout after inactivity
def auto_logout():
    global current_user
    if current_user:
        messagebox.showinfo("Info", "You have been logged out due to inactivity.")
        current_user = None
        home_page()

# Dashboard page
def dashboard_page():
    clear_frame()
    users = load_users()
    user_data = users.get(current_user, {})
    
    # Welcome message
    welcome_message = f"{user_data.get('first_name', '')} {user_data.get('last_name', '')}'s HashHaven"
    tk.Label(root, text=welcome_message, font=("Small Fonts", 24)).pack(pady=20)
    
    # Check for tampered logs
    has_tampered_logs = 'tampered_logs' in user_data and user_data['tampered_logs']
    
    # Display a warning message if logs have been tampered with
    if has_tampered_logs:
        warning_message = "Warning: Some logs have been tampered with. Please review the logs."
        tk.Label(root, text=warning_message, fg="red", font=("Arial", 12), wraplength=400).pack(pady=10)
        
        # Add a "Dismiss" button to clear the tampering alert
        def dismiss_alert():
            users[current_user].pop('tampered_logs', None)
            save_users(users)
            dashboard_page()  # Refresh the dashboard
        
        dismiss_button = tk.Button(root, text="Dismiss", command=dismiss_alert)
        dismiss_button.pack(pady=10)
    
    # Profile Logs button is red if logs are unseen or tampered, blue otherwise
    log_button_color = "#FF6F61" if user_data.get('logs_unseen', False) or has_tampered_logs else "#A2D5F2"

    # Frame for logs buttons
    logs_frame = tk.Frame(root)
    logs_frame.pack(pady=10)

    # Profile Logs button
    profile_logs_button = tk.Button(logs_frame, text="Profile Logs", command=logs_page, bg=log_button_color)
    profile_logs_button.pack(side="left", padx=10)

    # File Logs button
    file_logs_button = tk.Button(logs_frame, text="File Logs", command=file_logs_page)
    file_logs_button.pack(side="left", padx=10)

    # Frame for Encrypt and Decrypt buttons
    encrypt_decrypt_frame = tk.Frame(root)
    encrypt_decrypt_frame.pack(pady=10)

    # Encrypt button
    encrypt_button = tk.Button(encrypt_decrypt_frame, text="Encrypt", command=encrypt_page)
    encrypt_button.pack(side="left", padx=10)

    # Decrypt button
    decrypt_button = tk.Button(encrypt_decrypt_frame, text="Decrypt", command=decrypt_page)
    decrypt_button.pack(side="left", padx=10)

    # Profile button
    profile_button = tk.Button(root, text="Profile", command=profile_page)
    profile_button.pack(pady=10)
    
    # Logout button
    logout_button = tk.Button(root, text="Logout", command=home_page)
    logout_button.pack(pady=10)

# File Log page
def file_logs_page():
    clear_frame()

    # Logs title
    tk.Label(root, text="File Logs", font=("Small Fonts", 24)).pack(pady=20)

    # Directory selection frame
    directory_frame = tk.Frame(root)
    directory_frame.pack(pady=10)

    # Directory label
    tk.Label(directory_frame, text="Directory:").pack(side="left")

    # Directory text field
    directory_entry = tk.Entry(directory_frame, width=50)
    directory_entry.pack(side="left", padx=10)

    # Load the last checked directory
    users = load_users()
    user_data = users.get(current_user, {})
    last_checked_directory = user_data.get("last_checked_directory", "")
    directory_entry.insert(0, last_checked_directory)

    # Browse button
    def browse_directory():
        selected_directory = filedialog.askdirectory()
        if selected_directory:
            directory_entry.delete(0, tk.END)
            directory_entry.insert(0, selected_directory)

    browse_button = tk.Button(directory_frame, text="Browse", command=browse_directory)
    browse_button.pack(side="left", padx=10)

    # Ok button
    def on_ok():
        directory_path = directory_entry.get()
        if directory_path:
            results = check_file_integrity(directory_path)
            update_table(results)
        else:
            messagebox.showerror("Error", "Please select or enter a directory path.")

    ok_button = tk.Button(directory_frame, text="Scan", command=on_ok)
    ok_button.pack(side="left", padx=10)

    # Create a frame for the table with scrollbars
    table_frame = tk.Frame(root)
    table_frame.pack(pady=10, fill="both", expand=True)

    # Create horizontal and vertical scrollbars
    x_scroll = tk.Scrollbar(table_frame, orient="horizontal")
    y_scroll = tk.Scrollbar(table_frame, orient="vertical")

    # Logs table
    columns = ("Integrity Result", "File Name", "Status", "Previous Hash", "Current Hash", "Last Checked")
    tree = ttk.Treeview(table_frame, columns=columns, show="headings", 
                        xscrollcommand=x_scroll.set, yscrollcommand=y_scroll.set)

    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, anchor="center", width=150)

    # Configure scrollbars
    x_scroll.config(command=tree.xview)
    y_scroll.config(command=tree.yview)

    # Pack tree and scrollbars
    x_scroll.pack(side="bottom", fill="x")
    y_scroll.pack(side="right", fill="y")
    tree.pack(side="left", fill="both", expand=True)

    # Configure tags for colors
    tree.tag_configure("no_modifications", background="light green")
    tree.tag_configure("changes_detected", background="light coral")
    tree.tag_configure("separator", background="black", foreground="black", font=("Arial", 10, "bold"))

    # Function to update the table with results
    def update_table(results):
        # Add a separator row to indicate the start of a new check
        separator_values = ("─" * 20, "─" * 20, "─" * 20, "─" * 20, "─" * 20, "─" * 20)
        tree.insert("", "end", values=separator_values, tags=("separator",))

        # Do not clear the table; append new results
        for result in results:
            # Determine the tag based on the Integrity Result
            if "No modifications" in result["Integrity Result"]:
                tag = "no_modifications"
            else:
                tag = "changes_detected"

            # Insert the result into the table with the appropriate tag
            tree.insert("", "end", values=(
                result["Integrity Result"],
                result["File Name"],
                result["Status"],
                result["Previous Hash"],
                result["Current Hash"],
                result["Last Checked"]
            ), tags=(tag))

    # Load existing file logs when the page is opened
    users = load_users()
    user_data = users.get(current_user, {})
    file_logs = user_data.get("file_logs", {})

    # Convert file_logs dictionary to results format
    existing_results = []
    for file_path, file_data in file_logs.items():
        file_name = os.path.basename(file_path)
        existing_results.append({
            "Integrity Result": "No modifications" if file_data.get("status") == "Unchanged" else "Changes detected",
            "File Name": file_name,
            "Status": file_data.get("status", "Unknown"),
            "Previous Hash": file_data.get("hash", "N/A"),
            "Current Hash": file_data.get("hash", "N/A"),
            "Last Checked": file_data.get("last_checked", "N/A")
        })

    # Populate the table with existing file logs
    update_table(existing_results)

    # Export to CSV
    def export_to_csv():
        if not tree.get_children():
            messagebox.showerror("Error", "No data to export.")
            return

        file_path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
        if file_path:
            try:
                with open(file_path, mode="w", newline="", encoding="utf-8") as file:
                    writer = csv.writer(file)
                    writer.writerow(columns)  # Write headers
                    for item in tree.get_children():
                        values = tree.item(item)["values"]
                        # Skip separator rows (rows with all dashes)
                        if not all(value == "─" * 20 for value in values):
                            writer.writerow(values)
                messagebox.showinfo("Success", "File exported successfully!")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to export file: {e}")

    # Button frame for Back and Export buttons
    button_frame = tk.Frame(root)
    button_frame.pack(pady=10)

    # Back button
    back_button = tk.Button(button_frame, text="Back", command=dashboard_page)
    back_button.pack(side="left", padx=10)

    # Export button
    export_button = tk.Button(button_frame, text="Export", command=export_to_csv)
    export_button.pack(side="left", padx=10)

def check_file_integrity(directory_path):
    # Load the existing file integrity logs
    users = load_users()
    user_data = users.get(current_user, {})
    file_logs = user_data.get("file_logs", {})

    # Store the last checked directory
    users[current_user]["last_checked_directory"] = directory_path
    save_users(users)

    # Dictionary to store current file hashes and statuses
    current_hashes = {}
    results = []

    # Get current timestamp
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Iterate through all files in the directory
    for root_dir, _, files in os.walk(directory_path):
        for file_name in files:
            file_path = os.path.join(root_dir, file_name)

            # Calculate the file's hash (SHA-256)
            sha256_hash = hashlib.sha256()
            try:
                with open(file_path, "rb") as f:
                    for byte_block in iter(lambda: f.read(4096), b""):
                        sha256_hash.update(byte_block)
                file_hash = sha256_hash.hexdigest()
            except Exception as e:
                print(f"Error reading file {file_path}: {e}")
                continue

            # Store the current hash
            current_hashes[file_path] = file_hash

            # Check if the file has been logged before
            if file_path in file_logs:
                # Ensure file_logs[file_path] is a dictionary
                if isinstance(file_logs[file_path], dict):
                    previous_hash = file_logs[file_path].get("hash", "N/A")
                else:
                    # If file_logs[file_path] is not a dictionary, reset it
                    previous_hash = "N/A"
                    file_logs[file_path] = {"hash": file_hash, "last_checked": current_time, "status": "New"}
            else:
                previous_hash = "N/A"

            # Compare the current hash with the previous hash
            if previous_hash != "N/A" and previous_hash != file_hash:
                status = "Modified"
                integrity_result = "Changes detected"
            elif previous_hash == file_hash:
                status = "Unchanged"
                integrity_result = "No modifications"
            else:
                status = "New"
                integrity_result = "Changes detected"

            # Add result to the table data
            results.append({
                "Integrity Result": integrity_result,
                "File Name": file_name,
                "Status": status,
                "Previous Hash": previous_hash,
                "Current Hash": file_hash,
                "Last Checked": current_time
            })

    # Check for deleted files
    deleted_files = set(file_logs.keys()) - set(current_hashes.keys())
    for deleted_file in deleted_files:
        file_name = os.path.basename(deleted_file)
        results.append({
            "Integrity Result": "Changes detected",
            "File Name": file_name,
            "Status": "Deleted",
            "Previous Hash": file_logs[deleted_file].get("hash", "N/A"),
            "Current Hash": "N/A",
            "Last Checked": current_time
        })

    # Update the file logs with the current hashes
    users[current_user]["file_logs"] = {
        file_path: {
            "hash": current_hashes[file_path],
            "last_checked": current_time,
            "status": "Unchanged" if file_path in file_logs and file_logs[file_path].get("hash") == current_hashes[file_path] else "Modified"
        }
        for file_path in current_hashes
    }
    save_users(users)

    return results

# Profile page
@with_user_data
def profile_page(users):
    clear_frame()
    users = load_users()
    user_data = users.get(current_user, {})
    
    # User details
    tk.Label(root, text="My Profile", font=("Small Fonts", 24)).pack(pady=20)
    tk.Label(root, text=f"First Name: {user_data.get('first_name', '')}").pack()
    tk.Label(root, text=f"Last Name: {user_data.get('last_name', '')}").pack()
    tk.Label(root, text=f"Username: {current_user}").pack()
    
    # Button frame for side-by-side alignment
    button_frame = tk.Frame(root)
    button_frame.pack(pady=20)
    
    # Back button (to dashboard)
    back_button = tk.Button(button_frame, text="Back", command=dashboard_page)
    back_button.pack(side="left", padx=10)
    
    # Logout button
    logout_button = tk.Button(button_frame, text="Logout", command=home_page)
    logout_button.pack(side="left", padx=10)

def decrypt_page():
    clear_frame()

    # Decrypt title
    tk.Label(root, text="Decrypt a File", font=("Small Fonts", 24)).pack(pady=20)

    # File selection frame
    file_frame = tk.Frame(root)
    file_frame.pack(pady=10)

    # File label
    tk.Label(file_frame, text="File:").pack(side="left")

    # File text box
    file_entry = tk.Entry(file_frame, width=50)
    file_entry.pack(side="left", padx=10)

    # Browse button
    def browse_file():
        file_path = filedialog.askopenfilename()
        if file_path:
            file_entry.delete(0, tk.END)
            file_entry.insert(0, file_path)

    browse_button = tk.Button(file_frame, text="Browse", command=browse_file)
    browse_button.pack(side="left", padx=10)

    # Key input frame
    key_frame = tk.Frame(root)
    key_frame.pack(pady=10)

    # Key label
    tk.Label(key_frame, text="Enter Key:").pack(side="left")

    # Key text box
    key_entry = tk.Entry(key_frame, width=50)
    key_entry.pack(side="left", padx=10)

    # Function to decrypt the file
    def decrypt_file():
        file_path = file_entry.get()
        key = key_entry.get()

        if not file_path:
            messagebox.showerror("Error", "Please select a file to decrypt.")
            return
        if not key:
            messagebox.showerror("Error", "Please enter the decryption key.")
            return

        # Validate file type
        file_extension = os.path.splitext(file_path)[1].lower()
        if file_extension not in ALLOWED_FILE_TYPES:
            messagebox.showerror("Error", f"File type not allowed. Only {', '.join(ALLOWED_FILE_TYPES)} files are allowed.")
            return

        # Validate file size
        file_size = os.path.getsize(file_path)
        if file_size > MAX_FILE_SIZE:
            messagebox.showerror("Error", f"File size exceeds the maximum limit of {MAX_FILE_SIZE / (1024 * 1024)} MB.")
            return

        try:
            cipher = Fernet(key.encode('utf-8'))
            with open(file_path, "rb") as f:
                encrypted_data = f.read()
            decrypted_data = cipher.decrypt(encrypted_data)

            # Extract the original file name and extension
            file_name, _ = os.path.splitext(file_path)  # Split into name and extension
            # Remove the ".encrypted" suffix
            original_file_name = file_name.replace(".encrypted", "")
            # Restore the original file name and extension
            decrypted_file_path = original_file_name

            # Save the decrypted file with the original name
            with open(decrypted_file_path, "wb") as f:
                f.write(decrypted_data)

            # Show success message
            messagebox.showinfo(
                "Success",
                "File decrypted and saved successfully!\n\n"
                f"Decrypted file saved as: {os.path.basename(decrypted_file_path)}\n\n"
                "Edit and enter the original file type."
            )
        except Exception as e:
            messagebox.showerror("Error", f"Failed to decrypt file: {e}")

    # Button frame
    button_frame = tk.Frame(root)
    button_frame.pack(pady=10)

    # Back button
    back_button = tk.Button(button_frame, text="Back", command=dashboard_page)
    back_button.pack(side="left", padx=10)

    # Decrypt button
    decrypt_button = tk.Button(button_frame, text="Decrypt", command=decrypt_file)
    decrypt_button.pack(side="left", padx=10)

def encrypt_page():
    clear_frame()

    # Encrypt title
    tk.Label(root, text="Encrypt a File", font=("Small Fonts", 24)).pack(pady=20)

    # File selection frame
    file_frame = tk.Frame(root)
    file_frame.pack(pady=10)

    # File label
    tk.Label(file_frame, text="File:").pack(side="left")

    # File text box
    file_entry = tk.Entry(file_frame, width=50)
    file_entry.pack(side="left", padx=10)

    # Browse button
    def browse_file():
        file_path = filedialog.askopenfilename()
        if file_path:
            file_entry.delete(0, tk.END)
            file_entry.insert(0, file_path)

    browse_button = tk.Button(file_frame, text="Browse", command=browse_file)
    browse_button.pack(side="left", padx=10)

    # Key display frame
    key_frame = tk.Frame(root)
    key_frame.pack(pady=10)

    # Key label
    tk.Label(key_frame, text="Your Key:").pack(side="left")

    # Key text box
    key_entry = tk.Entry(key_frame, width=50, state="readonly")
    key_entry.pack(side="left", padx=10)

    # Function to encrypt the file
    def encrypt_file():
        file_path = file_entry.get()
        if not file_path:
            messagebox.showerror("Error", "Please select a file to encrypt.")
            return

        # Validate file type
        file_extension = os.path.splitext(file_path)[1].lower()
        if file_extension not in ALLOWED_FILE_TYPES:
            messagebox.showerror("Error", f"File type not allowed. Allowed types: {', '.join(ALLOWED_FILE_TYPES)}")
            return

        # Validate file size
        file_size = os.path.getsize(file_path)
        if file_size > MAX_FILE_SIZE:
            messagebox.showerror("Error", f"File size exceeds the maximum limit of {MAX_FILE_SIZE / (1024 * 1024)} MB.")
            return

        # Generate a unique key for the file
        key = Fernet.generate_key()
        cipher = Fernet(key)

        try:
            with open(file_path, "rb") as f:
                data = f.read()
            encrypted_data = cipher.encrypt(data)

            # Get the file name and extension
            file_name, file_extension = os.path.splitext(file_path)
            # Construct the encrypted file path without double extensions
            encrypted_file_path = file_name + ".encrypted"

            # Save the encrypted file
            with open(encrypted_file_path, "wb") as f:
                f.write(encrypted_data)

            # Display the key
            key_entry.config(state="normal")
            key_entry.delete(0, tk.END)
            key_entry.insert(0, key.decode('utf-8'))
            key_entry.config(state="readonly")

            # Show success message
            messagebox.showinfo(
                "Success",
                "File encrypted and downloaded successfully!\n\n"
                "Don't forget to copy your secret key!"
            )
        except Exception as e:
            messagebox.showerror("Error", f"Failed to encrypt file: {e}")

    # Button frame
    button_frame = tk.Frame(root)
    button_frame.pack(pady=10)

    # Back button
    back_button = tk.Button(button_frame, text="Back", command=dashboard_page)
    back_button.pack(side="left", padx=10)

    # Encrypt button
    encrypt_button = tk.Button(button_frame, text="Encrypt", command=encrypt_file)
    encrypt_button.pack(side="left", padx=10)

# Profile Logs page
@with_user_data
def logs_page(users):
    clear_frame()
    
    # Debug: Print the current user and their data
    print(f"Current user: {current_user}")
    print(f"User data: {users.get(current_user, {})}")
    
    user_data = users.get(current_user, {})
    
    # Reset the unseen logs flag
    if current_user in users:
        users[current_user]['logs_unseen'] = False
        save_users(users)
    
    # Logs title
    tk.Label(root, text="Profile Logs", font=("Small Fonts", 24)).pack(pady=20)
    
    # Create a frame for the table with scrollbars
    frame = tk.Frame(root)
    frame.pack(pady=10, fill="both", expand=True)
    
    # Create horizontal and vertical scrollbars
    x_scroll = tk.Scrollbar(frame, orient="horizontal")
    y_scroll = tk.Scrollbar(frame, orient="vertical")
    
    # Logs table
    columns = ("Keyword", "Date", "Time (UTC)", "Time (Local)", "IP Address", "Location")
    tree = ttk.Treeview(frame, columns=columns, show="headings", 
                        xscrollcommand=x_scroll.set, yscrollcommand=y_scroll.set)
    
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, anchor="center", width=200)
    
    # Configure scrollbars
    x_scroll.config(command=tree.xview)
    y_scroll.config(command=tree.yview)
    
    # Pack tree and scrollbars
    x_scroll.pack(side="bottom", fill="x")
    y_scroll.pack(side="right", fill="y")
    tree.pack(side="left", fill="both", expand=True)

    # Configure tags for colors
    tree.tag_configure("success", background="light green")  # Green for successful logins
    tree.tag_configure("failure", background="light coral")  # Red for failed logins
    tree.tag_configure("tampered", background="#FF6F61")     # Bright red for tampered logs

    # Populate table
    for log in user_data.get('logs', []):
        # Debug: Print the log being processed
        print(f"Processing log: {log}")
        
        # Handle location data
        location = "Unknown"
        if isinstance(log.get('location'), dict):  # Check if location is a dictionary
            city = log['location'].get('city', 'Unknown')
            state = log['location'].get('state', 'Unknown')
            country = log['location'].get('country', 'Unknown')
            location = f"{city}, {state}, {country}"
        else:
            location = str(log.get('location', 'Unknown'))  # Fallback for non-dictionary location data
        
        # Determine the tag and keyword based on the log status
        if log.get('tampered', False):  # Check if the log is marked as tampered
            tag = "tampered"
            keyword = "Tampered"  # Change the keyword to "Tampered"
        elif log['keyword'] == "Successful Login":
            tag = "success"
            keyword = log['keyword']
        elif log['keyword'] == "Failed Login":
            tag = "failure"
            keyword = log['keyword']
        else:
            tag = ""  # No color for other log types
            keyword = log['keyword']

        # Insert the log into the table with the appropriate tag and keyword
        tree.insert("", "end", values=(
            keyword,  # Use the updated keyword for tampered logs
            log['date'], 
            log['time_utc'], 
            log['time_local'], 
            log['ip_address'], 
            location
        ), tags=(tag))
    
    # Debug: Print the number of logs displayed
    print(f"Number of logs displayed: {len(user_data.get('logs', []))}")
    
    # Delete all logs button
    delete_button = tk.Button(root, text="Delete All Logs", command=lambda: delete_all_logs(tree))
    delete_button.pack(pady=10)
    
    # Back button
    exit_button = tk.Button(root, text="Back", command=dashboard_page)
    exit_button.pack(pady=10)

# Delete all logs
@with_user_data
def delete_all_logs(tree):
    if messagebox.askyesno("Confirm", "Are you sure you want to delete all logs?"):
        users = load_users()
        if current_user in users:
            users[current_user]['logs'] = []
            save_users(users)
            for item in tree.get_children():
                tree.delete(item)
def delete_all_logs(tree):
    if messagebox.askyesno("Confirm", "Are you sure you want to delete all logs?"):
        users = load_users()
        if current_user in users:
            users[current_user]['logs'] = []
            save_users(users)
            for item in tree.get_children():
                tree.delete(item)

# Login page
def login_page():
    clear_frame()
    tk.Label(root, text="HashHaven Login", font=("Small Fonts", 24)).pack(pady=20)

    tk.Label(root, text="Username:").pack()
    username_entry = tk.Entry(root)
    username_entry.pack()

    tk.Label(root, text="Password:").pack()
    password_entry = tk.Entry(root, show="*")
    password_entry.pack()

    def submit_login(event=None):  # Handles login on button click or Enter key
        handle_login(username_entry.get(), password_entry.get())

    # Bind Enter key to login
    root.bind('<Return>', submit_login)

    tk.Button(root, text="Login", command=submit_login).pack(pady=10)
    tk.Button(root, text="Back", command=home_page).pack(pady=10)

# Handle user sign-up
@with_user_data
def handle_signup(users, first_name, last_name, username, password, confirm_password):
    """
    Handles user sign-up with input validation, secure password hashing, and user data storage.
    
    Args:
        users (dict): The dictionary of existing users loaded by the @with_user_data decorator.
        first_name (str): The user's first name.
        last_name (str): The user's last name.
        username (str): The desired username.
        password (str): The user's password.
        confirm_password (str): The confirmation of the user's password.
    """
    # Validate first name and last name
    if not first_name.strip() or not last_name.strip():
        messagebox.showerror("Error", "First name and last name cannot be empty.")
        return

    # Validate username format
    if not re.match(r'^\w{3,20}$', username):  # Alphanumeric and underscores, 3-20 characters
        messagebox.showerror(
            "Error",
            "Username must be 3-20 characters long and contain only letters, numbers, and underscores."
        )
        return

    # Check if username is already taken
    if username in users:
        messagebox.showerror("Error", "Username already taken.")
        return

    # Validate password strength
    if not re.match(r'^(?=.*[A-Z])(?=.*[a-z])(?=.*\d)(?=.*[\W_]).{5,}$', password):
        messagebox.showerror(
            "Error",
            "Password must contain at least:\n"
            "- 5 characters\n"
            "- 1 uppercase letter\n"
            "- 1 lowercase letter\n"
            "- 1 number\n"
            "- 1 special character (e.g., !@#$%^&*)"
        )
        return

    # Check if passwords match
    if password != confirm_password:
        messagebox.showerror("Error", "Passwords do not match.")
        return

    # Hash the password
    try:
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt(12))
    except Exception as e:
        messagebox.showerror("Error", f"Failed to hash password: {e}")
        return

    # Save user data
    users[username] = {
        "first_name": first_name.capitalize(),
        "last_name": last_name.capitalize(),
        "password": hashed_password.decode('utf-8'),  # Store the hashed password as a string
        "ip_address": get_ip_address(),  # Log the user's IP address
        "logs": [],  # Initialize logs as an empty list
        "file_logs": {}  # Initialize file logs as an empty dictionary
    }

    # Save the updated users dictionary
    try:
        save_users(users)
    except Exception as e:
        messagebox.showerror("Error", f"Failed to save user data: {e}")
        return

    # Show success message
    messagebox.showinfo("Success", "Account created successfully!")
    home_page()  # Redirect to the home page

# Sign-up page
def signup_page():
    clear_frame()
    tk.Label(root, text="HashHaven Sign Up", font=("Small Fonts", 24)).pack(pady=20)

    tk.Label(root, text="First Name:").pack()
    first_name_entry = tk.Entry(root)
    first_name_entry.pack()

    tk.Label(root, text="Last Name:").pack()
    last_name_entry = tk.Entry(root)
    last_name_entry.pack()

    tk.Label(root, text="Username (no spaces):").pack()
    username_entry = tk.Entry(root)
    username_entry.pack()

    tk.Label(root, text="Password:").pack()
    password_entry = tk.Entry(root, show="*")
    password_entry.pack()

    tk.Label(root, text="Repeat Password:").pack()
    confirm_password_entry = tk.Entry(root, show="*")
    confirm_password_entry.pack()

    tk.Button(root, text="Create Account", command=lambda: handle_signup(
        first_name_entry.get(),
        last_name_entry.get(),
        username_entry.get(),
        password_entry.get(),
        confirm_password_entry.get()
    )).pack(pady=10)

    tk.Button(root, text="Cancel", command=home_page).pack(pady=10)

# Function to get the correct image path
def get_image_path():
    # Check if running as a bundled exe
    if getattr(sys, 'frozen', False):
        base_path = sys._MEIPASS  # PyInstaller's temp folder
    else:
        base_path = os.path.dirname(__file__)  # Regular script path

    return os.path.join(base_path, "noBgHh.png")

# Home page
def home_page():
    global current_user
    if current_user:
        users = load_users()
        save_users(users)  # Save any pending changes
    clear_frame()

    # Load and resize the logo image
    try:
        # Construct the full path to the image
        image_path = r"C:\Users\scar\Downloads\-ASC\HashHaven\noBgHh.png"
        # Load the image using PIL
        image = Image.open(image_path)
        new_height = 180  # Desired height
        # Calculate new width to maintain aspect ratio
        aspect_ratio = image.width / image.height
        new_width = int(new_height * aspect_ratio)
        # Resize the image
        image = image.resize((new_width, new_height))  # Resize 
        logo_image = ImageTk.PhotoImage(image)
        logo_label = tk.Label(root, image=logo_image, bg="#FAF9F6")
        logo_label.image = logo_image  # Keep a reference to avoid garbage collection
        logo_label.pack(pady=20)
    except Exception as e:
        print(f"Error loading logo: {e}")
        # Fallback to text if the image fails to load
        tk.Label(root, text="HashHaven", font=("Arial", 24), bg="#FAF9F6").pack(pady=20)
    
    # Button frame for Login and Sign Up buttons
    button_frame = tk.Frame(root)
    button_frame.pack(pady=10)
    
    # Login button
    login_button = tk.Button(button_frame, text="Login", command=login_page)
    login_button.pack(side=tk.LEFT, padx=10)
    
    # Sign Up button
    signup_button = tk.Button(button_frame, text="Sign Up", command=signup_page)
    signup_button.pack(side=tk.LEFT, padx=10)
    
    # Exit button
    exit_button = tk.Button(root, text="Exit", command=exit_program)
    exit_button.pack(pady=30)

# Start app
home_page()
root.mainloop()