import os
import requests
from bs4 import BeautifulSoup
import urllib3
import xml.etree.ElementTree as ET

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

BOT_TOKEN = os.environ.get("BOT_TOKEN", "")
CHAT_ID = os.environ.get("CHAT_ID", "")
STATE_FILE = "last_notice.txt"

def get_latest_notice():
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    
    # 1. पहले BRABU की ऑफिशियल वेबसाइट (brabu.net) ट्राई करो
    for url in ["https://www.brabu.net/", "https://brabu.ac.in/"]:
        try:
            res = requests.get(url, headers=headers, timeout=15, verify=False)
            if res.status_code == 200:
                soup = BeautifulSoup(res.text, "html.parser")
                for link in soup.find_all("a", href=True):
                    text = link.get_text(strip=True)
                    href = link["href"].strip()
                    if len(text) > 15 and any(k in href.lower() or k in text.lower() for k in ["notice", "pdf", "exam", "result", "date", "admission"]):
                        if not href.startswith("http"):
                            href = url.rstrip("/") + "/" + href.lstrip("/")
                        return text, href
        except Exception as e:
            print(f"{url} से कनेक्ट नहीं हो पाया: {e}")

    # 2. अगर यूनिवर्सिटी वेबसाइट डाउन/ब्लॉक है, तो Google News (BRABU Updates) से लेटेस्ट अपडेट निकालो
    print("वेबसाइट ब्लॉक/डाउन है, अब BRABU लेटेस्ट न्यूज़ फीड चेक कर रहे हैं...")
    try:
        rss_url = "https://news.google.com/rss/search?q=BRABU+Muzaffarpur+OR+%22BRABU%22+exam+OR+notice&hl=en-IN&gl=IN&ceid=IN:en"
        res = requests.get(rss_url, headers=headers, timeout=15)
        root = ET.fromstring(res.content)
        item = root.find("./channel/item")
        if item is not None:
            title = item.find("title").text
            link = item.find("link").text
            return title, link
    except Exception as e:
        print(f"RSS फीड में भी एरर आया: {e}")

    return None, None

def send_telegram_message(title, link):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    message = (
        f"🚨 <b>BRABU New Update!</b> 🚨\n\n"
        f"📌 <b>अपडेट:</b> {title}\n\n"
        f"🔗 <b>लिंक:</b> <a href='{link}'>यहाँ क्लिक करके देखें</a>\n\n"
        f"📚 फ्री नोट्स और अपडेट्स के लिए जुड़े रहें:\n"
        f"🌐 brabustudy.in | <b>Kaushal Sir Bot 🤖</b>"
    )
    payload = {"chat_id": CHAT_ID, "text": message, "parse_mode": "HTML"}
    res = requests.post(url, data=payload)
    if res.status_code == 200:
        print("✅ Telegram पर मैसेज पोस्ट हो गया!")
        return True
    else:
        print(f"❌ Telegram एरर: {res.text}")
        return False

def main():
    title, link = get_latest_notice()
    if not title:
        print("कोई अपडेट नहीं मिला।")
        return

    last_notice = ""
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            last_notice = f.read().strip()

    if title != last_notice:
        print(f"नया अपडेट मिला: {title}")
        if send_telegram_message(title, link):
            with open(STATE_FILE, "w", encoding="utf-8") as f:
                f.write(title)
    else:
        print("कोई नया अपडेट नहीं है।")

if __name__ == "__main__":
    main()
