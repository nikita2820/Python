import os

CATALOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "file.txt")


def load_books():
    books = []
    used_ids = set()
    with open(CATALOG, "r", encoding="utf-8-sig") as file:
        for line_no, line in enumerate(file, 1):
            if not line.strip():
                continue
            try:
                book_id, title, author, year, total, issued = (
                    part.strip() for part in line.rstrip("\r\n").split(";")
                )
                book_id, year, total, issued = map(int, (book_id, year, total, issued))
                if (book_id <= 0 or book_id in used_ids or not title or not author
                        or not 1 <= year <= 9999 or not 0 <= issued <= total):
                    raise ValueError
            except ValueError:
                raise ValueError(f"Неверная запись в строке {line_no} файла file.txt.") from None
            used_ids.add(book_id)
            books.append({"id": book_id, "title": title, "author": author,
                          "year": year, "total": total, "issued": issued})
    return books


def save_books(books):
    temp_file = CATALOG + ".tmp.txt"
    with open(temp_file, "w", encoding="utf-8") as file:
        for book in books:
            fields = ("id", "title", "author", "year", "total", "issued")
            file.write(";".join(str(book[field]) for field in fields) + "\n")
    os.replace(temp_file, CATALOG)


def show_books(books):
    if not books:
        print("Книги не найдены.")
    for book in books:
        free = book["total"] - book["issued"]
        print(f"[{book['id']}] {book['title']} / {book['author']} ({book['year']})")
        print(f"    Всего: {book['total']}, выдано: {book['issued']}, свободно: {free}")


def read_text(prompt, current=None):
    while True:
        value = input(prompt).strip()
        if not value and current is not None:
            return current
        if value and ";" not in value:
            return value
        print("Введи непустой текст без точки с запятой.")


def read_number(prompt, minimum, maximum=None, current=None):
    while True:
        value = input(prompt).strip()
        if not value and current is not None:
            return current
        try:
            number = int(value)
            if number >= minimum and (maximum is None or number <= maximum):
                return number
        except ValueError:
            pass
        if maximum is None:
            print(f"Введи целое число не меньше {minimum}.")
        else:
            print(f"Введи целое число от {minimum} до {maximum}.")


def choose_book(books):
    book_id = read_number("ID книги: ", 1)
    for book in books:
        if book["id"] == book_id:
            return book
    print("Книга с таким ID не найдена.")
    return None


def add_book(books):
    book_id = max((book["id"] for book in books), default=0) + 1
    title = read_text("Название: ")
    author = read_text("Автор: ")
    year = read_number("Год: ", 1, 9999)
    total = read_number("Всего экземпляров: ", 0)
    issued = read_number("Уже выдано (Enter = 0): ", 0, total, current=0)
    books.append({"id": book_id, "title": title, "author": author,
                  "year": year, "total": total, "issued": issued})
    return f"Книга добавлена. ID: {book_id}."


def find_books(books):
    query = input("Часть названия или автора: ").strip().casefold()
    if not query:
        print("Введи хотя бы один символ.")
        return
    matches = [book for book in books
               if query in book["title"].casefold() or query in book["author"].casefold()]
    show_books(matches)


def edit_book(book):
    print("Нажми Enter, чтобы оставить текущее значение.")
    title = read_text(f"Название [{book['title']}]: ", book["title"])
    author = read_text(f"Автор [{book['author']}]: ", book["author"])
    year = read_number(f"Год [{book['year']}]: ", 1, 9999, current=book["year"])
    issued = read_number(f"Выдано [{book['issued']}]: ", 0, current=book["issued"])
    old_total = book["total"] if book["total"] >= issued else None
    total = read_number(f"Всего [{book['total']}], не меньше {issued}: ",
                        issued, current=old_total)
    book.update(title=title, author=author, year=year, total=total, issued=issued)
    return "Книга изменена."


def issue_copies(book):
    free = book["total"] - book["issued"]
    if free == 0:
        print("Свободных экземпляров нет.")
        return None
    count = read_number(f"Сколько выдать (доступно {free}): ", 1, free)
    book["issued"] += count
    return f"Выдано экземпляров: {count}."


def return_copies(book):
    issued = book["issued"]
    if issued == 0:
        print("У этой книги нет выданных экземпляров.")
        return None
    count = read_number(f"Сколько вернуть (выдано {issued}): ", 1, issued)
    book["issued"] -= count
    return f"Принято экземпляров: {count}."


def show_statistics(books):
    total = sum(book["total"] for book in books)
    issued = sum(book["issued"] for book in books)
    print(f"Наименований: {len(books)}")
    print(f"Всего экземпляров: {total}")
    print(f"Выдано: {issued}")
    print(f"Свободно: {total - issued}")


def main():
    try:
        books = load_books()
    except (OSError, ValueError) as exc:
        print(f"Не удалось прочитать каталог: {exc}")
        return

    menu = (
        "\n1. Показать все книги\n2. Добавить книгу\n"
        "3. Найти по названию или автору\n4. Изменить книгу\n"
        "5. Удалить книгу\n6. Выдать экземпляры\n"
        "7. Принять возврат\n8. Статистика\n9. Выход"
    )

    while True:
        print(menu)
        command = input("Выбери пункт: ").strip()
        message = None

        if command == "1":
            show_books(books)
        elif command == "2":
            message = add_book(books)
        elif command == "3":
            find_books(books)
        elif command == "8":
            show_statistics(books)
        elif command == "9":
            save_books(books)
            print("Каталог сохранён.")
            break
        elif command in ("4", "5", "6", "7"):
            book = choose_book(books)
            if book is None:
                continue
            if command == "4":
                message = edit_book(book)
            elif command == "5":
                if input(f"Удалить «{book['title']}»? (да/нет): ").strip().casefold() == "да":
                    books.remove(book)
                    message = "Книга удалена."
                else:
                    print("Удаление отменено.")
            elif command == "6":
                message = issue_copies(book)
            else:
                message = return_copies(book)
        else:
            print("Выбери пункт от 1 до 9.")

        if message is not None:
            save_books(books)
            print(message)


if __name__ == "__main__":
    try:
        main()
    except OSError as exc:
        print(f"Не удалось сохранить каталог: {exc}")
