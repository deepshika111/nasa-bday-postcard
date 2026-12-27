# NASA Birthday Postcard

Ever wondered what space looked like on your birthday?

Type in your birthday and this app turns NASA's picture from that day into a postcard. You can flip it over, write a message, and download it to share.

**Try it here:** https://nasa-bday-postcard.vercel.app


![Airmail envelope with the birthday form](screenshots/screenshot1.png)

![Postcard front with the NASA picture](screenshots/screenshot2.png)

![Back of the postcard with a message and postmark](screenshots/screenshot3.png)

## What it does

- Finds NASA's Astronomy Picture of the Day for your birthday
- Flies it in as a 3D postcard, with star trails spinning behind it
- Lets you turn the card over and write your own message
- Saves the picture and your message as one image
- Works on phones and computers

**Born before June 16, 1995?** NASA hadn't started the daily picture yet, so you'll get the first one that falls on your birthday after that.

## Run it on your computer

You need Python 3.12 or newer.

```bash
git clone https://github.com/deepshika111/nasa-bday-postcard.git
cd nasa-bday-postcard
python3 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app:app --reload
```

Then open http://127.0.0.1:8000 in your browser.

On Windows, use `venv\Scripts\activate` instead of the `source` line.

### Prefer the terminal?

There is also a simple version with no web page:

```bash
python main.py
```

It asks for your birthday and saves the picture and a postcard in the `output` folder.

## How it works

1. You enter your birthday.
2. The app checks the date and asks NASA for that day's picture.
3. It shrinks the picture so the page loads faster.
4. Your browser builds the postcard and runs the animations.

## What's in each file

| File | What it does |
|---|---|
| `app.py` | Runs the web app |
| `apod.py` | Gets the picture details from NASA |
| `validation.py` | Checks the birthday and picks the right date |
| `static/` | The web page: design, animations and fonts |
| `main.py` | Runs the terminal version |
| `downloader.py` | Downloads pictures for the terminal version |
| `postcard.py` | Writes the postcard for the terminal version |

## Built with

Python, FastAPI, Pillow, and plain HTML, CSS and JavaScript.

## Good to know

- A few dates have no picture, such as June 17, 1995. The app will tell you if that happens.
- If NASA's website is down, the app won't be able to load new pictures.

## Credits

Pictures come from [NASA's Astronomy Picture of the Day](https://apod.nasa.gov/). Some belong to the photographers who took them, so check the credit before using one elsewhere.

This is a fan project. It is not made or endorsed by NASA.

Made by [Deepshika Thakur](https://www.linkedin.com/in/deepshika-thakur-760b00263).