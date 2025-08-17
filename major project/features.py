from datetime import datetime
import ipaddress
import re
import requests
from urllib.parse import urlparse
import urllib
from bs4 import BeautifulSoup

# 2.Checks for IP address in URL (Have_IP)
def havingIP(url):
    try:
        ipaddress.ip_address(url)
        return 1
    except:
        try:
            domain = urlparse(url).netloc
            ipaddress.ip_address(domain)
            return 1
        except:
            return 0

# 3.Checks the presence of @ in URL (Have_At)
def haveAtSign(url):
    if "@" in url:
        return 1
    else:
        return 0

# 4.Finding the length of URL and categorizing (URL_Length)
def getLength(url):
    if len(url) < 54:
        return 0
    else:
        return 1

# 5.Gives number of '/' in URL (URL_Depth)
def getDepth(url):
    s = urlparse(url).path.split('/')
    depth = 0
    for j in range(len(s)):
        if len(s[j]) != 0:
            depth = depth+1
    return depth

# 6.Checking for redirection '//' in the url (Redirection)
def redirection(url):
    pos = url.rfind('//')
    if pos > 6:
        if pos > 7:
            return 1
        else:
            return 0
    else:
        return 0

# 7.Existence of "HTTPS" Token in the Domain Part of the URL (https_Domain)
def httpDomain(url):
    domain = urlparse(url).netloc
    if 'https' in domain:
        return 1
    else:
        return 0

# 8. Checking for Shortening Services in URL (Tiny_URL)
shortening_services = r"(bit\.ly|goo\.gl|shorte\.st|go2l\.ink|x\.co|" \
                      r"ow\.ly|tinyurl|tr\.im|is\.gd|cli\.gs|yfrog\.com|" \
                      r"migre\.me|ff\.im|tiny\.cc|url4\.eu|twit\.ac|" \
                      r"su\.pr|twurl\.nl|snipurl\.com|short\.to|BudURL\.com|" \
                      r"ping\.fm|post\.ly|Just\.as|bkite\.com|snipr\.com|" \
                      r"fic\.kr|loopt\.us|doiop\.com|short\.ie|b23\.ru|" \
                      r"u\.to|j\.mp|buzurl\.com|cutt\.us|u\.bb|yourls\.org|" \
                      r"xib\.me|lnkd\.in|db\.tt|qr\.ae|adf\.ly|bit\.do|" \
                      r"t\.co|lnis\.ru|fur\.ly|cur\.lv|tinyurl\.com)"

def tinyURL(url):
    match = re.search(shortening_services, url)
    if match:
        return 1
    else:
        return 0

# 9.Checking for Prefix or Suffix Separated by (-) in the Domain (Prefix/Suffix)
def prefixSuffix(url):
    if '-' in urlparse(url).netloc:
        return 1            
    else:
        return 0            

# 12.Web traffic (Web_Traffic)
def web_traffic(url):
    return 1  # or 0, depending on what you want as default

# 13.Survival time of domain: The difference between termination time and creation time (Domain_Age)
def domainAge(domain_name):
    creation_date = domain_name.creation_date
    expiration_date = domain_name.expiration_date
    
    if (isinstance(creation_date, str) or isinstance(expiration_date, str)):
        try:
            creation_date = datetime.strptime(creation_date, '%Y-%m-%d')
            expiration_date = datetime.strptime(expiration_date, "%Y-%m-%d")
        except:
            return 1
            
    if ((expiration_date is None) or (creation_date is None)):
        return 1
    elif ((type(expiration_date) is list) or (type(creation_date) is list)):
        return 1
    else:
        ageofdomain = abs((expiration_date - creation_date).days)
        if ((ageofdomain/30) < 6):
            age = 1
        else:
            age = 0
    return age

# 14.End time of domain: The difference between termination time and current time(Domain_End)
def domainEnd(domain_name):
    expiration_date = domain_name.expiration_date
    
    if isinstance(expiration_date, str):
        try:
            expiration_date = datetime.strptime(expiration_date, "%Y-%m-%d")
        except:
            return 1
            
    if (expiration_date is None):
        return 1
    elif (type(expiration_date) is list):
        return 1
    else:
        today = datetime.now()
        end = abs((expiration_date - today).days)
        
    if ((end/30) < 6):
        end = 0
    else:
        end = 1
    return end

# 15. IFrame Redirection (iFrame)
def iframe(response):
    if response is None or isinstance(response, str) or not hasattr(response, "text"):
        return 1
    if re.findall(r"<iframe>|<frameBorder>", response.text):
        return 0
    else:
        return 1

# 16. Checks the effect of mouse over on status bar (Mouse_Over)
def mouseOver(response):
    if response is None or isinstance(response, str) or not hasattr(response, "text"):
        return 1
    if re.findall("<script>.+onmouseover.+</script>", response.text):
        return 1
    else:
        return 0

# 17. Checks the status of the right click attribute (Right_Click)
def rightClick(response):
    if response is None or isinstance(response, str) or not hasattr(response, "text"):
        return 1
    if re.findall(r"event.button ?== ?2", response.text):
        return 0
    else:
        return 1

# 18. Checks the number of forwardings (Web_Forwards)
def forwarding(response):
    if response is None or isinstance(response, str) or not hasattr(response, "history"):
        return 1
    if len(response.history) <= 2:
        return 0
    else:
        return 1

# Function to extract features
def featureExtraction(url, whois=None):
    features = []
    # Address bar based features (10)
    features.append(havingIP(url))
    features.append(haveAtSign(url))
    features.append(getLength(url))
    features.append(getDepth(url))
    features.append(redirection(url))
    features.append(httpDomain(url))
    features.append(tinyURL(url))
    features.append(prefixSuffix(url))

    # Domain based features (4)
    dns = 0
    try:
        if whois:
            domain_name = whois.whois(urlparse(url).netloc)
        else:
            dns = 1
            domain_name = None
    except:
        dns = 1
        domain_name = None

    features.append(dns)
    features.append(web_traffic(url))
    features.append(1 if dns == 1 else domainAge(domain_name))
    features.append(1 if dns == 1 else domainEnd(domain_name))

    # HTML & Javascript based features
    response = None
    try:
        response = requests.get(url, timeout=5)
    except Exception as e:
        # Log the exception if needed
        pass

    features.append(iframe(response))
    features.append(mouseOver(response))
    features.append(rightClick(response))
    features.append(forwarding(response))

    return features
