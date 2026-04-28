# TSIS 1: PhoneBook — Extended Contact Management

## 1. Install requirements

```bash
pip3 install psycopg2-binary
```

## 2. Create database

```bash
createdb phonebook
```

Or inside psql:

```sql
CREATE DATABASE phonebook;
```

## 3. Edit config.py

Put your PostgreSQL password:

```python
"password": "your_password"
```

## 4. Run SQL files

```bash
psql -U postgres -d phonebook -f schema.sql
psql -U postgres -d phonebook -f procedures.sql
```

## 5. Start program

```bash
python3 phonebook.py
```

## GitHub commands

```bash
git init
git add .
git commit -m "Create extended phonebook schema"
git commit -m "Add phonebook console features and JSON CSV import export"
git branch -M main
git remote add origin YOUR_REPOSITORY_URL
git push -u origin main
```
