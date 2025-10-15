"""
Mini Kütüphane 2.0
- Kitap ekleme, ödünç alma, iade etme
- Arama ve gecikenleri listeleme
- Kaydet/Yükle (JSON)

Öğrenci Görevleri:
1) BUGFIX bölümlerindeki hataları düzeltin.
2) TODO bölümlerini talimatlara göre doldurun.
3) tests.py dosyasını çalıştırarak doğrulayın.
"""

from datetime import datetime, timedelta
import json
from typing import List, Dict, Optional


def _today_str() -> str:
    return datetime.now().strftime("%Y-%m-%d")


def _in_days_str(days: int) -> str:
    return (datetime.now() + timedelta(days=days)).strftime("%Y-%m-%d")


BOOKS: List[Dict] = [
    {"id": 1, "title": "Dune", "author": "Frank Herbert", "available": True,  "borrower": None, "due_date": None},
    {"id": 2, "title": "Kürk Mantolu Madonna", "author": "Sabahattin Ali", "available": True,  "borrower": None, "due_date": None},
    {"id": 3, "title": "1984", "author": "George Orwell", "available": False, "borrower": "ayse", "due_date": _in_days_str(-2)},  # gecikmiş örnek
]


# -------------------------------------------------
# GÖREV 1 — BUGFIX: kitap ID üretimindeki hata
# -------------------------------------------------
def _next_book_id(books: List[Dict]) -> int:
    """Bir sonraki kullanılabilir kitap ID'sini döndürür.

    Kitaplar listesi boşsa 1 döndürülür. Aksi halde max(id) + 1 döndürülür.
    Bu, liste sırası değişse bile ID'lerin benzersiz kalmasını sağlar.
    """
    
    return max((b["id"] for b in books), default=0) + 1



# -------------------------------------------------
# GÖREV 2 — Fonksiyon: kitap ekle
# -------------------------------------------------
def add_book(books: List[Dict], title: str, author: str) -> Dict:
    """
    Yeni bir kitap ekler ve eklenen kitabı döner.
    - title/author boş bırakılamaz (boşsa ValueError)
    - available True, borrower/due_date None
    """

    title, author = (title or '').strip(), (author or '').strip()
    if not title or not author:
        raise ValueError("Kitap adı ve yazar boş bırakılamaz.")

    new_book = {
        "id" : _next_book_id(books),
        "title" : title,
        "author" : author,
        "available": True,
        "borrower": None,
        "due_date": None,
    }
    
    books.append(new_book)
    return new_book



# -------------------------------------------------
# GÖREV 3 — BUGFIX: arama hataları
# -------------------------------------------------
def search_books(books: List[Dict], query: str) -> List[Dict]:
    """
    Başlık ya da yazarda 'query' geçenleri (case-insensitive) döndürür.
    Boş query -> boş liste.
    """
    q = (query or "").strip().lower()
    if not q:
        return []

    return [
        b for b in books 
        if (q in (b.get("title") or "").lower() or q in (b.get("author") or "").lower())
    ]


# -------------------------------------------------
# GÖREV 4 — Fonksiyon: ödünç alma
# -------------------------------------------------
def borrow_book(books: List[Dict], book_id: int, username: str, days: int = 14) -> bool:
    """
    book_id'li kitabı 'username' adına 'days' günlüğüne ayırır.
    Dönüş: True (başarılı) / False (kitap zaten müsait değil ya da yok)
    """
    if not (username and username.strip()):
        return False

    for book in books:
        if book["id"] == book_id:
            if book["available"] == True:
                book["available"] = False
                book["borrower"] = username.strip()
                book["due_date"] = _in_days_str(days)
                return True
            return False
    return False



# -------------------------------------------------
# GÖREV 5 — Fonksiyon: iade etme
# -------------------------------------------------
def return_book(books: List[Dict], book_id: int) -> bool:
    """
    Kitabı iade eder; bulunursa alanları sıfırlar.
    True/False döner.
    """
    for book in books:
        if book["id"] == book_id:
            if book["available"] == False:
                book["available"] = True
                book["borrower"] = None
                book["due_date"] = None
                return True
            return False
    return False 
        


# -------------------------------------------------
# GÖREV 6 — Gecikenleri listele
# -------------------------------------------------
def list_overdue(books: List[Dict], today: Optional[str] = None) -> List[Dict]:
    """
    'today' (YYYY-MM-DD) tarihine göre geciken kitapları döndür.
    Notlar:
      - available True olanlar gecikmiş sayılmaz
      - due_date None olanlar da değil
    """

    today = today or _today_str()

    return [ book for book in books
        if not book.get("available") 
           and book.get("due_date") 
           and book["due_date"] < today]     



# -------------------------------------------------
# GÖREV 7 — Kaydet/Yükle (JSON)
# -------------------------------------------------
def save_to_file(books: List[Dict], path: str) -> None:
    """
    books listesini path'e JSON olarak kaydeder (UTF-8).
    """
    with open(path, "w", encoding="utf-8") as f:
        json.dump(books, f, ensure_ascii=False, indent=2)


def load_from_file(path: str) -> List[Dict]:
    """
    path'teki JSON içeriğini okuyup kitap listesi döndürür.
    Dosya yoksa boş liste döndür.
    """
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return []
    except json.JSONDecodeError:
        return []
    
    

# -------------------------------------------------
# Yardımcı CLI (isteğe bağlı)
# -------------------------------------------------
def _demo():
    global BOOKS
    while True:
        print("KÜTÜPHANE YÖNETİMİ")
        print("1. Kitapları listele")
        print("2. Kitap ekle")
        print("3. Kitap ara")
        print("4. Kitap ödünç al")
        print("5. Kitap iade et")
        print("6. Gecikenleri göster")
        print("7. Dosyaya kaydet")
        print("8. Dosyadan yükle")
        print("9. Çıkış")

        secim = input("Seçiminiz: ").strip()
        if secim == "1":
            for b in BOOKS:
                durum = "Müsait" if b["available"] else f"Ödünçt ({b['borrower']})"
                print(f"ID:{b['id']} | {b['title']} - {b['author']} | {durum}")
        elif secim == "2":
            title = input("Kitap adı: ")
            author = input("Yazar: ")
            add_book(BOOKS, title, author)
        elif secim == "3":
            q = input("Arama terimi: ")
            results = search_books(BOOKS, q)
            for b in results:
                print(f" - {b['title']} ({b['author']})")
        elif secim == "4":
            try:
                book_id = int(input("Kitap ID: "))
                username = input("Kullanıcı adı: ")
                borrow_book(BOOKS, book_id, username)
            except ValueError:
                print("Geçerli bir ID girin.")
        elif secim == "5":
            try:
                book_id = int(input("Kitap ID: "))
                return_book(BOOKS, book_id)
            except ValueError:
                print("Geçerli bir ID girin.")
        elif secim == "6":
            list_overdue(BOOKS)
        elif secim == "7":
            save_to_file(BOOKS, "books_data.json")
        elif secim == "8":
            BOOKS = load_from_file("books_data.json")
        elif secim == "9":
            print("Görüşmek üzere!")
            break
        else:
            print("Geçersiz seçim, 1-9 arası bir değer girin.")


if __name__ == "__main__":
    _demo()