from pywebostv.discovery import *
from pywebostv.connection import *
from pywebostv.controls import *
import sys
import json
import os

STORE_FILE = 'tv_token.json'

def get_tv_ip():
    print("TV aranıyor...")
    devices = WebOSClient.discover()
    if not devices:
        print("TV bulunamadı. Lütfen TV'nin açık ve aynı ağda olduğundan emin olun.")
        ip = input("Veya TV IP adresini manuel girin: ")
        if ip:
            return ip
        sys.exit(1)
    
    print(f"{len(devices)} TV bulundu.")
    for i, device in enumerate(devices):
        print(f"{i+1}: {device.host}")
    
    selection = int(input("Bağlanmak istediğiniz TV numarasını seçin: ")) - 1
    return devices[selection].host

def connect_to_tv(ip):
    client = WebOSClient(ip)
    client.connect()
    
    store = {}
    if os.path.exists(STORE_FILE):
        with open(STORE_FILE, 'r') as f:
            store = json.load(f)
            
    for status in client.register(store):
        if status == WebOSClient.PROMPTED:
            print("Lütfen TV ekranındaki uyarıyı kabul edin...")
        elif status == WebOSClient.REGISTERED:
            print("Kayıt başarılı!")
            
    with open(STORE_FILE, 'w') as f:
        json.dump(store, f)
        
    return client

def show_menu():
    print("\n--- Basit WebOS Kumanda ---")
    print("1. Ses Artır")
    print("2. Ses Azalt")
    print("3. Sesi Kapat/Aç (Mute)")
    print("4. Kanal İleri")
    print("5. Kanal Geri")
    print("6. TV'yi Kapat")
    print("7. Mesaj Gönder")
    print("8. Uygulama Başlat (YouTube)")
    print("0. Çıkış")
    return input("Seçiminiz: ")

def main():
    # ip = get_tv_ip()
    ip = "192.168.1.113"
    print(f"TV IP Adresi ayarlandı: {ip}")
    client = connect_to_tv(ip)
    
    media = MediaControl(client)
    system = SystemControl(client)
    app = ApplicationControl(client)
    tv_control = TvControl(client)
    
    while True:
        choice = show_menu()
        
        try:
            if choice == '1':
                media.volume_up()
                print("Ses artırıldı.")
            elif choice == '2':
                media.volume_down()
                print("Ses azaltıldı.")
            elif choice == '3':
                is_muted = media.get_volume()['muted']
                media.mute(not is_muted)
                print(f"Ses {'açıldı' if is_muted else 'kapatıldı'}.")
            elif choice == '4':
                tv_control.channel_up()
                print("Kanal değiştirildi (+).")
            elif choice == '5':
                tv_control.channel_down()
                print("Kanal değiştirildi (-).")
            elif choice == '6':
                print("TV kapatılıyor...")
                system.power_off()
                break
            elif choice == '7':
                msg = input("Mesajınız: ")
                system.notify(msg)
            elif choice == '8':
                print("YouTube başlatılıyor...")
                # YouTube app id genellikle 'youtube.leanback.v4' veya sadece 'youtube' olabilir
                # Listeden bulmak daha garantidir ama basitlik için deniyoruz
                apps = app.list_apps()
                yt = next((x for x in apps if 'youtube' in x['title'].lower()), None)
                if yt:
                    app.launch(yt)
                else:
                    print("YouTube uygulaması bulunamadı.")
            elif choice == '0':
                break
            else:
                print("Geçersiz seçim.")
        except Exception as e:
            print(f"Hata oluştu: {e}")

if __name__ == "__main__":
    main()
