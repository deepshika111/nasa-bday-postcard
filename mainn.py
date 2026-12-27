from datetime import date

from downloader import build_filename

url = "https://example.com/download?id=123"
apod_date = date(2026, 12, 22)
title = "The Beautiful Galaxy 2026"

path = build_filename(url, apod_date, title, "image/jpeg")

print(path)


from downloader import download

# url = "https://images.unsplash.com/photo-1462331940025-496dfbfc7564?w=800"
url = "https://www.example.com"

download(url, "output/test.jpg")
