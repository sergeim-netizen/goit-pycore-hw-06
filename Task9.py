# task4.py

from collections import UserDict

# --- Базовий клас для полів ---
class Field:
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)

# --- Клас для імені (обов'язкове поле) ---
class Name(Field):
    # Наразі не вимагає додаткової логіки, крім успадкованої
    pass

# --- Клас для телефону з валідацією ---
class Phone(Field):
    def __init__(self, value):
        # Валідація: 10 цифр
        if not (isinstance(value, str) and value.isdigit() and len(value) == 10):
            raise ValueError("Phone number must be a 10-digit string.")

        # Якщо валідація пройшла, викликаємо __init__ батьківського класу
        super().__init__(value)

# --- Клас для запису контакту ---
class Record:
    def __init__(self, name):
        self.name = Name(name)
        self.phones = []

    def add_phone(self, phone_number):
        """
        Додає новий об'єкт Phone до списку phones.
        Валідація відбувається в класі Phone.
        """
        phone = Phone(phone_number)
        self.phones.append(phone)

    def remove_phone(self, phone_number):
        """
        Видаляє об'єкт Phone зі списку phones.
        """
        # Шукаємо телефон для видалення
        phone_to_remove = None
        for phone in self.phones:
            if phone.value == phone_number:
                phone_to_remove = phone
                break

        # Якщо знайшли, видаляємо
        if phone_to_remove:
            self.phones.remove(phone_to_remove)
        else:
            raise ValueError(f"Phone number {phone_number} not found.")

    def edit_phone(self, old_number, new_number):
        """
        Знаходить телефон за старим номером та замінює його на новий.
        """
        # Шукаємо індекс телефону, який треба редагувати
        for i, phone in enumerate(self.phones):
            if phone.value == old_number:
                # Створюємо новий об'єкт Phone (валідація відбудеться тут)
                # і замінюємо старий
                self.phones[i] = Phone(new_number)
                return

        # Якщо старий номер не знайдено
        raise ValueError(f"Phone number {old_number} not found.")

    def find_phone(self, phone_number):
        """
        Знаходить та повертає об'єкт Phone за номером.
        """
        for phone in self.phones:
            if phone.value == phone_number:
                return phone

        # Якщо не знайдено, повертаємо None
        return None

    def __str__(self):
        return f"Contact name: {self.name.value}, phones: {'; '.join(p.value for p in self.phones)}"

# --- Клас адресної книги ---
class AddressBook(UserDict):
    def add_record(self, record: Record):
        """
        Додає запис до адресної книги.
        Ключем є ім'я (рядок), значенням - об'єкт Record.
        """
        self.data[record.name.value] = record

    def find(self, name: str) -> Record:
        """
        Знаходить та повертає запис (об'єкт Record) за ім'ям.
        """
        return self.data.get(name)

    def delete(self, name: str):
        """
        Видаляє запис з адресної книги за ім'ям.
        """
        if name in self.data:
            del self.data[name]

def input_error(func):
    """
    Декоратор для обробки помилок введення користувача.

    Обробляє KeyError, ValueError, IndexError, що виникають
    у функціях-обробниках команд.
    """
    def inner(*args, **kwargs):
        try:
            # Спробуємо виконати оригінальну функцію
            return func(*args, **kwargs)

        except ValueError:
            # Виникає, якщо 'add' або 'change' отримали не 2 аргументи
            return "Give me name and phone please."

        except KeyError:
            # Виникає, якщо 'phone' або 'change' не знайшли ім'я у контактах
            return "Contact not found."

        except IndexError:
            # Виникає, якщо 'phone' викликане без аргументів
            return "Enter user name."

    return inner

#
# ▼▼▼ ЦЕ КЛЮЧОВА ФУНКЦІЯ, ЯКА ВСЕ ВИПРАВЛЯЄ ▼▼▼
#
def parse_input(user_input):
    """
    Розбирає введений рядок на команду та аргументи.
    """
    # 'cmd, *args' означає:
    # 1. 'cmd' - це перше слово
    # 2. 'args' - це СПИСОК з УСІХ ІНШИХ слів (може бути порожнім)
    cmd, *args = user_input.split()
    cmd = cmd.strip().lower()

    # Завжди повертає 2 значення: рядок 'cmd' та список 'args'
    return cmd, args
#
# ▲▲▲ ЦЕ КЛЮЧОВА ФУНКЦІЯ, ЯКА ВСЕ ВИПРАВЛЯЄ ▲▲▲
#

@input_error
def add_contact(args, contacts):
    """
    Додає контакт.
    """
    # Ця стрічка викличе ValueError, якщо 'args' має не 2 елементи
    name, phone = args
    contacts[name] = phone
    return "Contact added."

@input_error
def change_contact(args, contacts):
    """
    Змінює контакт.
    """
    name, phone = args  # Може викликати ValueError
    if name not in contacts:
        raise KeyError  # Викликаємо помилку, яку зловить декоратор
    contacts[name] = phone
    return "Contact updated."

@input_error
def show_phone(args, contacts):
    """
    Показує телефон.
    """
    name = args[0]      # Може викликати IndexError
    return contacts[name] # Може викликати KeyError

def show_all(contacts):
    """
    Показує всі збережені контакти.
    """
    if not contacts:
        return "No contacts found."

    return "\n".join([f"{name}: {phone}" for name, phone in contacts.items()])

#
# ▼▼▼ ЦЯ ФУНКЦІЯ ТАКОЖ ВИПРАВЛЕНА ▼▼▼
#
def main():
    """
    Головний цикл бота.
    """
    contacts = {}
    print("Welcome to the assistant bot!")

    while True:
        user_input = input("Enter a command: ")

        # ЦЯ ПЕРЕВІРКА ВАЖЛИВА:
        # Запобігає збою, якщо користувач просто натиснув Enter
        if not user_input:
            continue

        # Цей рядок тепер ЗАВЖДИ буде працювати
        command, args = parse_input(user_input)

        if command in ["close", "exit"]:
            print("Good bye!")
            break

        elif command == "hello":
            print("How can I help you?")

        elif command == "add":
            print(add_contact(args, contacts))

        elif command == "change":
            print(change_contact(args, contacts))

        elif command == "phone":
            print(show_phone(args, contacts))

        elif command == "all":
            print(show_all(contacts))

        else:
            print("Invalid command.")

if __name__ == "__main__":
    main()
