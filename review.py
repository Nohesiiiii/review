import requests
import time
import random

TOKEN = "8384083334:AAElU4anxzMqV8sF_h12giCAf_8FQ80WRxo"
API = f"https://api.telegram.org/bot{TOKEN}"

QUESTIONS = [
    {"q":"What is a network?","o":["A single computer system","A communication between computers","Only wireless connections","Just the internet"],"a":"A communication between computers"},
    {"q":"What does UTP stand for?","o":["Universal Transmission Protocol","Unshielded Twisted Pair","United Telecommunication Pair","Universal Twisted Protocol"],"a":"Unshielded Twisted Pair"},
    {"q":"What does RJ-45 stand for?","o":["Registered Jack 45","Remote Jack 45","Router Jack 45","Radio Jack 45"],"a":"Registered Jack 45"},
    {"q":"What is the function of NIC?","o":["Network Internet Connector","Network Interface Card / LAN Card","Network Internal Component","Network Integration Circuit"],"a":"Network Interface Card / LAN Card"},
    {"q":"How many cables does UTP consist of?","o":["4 cables","6 cables","8 cables","10 cables"],"a":"8 cables"},
    {"q":"What does LAN stand for?","o":["Local Area Network","Large Area Network","Limited Access Network","Linked Area Network"],"a":"Local Area Network"},
    {"q":"What does WAN stand for?","o":["Wireless Area Network","Wide Area Network","Web Access Network","Wired Area Network"],"a":"Wide Area Network"},
    {"q":"1024 bits equals what?","o":["1 Byte","1 Kilo Bit (Kb)","1 Mega Bit (Mb)","1 Giga Bit (Gb)"],"a":"1 Kilo Bit (Kb)"},
    {"q":"1024 Megabytes equals what?","o":["1 Tera Byte (TB)","1 Kilo Byte (KB)","1 Giga Byte (GB)","1 Mega Byte (MB)"],"a":"1 Giga Byte (GB)"},
    {"q":"What is the role of clients in client-server communication?","o":["Request","Respond","Both request and respond","Neither"],"a":"Request"},
    {"q":"What is the role of servers in client-server communication?","o":["Request","Respond","Both request and respond","Neither"],"a":"Respond"},
    {"q":"What was the internet originally called?","o":["INTERNET","WEB","ARPANET","NETWORK"],"a":"ARPANET"},
    {"q":"Who developed TCP/IP?","o":["ISO","IBM","US Department of Defense","Cisco"],"a":"US Department of Defense"},
    {"q":"How many layers does the OSI model have?","o":["4 layers","5 layers","7 layers","8 layers"],"a":"7 layers"},
    {"q":"How many layers does the TCP/IP model have?","o":["4 layers","5 layers","7 layers","8 layers"],"a":"4 layers"},
    {"q":"What is the Application layer responsible for?","o":["Data encryption","Creating sessions","Communicates with network aware applications","Dividing data into segments"],"a":"Communicates with network aware applications"},
    {"q":"Which protocol uses port 80?","o":["FTP","SMTP","HTTP and HTTPS","DNS"],"a":"HTTP and HTTPS"},
    {"q":"Which protocol uses port 443?","o":["HTTP","SMTP","FTP","DNS"],"a":"HTTP"},
    {"q":"What does TCP stand for?","o":["Total Control Protocol","Transmission Control Protocol","Transfer Control Protocol","Transport Control Protocol"],"a":"Transmission Control Protocol"},
    {"q":"What is the main characteristic of TCP?","o":["Unreliable","Fast but unreliable","Reliable with acknowledgement","For video conferencing only"],"a":"Reliable with acknowledgement"},
    {"q":"What does UDP stand for?","o":["User Data Protocol","Unified Datagram Protocol","User Datagram Protocol","Universal Data Protocol"],"a":"User Datagram Protocol"},
    {"q":"What is the main characteristic of UDP?","o":["Very reliable","Unreliable but fast","Requires acknowledgement","Only for email"],"a":"Unreliable but fast"},
    {"q":"At which OSI layer does routing occur?","o":["Physical layer","Data Link layer","Network layer","Transport layer"],"a":"Network layer"},
    {"q":"What device operates at the Network layer?","o":["Switch","Hub","Router","NIC"],"a":"Router"},
    {"q":"What is a MAC address?","o":["Internet Protocol address","Manufacturer's code","Unique identifier of a computer","Router address"],"a":"Unique identifier of a computer"},
    {"q":"At which layer are bits converted to electrical signals?","o":["Data Link layer","Network layer","Transport layer","Physical layer"],"a":"Physical layer"},
    {"q":"What does PDU stand for?","o":["Protocol Data Unit","Packet Data Unit","Process Data Unit","Physical Data Unit"],"a":"Protocol Data Unit"},
    {"q":"Which layers of OSI model use PDU?","o":["Physical, Data Link, Network","Transport, Network, Data Link","Application, Presentation, Session","All layers"],"a":"Application, Presentation, Session"},
    {"q":"What does ISO stand for?","o":["Internet Standard Organization","International Organization for Standardization","Information Systems Organization","Internet Systems Organization"],"a":"International Organization for Standardization"},
    {"q":"What does IBM stand for?","o":["International Business Machines","Integrated Business Machine","Internet Business Machine","Information Business Management"],"a":"Integrated Business Machine"}
]

users = {}
last_id = 0

def send(chat_id, text, options=None):
    payload = {"chat_id": chat_id, "text": text}
    if options:
        payload["reply_markup"] = {
            "keyboard": [[o] for o in options],
            "resize_keyboard": True,
            "one_time_keyboard": True
        }
    requests.post(f"{API}/sendMessage", json=payload)

def ask_question(chat_id):
    u = users[chat_id]
    total = len(u["questions"])

    if u["index"] >= total:
        send(
            chat_id,
            f"🎉 QUIZ FINISHED!\n\nScore: {u['score']}/{total}"
        )
        del users[chat_id]
        return

    q = u["questions"][u["index"]]
    send(
        chat_id,
        f"📘 Question {u['index']+1}/{total}\n"
        f"⭐ Score: {u['score']}\n\n"
        f"{q['q']}",
        q["o"]
    )

def handle_message(msg):
    chat = msg["chat"]["id"]
    text = msg.get("text", "")

    if text == "/start":
        shuffled = random.sample(QUESTIONS, len(QUESTIONS))
        users[chat] = {
            "questions": shuffled,
            "index": 0,
            "score": 0
        }
        send(chat, "🚀 Network Technology Quiz Started!\nQuestions are randomized.")
        ask_question(chat)
        return

    if chat not in users:
        send(chat, "Type /start to begin the quiz.")
        return

    u = users[chat]
    q = u["questions"][u["index"]]

    if text == q["a"]:
        u["score"] += 1
        send(chat, "✅ Correct!")
    else:
        send(chat, f"❌ Wrong!\nCorrect answer: {q['a']}")

    u["index"] += 1
    ask_question(chat)

def main():
    global last_id
    print("Telegram Quiz Bot running (progress + score + random)...")

    while True:
        res = requests.get(f"{API}/getUpdates", params={"offset": last_id + 1}).json()
        for upd in res.get("result", []):
            last_id = upd["update_id"]
            if "message" in upd:
                handle_message(upd["message"])
        time.sleep(1)

if __name__ == "__main__":
    main()
