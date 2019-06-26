import re
import os
import json
import gearman
import smtplib
import datetime
import requests
import traceback
import socket
from unidecode import unidecode
from email.MIMEText import MIMEText
from email.MIMEImage import MIMEImage
from email.mime.base import MIMEBase
from email.MIMEMultipart import MIMEMultipart
from email.header import Header
from email.utils import formataddr
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm
from email import encoders


class CoverageExcelEmail(object):
    def __init__(self):
        print ("CoverageExcelEmail working ")
        with open("./web/config.json") as filename: self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names: self.worker_names = json.load(worker_names)
        self.server_path = 'http://'+str(self.config["serverip"])+":"+ str(self.config["serverport"])+"/"
        self.telegram_alarm = TelegramAlarm()
        self.gm_worker = gearman.GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("excel_email_responder", self.ExcelInterface)
        # Switch fromaddr on Tata Server
        self.fromaddr = "asmi.marketing.insights@gmail.com"
        # self.fromaddr = "no-reply@tatacommunications.com"
        print "Waiting For Requests............"

    def telegramAlert(self,error):
        try:
            error_dict = {"worker_name" : "newsletter_html_worker", "error_desc" : str(error)}
            if self.config["production_server"] : self.telegram_alarm.telegramAlert(error_dict)
        except Exception:
            print "TELEGRAM ALARM ERROR : ",traceback.format_exc()

    def login(self):
        try:
            # Switch SMTP relay on Tata Server
            # self.server = smtplib.SMTP('p44relay.vsnl.co.in', 25)
            self.server = smtplib.SMTP_SSL('smtp.googlemail.com', 465)
            self.server.login(self.fromaddr, "TAta12#$")
            print "LOGGED IN"
        except Exception:
            print "Login Error : ",traceback.format_exc()
            self.telegramAlert(str(traceback.format_exc()))

    def logout(self):
        try:
            self.server.quit()
            print "LOGOUT"
        except Exception:
            print "FAILED TO LOGOUT",traceback.format_exc()

    def mailStructure(self,email_id,excel_path):
        text = ""
        if excel_path:
            try:
                msg = MIMEMultipart()
                msg["From"] = formataddr((str(Header('ASMI', 'utf-8')), self.fromaddr))
                msg['To'] = email_id
                msg['Subject'] = "Coverage Report"
                part = MIMEBase('application', "octet-stream")
                with open(excel_path, 'rb') as file_e:
                    part.set_payload(file_e.read())
                encoders.encode_base64(part)
                part.add_header('Content-Disposition',
                                'attachment; filename="{}"'.format(os.path.basename(excel_path)))
                body = str("Hi there,\n\n Please find attached coverage report for uploaded accounts.")
                msg.attach(MIMEText(body,'plain'))
                msg.attach(part)
                text = msg.as_string()
            except Exception:
                print "Error in Mail Struture : ",traceback.format_exc()
                self.telegramAlert(str(traceback.format_exc()))
                file_e.close()
        return text

    def mailCoverageExcel(self,email_id,text):
        status = False
        try:
            if email_id and text:
                print "Notified to : ",email_id
                self.reLoginStatus()
                self.server.sendmail(self.fromaddr, email_id, text)
                if email_id not in ["vishwvir@lightinfosys.com","chinmaya@lightinfosys.com","shashank@lightinfosys.com"]:
                    print "-----Copy To :", ["vishwvir@lightinfosys.com","pavan@lightinfosys.com"]
                    self.server.sendmail(self.fromaddr, "vishwvir@lightinfosys.com", text)
                    self.server.sendmail(self.fromaddr, "pavan@lightinfosys.com", text)
                    
            else:
                print "Skipped : ",email_id
                self.server.sendmail(self.fromaddr, "vishwvir@lightinfosys.com", self.mailStructure(email_id,"MAIL NOT SENT TO : "+email_id))
                status = True
        except Exception as e :
            status = True
            print traceback.format_exc()
            self.telegramAlert(str(traceback.format_exc()))
        return status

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
            self.telegramAlert(str(traceback.format_exc()))

    def ExcelInterface(self,g_j,g_d):
        excel_sheet = json.loads(g_d.data)
        email_id_list = excel_sheet.get('recipient_email',[])
        excel_sheet_path = excel_sheet.get('path','')
        print "Coverage Excel Request..........",email_id_list
        self.login()
        try:
            for email_id in email_id_list:
                miss_excel = True
                if excel_sheet_path:
                    text = self.mailStructure(email_id,excel_sheet_path)
                    miss_excel = self.mailCoverageExcel(email_id,text)
                if miss_excel:
                    print "MISSED TO NOTIFY :",str(email_id)
            print "---------------"
        except Exception:
            print "EXCEPTION IN ExcelInterface : ",traceback.format_exc()
        self.logout()
        return ""

if __name__ == '__main__':
    excel_obj = CoverageExcelEmail()
    excel_obj.gm_worker.work()
