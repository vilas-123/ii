# -*- coding: utf-8 -*-
import email
import imaplib
# import smtplib
import datetime
# import yagmail
import re,os
import gearman
import json
import traceback
# from unidecode import unidecode
# import requests
# import urllib2
import traceback, base64
from bs4 import BeautifulSoup
from copy import deepcopy
# from email.MIMEMultipart import MIMEMultipart
# from email.MIMEText import MIMEText
# from email.MIMEImage import MIMEImage
# from email.parser import Parser

class AutoRespondToEmail():
    def __init__(self):
        smtp_ssl_host = "imap.gmail.com"
        smtp_ssl_port = 993
        self.server = imaplib.IMAP4_SSL(smtp_ssl_host, smtp_ssl_port)
        print "yo..."
        # self.server = smtplib.SMTP_SSL(smtp_ssl_host, smtp_ssl_port)
        self.username = 'chinmaya@lightinfosys.com'
        self.password = 'beatsAudio#2293'
        self.gm_client = gearman.GearmanClient(["localhost:4730"])


    def getCategorisedNews(self, html, email_date, last_date):
        print "in getCategorisedNews"
        soup = BeautifulSoup(html,"lxml")
        data = soup.find_all('div',{"align":'center'})
        data = data[3:]
        data = data[:-1]
        output = {}
        category = ""
        if os.path.exists('newsletter_mails/'+ last_date + '.json'):
            with open('newsletter_mails/' + last_date + '.json', 'r') as f:
                output = json.load(f)
            os.remove("./newsletter_mails/"+ last_date + ".json")

        for item in data:
            table = item.find('table')
            border = table.get('border', "")
            if border == '0':
                tr_tags = table.find_all('tr')
                for tr in tr_tags:
                    p_tag = tr.find('p',{"align" : "center"})
                    if p_tag:
                # if tr_tag:
                        category = re.sub(r"\s+", " ", p_tag.text.lower().strip())
                        print "category : ",category
                        if category and category not in output:
                            output[category] = []
                        break
            elif border == '1':
                td_tag = table.find('td',{'valign' : 'top'})
                p_tags = td_tag.find_all('p')
                if len(p_tags) == 3 :
                    url = p_tags[-1].find('a')
                    if url:
                        url = url["href"]

                    heading = p_tags[0].text
                    content = p_tags[1].text
                    temp_dict = {
                        "heading" : heading,
                        "text" : content,
                        "url" : url
                    }
                    if output and category:
                        output[category].append(temp_dict)
        # print json.dumps(output, indent = 4)
        # raw_input("======")
        if not os.path.exists('newsletter_mails'):
            os.mkdir('newsletter_mails')
        with open('newsletter_mails/' + email_date + '.json', 'w') as f:
            json.dump(output,f, indent = 4)


    def extractFromEmail(self):
        e_id = ""
        body = ""
        msg_body = ""
        response = {}
        responseJson = {}
        self.server.login(self.username, self.password)

        email_from = []
        body = ""
        email_subject = ""
        self.server.select('INBOX')
        status, data = self.server.search(None,'ALL')
        mail_ids = data[0]

        id_list = mail_ids.split()
        first_email_id = 9022
        latest_email_id = int(id_list[-1])
        if os.path.exists("./newsletter_mails"):
            mail_list = os.listdir("./newsletter_mails")
            if mail_list:
                first_email_id = mail_list[0]
                first_email_id = re.sub(".json", "", first_email_id)
                first_email_id = int(first_email_id.split("_")[-1])

        for i in range(first_email_id ,latest_email_id + 1):
            typ, data = self.server.fetch(i, '(RFC822)' )
            email_data = data[0][1]
            break_flag = False
            msg_html = ""
            msg_text = ""
            print "----------------------", i
            for response_part in data:
                if isinstance(response_part, tuple):
                    email_message = email.message_from_string(response_part[1])
                    email_from = email_message['from']
                    if email_from not in ['marketing.insights <marketing.insights@tatacommunications.com>'] :
                        continue

                    email_date = email_message['date'].split(" ")
                    email_date = " ".join(email_date[:-1])
                    email_date = re.sub(r'[^\w\:]+', ' ', email_date)
                    email_date = re.sub(r'\s+', ' ', email_date).strip()
                    check_date_str = datetime.datetime.strptime(email_date, "%a %d %b %Y %H:%M:%S")

                    mail_list = []
                    last_date = ""
                    check_last_date_str = ""
                    if os.path.exists("./newsletter_mails"):
                        mail_list = os.listdir("./newsletter_mails")
                        if mail_list:
                            last_date = mail_list[0]
                            last_date = re.sub(".json", "", last_date)
                            # last_date = last_date.replace('_', " ")
                            check_last_date_str = datetime.datetime.strptime(" ".join(last_date.split("_")[:-1]), "%a %d %b %Y %H:%M:%S")
                    print "last date: ", last_date

                    if check_last_date_str and check_date_str <= check_last_date_str:
                        continue
                    elif not last_date:
                        last_date = email_date

                    email_subject = email_message['subject']
                    #email_from = email_message['from']
                    # if os.path.exists("./newsletter_mails"):
                    #     mail_list = os.listdir("./newsletter_mails")
                        #mail_list = [os.remove("./newsletter_mails/"+i) for i in mail_list]
                        # mail_list = ["_" + i[1] + "_" + i[2] for i in mail_list]
                        # print json.dumps(mail_list, indent = 4)
                    if "TopX - Daily Newsletter" in email_subject:
                    # if "TopX - Daily Newsletter - 29th Dec.'17" in email_subject:

                        print "Voila !!! got the mail "
                        print 'From : ' + email_from + '\n'
                        print 'Subject : ' + email_subject + '\n'
                        email_date = re.sub(r'[^\w\:]+', ' ', email_date)
                        email_date = re.sub(r'\s+', ' ', email_date)
                        email_date = email_date.replace(' ', "_") + "_" + str(i)
                        last_date = last_date.replace(" ", "_")
                        print 'Date : ' + email_date + '\n'
                        print 'Last Date : ' + last_date + '\n'
                        body_parts = {}
                        body = ""

                        for part in email_message.get_payload():
                            if part.get_content_type() not in body_parts:
                                body_parts[ part.get_content_type() ] = []
                            if isinstance(part.get_payload(),list):
                                body_parts[ part.get_content_type()].extend(part.get_payload())
                            if isinstance(part.get_payload(),str) or isinstance(part.get_payload(),unicode):
                                body_parts[ part.get_content_type()].append(part.get_payload())
                                print "string found... !!!"

                        temp_body_parts = deepcopy(body_parts)
                        if 'multipart/alternative' in temp_body_parts:
                            del temp_body_parts['multipart/alternative']
                        # with open('body_coded.txt','w') as f:
                        #     json.dump(temp_body_parts, f, indent = 4)
                        for part, data in body_parts.iteritems():
                            if part == 'multipart/alternative':
                                for msg_instance in data:
                                    if msg_instance.get_content_type() == 'text/html':
                                        print msg_instance['Content-Transfer-Encoding']
                                        if msg_instance['Content-Transfer-Encoding'] == 'base64':
                                            msg_html = base64.urlsafe_b64decode(msg_instance.get_payload())
                                        elif msg_instance['Content-Transfer-Encoding'] == "quoted-printable":
                                            msg_html = msg_instance.get_payload(decode=1)
                                        self.getCategorisedNews(msg_html, email_date, last_date)
                                    if msg_instance.get_content_type() == 'text/plain':
                                        msg_text = base64.urlsafe_b64decode(msg_instance.get_payload())



                        print "*"*30
                        # print "msg_html", msg_html
                        print "*"*30

                        #break_flag = True
                        #break
            #if break_flag:
                #break
            # if break_flag:
            #     # temp_body_parts = deepcopy(body_parts)
            #     # if 'multipart/alternative' in temp_body_parts:
            #     #     del temp_body_parts['multipart/alternative']
            #     # with open('body_decoded.txt','w') as f:
            #     #     json.dump(temp_body_parts, f , indent = 4)
            #     from_addr = "rahul@lightinfosys.com"
            #     to_addr = "rahul@lightinfosys.com"
            #     self.yag = yagmail.SMTP(self.username, self.password)
            #     msgRoot = MIMEMultipart()
            #     msgRoot['Subject'] = 'test message Newsletter'
            #     msgRoot['From'] = from_addr
            #     msgRoot['To'] = to_addr
            #     msgRoot.preamble = 'This is a multi-part message in MIME format.'
            #     msg_html = msg_html.replace("cid:image005.png@01D363A6.C5DBE580", "data:image/gif;base64" + body_parts["image/png"][0])
            #     # msgAlternative = MIMEMultipart('alternative')
            #     # msgRoot.attach(msgAlternative)
            #
            #     # msgText = MIMEText(msg_text)
            #     msgText = MIMEText(msg_html)
            #     msgRoot.attach(msgText)
            #     # msgText = MIMEText(msg_html, 'html')
            #     # msgAlternative.attach(msgText)
            #
            #     # fp = open('test.jpg', 'rb')
            #     msgImage = MIMEImage(base64.b64decode(body_parts["image/png"][0]))
            #     # fp.close()
            #     print "+"*30
            #     print body_parts["image/png"][0]
            #     print "+"*30
            #     # Define the image's ID as referenced above
            #     msgImage.add_header('Content-ID', '')
            #     msgRoot.attach(msgImage)
            #     self.yag.send("rahul@lightinfosys.com", subject = "Test newsletter 21-Nov-17", contents = msg_html)
            #     self.yag.close()
            #     print "email sent... !!!"
                # break

        self.server.close()
        self.server.logout()

if __name__ == '__main__':
    obj = AutoRespondToEmail()
    # obj.extractFromEmail()

    # with open('current_html.txt','r') as f:
    #     html = f.read()
    # obj.getCategorisedNews(html)

#ssh azureuser@workappsinc.cloudapp.net
# dir : /mountdisk/emailDaemon
