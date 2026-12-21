import sys,re,html,subprocess
def hae(host,id,polku=""):
    """polku: esim. "/fi", jos kunnan Dynasty on osoitteessa https://<host>.oncloudos.com/fi/ (Loviisa)."""
    return hae_url(f"https://{host}.oncloudos.com{polku}/cgi/DREQUEST.PHP?page=meetingitem&id={id}")
def hae_url(url):
    r=subprocess.run(["curl","-sf","-A","Mozilla/5.0","--max-time","30",url],capture_output=True)
    raw=r.stdout
    if r.returncode!=0 or not raw.strip():
        return None  # haku epäonnistui: lähde näkyy lukemattomana, ei tyhjänä
    t=raw.decode("utf-8",errors="replace") if b"\xc3" in raw else raw.decode("latin-1")
    t=re.sub(r"(?is)<(script|style).*?</\1>","",t)
    t=re.sub(r"(?i)<br\s*/?>|</p>|</tr>|</div>|</h\d>","\n",t)
    t=html.unescape(re.sub(r"<[^>]+>"," ",t))
    t=re.sub(r"[ \t\xa0]+"," ",t); t=re.sub(r"\n\s*\n+","\n",t)
    t=t.strip()
    if not t or re.match(r"\d{3} /var/www/",t):
        return None  # palvelimen virheteksti (olematon id), ei pykälä
    return t
if __name__=="__main__":
    # Koko teksti oletuksena: päätösosa on pykälän lopussa, eikä sitä saa katkaista pois.
    t=hae(sys.argv[1],sys.argv[2])
    if t is None: sys.exit("Pykälää ei saatu haettua")
    print(t[:int(sys.argv[3])] if len(sys.argv)>3 else t)
