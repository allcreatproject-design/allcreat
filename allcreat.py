import requests, socket, re, os, time
from urllib.parse import urlparse

# WARNA
H = '\033[92m'
B = '\033[94m'
K = '\033[93m'
M = '\033[91m'
C = '\033[96m'
P = '\033[95m'
R = '\033[0m'
TEBAL = '\033[1m'

TARGET = ""
FOUND = []

def bersih():
    os.system('clear')

def tampil():
    bersih()
    print(C + r"""
  /\  | |  | | / __| _ \ __| /\ |_ _|
 /  \ | |__| || (__|   / _| /  \ | |
/_/\_\ \____|_\___|_|\_\___/_/\_\|_|
 \_\   \____\_\ \___\_\ \___\_\  \_\
""" + R)
    print(P + TEBAL + "        By allcreat project" + R)
    print(H + "="*50 + R)
    if TARGET:
        print(C + f"LOCK: {TARGET}" + R)
    else:
        print(K + "LOCK: Belum dikunci" + R)
    print(H + "="*50 + R)
    print(M + "Jika menyalahgunakan tools Allcreat, kami tidak bertanggung jawab." + R)
    print(H + "="*50 + R)

def proses(teks):
    print(K + f"\n[*] {teks}" + R)
    for i in range(3):
        print(C + "." + R, end="", flush=True)
        time.sleep(0.3)
    print("")

def lock_target():
    global TARGET
    tampil()
    print(C + "\n[ LOCK TARGET ]" + R)
    url = input("URL Target: ").strip()
    if not url.startswith("http"):
        url = "https://" + url
    TARGET = url.rstrip("/")
    print(H + f"\n[+] Terkunci ke: {TARGET}" + R)
    input("Enter...")

def scan_file():
    global FOUND
    tampil()
    if not TARGET:
        print(M + "Lock dulu! Ketik L" + R)
        input("Enter...")
        return
    print(C + "\n[1] SCAN FILE" + R)
    proses("Lagi nyari file html / js / css / php")
    daftar = [
        "index.html", "admin.html", "login.html", "dashboard.html",
        "robots.txt", "sitemap.xml", "sitemap.json",
        "js/admin.js", "js/data.js", "js/main.js", "js/app.js", "js/script.js", "js/config.js",
        "css/style.css", "style.css", "assets/style.css",
        "config.json", "package.json", "vercel.json", "netlify.toml",
        "README.md", "README.txt", ".env", ".git/config"
    ]
    FOUND = []
    for f in daftar:
        link = TARGET + "/" + f
        try:
            r = requests.get(link, timeout=5)
            if r.status_code == 200:
                print(H + f"[+] DITEMUKAN : {f} | 200 | {len(r.content)} byte" + R)
                FOUND.append(f)
            elif r.status_code in [301, 403]:
                print(K + f"[!] ADA TAPI KE-PROTECT : {f} | {r.status_code}" + R)
                FOUND.append(f)
            else:
                print(f"[-] Gak ada : {f}")
        except:
            print(M + f"[!] Error : {f}" + R)
    print(H + f"\nTotal file ketemu: {len(FOUND)}" + R)
    input("\nEnter...")

def buka_file():
    tampil()
    if not TARGET:
        print(M + "Lock dulu!" + R)
        input("Enter...")
        return
    print(C + "\n[2] BUKA FILE" + R)
    if FOUND:
        print(K + "File hasil scan No.1:" + R)
        for f in FOUND:
            print(f" - {f}")
        print("")
    nama = input("Masukin file, contoh js/data.js : ").strip()
    if not nama:
        return
    proses(f"Lagi buka {nama}")
    link = TARGET + "/" + nama
    try:
        r = requests.get(link, timeout=8)
        print(C + f"\n--- ISI {nama} ({len(r.content)} byte) ---" + R)
        print(r.text[:5000])
        print(C + "\n--- HASIL CEK ---" + R)
        isi = r.text.lower()
        ketemu = False
        if "password" in isi or "passwd" in isi:
            print(M + "[!] CELAH: Ada kata password di file ini" + R)
            ketemu = True
        if "api" in isi and "key" in isi:
            print(M + "[!] CELAH: Ada API Key di file ini" + R)
            ketemu = True
        if "admin" in isi:
            print(M + "[!] CELAH: Ada kata admin di file ini" + R)
            ketemu = True
        if "usn" in isi or "username" in isi:
            print(M + "[!] CELAH: Ada username di file ini" + R)
            ketemu = True
        if not ketemu:
            print(H + "[+] BERSIH: Gak ada data sensitif ketemu" + R)
    except Exception as e:
        print(M + f"Gagal: {e}" + R)
    input("\nEnter...")

def scan_port():
    tampil()
    if not TARGET:
        print(M + "Lock dulu!" + R)
        input("Enter...")
        return
    print(C + "\n[3] SCAN PORT PENTING" + R)
    host = urlparse(TARGET).hostname
    print(f"Host: {host}")
    proses("Lagi ngecek port penting")
    port_list = {21:"FTP", 22:"SSH", 80:"HTTP", 443:"HTTPS", 8080:"HTTP-ALT", 3306:"MySQL"}
    for p, nama in port_list.items():
        s = socket.socket()
        s.settimeout(2)
        hasil = s.connect_ex((host, p))
        if hasil == 0:
            print(H + f"[+] TERBUKA : {p} ({nama})" + R)
        else:
            print(f"[-] Tertutup : {p} ({nama})")
        s.close()
    input("\nEnter...")

def cari_celah():
    tampil()
    if not TARGET:
        print(M + "Lock dulu!" + R)
        input("Enter...")
        return
    print(C + "\n[4] CARI CELAH" + R)
    proses("Lagi ngecek XSS")
    # XSS - Reflected
    payloads_xss = [
        "<script>alert(1)</script>",
        "\"><svg onload=alert(1)>",
        "<img src=x onerror=alert(1)>",
        "ALLCREAT123<test>"
    ]
    for pay in payloads_xss:
        try:
            r = requests.get(TARGET + "/?q=" + pay + "&search=" + pay + "&s=" + pay, timeout=5)
            if pay in r.text:
                print(M + f"[!] CELAH XSS: Payload balik mentah -> {pay[:35]}" + R)
            else:
                print(H + f"[+] Aman XSS -> {pay[:20]}" + R)
        except:
            print(M + "[!] Gagal cek XSS" + R)

    proses("Lagi ngecek SQLi")
    payloads_sqli = ["'", "\"", "' OR '1'='1", "' OR 1=1--", "1' AND '1'='1"]
    for pay in payloads_sqli:
        try:
            r = requests.get(TARGET + "/?id=" + pay, timeout=5)
            isi = r.text.lower()
            if "sql" in isi or "mysql" in isi or "syntax" in isi or "query" in isi:
                print(M + f"[!] CELAH SQLi: Error SQL muncul -> {pay}" + R)
            else:
                print(H + f"[+] Aman SQLi -> {pay}" + R)
        except:
            print(M + "[!] Gagal cek SQLi" + R)

    proses("Lagi ngecek File Sensitif")
    for f in ["js/data.js", "js/admin.js", ".env", "config.json"]:
        try:
            r = requests.get(TARGET + "/" + f, timeout=5)
            if r.status_code == 200:
                print(M + f"[!] CELAH FILE: {f} bisa dibuka publik (200)" + R)
            else:
                print(H + f"[+] Aman File: {f} gak bisa dibuka" + R)
        except:
            pass
    print(H + "\n[+] Scan celah selesai" + R)
    input("\nEnter...")

while True:
    tampil()
    print(H + "[L] Lock Target" + R)
    print(C + "[1] Scan File html / js / css / php dll" + R)
    print(B + "[2] Buka File (bongkar file dari No.1)" + R)
    print(K + "[3] Scan Port Penting Saja" + R)
    print(M + "[4] Cari Celah XSS / SQLi / File" + R)
    print(P + "[0] Exit" + R)
    pilih = input("\nPilih: ").strip().lower()
    if pilih == "l":
        lock_target()
    elif pilih == "1":
        scan_file()
    elif pilih == "2":
        buka_file()
    elif pilih == "3":
        scan_port()
    elif pilih == "4":
        cari_celah()
    elif pilih == "0":
        bersih()
        print(H + "Thanks udah pake Allcreat Project!" + R)
        print(M + "Jika menyalahgunakan tools Allcreat, kami tidak bertanggung jawab." + R)
        break
    else:
        print(M + "Salah pilih!" + R)
        input("Enter...")
