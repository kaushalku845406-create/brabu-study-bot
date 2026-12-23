import os
import requests
from bs4 import BeautifulSoup
import urllib3

# यूनिवर्सिटी वेबसाइट्स पर अक्सर SSL एरर आता है, उसे इग्नोर करने के लिए
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# ================= सेटिंग्स (यहाँ अपनी डिटेल्स डालो) =================
BOT_TOKEN = os.environ.get("BOT_TOKEN", "यहाँ_अपना_BOT_TOKEN_डालो")
CHAT_ID = os.environ.get("CHAT_ID", "@तुम्हारे_चैनल_का_यूजरनेम")  # जैसे: @brabustudy
BRABU_URL = "https://www.brabu.ac.in/"  # या BRABU का नोटिस पेज URL
STATE_FILE = "last_notice.txt"
# ====================================================================

def get_latest_notice():
    """BRABU की वेबसाइट से सबसे नया नोटिस निकालता है"""
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    try:
        response = requests.get(BRABU_URL, headers=headers, timeout=20, verify=False)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")

        # वेबसाइट पर नोटिस/लिंक ढूँढना (PDF या Notice लिंक को प्राथमिकता)
        # नोट: अगर BRABU वेबसाइट का डिज़ाइन बदले, तो बस नीचे वाला हिस्सा एडजस्ट करना होगा
        notice_links = soup.find_all("a", href=True)
        
        for link in notice_links:
            text = link.get_text(strip=True)
            href = link["href"].strip()
            
            # काम के नोटिस फ़िल्टर करना (जिनमें 'notice', 'exam', 'result', 'pdf' या लंबा टाइटल हो)
            if len(text) > 15 and any(k in href.lower() or k in text.lower() for k in ["notice", "pdf", "exam", "result", "date", "admission"]):
                # अगर लिंक अधूरा (relative) है तो पूरा URL बनाओ
                if not href.startswith("http"):
                    href = "https://www.brabu.ac.in/" + href.lstrip("/")
                return text, href

        return None, None
    except Exception as e:
        print(f"वेबसाइट चेक करने में एरर आया: {e}")
        return None, None

def send_telegram_message(title, link):
    """Telegram चैनल/ग्रुप में मैसेज भेजता है"""
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    
    message = (
        f"🚨 <b>BRABU New Official Update!</b> 🚨\n\n"
        f"📌 <b>नोटिस:</b> {title}\n\n"
        f"🔗 <b>ऑफिशियल लिंक:</b> <a href='{link}'>यहाँ क्लिक करके देखें</a>\n\n"
        f"📚 फ्री नोट्स और अपडेट्स के लिए जुड़े रहें:\n"
        f"🌐 brabustudy.in | <b>Kaushal Sir Bot 🤖</b>"
    )
    
    payload = {
        "chat_id": CHAT_ID,
        "text": message,
        "parse_mode": "HTML",
        "disable_web_page_preview": False
    }
    
    response = requests.post(url, data=payload)
    if response.status_code == 200:
        print("✅ Telegram पर मैसेज सफलतापूर्वक पोस्ट हो गया!")
        return True
    else:
        print(f"❌ Telegram एरर: {response.text}")
        return False

def main():
    title, link = get_latest_notice()
    
    if not title:
        print("कोई नया नोटिस नहीं मिला या वेबसाइट डाउन है।")
        return

    # पिछला सेव किया गया नोटिस पढ़ो
    last_notice = ""
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            last_notice = f.read().strip()

    # अगर यह नोटिस नया है, तो पोस्ट करो और सेव करो
    if title != last_notice:
        print(f"नया नोटिस मिला: {title}")
        if send_telegram_message(title, link):
            with open(STATE_FILE, "w", encoding="utf-8") as f:
                f.write(title)
    else:
        print("कोई नया अपडेट नहीं है (पुराना ही नोटिस है)।")

if __name__ == "__main__":
    main()
    
