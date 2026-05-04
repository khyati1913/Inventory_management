import tkinter as tk
from tkinter import messagebox
import sqlite3
import pandas as pd
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.units import inch
import os

# ==========================================
# 1. DATABASE & INITIALIZATION (Basic SQL)
# ==========================================
def init_db():
    conn = sqlite3.connect('invento_tracker.db')
    cursor = conn.cursor()
    
    # Create tables based on your original logic
    cursor.execute('''CREATE TABLE IF NOT EXISTS users 
                      (username TEXT PRIMARY KEY, password TEXT)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS products 
                      (name TEXT PRIMARY KEY, price REAL, stock INTEGER, is_electronics TEXT, warranty INTEGER)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS sales 
                      (id INTEGER PRIMARY KEY AUTOINCREMENT, customer TEXT, product TEXT, qty INTEGER, revenue REAL, date TEXT)''')
    
    # Create a default admin user if the table is empty
    cursor.execute("SELECT * FROM users")
    if not cursor.fetchone():
        cursor.execute("INSERT INTO users VALUES ('admin', 'admin123')")
        
    conn.commit()
    conn.close()

init_db()

# ==========================================
# 1.5 PDF BILL GENERATION FUNCTION
# ==========================================
def generate_pdf_bill(customer_name, product_name, quantity, price_per_unit, total_cost, sale_date):
    """Generate a PDF bill and save it to a bills folder"""
    try:
        # Create bills folder if it doesn't exist
        bills_folder = "bills"
        if not os.path.exists(bills_folder):
            os.makedirs(bills_folder)
        
        # Create filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = os.path.join(bills_folder, f"Bill_{customer_name}_{timestamp}.pdf")
        
        # Create PDF document
        doc = SimpleDocTemplate(filename, pagesize=letter, topMargin=0.5*inch, bottomMargin=0.5*inch)
        elements = []
        
        # Styles
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#008B8B'),
            spaceAfter=6,
            alignment=1  # Center alignment
        )
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Normal'],
            fontSize=12,
            textColor=colors.HexColor('#000000'),
            spaceAfter=12
        )
        
        # Title
        elements.append(Paragraph("INVENTO TRACKER", title_style))
        elements.append(Paragraph("Sales Bill / Invoice", styles['Normal']))
        elements.append(Spacer(1, 0.3*inch))
        
        # Bill Information
        bill_info = f"""
        <b>Bill Date & Time:</b> {sale_date}<br/>
        <b>Customer Name:</b> {customer_name.title()}<br/>
        <b>Bill ID:</b> {timestamp}
        """
        elements.append(Paragraph(bill_info, styles['Normal']))
        elements.append(Spacer(1, 0.2*inch))
        
        # Items Table
        data = [
            ['Product Name', 'Unit Price (₹)', 'Quantity', 'Total (₹)'],
            [product_name.title(), f'₹{price_per_unit:.2f}', str(quantity), f'₹{total_cost:.2f}']
        ]
        
        table = Table(data, colWidths=[2.5*inch, 1.5*inch, 1*inch, 1.5*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#008B8B')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 1), (-1, -1), 11),
        ]))
        elements.append(table)
        elements.append(Spacer(1, 0.2*inch))
        
        # Summary
        summary = f"""
        <b>Total Amount Due:</b> ₹{total_cost:.2f}<br/>
        <b>Payment Status:</b> Paid
        """
        elements.append(Paragraph(summary, heading_style))
        elements.append(Spacer(1, 0.3*inch))
        
        # Footer
        footer = "Thank you for your purchase! | Invento Tracker"
        elements.append(Paragraph(footer, ParagraphStyle('Footer', parent=styles['Normal'], fontSize=10, alignment=1)))
        
        # Build PDF
        doc.build(elements)
        return filename
        
    except Exception as e:
        raise Exception(f"Error generating PDF: {str(e)}")

# ==========================================
# 2. GUI SETUP & OPERATIONS
# ==========================================

def open_dashboard(username):
    # Hide Window 1 (Login)
    window1.withdraw()
    
    # --- WINDOW 2: DASHBOARD ---
    window2 = tk.Toplevel()
    window2.title("Window 2 - Invento Tracker")
    window2.geometry("650x450")
    window2.configure(bg="powderblue")
    
    # 1. TOP HEADER
    header_frame = tk.Frame(window2, bd=2, relief="ridge", bg="lightseagreen")
    header_frame.pack(side="top", fill="x")
    
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M")
    tk.Label(header_frame, text=f"Date & Time: {current_time}", bg="bisque").pack(side="left", padx=10)
    
    def logout():
        window2.destroy()
        window1.deiconify() # Show login window again
        
    tk.Button(header_frame, text="Logout", command=logout,bg="bisque").pack(side="right", padx=10)
    tk.Label(header_frame, text=f"Username: {username}", bg="bisque").pack(side="right", padx=10)
    
    # Window 2 Title
    tk.Label(window2, text="Window 2: Main Dashboard",bg="powderblue", font=("Arial", 14, "bold")).pack(pady=10)
    
    # 2. MIDDLE BLANK PART (Operations / Use Cases)
    middle_frame = tk.Frame(window2, bg="powderblue")
    middle_frame.pack(expand=True, fill="both", pady=20)
    
    # --- ACTION FUNCTIONS ---

    def add_user_window():
        messagebox.showinfo("Info", "Use the 'Register ID/Pass' button on the main Login screen to add new users!")

    def add_product_window():
        action_win = tk.Toplevel(window2)
        action_win.title("Add Product")
        action_win.geometry("300x300")
        
        tk.Label(action_win, text="Product Name:").pack()
        name_entry = tk.Entry(action_win)
        name_entry.pack()
        
        tk.Label(action_win, text="Price (₹):").pack()
        price_entry = tk.Entry(action_win)
        price_entry.pack()
        
        tk.Label(action_win, text="Stock Qty:").pack()
        stock_entry = tk.Entry(action_win)
        stock_entry.pack()
        
        tk.Label(action_win, text="Is it Electronics? (yes/no):").pack()
        type_entry = tk.Entry(action_win)
        type_entry.pack()

        tk.Label(action_win, text="Warranty (years - if electronics):").pack()
        warranty_entry = tk.Entry(action_win)
        warranty_entry.pack()
        warranty_entry.insert(0, "0") # Default to 0
        
        def save_product():
            try:
                n = name_entry.get().strip().lower()
                p = float(price_entry.get())
                s = int(stock_entry.get())
                is_elec = type_entry.get().strip().lower()
                w = int(warranty_entry.get())
                
                conn = sqlite3.connect('invento_tracker.db')
                cursor = conn.cursor()
                cursor.execute("INSERT INTO products VALUES (?, ?, ?, ?, ?)", (n, p, s, is_elec, w))
                conn.commit()
                conn.close()
                messagebox.showinfo("Success", f"{n.title()} Added to Database!")
                action_win.destroy()
            except sqlite3.IntegrityError:
                messagebox.showerror("Error", "Product already exists!")
            except ValueError:
                messagebox.showerror("Error", "Please enter valid numbers for Price, Stock, and Warranty!")
                
        tk.Button(action_win, text="Save Product", command=save_product,bg="palegreen").pack(pady=15)

    def remove_product_window():
        action_win = tk.Toplevel(window2)
        action_win.title("Remove Product")
        action_win.geometry("300x150")
        
        tk.Label(action_win, text="Enter Product Name to Remove:").pack(pady=10)
        name_entry = tk.Entry(action_win)
        name_entry.pack()
        
        def delete_product():
            n = name_entry.get().strip().lower()
            conn = sqlite3.connect('invento_tracker.db')
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM products WHERE name=?", (n,))
            if cursor.fetchone():
                cursor.execute("DELETE FROM products WHERE name=?", (n,))
                conn.commit()
                messagebox.showinfo("Deleted", f"{n.title()} removed from inventory.")
                action_win.destroy()
            else:
                messagebox.showerror("Not Found", "Product does not exist.")
            conn.close()
            
        tk.Button(action_win, text="Remove", command=delete_product, fg="red").pack(pady=10)

    def view_stock_window():
        action_win = tk.Toplevel(window2)
        action_win.title("View Stock")
        action_win.geometry("500x350")
        
        text_area = tk.Text(action_win, width=60, height=18)
        text_area.pack(pady=10)
        
        conn = sqlite3.connect('invento_tracker.db')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM products")
        items = cursor.fetchall()
        conn.close()
        
        text_area.insert(tk.END, f"{'NAME':<15} | {'PRICE':<10} | {'STOCK':<6} | {'TYPE':<12} | {'WARRANTY':<10}\n")
        text_area.insert(tk.END, "="*65 + "\n")
        for item in items:
            name, price, stock, p_type, warr = item
            warr_text = f"{warr} yrs" if p_type == "yes" else "N/A"
            text_area.insert(tk.END, f"{name.title():<15} | ₹{price:<9} | {stock:<6} | {p_type:<12} | {warr_text:<10}\n")
        
        text_area.config(state=tk.DISABLED) # Make read-only

    def generate_bill_window():
        action_win = tk.Toplevel(window2)
        action_win.title("Bill Generation")
        action_win.geometry("350x250")
        
        tk.Label(action_win, text="Customer Name:").pack()
        cust_entry = tk.Entry(action_win)
        cust_entry.pack()
        
        tk.Label(action_win, text="Product Name:").pack()
        prod_entry = tk.Entry(action_win)
        prod_entry.pack()
        
        tk.Label(action_win, text="Quantity:").pack()
        qty_entry = tk.Entry(action_win)
        qty_entry.pack()
        
        def process_bill():
            c_name = cust_entry.get()
            p_name = prod_entry.get().strip().lower()
            try:
                qty = int(qty_entry.get())
            except ValueError:
                messagebox.showerror("Error", "Quantity must be a number!")
                return
                
            conn = sqlite3.connect('invento_tracker.db')
            cursor = conn.cursor()
            
            # Check Stock
            cursor.execute("SELECT price, stock FROM products WHERE name=?", (p_name,))
            result = cursor.fetchone()
            
            if result:
                price, current_stock = result
                if current_stock >= qty:
                    # Calculate total and reduce stock
                    total_cost = price * qty
                    new_stock = current_stock - qty
                    cursor.execute("UPDATE products SET stock=? WHERE name=?", (new_stock, p_name))
                    
                    # Log Sale
                    sale_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    cursor.execute("INSERT INTO sales (customer, product, qty, revenue, date) VALUES (?, ?, ?, ?, ?)", 
                                   (c_name, p_name, qty, total_cost, sale_date))
                    conn.commit()
                    
                    # Generate PDF Bill
                    try:
                        pdf_file = generate_pdf_bill(c_name, p_name, qty, price, total_cost, sale_date)
                        messagebox.showinfo("Bill Generated", 
                            f"Billed ₹{total_cost} to {c_name}!\n"
                            f"Stock updated successfully.\n"
                            f"PDF Bill saved: {pdf_file}")
                    except Exception as e:
                        messagebox.showwarning("Warning", 
                            f"Bill Generated but PDF creation failed: {str(e)}\n"
                            f"Billed ₹{total_cost} to {c_name}!")
                    
                    action_win.destroy()
                else:
                    messagebox.showwarning("Low Stock", f"Only {current_stock} units available!")
            else:
                messagebox.showerror("Error", "Product not found in database!")
            conn.close()

        tk.Button(action_win, text="Generate & Deduct Stock", command=process_bill,bg="teal").pack(pady=15)

    def order_details_window():
        # This uses PANDAS just like your pasted code!
        action_win = tk.Toplevel(window2)
        action_win.title("Order Details (Pandas Report)")
        action_win.geometry("500x350")
        
        text_area = tk.Text(action_win, width=60, height=18)
        text_area.pack(pady=10)
        
        # Connect to SQL via Pandas
        conn = sqlite3.connect('invento_tracker.db')
        try:
            df = pd.read_sql_query("SELECT * FROM sales", conn)
            if df.empty:
                text_area.insert(tk.END, "No sales recorded yet.")
            else:
                text_area.insert(tk.END, "--- RAW SALES HISTORY ---\n")
                text_area.insert(tk.END, df.to_string(index=False))
                
                # Group by product to show total sales per item (from your code)
                text_area.insert(tk.END, "\n\n--- SUMMARY BY PRODUCT ---\n")
                summary_df = df.groupby('product')[['qty', 'revenue']].sum().reset_index()
                text_area.insert(tk.END, summary_df.to_string(index=False))
        except Exception as e:
            text_area.insert(tk.END, f"Error loading Pandas data: {e}")
        finally:
            conn.close()
            
        text_area.config(state=tk.DISABLED)

    # --- Middle Part Buttons Grid ---
    tk.Button(middle_frame, text="Add User", width=18, height=2, command=add_user_window,bg="turquoise").grid(row=0, column=0, padx=20, pady=10)
    tk.Button(middle_frame, text="Add Product", width=18, height=2, command=add_product_window,bg="turquoise").grid(row=0, column=1, padx=20, pady=10)
    tk.Button(middle_frame, text="Remove Product", width=18, height=2, command=remove_product_window,bg="turquoise").grid(row=1, column=0, padx=20, pady=10)
    tk.Button(middle_frame, text="View Stock", width=18, height=2, command=view_stock_window,bg="turquoise").grid(row=1, column=1, padx=20, pady=10)
    tk.Button(middle_frame, text="Bill Generation", width=18, height=2, command=generate_bill_window,bg="turquoise").grid(row=2, column=0, padx=20, pady=10)
    tk.Button(middle_frame, text="Order Details", width=18, height=2, command=order_details_window,bg="turquoise").grid(row=2, column=1, padx=20, pady=10)
    
    # Center the grid in the middle frame
    middle_frame.grid_columnconfigure(0, weight=1)
    middle_frame.grid_columnconfigure(1, weight=1)
    
    # 3. BOTTOM FOOTER
    footer_frame = tk.Frame(window2,bg="lightseagreen", bd=1, relief="sunken")
    footer_frame.pack(side="bottom", fill="x")
    tk.Label(footer_frame, text="python project", font=("Arial", 10, "italic")).pack(pady=5)


# ==========================================
# 3. MAIN WINDOW (Window 1: LOGIN)
# ==========================================
window1 = tk.Tk()
window1.title("Window 1 - Login")
window1.geometry("600x320")

# Left Column (Project Details & Photo)
left_frame = tk.Frame(window1, bg="paleturquoise",bd=2, relief="groove", width=350, height=370)
left_frame.pack(side="left", fill="both", expand=True)
left_frame.pack_propagate(False)

# Failsafe Image Loading
try:
    img = tk.PhotoImage(file=r"C:\Users\Shivani\OneDrive\Pictures\group_photo.png")
    img = img.subsample(3, 3) 
    photo_label = tk.Label(left_frame, image=img)
    photo_label.image = img 
    photo_label.pack(pady=10)
except Exception:
    photo_label = tk.Label(left_frame, text="[ Photo of members ]\n(Save image as 'group_photo.png')", bg="lightcyan", fg="white", width=30, height=6)
    photo_label.pack(pady=10)

tk.Label(left_frame, text="Project name:",bg="paleturquoise", font=("Arial", 32, "bold")).pack()
tk.Label(left_frame, text="INVENTO TRACKER",bg="paleturquoise", font=("Arial", 32)).pack(pady=5)

tk.Label(left_frame, text="Name of members:",bg="paleturquoise", font=("Arial", 32, "bold")).pack()
tk.Label(left_frame, text="SHIVANI\nRAGHAV\nKHYATI", bg="paleturquoise",font=("Arial", 32)).pack()

# Right Column (Login Area)
right_frame = tk.Frame(window1, bd=2, relief="groove", width=300, height=320)
right_frame.pack(side="right", fill="both", expand=True)

tk.Label(right_frame,bg="paleturquoise", text="LOGIN", font=("Arial", 40, "bold")).pack(pady=30)

id_frame = tk.Frame(right_frame)
id_frame.pack(pady=5)
tk.Label(id_frame, text="login id:").pack(side="left")
id_entry = tk.Entry(id_frame)
id_entry.pack(side="right", padx=5)

pass_frame = tk.Frame(right_frame)
pass_frame.pack(pady=5)
tk.Label(pass_frame, text="pass:").pack(side="left")
pass_entry = tk.Entry(pass_frame, show="*")
pass_entry.pack(side="right", padx=5)

def attempt_login():
    user = id_entry.get()
    pwd = pass_entry.get()
    
    conn = sqlite3.connect('invento_tracker.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username=? AND password=?", (user, pwd))
    result = cursor.fetchone()
    conn.close()
    
    if result:
        id_entry.delete(0, tk.END)
        pass_entry.delete(0, tk.END)
        open_dashboard(user)
    else:
        messagebox.showerror("Error", "Invalid Login ID or Password")

def attempt_register():
    user = id_entry.get()
    pwd = pass_entry.get()
    if not user or not pwd:
        messagebox.showwarning("Warning", "Enter an ID and Password to register!")
        return
        
    conn = sqlite3.connect('invento_tracker.db')
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO users VALUES (?, ?)", (user, pwd))
        conn.commit()
        messagebox.showinfo("Success", "Registered! You can now login.")
    except sqlite3.IntegrityError:
        messagebox.showerror("Error", "Username already exists!")
    conn.close()

tk.Button(right_frame, text="[ login ]", bg="paleturquoise",command=attempt_login, width=25).pack(pady=15)
tk.Button(right_frame, text="Register ID/Pass",bg="paleturquoise", command=attempt_register,font=("Arial", 16, "bold")).pack()

window1.mainloop()
