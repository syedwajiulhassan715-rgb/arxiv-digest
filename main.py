import requests
import hashlib
import json
import time
import os
import xml.etree.ElementTree as ET 
from bs4 import BeautifulSoup
from email.mime.text import MIMEText
import smtplib
from datetime import datetime, timedelta
from dotenv import load_dotenv

import urllib.parse

#load the .env file into memory so os.environ.get() can read it 
load_dotenv()


#constant values
QUERY = "Agentic AI"
MAX_RESULTS = 10
#func1
def fetch_papers(query, days_back=1):
    #calculates yesterday's date
    yesterday = datetime.now() - timedelta(days=days_back)
    date_str = yesterday.strftime("%Y%m%d")

    #Now arcxiv API url query seaches title author etc
    url = (
    f"https://export.arxiv.org/api/query"
    f"?search_query=all:{urllib.parse.quote(query)}"
    f"&start=0"
    f"&max_results={MAX_RESULTS}"
    f"&sortBy=submittedDate"
    f"&sortOrder=descending"
    )
    #attemp+ timeout if no response 
    try:
        response = requests.get(url, timeout=10)
        #raises for status check if it is 4xx or 5xx raise HTTPError automatically
        response.raise_for_status()

    except requests.exceptions.Timeout:
        print("TIMEOUT: Arxiv did not respond within 10 seconds")
        return None
        
    except requests.exceptions.ConnectionError:
        print("CONNECTION ERROR: Check your internet connection")
        return None

    except requests.exceptions.HTTPError as e:
        #server responds but with an error code (404,500 etc)
        print(f"HTTP ERROR: Arxiv returned {e}")
        return None
    
    return parse_papers(response.text)
    

    #now we are going to parse xml intp readab;e text 
#2
def parse_papers(xml_text):
     
    namespace = {"atom": "http://www.w3.org/2005/Atom"}
        #Arxiv XML uses a namespace prefix "atom:"
        #without this dict, findall ("entry") finds nothing
    namespace = {"atom": "http://www.w3.org/2005/Atom"}

        # Parse the XML string into a navigable tree structure 
        #wrapped in try/except because malformed XML will crash without it

    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        print("ERROR: could not parse Arxiv response - malformed XML")
        return None

        #find all entry elements
    entries = root.findall("atom:entry", namespace)

        #if arxiv returns no result then we will tell the user instead pf sending blank mail
    if not entries:
        return "No new papers found for this query."

    papers = []

    for entry in entries:
            #.text gets the text inside  the XML tag
            #.strip() removes leading and trailing whitespaces

            title = entry.find("atom:title", namespace).text.strip()
            summary = entry.find("atom:summary", namespace).text.strip()
            link = entry.find("atom:id", namespace).text.strip()


         # [:300] = first 300 characters only
        # Enough to understand the paper, not enough to replace reading it
        # "..." signals to the reader that the summary continues
            paper = (
                 f"TITLE: {title}\n\n"
                f"SUMMARY: {summary[:300]}...\n\n"
                f"LINK: {link}\n"
            )
            papers.append(paper)

            # "─" * 60 creates a visual divider line 60 characters wide
            # \n adds blank lines around it for spacing
            # .join() puts this divider between every paper in the list
    divider = "\n" + "─" * 60 + "\n\n"
    return divider.join(papers)
    


        #3 sending email via gmail SMTP
def send_email(content, recipient): 
    #Reading credential from environment variables, never from code
    #.get() returns silently None if the variable does not exists 
    email_address = os.environ.get('EMAIL_ADDRESS')
    email_password = os.environ.get('EMAIL_PASSWORD')

    #now it will stop immediately if credentials are missing 
    if not email_address or not email_password:
        print('ERROR: EMAIL_ADDRESS or EMAIL_PASSWORD missing from .env')
        return False 

    #stops if recipient is missing 
    if not recipient: 
        print("ERROR: RECIPIENT_EMAIL missing from .env")
        return False

    #subject line with today's date 
    subject = f"Arxiv Digest - {datetime.now().strftime('%B %d, %Y')}"


    #MIME creates the email object
    msg = MIMEText(content, "plain", "utf-8")
    msg["Subject"] = subject
    msg["From"] = email_address
    msg["To"]  = recipient

    try:
        with smtplib.SMTP("smtp.gmail.com", 587) as server:

        #starttls() encrypts the connection
            server.starttls()
            server.login(email_address, email_password)
            server.sendmail(email_address, recipient, msg.as_string())
                #return true only if the send mail completed without exceptions
        return True

    except smtplib.SMTPAuthenticationError:
        print(f"ERROR: Email failed to send : check your password")
        return False
    except smtplib.SMTPException as e:
        print(f"ERROR: Email failed to send: {e}")
        return False



            #4 Main runner 
            # Orchestrate the full flow and report results
def run_digest():
    print(f"Starting Arxiv Digest - {datetime.now().strftime('%B %d, %Y %H:%M')}")
    print(f"Query: '{QUERY}'")

    #1 fetch and parse papers
    papers = fetch_papers(QUERY)

    #if failed paper is none
    if papers is None:
        print("Digest absorted- could not fetch papers.")
        return

    recipient = os.environ.get("RECIPIENT_EMAIL")

    success = send_email(papers, recipient)

    if success:
        print(f"Digest sent successfully to {recipient}")
    else:
        print("Digest failed - check errors above.")     

#next impro

            
if __name__ == "__main__":
    run_digest()
                
