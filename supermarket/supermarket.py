import sqlite3
from datetime import datetime
from tkinter import Tk, Label, Entry, Button, messagebox, ttk



def create_database():
    conn = sqlite3.connect('supermarket.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS products (
                    id INTEGER PRIMARY KEY,
                    name TEXT NOT NULL,
                    price REAL NOT NULL,
                    quantity INTEGER NOT NULL
                )''')
    c.execute('''CREATE TABLE IF NOT EXISTS sales (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    product_id INTEGER NOT NULL,
                    quantity INTEGER NOT NULL,
                    sale_date TEXT NOT NULL,
                    FOREIGN KEY (product_id) REFERENCES products (id)
                )''')
    conn.commit()
    conn.close()



def add_product():
    product_id = entry_id.get()
    name = entry_name.get()
    price = entry_price.get()
    quantity = entry_quantity.get()

    if not product_id or not name or not price or not quantity:
        messagebox.showwarning("خطا", "لطفاً تمام فیلدها را پر کنید!")
        return

    try:
        product_id = int(product_id)
        price = float(price)
        quantity = int(quantity)

        conn = sqlite3.connect('supermarket.db')
        c = conn.cursor()


        c.execute("SELECT id FROM products WHERE id = ?", (product_id,))
        if c.fetchone():
            messagebox.showwarning("خطا", "این شناسه محصول قبلاً استفاده شده است!")
            return

        c.execute("INSERT INTO products (id, name, price, quantity) VALUES (?, ?, ?, ?)",
                  (product_id, name, price, quantity))
        conn.commit()
        conn.close()
        messagebox.showinfo("موفقیت", "محصول با موفقیت اضافه شد!")

        # پاک کردن فیلدها
        entry_id.delete(0, 'end')
        entry_name.delete(0, 'end')
        entry_price.delete(0, 'end')
        entry_quantity.delete(0, 'end')
        view_products()

    except ValueError:
        messagebox.showerror("خطا", "لطفاً مقادیر عددی را به درستی وارد کنید!")
    except Exception as e:
        messagebox.showerror("خطا", f"خطا در اضافه کردن محصول: {e}")



def view_products():
    for row in tree.get_children():
        tree.delete(row)

    conn = sqlite3.connect('supermarket.db')
    c = conn.cursor()
    c.execute("SELECT * FROM products ORDER BY id")
    products = c.fetchall()
    conn.close()

    for product in products:
        tree.insert("", "end", values=product)



def add_sale():
    product_id = entry_sale_product_id.get()
    quantity = entry_sale_quantity.get()

    if not product_id or not quantity:
        messagebox.showwarning("خطا", "لطفاً تمام فیلدها را پر کنید!")
        return

    try:
        product_id = int(product_id)
        quantity = int(quantity)

        conn = sqlite3.connect('supermarket.db')
        c = conn.cursor()

        # بررسی وجود محصول
        c.execute("SELECT name, quantity FROM products WHERE id = ?", (product_id,))
        result = c.fetchone()

        if not result:
            messagebox.showwarning("خطا", "محصول با این شناسه یافت نشد!")
            return

        product_name, current_quantity = result

        if current_quantity < quantity:
            messagebox.showwarning("خطا", f"موجودی کافی نیست! موجودی فعلی: {current_quantity}")
            return

        # به‌روزرسانی موجودی و ثبت فروش
        c.execute("UPDATE products SET quantity = quantity - ? WHERE id = ?", (quantity, product_id))
        sale_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        c.execute("INSERT INTO sales (product_id, quantity, sale_date) VALUES (?, ?, ?)",
                  (product_id, quantity, sale_date))
        conn.commit()
        conn.close()

        messagebox.showinfo("موفقیت", f"فروش محصول '{product_name}' با موفقیت ثبت شد!")
        entry_sale_product_id.delete(0, 'end')
        entry_sale_quantity.delete(0, 'end')
        view_products()

    except ValueError:
        messagebox.showerror("خطا", "لطفاً مقادیر عددی را به درستی وارد کنید!")
    except Exception as e:
        messagebox.showerror("خطا", f"خطا در ثبت فروش: {e}")



def delete_product():
    selected_item = tree.selection()
    if not selected_item:
        messagebox.showwarning("خطا", "لطفاً یک محصول را انتخاب کنید!")
        return

    product_id = tree.item(selected_item)['values'][0]
    product_name = tree.item(selected_item)['values'][1]

    result = messagebox.askyesno("تأیید", f"آیا از حذف محصول '{product_name}' مطمئن هستید؟")
    if result:
        try:
            conn = sqlite3.connect('supermarket.db')
            c = conn.cursor()
            c.execute("DELETE FROM products WHERE id = ?", (product_id,))
            conn.commit()
            conn.close()
            messagebox.showinfo("موفقیت", "محصول با موفقیت حذف شد!")
            view_products()
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در حذف محصول: {e}")



def search_product():
    product_id = entry_search_id.get()
    if not product_id:
        messagebox.showwarning("خطا", "لطفاً شناسه محصول را وارد کنید!")
        return

    try:
        product_id = int(product_id)
        conn = sqlite3.connect('supermarket.db')
        c = conn.cursor()
        c.execute("SELECT * FROM products WHERE id = ?", (product_id,))
        product = c.fetchone()
        conn.close()

        if product:
            messagebox.showinfo("نتیجه جستجو",
                                f"شناسه: {product[0]}\nنام: {product[1]}\nقیمت: {product[2]}\nموجودی: {product[3]}")
        else:
            messagebox.showwarning("نتیجه", "محصولی با این شناسه یافت نشد!")

    except ValueError:
        messagebox.showerror("خطا", "لطفاً یک شناسه عددی وارد کنید!")



root = Tk()
root.title("سیستم مدیریت سوپرمارکت")
root.geometry("1000x750")
root.configure(bg="#0078D7")

font_name = "Tahoma"


style = ttk.Style()
style.configure("TLabel", background="#0078D7", foreground="#00FF00", font=(font_name, 12))
style.configure("TButton", background="#800080", foreground="#FFFFFF", font=(font_name, 12))
style.configure("Treeview", font=(font_name, 11))
style.configure("Treeview.Heading", font=(font_name, 12, "bold"))
style.configure("TLabelframe", background="#0078D7", font=(font_name, 12, "bold"))


frame_add = ttk.LabelFrame(root, text="اضافه کردن محصول جدید")
frame_add.grid(row=0, column=0, padx=10, pady=10, sticky="ew", columnspan=2)

Label(frame_add, text="شناسه محصول:", font=(font_name, 12), bg="#0078D7", fg="#00FF00").grid(row=0, column=0, padx=5,
                                                                                             pady=5)
entry_id = Entry(frame_add, font=(font_name, 12), width=15)
entry_id.grid(row=0, column=1, padx=5, pady=5)

Label(frame_add, text="نام محصول:", font=(font_name, 12), bg="#0078D7", fg="#00FF00").grid(row=0, column=2, padx=5,
                                                                                           pady=5)
entry_name = Entry(frame_add, font=(font_name, 12), width=20)
entry_name.grid(row=0, column=3, padx=5, pady=5)

Label(frame_add, text="قیمت (تومان):", font=(font_name, 12), bg="#0078D7", fg="#00FF00").grid(row=1, column=0, padx=5,
                                                                                              pady=5)
entry_price = Entry(frame_add, font=(font_name, 12), width=15)
entry_price.grid(row=1, column=1, padx=5, pady=5)

Label(frame_add, text="تعداد:", font=(font_name, 12), bg="#0078D7", fg="#00FF00").grid(row=1, column=2, padx=5, pady=5)
entry_quantity = Entry(frame_add, font=(font_name, 12), width=15)
entry_quantity.grid(row=1, column=3, padx=5, pady=5)

Button(frame_add, text="اضافه کردن محصول", command=add_product,
       bg="#800080", fg="#FFFFFF", font=(font_name, 12)).grid(row=2, column=0, columnspan=4, pady=10)


frame_search = ttk.LabelFrame(root, text="جستجوی محصول")
frame_search.grid(row=1, column=0, padx=10, pady=10, sticky="ew")

Label(frame_search, text="شناسه محصول:", font=(font_name, 12), bg="#0078D7", fg="#00FF00").grid(row=0, column=0, padx=5,
                                                                                                pady=5)
entry_search_id = Entry(frame_search, font=(font_name, 12), width=15)
entry_search_id.grid(row=0, column=1, padx=5, pady=5)

Button(frame_search, text="جستجو", command=search_product,
       bg="#800080", fg="#FFFFFF", font=(font_name, 12)).grid(row=0, column=2, padx=5, pady=5)


frame_sale = ttk.LabelFrame(root, text="ثبت فروش جدید")
frame_sale.grid(row=1, column=1, padx=10, pady=10, sticky="ew")

Label(frame_sale, text="شناسه محصول:", font=(font_name, 12), bg="#0078D7", fg="#00FF00").grid(row=0, column=0, padx=5,
                                                                                              pady=5)
entry_sale_product_id = Entry(frame_sale, font=(font_name, 12), width=15)
entry_sale_product_id.grid(row=0, column=1, padx=5, pady=5)

Label(frame_sale, text="تعداد فروش:", font=(font_name, 12), bg="#0078D7", fg="#00FF00").grid(row=1, column=0, padx=5,
                                                                                             pady=5)
entry_sale_quantity = Entry(frame_sale, font=(font_name, 12), width=15)
entry_sale_quantity.grid(row=1, column=1, padx=5, pady=5)

Button(frame_sale, text="ثبت فروش", command=add_sale,
       bg="#800080", fg="#FFFFFF", font=(font_name, 12)).grid(row=2, column=0, columnspan=2, pady=10)


frame_manage = ttk.LabelFrame(root, text="مدیریت محصولات")
frame_manage.grid(row=2, column=0, padx=10, pady=10, sticky="ew", columnspan=2)

Button(frame_manage, text="حذف محصول انتخاب شده", command=delete_product,
       bg="#FF0000", fg="#FFFFFF", font=(font_name, 12)).grid(row=0, column=0, padx=5, pady=5)

# بخش نمایش محصولات
frame_products = ttk.LabelFrame(root, text="لیست محصولات")
frame_products.grid(row=3, column=0, padx=10, pady=10, sticky="nsew", columnspan=2)

columns = ("id", "name", "price", "quantity")
tree = ttk.Treeview(frame_products, columns=columns, show="headings", height=15)

tree.heading("id", text="شناسه")
tree.heading("name", text="نام محصول")
tree.heading("price", text="قیمت (تومان)")
tree.heading("quantity", text="تعداد موجودی")

tree.column("id", width=100)
tree.column("name", width=250)
tree.column("price", width=150)
tree.column("quantity", width=150)

tree.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")

scrollbar = ttk.Scrollbar(frame_products, orient="vertical", command=tree.yview)
scrollbar.grid(row=0, column=1, sticky="ns")
tree.configure(yscrollcommand=scrollbar.set)


root.grid_rowconfigure(3, weight=1)
root.grid_columnconfigure(0, weight=1)
root.grid_columnconfigure(1, weight=1)
frame_products.grid_rowconfigure(0, weight=1)
frame_products.grid_columnconfigure(0, weight=1)


create_database()
view_products()


root.mainloop()