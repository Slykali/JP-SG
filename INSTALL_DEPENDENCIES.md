# How to Install Dependencies

## Option 1: Using pip3 (Recommended)

Run this command in your terminal:

```bash
pip3 install PyQt6 Pillow supabase python-dotenv
```

If you get permission errors, use:

```bash
pip3 install --user PyQt6 Pillow supabase python-dotenv
```

## Option 2: Using requirements.txt

```bash
pip3 install -r requirements.txt
```

Or with user flag:

```bash
pip3 install --user -r requirements.txt
```

## Option 3: Using Virtual Environment (Best Practice)

```bash
# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate  # On macOS/Linux
# OR
venv\Scripts\activate  # On Windows

# Install dependencies
pip install -r requirements.txt
```

## Option 4: If pip is broken, reinstall it

```bash
python3 -m ensurepip --upgrade
```

Then try Option 1 again.

## After Installation

Run the app:

```bash
python3 desktop_app_ultimate.py
```
