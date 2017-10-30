import re
import traceback

def SourceLink(link):
    
    try:
        if link and not re.search(r'^(http|https)://', link, flags=0):
            link = 'http://' + link
    except Exception:
        print "ERROR in peopleSender", traceback.format_exc()
        
    return link