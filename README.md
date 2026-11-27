# JONI - Autonomous AI Desktop Agent

আপনার পিসি নিয়ন্ত্রণ, ফেসবুক পেজ, ইউটিউব, ফরেক্স/ট্রেডিং এবং মেসেজিং অটোমেশনের জন্য এটি একটি সম্পূর্ণ কার্যকরী এআই এজেন্ট।

## ফাইল ও ফিচার:
- `run_joni.bat`: ডাবল-ক্লিক করে সরাসরি JONI চালু করার ফাইল।
- `jarvis/main.py`: প্রধান কমান্ড প্রম্পট ও ভয়েস লুপ।
- `jarvis/core/brain.py`: JONI-এর এআই ব্রেন (Gemini 3.8 Flash দ্বারা চালিত)।
- `jarvis/core/voice.py`: ElevenLabs আল্ট্রা-রিয়েল ভয়েস ইঞ্জিন।
- `jarvis/modules/pc_control.py`: পিসি অ্যাপ ওপেন, ক্লোজ, স্ক্রিনশট, সিস্টেম স্ট্যাটাস।
- `jarvis/modules/social_media.py`: ফেসবুক পেজ পোস্ট ও ইউটিউব চ্যানেল মনিটর।
- `jarvis/modules/trading.py`: ফরেক্স (MetaTrader 5) ও ট্রেডিং কোট।
- `jarvis/modules/communication.py`: টেলিগ্রাম ও মেসেজিং অ্যালার্ট।
- `.env`: আপনার API Keys ও সেটিংস কনফিগারেশন ফাইল।

## চালু করার নিয়ম:
- সরাসরি `run_joni.bat` ফাইলে ডাবল-ক্লিক করুন।
