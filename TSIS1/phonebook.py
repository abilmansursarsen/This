import csv
import json
from datetime import datetime
from typing import Optional

import psycopg2
from psycopg2.extras import RealDictCursor

from connect import get_connection


VALID_PHONE_TYPES = {"home", "work", "mobile"}
VALID_SORT_COLUMNS = {
    "name": "c.name",
    "birthday": "c.birthday",
    "date": "c.date_added",
    "date_added": "c.date_added",
}


def input_optional(prompt: str) -> Optional[str]:
    value = input(prompt).strip()
    return value if value else None


def normalize_date(value: Optional[str]) -> Optional[str]:
    if not value:
        return None
    try:
        datetime.strptime(value, "%Y-%m-%d")
        return value
    except ValueError:
        print("Date format must be YYYY-MM-DD. Saved as empty.")
        return None


def get_or_create_group(cur, group_name: Optional[str]) -> Optional[int]:
    if not group_name:
        group_name = "Other"
    cur.execute("INSERT INTO groups(name) VALUES (%s) ON CONFLICT (name) DO NOTHING", (group_name,))
    cur.execute("SELECT id FROM groups WHERE LOWER(name)=LOWER(%s)", (group_name,))
    row = cur.fetchone()
    return row[0] if row else None


def add_contact(name: str, email: Optional[str], birthday: Optional[str], group_name: Optional[str], phones=None, overwrite=False):
    phones = phones or []
    with get_connection() as conn:
        with conn.cursor() as cur:
            group_id = get_or_create_group(cur, group_name)
            if overwrite:
                cur.execute("""
                    INSERT INTO contacts(name, email, birthday, group_id)
                    VALUES (%s, %s, %s, %s)
                    ON CONFLICT (name) DO UPDATE
                    SET email = EXCLUDED.email,
                        birthday = EXCLUDED.birthday,
                        group_id = EXCLUDED.group_id
                    RETURNING id
                """, (name, email, birthday, group_id))
                contact_id = cur.fetchone()[0]
                cur.execute("DELETE FROM phones WHERE contact_id=%s", (contact_id,))
            else:
                cur.execute("""
                    INSERT INTO contacts(name, email, birthday, group_id)
                    VALUES (%s, %s, %s, %s)
                    ON CONFLICT (name) DO NOTHING
                    RETURNING id
                """, (name, email, birthday, group_id))
                result = cur.fetchone()
                if result is None:
                    print(f"Duplicate skipped: {name}")
                    return
                contact_id = result[0]

            for item in phones:
                phone = item.get("phone")
                phone_type = item.get("type", "mobile")
                if phone and phone_type in VALID_PHONE_TYPES:
                    cur.execute("""
                        INSERT INTO phones(contact_id, phone, type)
                        VALUES (%s, %s, %s)
                        ON CONFLICT (contact_id, phone) DO UPDATE SET type=EXCLUDED.type
                    """, (contact_id, phone, phone_type))
        conn.commit()
    print(f"Saved: {name}")


def add_contact_console():
    name = input("Name: ").strip()
    if not name:
        print("Name is required.")
        return
    email = input_optional("Email: ")
    birthday = normalize_date(input_optional("Birthday YYYY-MM-DD: "))
    group_name = input_optional("Group Family/Work/Friend/Other: ") or "Other"
    phones = []
    while True:
        phone = input_optional("Phone number (empty to stop): ")
        if not phone:
            break
        phone_type = input("Type home/work/mobile: ").strip().lower()
        if phone_type not in VALID_PHONE_TYPES:
            phone_type = "mobile"
        phones.append({"phone": phone, "type": phone_type})
    add_contact(name, email, birthday, group_name, phones)


def print_contacts(rows):
    if not rows:
        print("No contacts found.")
        return
    print("-" * 110)
    for r in rows:
        print(f"ID: {r['contact_id']} | Name: {r['name']} | Email: {r['email'] or '-'} | Birthday: {r['birthday'] or '-'}")
        print(f"Group: {r['group_name'] or '-'} | Phones: {r['phones'] or '-'} | Added: {r['date_added']}")
        print("-" * 110)


def list_all(sort_by="name"):
    sort_column = VALID_SORT_COLUMNS.get(sort_by, "c.name")
    query = f"""
        SELECT c.id AS contact_id, c.name, c.email, c.birthday, g.name AS group_name,
               COALESCE(STRING_AGG(p.phone || ' (' || p.type || ')', ', ' ORDER BY p.id), '') AS phones,
               c.date_added
        FROM contacts c
        LEFT JOIN groups g ON c.group_id = g.id
        LEFT JOIN phones p ON p.contact_id = c.id
        GROUP BY c.id, c.name, c.email, c.birthday, g.name, c.date_added
        ORDER BY {sort_column} NULLS LAST
    """
    with get_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(query)
            print_contacts(cur.fetchall())


def filter_by_group():
    group_name = input("Group name: ").strip()
    with get_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("""
                SELECT c.id AS contact_id, c.name, c.email, c.birthday, g.name AS group_name,
                       COALESCE(STRING_AGG(p.phone || ' (' || p.type || ')', ', ' ORDER BY p.id), '') AS phones,
                       c.date_added
                FROM contacts c
                LEFT JOIN groups g ON c.group_id = g.id
                LEFT JOIN phones p ON p.contact_id = c.id
                WHERE g.name ILIKE %s
                GROUP BY c.id, c.name, c.email, c.birthday, g.name, c.date_added
                ORDER BY c.name
            """, (group_name,))
            print_contacts(cur.fetchall())


def search_by_email():
    query = input("Email search text: ").strip()
    with get_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("""
                SELECT c.id AS contact_id, c.name, c.email, c.birthday, g.name AS group_name,
                       COALESCE(STRING_AGG(p.phone || ' (' || p.type || ')', ', ' ORDER BY p.id), '') AS phones,
                       c.date_added
                FROM contacts c
                LEFT JOIN groups g ON c.group_id = g.id
                LEFT JOIN phones p ON p.contact_id = c.id
                WHERE c.email ILIKE %s
                GROUP BY c.id, c.name, c.email, c.birthday, g.name, c.date_added
                ORDER BY c.name
            """, (f"%{query}%",))
            print_contacts(cur.fetchall())


def extended_search():
    query = input("Search name/email/phone: ").strip()
    with get_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SELECT * FROM search_contacts(%s)", (query,))
            print_contacts(cur.fetchall())


def paginated_navigation():
    limit_text = input("Page size (default 5): ").strip()
    limit = int(limit_text) if limit_text.isdigit() else 5
    page = 0
    while True:
        offset = page * limit
        with get_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("SELECT * FROM get_contacts_page(%s, %s)", (limit, offset))
                rows = cur.fetchall()
        print(f"\nPage {page + 1}")
        print_contacts(rows)
        command = input("next / prev / quit: ").strip().lower()
        if command == "next":
            page += 1
        elif command == "prev":
            page = max(0, page - 1)
        elif command == "quit":
            break
        else:
            print("Unknown command.")


def add_phone_console():
    name = input("Contact name: ").strip()
    phone = input("New phone: ").strip()
    phone_type = input("Type home/work/mobile: ").strip().lower()
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("CALL add_phone(%s, %s, %s)", (name, phone, phone_type))
        conn.commit()
    print("Phone added.")


def move_to_group_console():
    name = input("Contact name: ").strip()
    group = input("New group: ").strip()
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("CALL move_to_group(%s, %s)", (name, group))
        conn.commit()
    print("Contact moved.")


def export_json(filename="contacts.json"):
    with get_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("""
                SELECT c.id, c.name, c.email, c.birthday, g.name AS group_name, c.date_added
                FROM contacts c
                LEFT JOIN groups g ON c.group_id = g.id
                ORDER BY c.name
            """)
            contacts = cur.fetchall()
            for c in contacts:
                cur.execute("SELECT phone, type FROM phones WHERE contact_id=%s ORDER BY id", (c["id"],))
                c["phones"] = cur.fetchall()
                c["birthday"] = str(c["birthday"]) if c["birthday"] else None
                c["date_added"] = str(c["date_added"]) if c["date_added"] else None
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(contacts, f, ensure_ascii=False, indent=4)
    print(f"Exported to {filename}")


def import_json(filename="contacts.json"):
    try:
        with open(filename, "r", encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        print("JSON file not found.")
        return

    for item in data:
        name = item.get("name")
        if not name:
            continue
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT id FROM contacts WHERE LOWER(name)=LOWER(%s)", (name,))
                duplicate = cur.fetchone()
        overwrite = False
        if duplicate:
            answer = input(f"Duplicate '{name}'. skip or overwrite? ").strip().lower()
            if answer != "overwrite":
                print(f"Skipped: {name}")
                continue
            overwrite = True
        add_contact(
            name=name,
            email=item.get("email"),
            birthday=normalize_date(item.get("birthday")),
            group_name=item.get("group_name") or item.get("group") or "Other",
            phones=item.get("phones", []),
            overwrite=overwrite,
        )


def import_csv(filename="contacts.csv"):
    try:
        with open(filename, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            grouped = {}
            for row in reader:
                name = row.get("name", "").strip()
                if not name:
                    continue
                if name not in grouped:
                    grouped[name] = {
                        "name": name,
                        "email": row.get("email") or None,
                        "birthday": normalize_date(row.get("birthday")),
                        "group": row.get("group") or "Other",
                        "phones": [],
                    }
                phone = row.get("phone")
                phone_type = (row.get("type") or "mobile").lower()
                if phone and phone_type in VALID_PHONE_TYPES:
                    grouped[name]["phones"].append({"phone": phone, "type": phone_type})
        for item in grouped.values():
            add_contact(item["name"], item["email"], item["birthday"], item["group"], item["phones"])
    except FileNotFoundError:
        print("CSV file not found.")


def menu():
    while True:
        print("""
========== PHONEBOOK TSIS1 ==========
1. Add contact
2. List all contacts sorted
3. Filter by group
4. Search by email
5. Extended search: name/email/phone
6. Paginated navigation
7. Add phone using procedure
8. Move contact to group using procedure
9. Export to JSON
10. Import from JSON
11. Import from CSV
0. Exit
""")
        choice = input("Choose: ").strip()
        try:
            if choice == "1":
                add_contact_console()
            elif choice == "2":
                sort_by = input("Sort by name/birthday/date_added: ").strip().lower()
                list_all(sort_by)
            elif choice == "3":
                filter_by_group()
            elif choice == "4":
                search_by_email()
            elif choice == "5":
                extended_search()
            elif choice == "6":
                paginated_navigation()
            elif choice == "7":
                add_phone_console()
            elif choice == "8":
                move_to_group_console()
            elif choice == "9":
                filename = input("JSON filename (default contacts.json): ").strip() or "contacts.json"
                export_json(filename)
            elif choice == "10":
                filename = input("JSON filename (default contacts.json): ").strip() or "contacts.json"
                import_json(filename)
            elif choice == "11":
                filename = input("CSV filename (default contacts.csv): ").strip() or "contacts.csv"
                import_csv(filename)
            elif choice == "0":
                break
            else:
                print("Wrong option.")
        except psycopg2.Error as e:
            print("Database error:", e)
        except Exception as e:
            print("Error:", e)


if __name__ == "__main__":
    menu()
