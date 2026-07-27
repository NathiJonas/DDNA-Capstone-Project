#!/usr/bin/env python3
"""
Greenfield Farm Management System
Complete Combined Application
Version: 1.0.0
Date: 2026-07-03
"""

import mysql.connector
from mysql.connector import Error
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from tkinter import Toplevel, Frame, Label, Entry, Button, StringVar, IntVar, DoubleVar
from datetime import datetime
import hashlib
import re
import sys
import os

# ============================================
# DATABASE CONFIGURATION
# ============================================

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'loyiso99NANA?',  # Update with your password
    'database': 'greenfield_farm_db',
    'port': 3306,
    'raise_on_warnings': True,
    'use_pure': True,
    'charset': 'utf8mb4',
    'collation': 'utf8mb4_unicode_ci'
}

# ============================================
# DATABASE HELPER FUNCTIONS
# ============================================

def get_db_connection():
    """Create and return a database connection."""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        messagebox.showerror("Database Error", f"Failed to connect to database:\n{str(e)}")
        return None

def execute_query(query, params=None, fetch=False, commit=False):
    """Execute a SQL query with optional parameters."""
    conn = get_db_connection()
    if not conn:
        return None
    
    cursor = None
    result = None
    
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query, params or ())
        
        if fetch:
            result = cursor.fetchall()
        elif commit:
            conn.commit()
            result = cursor.lastrowid
        
        return result
    except Error as e:
        if commit:
            conn.rollback()
        messagebox.showerror("Database Error", f"Error executing query:\n{str(e)}\n\nQuery: {query[:200]}")
        return None
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

def execute_stored_procedure(proc_name, params=None):
    """Execute a stored procedure with parameters."""
    conn = get_db_connection()
    if not conn:
        return None
    
    cursor = None
    result = None
    
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.callproc(proc_name, params or ())
        
        # Fetch results from the first result set
        for result_set in cursor.stored_results():
            result = result_set.fetchall()
            break
        
        conn.commit()
        return result
    except Error as e:
        conn.rollback()
        messagebox.showerror("Stored Procedure Error", f"Error executing {proc_name}:\n{str(e)}")
        return None
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

def hash_password(password):
    """Hash a password using SHA-256."""
    return hashlib.sha256(password.encode()).hexdigest()

def validate_email(email):
    """Validate email format."""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

# ============================================
# AUTHENTICATION MODULE
# ============================================

class LoginWindow:
    """Login window for the application."""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Greenfield Farm - Login")
        self.root.geometry("400x500")
        self.root.resizable(False, False)
        
        # Center the window
        self.center_window()
        
        # Variables
        self.username_var = StringVar()
        self.password_var = StringVar()
        
        # Create UI
        self.create_widgets()
        
        # Bind Enter key
        self.root.bind('<Return>', lambda e: self.login())
    
    def center_window(self):
        """Center the window on screen."""
        self.root.update_idletasks()
        width = 400
        height = 500
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def create_widgets(self):
        """Create login window widgets."""
        # Main frame
        main_frame = Frame(self.root, padx=30, pady=30)
        main_frame.pack(fill='both', expand=True)
        
        # Logo/Title
        title_label = Label(main_frame, text="🌾 Greenfield Farm", 
                           font=('Arial', 24, 'bold'), fg='#2c5f2d')
        title_label.pack(pady=(0, 5))
        
        subtitle_label = Label(main_frame, text="Management System", 
                              font=('Arial', 14), fg='#666')
        subtitle_label.pack(pady=(0, 30))
        
        # Separator
        ttk.Separator(main_frame, orient='horizontal').pack(fill='x', pady=(0, 20))
        
        # Username
        Label(main_frame, text="Username:", font=('Arial', 10)).pack(anchor='w', pady=(10, 5))
        Entry(main_frame, textvariable=self.username_var, font=('Arial', 11), 
              width=30).pack(fill='x', pady=(0, 10))
        
        # Password
        Label(main_frame, text="Password:", font=('Arial', 10)).pack(anchor='w', pady=(5, 5))
        Entry(main_frame, textvariable=self.password_var, font=('Arial', 11), 
              width=30, show='●').pack(fill='x', pady=(0, 15))
        
        # Login button
        login_btn = Button(main_frame, text="Login", command=self.login,
                          font=('Arial', 12, 'bold'), bg='#2c5f2d', fg='white',
                          relief='flat', padx=20, pady=10)
        login_btn.pack(fill='x', pady=10)
        
        # Sample credentials
        info_frame = Frame(main_frame, bg='#f0f0f0', relief='solid', bd=1)
        info_frame.pack(fill='x', pady=20, padx=10)
        
        Label(info_frame, text="Sample Credentials:", font=('Arial', 9, 'bold'), 
              bg='#f0f0f0').pack(anchor='w', padx=10, pady=(10, 5))
        Label(info_frame, text="Admin: admin / admin123", 
              bg='#f0f0f0', font=('Arial', 9)).pack(anchor='w', padx=10)
        Label(info_frame, text="Manager: manager / manager123", 
              bg='#f0f0f0', font=('Arial', 9)).pack(anchor='w', padx=10)
        Label(info_frame, text="Staff: staff / staff123", 
              bg='#f0f0f0', font=('Arial', 9)).pack(anchor='w', padx=10, pady=(0, 10))
        
        # Status bar
        self.status_label = Label(main_frame, text="", font=('Arial', 9), fg='red')
        self.status_label.pack(pady=(5, 0))
    
    def login(self):
        """Handle login attempt."""
        username = self.username_var.get().strip()
        password = self.password_var.get().strip()
        
        if not username or not password:
            self.status_label.config(text="Please enter username and password")
            return
        
        # Hash password
        hashed_pw = hash_password(password)
        
        # Query database
        query = """
            SELECT EmployeeID, FirstName, LastName, Role 
            FROM Employees 
            WHERE Username = %s AND PasswordHash = %s AND IsActive = TRUE
        """
        result = execute_query(query, (username, hashed_pw), fetch=True)
        
        if result and len(result) > 0:
            user = result[0]
            self.root.destroy()
            # Open main application
            root_main = tk.Tk()
            app = FarmManagementApp(root_main, user)
            root_main.mainloop()
        else:
            self.status_label.config(text="Invalid username or password")
            self.password_var.set("")

# ============================================
# MAIN APPLICATION
# ============================================

class FarmManagementApp:
    """Main application window."""
    
    def __init__(self, root, user):
        self.root = root
        self.root.title(f"Greenfield Farm Management - {user['FirstName']} {user['LastName']}")
        self.root.geometry("1200x700")
        
        # Store user info
        self.user = user
        self.current_user_id = user['EmployeeID']
        self.user_role = user['Role']
        
        # Set color scheme
        self.colors = {
            'primary': '#2c5f2d',
            'secondary': '#4a7c4b',
            'accent': '#f5a623',
            'bg': '#f5f7f5',
            'white': '#ffffff',
            'text': '#333333',
            'success': '#27ae60',
            'danger': '#e74c3c',
            'warning': '#f39c12'
        }
        
        # Configure root
        self.root.configure(bg=self.colors['bg'])
        
        # Create UI
        self.create_menu()
        self.create_main_frame()
        self.show_dashboard()
        
        # Center window
        self.center_window()
    
    def center_window(self):
        """Center the window on screen."""
        self.root.update_idletasks()
        width = 1200
        height = 700
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def create_menu(self):
        """Create the menu bar."""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Dashboard", command=self.show_dashboard)
        file_menu.add_separator()
        file_menu.add_command(label="Logout", command=self.logout)
        file_menu.add_command(label="Exit", command=self.root.quit)
        
        # Customers menu
        customers_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Customers", menu=customers_menu)
        customers_menu.add_command(label="View All Customers", 
                                  command=lambda: self.show_crud('customers'))
        customers_menu.add_command(label="Add New Customer", 
                                  command=lambda: self.show_add_form('customers'))
        
        # Products menu
        products_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Products", menu=products_menu)
        products_menu.add_command(label="View All Products", 
                                 command=lambda: self.show_crud('products'))
        products_menu.add_command(label="Add New Product", 
                                 command=lambda: self.show_add_form('products'))
        products_menu.add_separator()
        products_menu.add_command(label="Low Stock Alerts", 
                                 command=self.show_low_stock)
        
        # Orders menu
        orders_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Orders", menu=orders_menu)
        orders_menu.add_command(label="View All Orders", 
                               command=lambda: self.show_crud('orders'))
        orders_menu.add_command(label="Create New Order", 
                               command=self.show_order_form)
        
        # Reports menu
        reports_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Reports", menu=reports_menu)
        reports_menu.add_command(label="Sales Report", 
                                command=self.show_sales_report)
        reports_menu.add_command(label="Top Products", 
                                command=self.show_top_products)
        reports_menu.add_command(label="Customer Analytics", 
                                command=self.show_customer_analytics)
        
        # Admin menu (only for Admin and Manager)
        if self.user_role in ['Admin', 'Manager']:
            admin_menu = tk.Menu(menubar, tearoff=0)
            menubar.add_cascade(label="Admin", menu=admin_menu)
            admin_menu.add_command(label="Employees", 
                                  command=lambda: self.show_crud('employees'))
            admin_menu.add_command(label="Suppliers", 
                                  command=lambda: self.show_crud('suppliers'))
            admin_menu.add_command(label="Equipment", 
                                  command=lambda: self.show_crud('equipment'))
    
    def create_main_frame(self):
        """Create the main content frame."""
        # Main container
        self.main_container = Frame(self.root, bg=self.colors['bg'])
        self.main_container.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Header
        header_frame = Frame(self.main_container, bg=self.colors['white'], 
                           relief='solid', bd=1)
        header_frame.pack(fill='x', pady=(0, 15))
        
        Label(header_frame, text="Greenfield Farm Management System", 
              font=('Arial', 18, 'bold'), bg=self.colors['white'], 
              fg=self.colors['primary']).pack(side='left', padx=20, pady=15)
        
        # User info
        user_info = f"{self.user['FirstName']} {self.user['LastName']} ({self.user_role})"
        Label(header_frame, text=f"👤 {user_info}", font=('Arial', 10), 
              bg=self.colors['white']).pack(side='right', padx=20)
        
        # Content frame
        self.content_frame = Frame(self.main_container, bg=self.colors['bg'])
        self.content_frame.pack(fill='both', expand=True)
    
    def clear_content(self):
        """Clear the content frame."""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
    
    # ========================================
    # DASHBOARD
    # ========================================
    
    def show_dashboard(self):
        """Show the dashboard."""
        self.clear_content()
        
        # Stats frame
        stats_frame = Frame(self.content_frame, bg=self.colors['bg'])
        stats_frame.pack(fill='x', pady=(0, 20))
        
        # Get statistics
        stats = self.get_dashboard_stats()
        
        # Create stat cards
        cards = [
            ("📦 Total Orders", stats.get('total_orders', 0), self.colors['primary']),
            ("💰 Total Revenue", f"${stats.get('total_revenue', 0):,.2f}", self.colors['accent']),
            ("📊 Total Products", stats.get('total_products', 0), self.colors['secondary']),
            ("⚠️ Low Stock", stats.get('low_stock', 0), self.colors['danger'])
        ]
        
        for i, (label, value, color) in enumerate(cards):
            card = Frame(stats_frame, bg=self.colors['white'], relief='raised', bd=2)
            card.grid(row=0, column=i, padx=10, pady=10, sticky='ew')
            
            Label(card, text=label, font=('Arial', 11), bg=self.colors['white']).pack(pady=(10, 5))
            Label(card, text=str(value), font=('Arial', 24, 'bold'), 
                  bg=self.colors['white'], fg=color).pack(pady=(0, 10))
            
            stats_frame.grid_columnconfigure(i, weight=1)
        
        # Quick actions
        actions_frame = Frame(self.content_frame, bg=self.colors['bg'])
        actions_frame.pack(fill='x', pady=20)
        
        Label(actions_frame, text="Quick Actions", font=('Arial', 14, 'bold'),
              bg=self.colors['bg']).pack(anchor='w', pady=(0, 10))
        
        actions = Frame(actions_frame, bg=self.colors['white'], relief='solid', bd=1)
        actions.pack(fill='x', padx=5)
        
        btn_frame = Frame(actions, bg=self.colors['white'])
        btn_frame.pack(pady=15)
        
        Button(btn_frame, text="➕ New Order", command=self.show_order_form,
               bg=self.colors['primary'], fg='white', padx=20, pady=8,
               font=('Arial', 10, 'bold')).pack(side='left', padx=10)
        
        Button(btn_frame, text="📦 Add Product", 
               command=lambda: self.show_add_form('products'),
               bg=self.colors['secondary'], fg='white', padx=20, pady=8,
               font=('Arial', 10, 'bold')).pack(side='left', padx=10)
        
        Button(btn_frame, text="⚠️ Low Stock Alert", command=self.show_low_stock,
               bg=self.colors['danger'], fg='white', padx=20, pady=8,
               font=('Arial', 10, 'bold')).pack(side='left', padx=10)
        
        # Recent orders
        recent_frame = Frame(self.content_frame, bg=self.colors['bg'])
        recent_frame.pack(fill='both', expand=True)
        
        Label(recent_frame, text="Recent Orders", font=('Arial', 14, 'bold'),
              bg=self.colors['bg']).pack(anchor='w', pady=(10, 5))
        
        self.show_recent_orders(recent_frame)
    
    def get_dashboard_stats(self):
        """Get dashboard statistics."""
        stats = {}
        
        # Total orders
        result = execute_query("SELECT COUNT(*) as count FROM Orders", fetch=True)
        stats['total_orders'] = result[0]['count'] if result else 0
        
        # Total revenue
        result = execute_query("SELECT SUM(TotalAmount) as revenue FROM Orders", fetch=True)
        stats['total_revenue'] = result[0]['revenue'] if result and result[0]['revenue'] else 0
        
        # Total products
        result = execute_query("SELECT COUNT(*) as count FROM Products", fetch=True)
        stats['total_products'] = result[0]['count'] if result else 0
        
        # Low stock
        result = execute_query("SELECT COUNT(*) as count FROM vw_LowStockAlerts", fetch=True)
        stats['low_stock'] = result[0]['count'] if result else 0
        
        return stats
    
    def show_recent_orders(self, parent):
        """Show recent orders in a treeview."""
        # Treeview frame
        tree_frame = Frame(parent, bg=self.colors['white'], relief='solid', bd=1)
        tree_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Create treeview
        columns = ('OrderID', 'Customer', 'OrderDate', 'Total', 'Status')
        tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=8)
        
        # Define headings
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100, anchor='center')
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        # Load data
        query = """
            SELECT o.OrderID, c.Name as Customer, o.OrderDate, o.TotalAmount, o.Status
            FROM Orders o
            JOIN Customers c ON o.CustomerID = c.CustomerID
            ORDER BY o.OrderDate DESC
            LIMIT 10
        """
        result = execute_query(query, fetch=True)
        
        if result:
            for row in result:
                tree.insert('', 'end', values=(
                    row['OrderID'],
                    row['Customer'][:25],
                    row['OrderDate'].strftime('%Y-%m-%d'),
                    f"${row['TotalAmount']:.2f}",
                    row['Status']
                ))
        
        # Pack widgets
        tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
    
    # ========================================
    # CRUD OPERATIONS
    # ========================================
    
    def show_crud(self, table):
        """Show CRUD view for a table."""
        self.clear_content()
        
        # Title
        title = table.capitalize()
        Label(self.content_frame, text=f"{title} Management", 
              font=('Arial', 18, 'bold'), bg=self.colors['bg'],
              fg=self.colors['primary']).pack(anchor='w', pady=(0, 10))
        
        # Toolbar
        toolbar = Frame(self.content_frame, bg=self.colors['bg'])
        toolbar.pack(fill='x', pady=5)
        
        Button(toolbar, text=f"➕ Add {title[:-1]}", 
               command=lambda: self.show_add_form(table),
               bg=self.colors['primary'], fg='white', padx=15, pady=5).pack(side='left', padx=5)
        
        Button(toolbar, text="🔄 Refresh", 
               command=lambda: self.show_crud(table),
               bg=self.colors['secondary'], fg='white', padx=15, pady=5).pack(side='left', padx=5)
        
        # Search
        Label(toolbar, text="Search:", bg=self.colors['bg']).pack(side='left', padx=(20, 5))
        search_var = StringVar()
        search_entry = Entry(toolbar, textvariable=search_var, width=20)
        search_entry.pack(side='left', padx=5)
        
        def search():
            self.show_crud_with_search(table, search_var.get())
        
        Button(toolbar, text="🔍 Search", command=search,
               bg=self.colors['accent'], fg='white', padx=10, pady=5).pack(side='left', padx=5)
        
        # Treeview
        tree_frame = Frame(self.content_frame, bg=self.colors['white'], relief='solid', bd=1)
        tree_frame.pack(fill='both', expand=True, pady=10)
        
        # Get table data
        data = self.get_table_data(table, search_var.get())
        columns = self.get_table_columns(table)
        
        if not columns:
            Label(tree_frame, text="No data available", 
                  font=('Arial', 14), bg=self.colors['white']).pack(pady=50)
            return
        
        # Create treeview
        tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)
        
        # Define headings
        for col in columns:
            display_col = col.replace('_', ' ').title()
            tree.heading(col, text=display_col)
            tree.column(col, width=120, anchor='center', minwidth=80)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        # Load data
        if data:
            for row in data:
                values = []
                for col in columns:
                    val = row.get(col)
                    if isinstance(val, datetime):
                        val = val.strftime('%Y-%m-%d %H:%M')
                    elif isinstance(val, float):
                        val = f"{val:.2f}"
                    elif val is None:
                        val = ''
                    values.append(val)
                tree.insert('', 'end', values=values)
        
        # Double-click to view/edit
        def on_double_click(event):
            selection = tree.selection()
            if selection:
                item = tree.item(selection[0])
                id_value = item['values'][0]
                self.show_edit_form(table, id_value)
        
        tree.bind('<Double-Button-1>', on_double_click)
        
        # Pack widgets
        tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
    
    def show_crud_with_search(self, table, search_term):
        """Show CRUD with search filter."""
        self.clear_content()
        
        # Title
        title = table.capitalize()
        Label(self.content_frame, text=f"{title} Management", 
              font=('Arial', 18, 'bold'), bg=self.colors['bg'],
              fg=self.colors['primary']).pack(anchor='w', pady=(0, 10))
        
        # Search result info
        if search_term:
            Label(self.content_frame, text=f"Search results for: '{search_term}'", 
                  font=('Arial', 10, 'italic'), bg=self.colors['bg']).pack(anchor='w')
        
        # Treeview
        tree_frame = Frame(self.content_frame, bg=self.colors['white'], relief='solid', bd=1)
        tree_frame.pack(fill='both', expand=True, pady=10)
        
        # Get table data
        data = self.get_table_data(table, search_term)
        columns = self.get_table_columns(table)
        
        if not columns or not data:
            Label(tree_frame, text="No results found", 
                  font=('Arial', 14), bg=self.colors['white']).pack(pady=50)
            return
        
        # Create treeview
        tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)
        
        # Define headings
        for col in columns:
            display_col = col.replace('_', ' ').title()
            tree.heading(col, text=display_col)
            tree.column(col, width=120, anchor='center', minwidth=80)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        # Load data
        for row in data:
            values = []
            for col in columns:
                val = row.get(col)
                if isinstance(val, datetime):
                    val = val.strftime('%Y-%m-%d %H:%M')
                elif isinstance(val, float):
                    val = f"{val:.2f}"
                elif val is None:
                    val = ''
                values.append(val)
            tree.insert('', 'end', values=values)
        
        tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
    
    def get_table_columns(self, table):
        """Get columns for a table."""
        table_map = {
            'customers': 'Customers',
            'products': 'Products',
            'orders': 'Orders',
            'employees': 'Employees',
            'suppliers': 'Suppliers',
            'equipment': 'Equipment'
        }
        
        table_name = table_map.get(table, table.capitalize())
        
        # Get column info
        query = f"SHOW COLUMNS FROM {table_name}"
        result = execute_query(query, fetch=True)
        
        if result:
            # Exclude password hash and other sensitive columns
            exclude = ['PasswordHash', 'CreatedAt']
            return [col['Field'] for col in result if col['Field'] not in exclude][:8]
        return []
    
    def get_table_data(self, table, search_term=''):
        """Get data for a table with optional search."""
        table_map = {
            'customers': 'Customers',
            'products': 'Products',
            'orders': 'Orders',
            'employees': 'Employees',
            'suppliers': 'Suppliers',
            'equipment': 'Equipment'
        }
        
        table_name = table_map.get(table, table.capitalize())
        
        # Build query with search
        query = f"SELECT * FROM {table_name}"
        
        if search_term:
            # Get columns for search
            columns = self.get_table_columns(table)
            if columns:
                conditions = []
                for col in columns:
                    conditions.append(f"{col} LIKE '%{search_term}%'")
                query += f" WHERE {' OR '.join(conditions)}"
        
        query += " LIMIT 100"
        
        return execute_query(query, fetch=True) or []
    
    # ========================================
    # ADD/EDIT FORMS
    # ========================================
    
    def show_add_form(self, table):
        """Show add form for a table."""
        if table == 'customers':
            self.show_customer_form()
        elif table == 'products':
            self.show_product_form()
        elif table == 'orders':
            self.show_order_form()
        elif table == 'employees':
            self.show_employee_form()
        elif table == 'suppliers':
            self.show_supplier_form()
        elif table == 'equipment':
            self.show_equipment_form()
    
    def show_edit_form(self, table, id_value):
        """Show edit form for a table."""
        # Simplified - show a message for now
        messagebox.showinfo("Edit", f"Edit {table} record ID: {id_value}")
    
    def show_customer_form(self, edit_data=None):
        """Show customer add/edit form."""
        form_window = Toplevel(self.root)
        form_window.title("Add Customer" if not edit_data else "Edit Customer")
        form_window.geometry("500x550")
        form_window.resizable(False, False)
        
        # Center the window
        form_window.update_idletasks()
        x = (form_window.winfo_screenwidth() // 2) - 250
        y = (form_window.winfo_screenheight() // 2) - 275
        form_window.geometry(f"+{x}+{y}")
        
        # Variables
        vars = {
            'name': StringVar(),
            'email': StringVar(),
            'phone': StringVar(),
            'address': StringVar(),
            'city': StringVar(),
            'postal_code': StringVar(),
            'customer_type': StringVar(value='Retail'),
            'notes': StringVar()
        }
        
        if edit_data:
            for key in vars:
                vars[key].set(edit_data.get(key, ''))
        
        # Form fields
        main_frame = Frame(form_window, padx=30, pady=20)
        main_frame.pack(fill='both', expand=True)
        
        fields = [
            ('Name *', 'name'),
            ('Email', 'email'),
            ('Phone', 'phone'),
            ('Address', 'address'),
            ('City', 'city'),
            ('Postal Code', 'postal_code'),
            ('Customer Type', 'customer_type'),
            ('Notes', 'notes')
        ]
        
        for label, key in fields:
            Label(main_frame, text=label, font=('Arial', 10)).pack(anchor='w', pady=(10, 2))
            
            if key == 'customer_type':
                # Dropdown
                ttk.Combobox(main_frame, textvariable=vars[key], 
                           values=['Retail', 'Wholesale', 'Corporate', 'Online'],
                           state='readonly').pack(fill='x', pady=(0, 5))
            elif key == 'notes':
                Entry(main_frame, textvariable=vars[key], font=('Arial', 10)).pack(fill='x', pady=(0, 5))
            else:
                Entry(main_frame, textvariable=vars[key], font=('Arial', 10)).pack(fill='x', pady=(0, 5))
        
        # Buttons
        btn_frame = Frame(main_frame)
        btn_frame.pack(fill='x', pady=20)
        
        def save_customer():
            # Validate required fields
            if not vars['name'].get().strip():
                messagebox.showerror("Validation Error", "Name is required")
                return
            
            if vars['email'].get().strip() and not validate_email(vars['email'].get()):
                messagebox.showerror("Validation Error", "Invalid email format")
                return
            
            # Insert customer
            query = """
                INSERT INTO Customers (Name, Email, Phone, Address, City, PostalCode, CustomerType, Notes)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """
            params = (
                vars['name'].get().strip(),
                vars['email'].get().strip() or None,
                vars['phone'].get().strip() or None,
                vars['address'].get().strip() or None,
                vars['city'].get().strip() or None,
                vars['postal_code'].get().strip() or None,
                vars['customer_type'].get(),
                vars['notes'].get().strip() or None
            )
            
            result = execute_query(query, params, commit=True)
            if result is not None:
                messagebox.showinfo("Success", "Customer added successfully!")
                form_window.destroy()
                self.show_crud('customers')
        
        Button(btn_frame, text="Save", command=save_customer,
               bg=self.colors['primary'], fg='white', padx=20, pady=8,
               font=('Arial', 10, 'bold')).pack(side='left', padx=5)
        
        Button(btn_frame, text="Cancel", command=form_window.destroy,
               bg='#95a5a6', fg='white', padx=20, pady=8,
               font=('Arial', 10, 'bold')).pack(side='left', padx=5)
    
    def show_product_form(self, edit_data=None):
        """Show product add/edit form."""
        form_window = Toplevel(self.root)
        form_window.title("Add Product" if not edit_data else "Edit Product")
        form_window.geometry("500x600")
        form_window.resizable(False, False)
        
        # Center
        form_window.update_idletasks()
        x = (form_window.winfo_screenwidth() // 2) - 250
        y = (form_window.winfo_screenheight() // 2) - 300
        form_window.geometry(f"+{x}+{y}")
        
        # Variables
        vars = {
            'name': StringVar(),
            'category': StringVar(),
            'unit_price': DoubleVar(),
            'stock_quantity': IntVar(),
            'product_type': StringVar(value='Crop'),
            'harvest_date': StringVar(),
            'weight': DoubleVar(),
            'breed': StringVar(),
            'age': IntVar()
        }
        
        if edit_data:
            for key in vars:
                vars[key].set(edit_data.get(key, ''))
        
        # Form fields
        main_frame = Frame(form_window, padx=30, pady=20)
        main_frame.pack(fill='both', expand=True)
        
        Label(main_frame, text="Product Information", font=('Arial', 12, 'bold'),
              fg=self.colors['primary']).pack(anchor='w', pady=(0, 10))
        
        # Basic fields
        fields = [
            ('Product Name *', 'name'),
            ('Category', 'category'),
            ('Unit Price *', 'unit_price'),
            ('Stock Quantity *', 'stock_quantity'),
            ('Product Type', 'product_type')
        ]
        
        for label, key in fields:
            Label(main_frame, text=label, font=('Arial', 10)).pack(anchor='w', pady=(10, 2))
            
            if key == 'product_type':
                ttk.Combobox(main_frame, textvariable=vars[key],
                           values=['Crop', 'Livestock'],
                           state='readonly').pack(fill='x', pady=(0, 5))
            else:
                Entry(main_frame, textvariable=vars[key], font=('Arial', 10)).pack(fill='x', pady=(0, 5))
        
        # Separator
        ttk.Separator(main_frame, orient='horizontal').pack(fill='x', pady=15)
        
        Label(main_frame, text="Product Details", font=('Arial', 11, 'bold'),
              fg=self.colors['secondary']).pack(anchor='w', pady=(0, 10))
        
        # Type-specific fields
        crop_fields = [
            ('Harvest Date (YYYY-MM-DD)', 'harvest_date'),
            ('Weight (kg)', 'weight')
        ]
        
        livestock_fields = [
            ('Breed', 'breed'),
            ('Age (months)', 'age')
        ]
        
        # Show all fields for simplicity
        all_fields = crop_fields + livestock_fields
        for label, key in all_fields:
            Label(main_frame, text=label, font=('Arial', 10)).pack(anchor='w', pady=(10, 2))
            Entry(main_frame, textvariable=vars[key], font=('Arial', 10)).pack(fill='x', pady=(0, 5))
        
        # Buttons
        btn_frame = Frame(main_frame)
        btn_frame.pack(fill='x', pady=20)
        
        def save_product():
            # Validate
            if not vars['name'].get().strip():
                messagebox.showerror("Validation Error", "Product name is required")
                return
            
            if vars['unit_price'].get() <= 0:
                messagebox.showerror("Validation Error", "Unit price must be greater than 0")
                return
            
            if vars['stock_quantity'].get() < 0:
                messagebox.showerror("Validation Error", "Stock quantity cannot be negative")
                return
            
            # Insert product
            query = """
                INSERT INTO Products (ProductName, Category, UnitPrice, StockQuantity, ProductType)
                VALUES (%s, %s, %s, %s, %s)
            """
            params = (
                vars['name'].get().strip(),
                vars['category'].get().strip() or None,
                vars['unit_price'].get(),
                vars['stock_quantity'].get(),
                vars['product_type'].get()
            )
            
            result = execute_query(query, params, commit=True)
            if result is not None:
                # If it's a crop or livestock, insert into subtype table
                product_id = result
                if vars['product_type'].get() == 'Crop':
                    sub_query = """
                        INSERT INTO CropProduce (ProductID, HarvestDate, Weight)
                        VALUES (%s, %s, %s)
                    """
                    sub_params = (
                        product_id,
                        vars['harvest_date'].get().strip() or None,
                        vars['weight'].get() if vars['weight'].get() > 0 else None
                    )
                    execute_query(sub_query, sub_params, commit=True)
                elif vars['product_type'].get() == 'Livestock':
                    sub_query = """
                        INSERT INTO LivestockProduce (ProductID, Breed, Age)
                        VALUES (%s, %s, %s)
                    """
                    sub_params = (
                        product_id,
                        vars['breed'].get().strip() or None,
                        vars['age'].get() if vars['age'].get() > 0 else None
                    )
                    execute_query(sub_query, sub_params, commit=True)
                
                messagebox.showinfo("Success", "Product added successfully!")
                form_window.destroy()
                self.show_crud('products')
        
        Button(btn_frame, text="Save", command=save_product,
               bg=self.colors['primary'], fg='white', padx=20, pady=8,
               font=('Arial', 10, 'bold')).pack(side='left', padx=5)
        
        Button(btn_frame, text="Cancel", command=form_window.destroy,
               bg='#95a5a6', fg='white', padx=20, pady=8,
               font=('Arial', 10, 'bold')).pack(side='left', padx=5)
    
    def show_order_form(self):
        """Show order creation form."""
        form_window = Toplevel(self.root)
        form_window.title("Create New Order")
        form_window.geometry("700x600")
        
        # Center
        form_window.update_idletasks()
        x = (form_window.winfo_screenwidth() // 2) - 350
        y = (form_window.winfo_screenheight() // 2) - 300
        form_window.geometry(f"+{x}+{y}")
        
        # Variables
        customer_id = IntVar()
        order_date = StringVar(value=datetime.now().strftime('%Y-%m-%d'))
        status = StringVar(value='Pending')
        items = []  # List of (product_id, quantity)
        
        # Main frame
        main_frame = Frame(form_window, padx=20, pady=20)
        main_frame.pack(fill='both', expand=True)
        
        Label(main_frame, text="Create New Order", font=('Arial', 16, 'bold'),
              fg=self.colors['primary']).pack(anchor='w', pady=(0, 15))
        
        # Customer selection
        customer_frame = Frame(main_frame)
        customer_frame.pack(fill='x', pady=5)
        
        Label(customer_frame, text="Customer:", font=('Arial', 10)).pack(side='left', padx=(0, 10))
        
        # Get customers for dropdown
        customers = execute_query("SELECT CustomerID, Name FROM Customers ORDER BY Name", fetch=True) or []
        customer_names = [f"{c['CustomerID']}: {c['Name']}" for c in customers]
        
        if customer_names:
            customer_var = StringVar()
            customer_dropdown = ttk.Combobox(customer_frame, textvariable=customer_var,
                                           values=customer_names, width=40)
            customer_dropdown.pack(side='left')
            
            def on_customer_select(event):
                selected = customer_var.get()
                if selected:
                    customer_id.set(int(selected.split(':')[0]))
            
            customer_dropdown.bind('<<ComboboxSelected>>', on_customer_select)
        
        # Order details
        details_frame = Frame(main_frame)
        details_frame.pack(fill='x', pady=15)
        
        Label(details_frame, text="Order Date:", font=('Arial', 10)).grid(row=0, column=0, sticky='w', padx=5)
        Entry(details_frame, textvariable=order_date, width=15).grid(row=0, column=1, padx=5)
        
        Label(details_frame, text="Status:", font=('Arial', 10)).grid(row=0, column=2, sticky='w', padx=(20, 5))
        ttk.Combobox(details_frame, textvariable=status,
                   values=['Pending', 'Processing', 'Shipped', 'Delivered'],
                   state='readonly', width=12).grid(row=0, column=3, padx=5)
        
        # Order items section
        items_frame = Frame(main_frame)
        items_frame.pack(fill='both', expand=True, pady=10)
        
        Label(items_frame, text="Order Items", font=('Arial', 11, 'bold'),
              fg=self.colors['secondary']).pack(anchor='w')
        
        # Items listbox
        list_frame = Frame(items_frame, relief='solid', bd=1)
        list_frame.pack(fill='both', expand=True, pady=5)
        
        items_listbox = tk.Listbox(list_frame, height=6)
        items_listbox.pack(side='left', fill='both', expand=True)
        
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=items_listbox.yview)
        scrollbar.pack(side='right', fill='y')
        items_listbox.configure(yscrollcommand=scrollbar.set)
        
        # Add item controls
        add_item_frame = Frame(items_frame)
        add_item_frame.pack(fill='x', pady=5)
        
        # Get products
        products = execute_query("SELECT ProductID, ProductName, StockQuantity FROM Products WHERE StockQuantity > 0 ORDER BY ProductName", fetch=True) or []
        product_names = [f"{p['ProductID']}: {p['ProductName']} (Stock: {p['StockQuantity']})" for p in products]
        
        if product_names:
            product_var = StringVar()
            product_dropdown = ttk.Combobox(add_item_frame, textvariable=product_var,
                                          values=product_names, width=35)
            product_dropdown.pack(side='left', padx=(0, 5))
            
            quantity_var = IntVar(value=1)
            Label(add_item_frame, text="Qty:").pack(side='left', padx=(10, 5))
            Entry(add_item_frame, textvariable=quantity_var, width=6).pack(side='left', padx=5)
            
            def add_item():
                selected = product_var.get()
                if not selected:
                    messagebox.showwarning("Warning", "Please select a product")
                    return
                
                product_id = int(selected.split(':')[0])
                quantity = quantity_var.get()
                
                if quantity <= 0:
                    messagebox.showwarning("Warning", "Quantity must be greater than 0")
                    return
                
                # Check stock
                for p in products:
                    if p['ProductID'] == product_id:
                        if quantity > p['StockQuantity']:
                            messagebox.showerror("Error", f"Insufficient stock. Available: {p['StockQuantity']}")
                            return
                        break
                
                items.append((product_id, quantity))
                # Update listbox
                product_name = selected.split(':')[1].strip()
                items_listbox.insert('end', f"{product_name} x {quantity}")
                product_var.set('')
                quantity_var.set(1)
            
            Button(add_item_frame, text="Add Item", command=add_item,
                   bg=self.colors['secondary'], fg='white').pack(side='left', padx=5)
            
            def remove_item():
                selection = items_listbox.curselection()
                if selection:
                    index = selection[0]
                    items.pop(index)
                    items_listbox.delete(index)
            
            Button(add_item_frame, text="Remove", command=remove_item,
                   bg=self.colors['danger'], fg='white').pack(side='left', padx=5)
        
        # Buttons
        btn_frame = Frame(main_frame)
        btn_frame.pack(fill='x', pady=15)
        
        def place_order():
            if customer_id.get() == 0:
                messagebox.showerror("Error", "Please select a customer")
                return
            
            if not items:
                messagebox.showerror("Error", "Please add at least one item")
                return
            
            # Calculate total
            total = 0
            for product_id, qty in items:
                for p in products:
                    if p['ProductID'] == product_id:
                        # Get unit price
                        price_query = "SELECT UnitPrice FROM Products WHERE ProductID = %s"
                        price_result = execute_query(price_query, (product_id,), fetch=True)
                        if price_result:
                            total += price_result[0]['UnitPrice'] * qty
                        break
            
            # Place order using stored procedure
            try:
                # Insert order
                order_query = """
                    INSERT INTO Orders (CustomerID, OrderDate, Status, TotalAmount)
                    VALUES (%s, %s, %s, %s)
                """
                order_params = (customer_id.get(), order_date.get(), status.get(), total)
                order_id = execute_query(order_query, order_params, commit=True)
                
                if order_id:
                    # Add order lines
                    for product_id, qty in items:
                        line_query = """
                            INSERT INTO OrderLines (OrderID, ProductID, Quantity, UnitPriceAtSale)
                            VALUES (%s, %s, %s, (SELECT UnitPrice FROM Products WHERE ProductID = %s))
                        """
                        execute_query(line_query, (order_id, product_id, qty, product_id), commit=True)
                        
                        # Update stock
                        update_query = "UPDATE Products SET StockQuantity = StockQuantity - %s WHERE ProductID = %s"
                        execute_query(update_query, (qty, product_id), commit=True)
                    
                    messagebox.showinfo("Success", f"Order #{order_id} created successfully!")
                    form_window.destroy()
                    self.show_dashboard()
                else:
                    messagebox.showerror("Error", "Failed to create order")
            
            except Exception as e:
                messagebox.showerror("Error", f"Failed to place order: {str(e)}")
        
        Button(btn_frame, text="Place Order", command=place_order,
               bg=self.colors['primary'], fg='white', padx=30, pady=10,
               font=('Arial', 11, 'bold')).pack(side='left', padx=5)
        
        Button(btn_frame, text="Cancel", command=form_window.destroy,
               bg='#95a5a6', fg='white', padx=20, pady=10,
               font=('Arial', 11, 'bold')).pack(side='left', padx=5)
    
    def show_employee_form(self):
        """Show employee add form."""
        messagebox.showinfo("Employee Form", "Employee management form would open here")
    
    def show_supplier_form(self):
        """Show supplier add form."""
        messagebox.showinfo("Supplier Form", "Supplier management form would open here")
    
    def show_equipment_form(self):
        """Show equipment add form."""
        messagebox.showinfo("Equipment Form", "Equipment management form would open here")
    
    # ========================================
    # REPORTS
    # ========================================
    
    def show_low_stock(self):
        """Show low stock alerts."""
        self.clear_content()
        
        Label(self.content_frame, text="Low Stock Alerts", 
              font=('Arial', 18, 'bold'), bg=self.colors['bg'],
              fg=self.colors['danger']).pack(anchor='w', pady=(0, 10))
        
        # Treeview
        tree_frame = Frame(self.content_frame, bg=self.colors['white'], relief='solid', bd=1)
        tree_frame.pack(fill='both', expand=True, pady=10)
        
        # Get data from view
        data = execute_query("SELECT * FROM vw_LowStockAlerts", fetch=True) or []
        
        if not data:
            Label(tree_frame, text="✅ No low stock items found", 
                  font=('Arial', 14), fg='green', bg=self.colors['white']).pack(pady=50)
            return
        
        columns = ['ProductID', 'ProductName', 'StockQuantity']
        tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            display_col = col.replace('_', ' ').title()
            tree.heading(col, text=display_col)
            tree.column(col, width=150, anchor='center')
        
        for row in data:
            tree.insert('', 'end', values=(
                row['ProductID'],
                row['ProductName'],
                row['StockQuantity']
            ))
        
        tree.pack(fill='both', expand=True)
    
    def show_sales_report(self):
        """Show sales report."""
        self.clear_content()
        
        Label(self.content_frame, text="Sales Report", 
              font=('Arial', 18, 'bold'), bg=self.colors['bg'],
              fg=self.colors['primary']).pack(anchor='w', pady=(0, 10))
        
        # Date filter
        filter_frame = Frame(self.content_frame, bg=self.colors['bg'])
        filter_frame.pack(fill='x', pady=10)
        
        Label(filter_frame, text="Date Range:", font=('Arial', 10),
              bg=self.colors['bg']).pack(side='left', padx=5)
        
        start_date = StringVar(value=datetime.now().strftime('%Y-01-01'))
        end_date = StringVar(value=datetime.now().strftime('%Y-%m-%d'))
        
        Entry(filter_frame, textvariable=start_date, width=12).pack(side='left', padx=5)
        Label(filter_frame, text="to", bg=self.colors['bg']).pack(side='left')
        Entry(filter_frame, textvariable=end_date, width=12).pack(side='left', padx=5)
        
        def generate_report():
            self.generate_sales_report(start_date.get(), end_date.get())
        
        Button(filter_frame, text="Generate Report", command=generate_report,
               bg=self.colors['primary'], fg='white', padx=15, pady=5).pack(side='left', padx=10)
        
        # Report area
        self.report_frame = Frame(self.content_frame, bg=self.colors['white'], relief='solid', bd=1)
        self.report_frame.pack(fill='both', expand=True, pady=10)
        
        # Generate initial report
        self.generate_sales_report(start_date.get(), end_date.get())
    
    def generate_sales_report(self, start_date, end_date):
        """Generate and display sales report."""
        # Clear report frame
        for widget in self.report_frame.winfo_children():
            widget.destroy()
        
        # Use stored procedure
        try:
            data = execute_stored_procedure('sp_SalesReportByDateRange', (start_date, end_date))
            
            if not data:
                Label(self.report_frame, text="No sales data for this period", 
                      font=('Arial', 12), bg=self.colors['white']).pack(pady=50)
                return
            
            # Create treeview
            columns = ['OrderID', 'Customer', 'OrderDate', 'TotalAmount', 'Status']
            tree = ttk.Treeview(self.report_frame, columns=columns, show='headings', height=15)
            
            for col in columns:
                display_col = col.replace('_', ' ').title()
                tree.heading(col, text=display_col)
                tree.column(col, width=140, anchor='center')
            
            # Add scrollbar
            scrollbar = ttk.Scrollbar(self.report_frame, orient='vertical', command=tree.yview)
            tree.configure(yscrollcommand=scrollbar.set)
            
            total_revenue = 0
            for row in data:
                amount = row.get('TotalAmount', 0) or 0
                total_revenue += amount
                tree.insert('', 'end', values=(
                    row.get('OrderID'),
                    row.get('Customer', '')[:25],
                    row.get('OrderDate', '').strftime('%Y-%m-%d') if row.get('OrderDate') else '',
                    f"${amount:.2f}",
                    row.get('Status', '')
                ))
            
            # Summary
            summary = f"Total Orders: {len(data)}  |  Total Revenue: ${total_revenue:,.2f}"
            Label(self.report_frame, text=summary, font=('Arial', 11, 'bold'),
                  bg=self.colors['white'], fg=self.colors['primary']).pack(pady=10)
            
            tree.pack(side='left', fill='both', expand=True)
            scrollbar.pack(side='right', fill='y')
            
        except Exception as e:
            Label(self.report_frame, text=f"Error generating report: {str(e)}",
                  font=('Arial', 12), fg='red', bg=self.colors['white']).pack(pady=50)
    
    def show_top_products(self):
        """Show top products report."""
        self.clear_content()
        
        Label(self.content_frame, text="Top Selling Products", 
              font=('Arial', 18, 'bold'), bg=self.colors['bg'],
              fg=self.colors['secondary']).pack(anchor='w', pady=(0, 10))
        
        # Treeview
        tree_frame = Frame(self.content_frame, bg=self.colors['white'], relief='solid', bd=1)
        tree_frame.pack(fill='both', expand=True, pady=10)
        
        query = """
            SELECT p.ProductName, COUNT(ol.OrderLineID) as TimesOrdered, 
                   SUM(ol.Quantity) as TotalQuantity, 
                   SUM(ol.Quantity * ol.UnitPriceAtSale) as TotalRevenue
            FROM OrderLines ol
            JOIN Products p ON ol.ProductID = p.ProductID
            GROUP BY ol.ProductID
            ORDER BY TotalRevenue DESC
            LIMIT 10
        """
        data = execute_query(query, fetch=True) or []
        
        if not data:
            Label(tree_frame, text="No product data available", 
                  font=('Arial', 12), bg=self.colors['white']).pack(pady=50)
            return
        
        columns = ['ProductName', 'TimesOrdered', 'TotalQuantity', 'TotalRevenue']
        tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            display_col = col.replace('_', ' ').title()
            tree.heading(col, text=display_col)
            tree.column(col, width=150, anchor='center')
        
        for row in data:
            tree.insert('', 'end', values=(
                row['ProductName'][:25],
                row['TimesOrdered'],
                row['TotalQuantity'],
                f"${row['TotalRevenue']:.2f}"
            ))
        
        tree.pack(fill='both', expand=True)
    
    def show_customer_analytics(self):
        """Show customer analytics."""
        self.clear_content()
        
        Label(self.content_frame, text="Customer Analytics", 
              font=('Arial', 18, 'bold'), bg=self.colors['bg'],
              fg=self.colors['accent']).pack(anchor='w', pady=(0, 10))
        
        # Treeview
        tree_frame = Frame(self.content_frame, bg=self.colors['white'], relief='solid', bd=1)
        tree_frame.pack(fill='both', expand=True, pady=10)
        
        query = """
            SELECT c.Name, COUNT(o.OrderID) as OrderCount, 
                   SUM(o.TotalAmount) as TotalSpent,
                   AVG(o.TotalAmount) as AverageOrder
            FROM Customers c
            JOIN Orders o ON c.CustomerID = o.CustomerID
            GROUP BY c.CustomerID
            ORDER BY TotalSpent DESC
            LIMIT 20
        """
        data = execute_query(query, fetch=True) or []
        
        if not data:
            Label(tree_frame, text="No customer data available", 
                  font=('Arial', 12), bg=self.colors['white']).pack(pady=50)
            return
        
        columns = ['Name', 'OrderCount', 'TotalSpent', 'AverageOrder']
        tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            display_col = col.replace('_', ' ').title()
            tree.heading(col, text=display_col)
            tree.column(col, width=150, anchor='center')
        
        for row in data:
            tree.insert('', 'end', values=(
                row['Name'][:25],
                row['OrderCount'],
                f"${row['TotalSpent']:.2f}",
                f"${row['AverageOrder']:.2f}"
            ))
        
        tree.pack(fill='both', expand=True)
    
    # ========================================
    # LOGOUT
    # ========================================
    
    def logout(self):
        """Logout and return to login screen."""
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            self.root.destroy()
            root_login = tk.Tk()
            LoginWindow(root_login)
            root_login.mainloop()

# ============================================
# APPLICATION LAUNCHER
# ============================================

def main():
    """Main entry point for the application."""
    try:
        # Test database connection
        conn = get_db_connection()
        if not conn:
            print("❌ Failed to connect to database. Please check your configuration.")
            print("   Update DB_CONFIG with your database credentials.")
            sys.exit(1)
        conn.close()
        
        # Launch login window
        root = tk.Tk()
        LoginWindow(root)
        root.mainloop()
        
    except Exception as e:
        print(f"❌ Application error: {str(e)}")
        print("   Make sure all dependencies are installed:")
        print("   pip install mysql-connector-python pillow")
        sys.exit(1)

if __name__ == "__main__":
    main()