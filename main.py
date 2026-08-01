import tkinter
from tkinter import *
from tkinter import filedialog
from PIL import Image, ImageTk
from cryptography.fernet import Fernet
import hashlib
import base64
from tkinter import messagebox

# pencere
window = Tk()
window.title("Top Secret")
window.geometry("500x800")

# foto
pil_img = Image.open("topsecret.png")
pil_img = pil_img.resize((300, 200))
img = ImageTk.PhotoImage(pil_img)
image_label = Label(window, image=img)
image_label.image = img
image_label.pack(side="top")


def derive_key(password):
    hashed = hashlib.sha256(password.encode("utf-8")).digest()
    key = base64.urlsafe_b64encode(hashed)
    return key

def encrypt():
    password = master_key_entry.get()
    note = secret_note_entry.get(1.0, "end").strip()

    if not password:
        messagebox.showwarning("Uyarı", "Lütfen bir master key girin")
        return
    if not note:
        messagebox.showwarning("Uyarı", "Lütfen şifrelenecek bir metin girin")
        return

    salt = os.urandom(SALT_SIZE)
    key = derive_key(password, salt)
    master_key = Fernet(key)
    encrypted_note = master_key.encrypt(note.encode("utf-8"))

    # Şifre çözerken salt'a tekrar ihtiyaç var, bu yüzden salt'ı
    # şifreli metnin başına ekleyip birlikte saklıyoruz/gösteriyoruz.
    payload = base64.urlsafe_b64encode(salt).decode("utf-8") + ":" + encrypted_note.decode("utf-8")
    open_a_document(payload)


def decrypt_a_text():
    note_text = secret_note_entry.get(1.0, "end").strip()
    if note_text == "":
        messagebox.showwarning("Uyarı", "Lütfen şifreli metni kutuya yapıştırın")
        return

    password = master_key_entry.get()
    key = derive_key(password)
    master_key = Fernet(key)
    decrypted_note = master_key.decrypt(secret_note_entry.get(1.0 , "end").encode("utf-8"))
    secret_note_entry.delete(1.0, "end")
    secret_note_entry.insert(1.0, decrypted_note.decode("utf-8"))

def save_and_encrypt():
    encrypt()

def save_and_decrypt():
    decrypt_a_text()


#label

label1 = Label(window, text="Enter Your Title")
label1.pack(side="top")

title_entry = Entry(window, width=50)
title_entry.pack(side="top")

label2 = Label(window, text="Enter Your Secret")
label2.pack(side="top")

secret_note_entry = Text(window, width=50, height=20)
secret_note_entry.pack(side="top")

label3 = Label(text="Enter Master key")
label3.pack(side="top")

master_key_entry = Entry(window, width=50)
master_key_entry.pack(side="top")

save_and_encrypt = Button(text="Save and Encrypt", command=save_and_encrypt)
save_and_encrypt.config(padx=5, pady=5)
save_and_encrypt.pack()

decrypt = Button(text="Decrypt", command=save_and_decrypt)
decrypt.config(padx=5, pady=5)
decrypt.pack()

window.mainloop()