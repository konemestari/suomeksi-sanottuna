import sys,re,html,subprocess
def hae(host,id):
    raw=subprocess.run(["curl","-s","-A","Mozilla/5.0","--max-time","30",f"https://{host}.oncloudos.com/cgi/DREQUEST.PHP?page=meetingitem&id={id}"],capture_output=True).stdout
    t=raw.decode("utf-8",errors="replace") if b"\xc3" in raw else raw.decode("latin-1")
    t=re.sub(r"(?is)<(script|style).*?</\1>","",t)
    t=re.sub(r"(?i)<br\s*/?>|</p>|</tr>|</div>|</h\d>","\n",t)
    t=html.unescape(re.sub(r"<[^>]+>"," ",t))
    t=re.sub(r"[ \t\xa0]+"," ",t); t=re.sub(r"\n\s*\n+","\n",t)
    return t.strip()
if __name__=="__main__":
    # Koko teksti oletuksena: päätösosa on pykälän lopussa, eikä sitä saa katkaista pois.
    t=hae(sys.argv[1],sys.argv[2])
    print(t[:int(sys.argv[3])] if len(sys.argv)>3 else t)
