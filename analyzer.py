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