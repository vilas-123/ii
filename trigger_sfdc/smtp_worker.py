import json
import gearman
import smtplib
import traceback
from unidecode import unidecode
from email.header import Header
from email.utils import formataddr
from email.MIMEText import MIMEText
from email.MIMEImage import MIMEImage
from email.MIMEBase import MIMEBase
from email import encoders
from email.MIMEMultipart import MIMEMultipart

class SMTPWorker(object):
    def __init__(self):
        self.gm_worker = gearman.GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("smtp_mailer_worker", self.main)

        # Switch fromaddr on Tata Server
        self.fromaddr = "asmi.marketing.insights@gmail.com"
        # self.fromaddr = "no-reply@tatacommunications.com"
        self.login()


    def login(self):
        try:
            # Switch SMTP relay on Tata Server
            # self.server = smtplib.SMTP('p44relay.vsnl.co.in', 25)
            self.server = smtplib.SMTP_SSL('smtp.googlemail.com', 465)
            self.server.login(self.fromaddr, "TAta12#$")
            print "LOGGED IN"
        except Exception:
            print "Login Error : ",traceback.format_exc()

    def logout(self):
        try:
            self.server.quit()
            print "LOGOUT"
        except Exception:
            print "FAILED TO LOGOUT",traceback.format_exc()

    def reLoginStatus(self):
        try:
            status = self.server.noop()[0]
            if not (status == 250):
                print "SESSION TIMEOUT"
                self.login()
                print "ACTIVE SESSION"
            else: print "ACTIVE SESSION"
        except Exception:
            print '\n\n """IMPORTANT""" Error on Sending'

    def mailStructure(self, toaddrs_dict, mailer, subject, image_dict, attachment_dict):
        text = ""
        if mailer:
            try:
                msg = MIMEMultipart()
                msg["From"] = formataddr((str(Header('ASMI', 'utf-8')), self.fromaddr))
                msg['To'] = ", ".join(toaddrs_dict["to"])
                if toaddrs_dict["cc"]:
                    msg["cc"] = ", ".join(toaddrs_dict["cc"])
                msg['Subject'] = subject
                msg.attach(MIMEText(str(unidecode(mailer)), 'html'))
                for k,v in image_dict.iteritems():
                    fp = open(v, 'rb')
                    msgImage = MIMEImage(fp.read())
                    fp.close()
                    # Define the image's ID as referenced above
                    msgImage.add_header('Content-ID', '<'+k+'>')
                    msg.attach(msgImage)
                for k,v in attachment_dict.iteritems():
                    fp = open(v, 'rb')
                    msgAttach = MIMEBase('application', 'octet-stream')
                    msgAttach.set_payload((fp).read())
                    fp.close()
                    encoders.encode_base64(msgAttach)
                    msgAttach.add_header('Content-Disposition', "attachment; filename= %s" % k)
                    msg.attach(msgAttach)
                text = msg.as_string()
            except Exception:
                print "Error in Mail Struture : ",traceback.format_exc()
        return text

    def mailNewsletter(self,email_id,text):
        status = False
        try:
            if isinstance(email_id,list) and email_id and isinstance(email_id[0],list):
                email_id = sum(filter(None, email_id),[])
            if email_id and text:
                print "Notified to : ",email_id
                self.reLoginStatus()
                self.server.sendmail(self.fromaddr, email_id, text)
                if not set(email_id).intersection(set(["vishwvir@lightinfosys.com","chinmaya@lightinfosys.com","shashank@lightinfosys.com"])):
                    print "-----Copy To :", ["vishwvir@lightinfosys.com"]
                    self.server.sendmail(self.fromaddr, "vishwvir@lightinfosys.com", text)
            else:
                print "Skipped : ",email_id
                self.server.sendmail(self.fromaddr, "vishwvir@lightinfosys.com", self.mailStructure(email_id,"MAIL NOT SENT TO :"+ str(email_id),[],{},{}))
                status = True
        except Exception as e :
            status = True
            print "Error in mailNewsletter:\n", traceback.format_exc()
        return status

    def main(self,g_j,g_d):
        data = {"html_txt": "", "toaddrs_dict": {}, "subject": ""}
        data = json.loads(g_d.data)
        image_dict = data.get("image_dict",{})
        attachment_dict = data.get("attachment_dict",{})
        print "SUBSCRIBED NEWSLETTER REQUEST.........."
        self.login()
        try:
            if data["html_txt"]:
                text = self.mailStructure(data["toaddrs_dict"],data["html_txt"], data["subject"], image_dict, attachment_dict)
                miss_newsletter = self.mailNewsletter([data["toaddrs_dict"]["to"],data["toaddrs_dict"]["cc"]],text)
                if miss_newsletter:
                    print "MISSED TO NOTIFY :",str(data["toaddrs_dict"])
            print "---------------"
        except Exception:
            print "EXCEPTION IN NLINTERFACE : ",traceback.format_exc()
        self.logout()
        return ""

if __name__ == '__main__':
    obj = SMTPWorker()
    obj.gm_worker.work()
