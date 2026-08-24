# StorePOS

An offline point-of-sale, inventory and profit-tracking till for shops, supermarkets
and filling stations. Runs entirely on one computer with no internet connection.

Built for: small/medium retail (provision stores, supermarkets, pharmacies, filling
stations). One till per computer in this version — see **Roadmap** for multi-till notes.

---

## 1. What it does

- **Front end (the till)** — sign in with a name + password, see product photos,
  names and prices. Tap to sell, print a receipt. This is the whole world for
  Staff.
- **Back office** — add products, see cost price and profit, daily profit
  history, store settings, and **see each staff member's sales** — locked
  behind one Admin password, yours only.
- **Products** — photo, cost price, selling price, opening stock. Profit per unit
  is calculated automatically (selling price − cost price).
- **Stock tracking** — for every product you always see: quantity added, quantity
  sold, quantity remaining, ₦ value sold, ₦ value remaining, and total profit so far.
- **Receipts** — printable, formatted for an 80mm thermal roll (also fine on A4),
  shows your store name/address/logo and who served the customer. Deliberately
  does **not** show your profit margin to Staff — that stays in the back office.
- **Daily profit report** — a running ledger, one row per day, that grows forever
  as you sell.
- **Works on phones/tablets/laptops** — the screens resize down to a phone screen
  too, in case you ever open it on a tablet at the till.

---

## 2. The stack (and why)

| Piece | Choice | Why |
|---|---|---|
| Backend | **Django 6** + **SQLite** | SQLite is a single file on disk — no database server to install. Matches your existing Django experience. |
| Desktop window | **pywebview** | Opens the app in its own native window (no browser bar). Uses the OS's built-in web engine — no Chromium to bundle. |
| Local web server | **waitress** | A small, steady, pure-Python production server. Safer than Django's `runserver` for this. |
| Styling | **Tailwind CSS**, compiled to a plain `.css` file | No CDN, no internet needed at runtime. |
| Packaging | **PyInstaller** | Bundles Python + Django + everything into one program you can hand to a shop. |
| Images | **Pillow** | Handles product photo uploads/thumbnails. |

Everything is plain Python + Django templates + Tailwind — no separate frontend
framework, no Node.js needed to *run* the app (only to tweak the CSS).

---

## 3. Is it "installed on the hard drive"?

Yes — once packaged (§8), the program is one file that lives on the
computer's hard disk/SSD, same as installing VLC or LibreOffice. Its database
(`db.sqlite3`) and uploaded product photos (`media/`) live in a folder right next
to that program file. No internet connection is used at any point while running.
To move the till to a new computer, copy that program file + its `db.sqlite3` +
`media` folder over — that's the entire backup/migration story.

**No address bar, no browser, nothing "web-like" for the client.** This only
shows up while *you and I* are testing with `python manage.py runserver` in an
ordinary browser tab (that's just for development). The actual program a shop
runs — `run_desktop.py`, or the packaged `.exe`/Linux program from §8 — opens
in its own plain window via pywebview, which has no address bar, no tabs, no
browser menu at all. It looks exactly like a normal installed program, full stop.

---

## 4. Running it for development (on your own laptop)

You need **Python 3.11+** (you likely already have this on Ubuntu) and, only if
you want to tweak colors/styling, **Node.js** (which you already have, from Capacitor).

```bash
# 1. Go into the project folder
cd storepos

# 2. Create a virtual environment and activate it
python3 -m venv venv
source venv/bin/activate

# 3. Install Python dependencies
pip install -r requirements.txt

# 4. Apply database migrations (creates db.sqlite3)
python manage.py migrate

# 5. Run it
python manage.py runserver
```

Open **http://127.0.0.1:8000** in a browser. The very first time ever, you'll
land on a "Welcome to StorePOS" screen to create your one Admin login — no
terminal command needed. After that, the app opens straight to the till.

To run it in its actual desktop window (instead of a browser tab):

```bash
python run_desktop.py
```

> **First time only**, pywebview needs a system webview component. On Ubuntu:
> ```bash
> sudo apt install python3-gi python3-gi-cairo gir1.2-gtk-3.0 gir1.2-webkit2-4.1
> ```
> (On Ubuntu 22.04 or older, use `gir1.2-webkit2-4.0` instead of `4.1`.)
> This is a one-time setup per computer — already installed, you'll never think
> about it again. Windows doesn't need this step (see §8).

---

## 5. The front end and the back office

This is the core idea of the whole app:

- **The front end (the till)** — one sign-in screen (name + password), full-screen,
  no sidebar, just product photos/names/prices and a cart. Staff sign in here
  to sell and print receipts, and can look up old receipts too. They will
  **never** see a product's cost price or any profit figure, anywhere — even
  on a receipt lookup.
- **The back office** — everything else: adding/editing products, cost prices,
  daily profit history, **each staff member's sales totals**, store settings.
  Only an Admin account can reach this — Staff accounts are turned away even
  if they type the URL directly.

| | Front end (till + receipts) | Back office (products, cost, profit, reports, settings, staff) |
|---|---|---|
| **Staff** | ✅ | ❌ — never, not even by typing the URL directly |
| **You (Admin)** | ✅ | ✅ |

There's only **one** sign-in screen — the same one for everyone. What you see
afterwards depends on the account: Staff land straight on the till; the Admin
lands in the back office (with a "🏠 Back office" button on the till too, in
case you want to sell something yourself).

Every sale is tied to whoever was actually signed in — so the back office can
show exactly what each staff member sold, any day.

---

## 6. Everyday use, once it's running

1. **Sign in as Admin** and **add products** — Products & Stock → Add product.
   Photo, cost price, selling price, opening stock quantity.
2. **Create a login for each staff member** — Staff → + Add staff login (just
   a name + password — they don't get back-office access).
3. **Staff sign in and sell** — open the till, sign in, tap products to build
   a sale (tap again to add more) → enter amount paid (optional — defaults to
   the exact total) → "Complete sale & print receipt."
4. **Print the receipt** — click "Print receipt." This opens the computer's
   normal print dialog — pick your thermal printer or A4 printer, same as
   printing from any program.
5. **Restock** (Admin only) — open a product → "+ Restock" → enter the new
   quantity that just arrived. History of every restock is kept.
6. **Check profit, and who sold what** — Dashboard shows today's totals live,
   including a breakdown by staff member. Daily Profit Report shows the full
   day-by-day history, forever. Staff shows each person's all-time totals.

---

## 7. Customizing it for your store

- **Store name, address, phone, logo, receipt footer message** — Store Settings
  in the back office. Shows on every receipt immediately.
- **Add/manage staff logins** — Staff, in the back office (Admin only).
- **Colors/branding** — edit `tailwind.config.js` (the `ledger`/`naira`/`paper`/`ink`
  colors) or `static/css/input.css`, then rebuild:
  ```bash
  npm install
  npm run build:css
  ```

---

## 8. Packaging into an installable program

PyInstaller builds a program for whichever operating system you run it **on** —
you can't build a Windows `.exe` from Ubuntu, or vice versa. Build each on its
own machine (or a Windows VM).

### On Ubuntu (build the Linux version)

The whole thing is one command:
```bash
./build.sh
```
That just runs the two steps below for you — use them directly if you'd rather:
```bash
source venv/bin/activate
pip install -r requirements-build.txt
pyinstaller storepos.spec
```

The result is `dist/StorePOS` — a single file. Copy it anywhere (a USB stick, a
new computer's Desktop) and double-click/run it. The first launch on a machine
creates a fresh `db.sqlite3` and `media/` folder right beside it automatically.

### On Windows (build the .exe)

Same idea, from a Windows machine with Python 3.11+ installed:

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
pip install -r requirements-build.txt
pyinstaller storepos.spec
```

Result: `dist\StorePOS.exe`. Windows 10/11 already ships the WebView2 runtime
pywebview needs, so there's nothing extra to install on most PCs. If a very old
Windows install complains, it just needs the small, free
["WebView2 Runtime"](https://developer.microsoft.com/microsoft-edge/webview2/)
from Microsoft (one-time, offline installer available).

### Installing onto a shop's computer

1. Copy just the one program file (`StorePOS` or `StorePOS.exe`) onto the shop's
   computer — Desktop is fine.
2. Double-click it. First launch shows the "Welcome" screen to create that shop's
   own Admin login.
3. That's the whole install. No Python, no terminal, nothing else needed on that
   computer.

### Backing up a shop's data

Copy these two things (sitting right next to the program file) somewhere safe —
a USB stick, cloud folder, anywhere:
- `db.sqlite3` (every product, sale and receipt)
- `media/` folder (product photos, store logo)

### Updating a client who's already using it

This is the bit that matters for selling it long-term: when you fix something
or add a feature later, you rebuild (`./build.sh`) and get a new `StorePOS`
file — but the client's `db.sqlite3` and `media/` sit in their own folder,
**separate** from that program file. So updating them is just:

1. Send them the new `StorePOS` file (USB stick, WhatsApp, whatever).
2. They replace the old program file with the new one, **in the same folder**
   — don't touch `db.sqlite3` or `media/`.
3. Done. All their products, sales and history are exactly as they left them,
   now running the updated version.

The only time this *isn't* a straight swap: if I make a change that alters the
database structure (like the staff-login change earlier in this build) — then
the new version's first launch automatically runs any needed migrations on
their existing `db.sqlite3`, same as it does in development. Still no data
loss, just worth testing on a copy of their data first if the change is a big one.

---

## 9. Project structure

```
storepos/
├── manage.py
├── run_desktop.py          # desktop launcher (pywebview + waitress)
├── storepos.spec           # PyInstaller build config
├── requirements.txt
├── storepos/                settings, urls
├── accounts/                 the one sign-in screen, first-run setup, Staff management
├── inventory/                products, categories, stock/restock (Admin only)
├── sales/                    till (cart), checkout, receipts, sales history
├── dashboard/                today's stats incl. by-staff, daily profit report, store settings (Admin only)
├── templates/
│   ├── base.html             the back office shell (sidebar) — Admin only
│   ├── pos_base.html         the front/till shell (full-screen, no sidebar) — Staff + Admin
│   └── ...                   organized by app
└── static/css/                Tailwind input + compiled output.css
```

---

## 10. Roadmap ideas (not built yet, but the data model is ready for)

- **Multiple tills sharing one stockroom** (for a bigger place like a
  supermarket) — would mean running the Django side on one "server" PC and
  having other till PCs connect to it over the shop's own LAN/WiFi (still no
  internet needed). This is the natural next step if one computer isn't enough.
- **Barcode scanner support** — most USB barcode scanners just "type" the
  number really fast, so this mostly means adding a barcode field to the till
  search box.
- **Low-stock alerts via SMS/WhatsApp** — could hook into your existing
  BMBDataSub SMS provider integration.
- **Exporting sales/profit to Excel/PDF** for an accountant.

## 11. Troubleshooting

- **Double-clicking the program shows nothing at all (Linux)** → don't
  double-click it for diagnosis — run it from a terminal instead, so you can
  actually see what it prints:
  ```bash
  cd /path/to/the/folder
  ./StorePOS
  ```
  If you see `ModuleNotFoundError: No module named 'gi'` or `GTK cannot be
  loaded`, install the GTK/WebKit packages from §4 — that's the one-time
  per-computer setup pywebview needs on Linux.
- **"Address already in use"** → close any other copy of StorePOS running, or
  another program using that port.
- **Forgot the Admin password** → from a terminal in the project folder:
  `python manage.py changepassword <username>`. (For a packaged .exe, ask — we
  can add a "reset from USB key" tool if this comes up often.)
