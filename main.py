import os
import base64
import tkinter
from tkinter import *
from tkinter import filedialog
from tkinter import messagebox
from PIL import Image, ImageTk
from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

# Betiğin bulunduğu klasörü baz al, farklı dizinden çalıştırılsa bile
# topsecret.png dosyası her zaman doğru yerden bulunsun.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGE_PATH = os.path.join(BASE_DIR, "topsecret.png")

PBKDF2_ITERATIONS = 200_000
SALT_SIZE = 16

# pencere
window = Tk()
window.title("Top Secret")
window.geometry("500x800")

# foto
pil_img = Image.open(IMAGE_PATH)
pil_img = pil_img.resize((300, 200))
img = ImageTk.PhotoImage(pil_img)
image_label = Label(window, image=img)
image_label.image = img
image_label.pack(side="top")


def derive_key(password, salt):
    """Şifreden PBKDF2 (salt + çok sayıda iterasyon) ile bir Fernet anahtarı türetir."""
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=PBKDF2_ITERATIONS,
    )
    key = base64.urlsafe_b64encode(kdf.derive(password.encode("utf-8")))
    return key


def open_a_document(payload_text):
    filename = filedialog.asksaveasfilename(defaultextension=".txt")
    if not filename:
        # Kullanıcı kaydetme penceresini iptal etti, hiçbir şey yapma.
        return
    try:
        with open(filename, "w", encoding="utf-8") as f:
            f.write(title_entry.get() + "\n")
            f.write(payload_text)
    except OSError as e:
        messagebox.showerror("Hata", f"Dosya kaydedilemedi:\n{e}")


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
    if not password:
        messagebox.showwarning("Uyarı", "Lütfen master key girin")
        return

    if ":" not in note_text:
        messagebox.showerror("Hata", "Şifreli metin formatı geçersiz")
        return

    salt_b64, token = note_text.split(":", 1)
    try:
        salt = base64.urlsafe_b64decode(salt_b64.encode("utf-8"))
        key = derive_key(password, salt)
        master_key = Fernet(key)
        decrypted_note = master_key.decrypt(token.encode("utf-8"))
    except (InvalidToken, ValueError, Exception):
        messagebox.showerror("Hata", "Yanlış master key veya bozuk/geçersiz metin")
        return

    secret_note_entry.delete(1.0, "end")
    secret_note_entry.insert(1.0, decrypted_note.decode("utf-8"))


def save_and_encrypt_action():
    encrypt()


def save_and_decrypt_action():
    decrypt_a_text()


# label
label1 = Label(window, text="Enter Your Title")
label1.pack(side="top")

title_entry = Entry(window, width=50)
title_entry.pack(side="top")

label2 = Label(window, text="Enter Your Secret")
label2.pack(side="top")

secret_note_entry = Text(window, width=50, height=20)
secret_note_entry.pack(side="top")

label3 = Label(window, text="Enter Master key")
label3.pack(side="top")

master_key_entry = Entry(window, width=50, show="*")
master_key_entry.pack(side="top")

encrypt_button = Button(window, text="Save and Encrypt", command=save_and_encrypt_action)
encrypt_button.config(padx=5, pady=5)
encrypt_button.pack()

decrypt_button = Button(window, text="Decrypt", command=save_and_decrypt_action)
decrypt_button.config(padx=5, pady=5)
decrypt_button.pack()

window.mainloop()