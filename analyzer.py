import sys
from email import policy
from email.parser import BytesParser
from email.utils import parseaddr

with open(sys.argv[1], "rb") as f:
    msg = BytesParser(policy=policy.default).parse(f)

sender = parseaddr(msg.get("From", ""))[1]
reply = parseaddr(msg.get("Reply-To", ""))[1]
print("From:", sender)

if reply and reply.split("@")[-1].lower() != sender.split("@")[-1].lower():
    print("FLAG: replies go to a different domain:", reply)

results = " ".join(msg.get_all("Authentication-Results", [])).lower()

for check in ["spf", "dkim", "dmarc"]:
    if check + "=pass" in results:
        print(check.upper(), "passed")
    else:
        print("FLAG:", check.upper(), "did not pass or is missing")

from html.parser import HTMLParser
from urllib.parse import urlparse

class LinkFinder(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.href = None
        self.text = ""

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.href = dict(attrs).get("href") or ""
            self.text = ""

    def handle_data(self, data):
        if self.href is not None:
            self.text += data

    def handle_endtag(self, tag):
        if tag == "a" and self.href is not None:
            self.links.append((self.href, self.text.strip()))
            self.href = None

def domain(address):
    if "://" not in address:
        address = "http://" + address
    return (urlparse(address).hostname or "").removeprefix("www.")

body = msg.get_body(preferencelist=("html",))
if body:
    finder = LinkFinder()
    finder.feed(body.get_content())
    for href, text in finder.links:
        looks_like_address = "." in text and " " not in text
        if href.startswith("http") and looks_like_address and domain(text) != domain(href):
            print("FLAG: link shows", text, "but goes to", domain(href))
            
risky = (".exe", ".js", ".vbs", ".scr", ".iso", ".docm", ".xlsm")

for part in msg.iter_attachments():
    name = part.get_filename() or ""
    if name.lower().endswith(risky):
        print("FLAG: risky attachment type:", name)