import os

import tkinter as tk
from tkinter import filedialog, messagebox
from cryptography.fernet import Fernet
import  sqlite3

class AyoubVault:
    def __init__(self, root):
        self.root = root
        self.root.title( 'Vault')
        self.root.geometry('600x400')
        self.root.configure(bg='#1E1E2F')

        self.key = self.load_key()
        self.create_db()

        title = tk.Label(root, text=' VAULT', font=('Consolas', 22, 'bold'), fg='#00FFC6', bg='#1E1E2F')
        title.pack(pady=20)

        btn_frame = tk.Frame(root, bg='#1E1E2F')
        btn_frame.pack(pady=30)

        tk.Button(btn_frame, text='Add File', font=('Consolas', 14), bg='#2D2D44', fg='#FFFFFF', width=15, command=self.add_file).grid(row=0, column=0, padx=10, pady=10)
        tk.Button(btn_frame, text='Decrypt File', font=('Consolas', 14), bg='#00FFC6', fg='#000000', width=15, command=self.decrypt_file).grid(row=0, column=1, padx=10, pady=10)
        tk.Button(btn_frame, text='View Files', font=('Consolas', 14), bg='#FF007A', fg='#FFFFFF', width=15, command=self.view_files).grid(row=1, column=0, columnspan=2, pady=10)

        self.status = tk.Label(root, text='Ready.', font=('Consolas', 12), fg='#BBBBBB', bg='#1E1E2F')
        self.status.pack(side='bottom', pady=10)

    def load_key(self):
        key_file = 'vault.key'
        if os.path.exists(key_file):
            with open(key_file, 'rb') as f:
                return f.read()
        else:
            key = Fernet.generate_key()
            with open(key_file, 'wb') as f:
                f.write(key)
            return key

    def create_db(self):
        conn = sqlite3.connect('vault.db')
        c = conn.cursor()
        c.execute('''CREATE TABLE IF NOT EXISTS files (id INTEGER PRIMARY KEY, name TEXT, path TEXT)''')
        conn.commit()
        conn.close()

    def add_file(self):
        file_path = filedialog.askopenfilename()
        if not file_path:
            return
        with open(file_path, 'rb') as file:
            data = file.read()
        encrypted_data = Fernet(self.key).encrypt(data)
        vault_dir = 'vault_files'
        os.makedirs(vault_dir, exist_ok=True)
        file_name = os.path.basename(file_path) + '.vault'
        with open(os.path.join(vault_dir, file_name), 'wb') as file:
            file.write(encrypted_data)
        conn = sqlite3.connect('vault.db')
        c = conn.cursor()
        c.execute('INSERT INTO files (name, path) VALUES (?, ?)', (file_name, os.path.join(vault_dir, file_name)))
        conn.commit()
        conn.close()
        self.status.config(text=f'File {file_name} encrypted and saved!')

    def decrypt_file(self):
        conn = sqlite3.connect('vault.db')
        c = conn.cursor()
        c.execute('SELECT * FROM files')
        files = c.fetchall()
        conn.close()
        if not files:
            messagebox.showinfo('Ayoub Vault', 'No files found!')
            return
        file_list = tk.Toplevel(self.root)
        file_list.title('Decrypt File')
        file_list.configure(bg='#2D2D44')
        for file in files:
            btn = tk.Button(file_list, text=file[1], bg='#00FFC6', fg='#000', font=('Consolas', 12), command=lambda p=file[2]: self.decrypt_action(p))
            btn.pack(pady=5, fill='x')

    def decrypt_action(self, path):
        with open(path, 'rb') as file:
            encrypted_data = file.read()
        data = Fernet(self.key).decrypt(encrypted_data)
        save_path = filedialog.asksaveasfilename(defaultextension='', initialfile=os.path.basename(path).replace('.vault', ''))
        if save_path:
            with open(save_path, 'wb') as file:
                file.write(data)
            self.status.config(text=f'File decrypted and saved as {save_path}')

    def view_files(self):
        conn = sqlite3.connect('vault.db')
        c = conn.cursor()
        c.execute('SELECT name FROM files')
        files = c.fetchall()
        conn.close()
        if not files:
            messagebox.showinfo('Ayoub Vault', 'No files stored!')
            return
        file_window = tk.Toplevel(self.root)
        file_window.title('Stored Files')
        file_window.configure(bg='#1E1E2F')
        for f in files:
            tk.Label(file_window, text=f[0], font=('Consolas', 12), bg='#1E1E2F', fg='#FFFFFF').pack(pady=4)

if __name__ == '__main__':
    root = tk.Tk()
    app = AyoubVault(root)
    root.mainloop()
