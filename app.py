import streamlit as st # Web arayüzünü oluşturmamızı sağlayan kütüphane
import requests # İnternetten (API) il/ilçe bilgilerini çekmek için
import json # Verileri dosyaya kaydetmek ve okumak için kullanılan format
import os # Bilgisayarda dosya var mı yok mu kontrol etmek için

# --- AYARLAR ---
VERI_DOSYASI = "kayitlar.json" # Verilerin saklanacağı dosyanın ismi

# 1. FONKSİYON: Gelen veriyi dosyaya ekleme (Arşivleme)
def veriyi_kaydet(yeni_bilgi_paketi):
    mevcut_veriler = [] # Başta boş bir liste oluşturuyoruz
    
    # Eğer daha önce oluşturulmuş bir dosya varsa içindeki eski kayıtları oku
    #with open ile sadece kendimiz işlem yapabiliyoruz başkası giremez
    if os.path.exists(VERI_DOSYASI):
        with open(VERI_DOSYASI, "r", encoding="utf-8") as dosya:#utf8 ile türkçe karakter yazabilirz yani tercuman diyebiriz
            mevcut_veriler = json.load(dosya) # Dosyadaki eski listeyi çekip içeri alıyoruz
    
    # Web formundan gelen yeni veriyi bu listenin sonuna ekliyoruz
    mevcut_veriler.append(yeni_bilgi_paketi)
    
    # Güncellenmiş listeyi (Eskiler + Yeni) dosyaya tekrar yazıyoruz
    with open(VERI_DOSYASI, "w", encoding="utf-8") as dosya:
        json.dump(mevcut_veriler, dosya, ensure_ascii=False, indent=4)

# 2. FONKSİYON: İlleri ve İlçeleri API üzerinden çekme
@st.cache_data # Verileri her seferinde internetten çekip sistemi yavaşlatmasın diye önbelleğe alır
def yerlesim_verilerini_cek():
    cevap = requests.get("https://turkiyeapi.dev/api/v1/provinces") # API adresine istek gönderir
    return cevap.json()["data"] # Gelen verinin içindeki 'data' kısmını döndürür

# --- WEB ARAYÜZÜ (VİTRİN) ---
st.title("📂 Veri Giriş ve Kayıt Sistemi")
st.write("Bilgileri girin ve sisteme mühürleyin.")

# Veri Giriş Alanları
ad = st.text_input("İsim") # Kullanıcıdan metin alır
soyad = st.text_input("Soyisim") # Kullanıcıdan metin alır
tc = st.text_input("TC Numarası", max_chars=11) # Maksimum 11 karakter sınırı koyar
cinsiyet = st.selectbox("Cinsiyet", ["Belirtilmemiş", "Erkek", "Kadın"]) # Açılır menü

# İl ve İlçe Seçim Mantığı
try:
    tum_veriler = yerlesim_verilerini_cek() # API fonksiyonunu çağırır
    il_isimleri = [i["name"] for i in tum_veriler] # Sadece il isimlerini bir listeye toplar
    
    secilen_il = st.selectbox("İl", il_isimleri) # İlleri menüde gösterir
    
    # Seçilen ilin içindeki ilçeleri bulup listeler
    il_ayrinti = next(i for i in tum_veriler if i["name"] == secilen_il)
    secilen_ilce = st.selectbox("İlçe", il_ayrinti["districts"])
    
    mahalle = st.text_input("Mahalle") # Mahalle bilgisini manuel alır
except:
    st.error("API bağlantısı kurulamadı!") # İnternet yoksa hata verir

# KAYDET BUTONU VE ÇALIŞMA MANTIĞI
if st.button("Veriyi Sisteme İşle"):
    # Gerekli alanların dolu olup olmadığını kontrol eder
    if ad and soyad and len(tc) == 11:
        # Formdaki tüm bilgileri tek bir 'paket' (sözlük) haline getirir
        veri_paketi = {
            "ad": ad,
            "soyad": soyad,
            "tc": tc,
            "cinsiyet": cinsiyet,
            "konum": {
                "il": secilen_il,
                "ilce": secilen_ilce,
                "mahalle": mahalle
            }
        }
        # Hazırlanan paketi dosyaya yazması için kayıt fonksiyonuna gönderir
        veriyi_kaydet(veri_paketi)
        st.success("Veri başarıyla JSON dosyasına kaydedildi!")
    else:
        st.warning("Lütfen tüm alanları doğru şekilde doldurun!")

# Kayıtlı Verileri İzleme
if st.checkbox("Dosyadaki Tüm Kayıtları Göster"):
    if os.path.exists(VERI_DOSYASI):
        with open(VERI_DOSYASI, "r", encoding="utf-8") as f:
            st.json(json.load(f)) # JSON dosyasının içeriğini ekrana düzenli basar

#as f bu dosyayı imdiiilik f diye kaydettim alttada f diye çağırdm




#### KODU ÇALIŞTIRMAK İÇİN BUNU YAZ   "python -m streamlit run devlet.py"
