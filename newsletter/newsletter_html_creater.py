import re
import os
import json
import gearman
import smtplib
import datetime
import requests
import traceback
from email.MIMEText import MIMEText
from email.MIMEImage import MIMEImage
from email.MIMEMultipart import MIMEMultipart
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm


class HtmlCreater(object):
    def __init__(self):
        print ("HtmlCreater working ")
        with open("./web/config.json") as filename: self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names: self.worker_names = json.load(worker_names)
        self.server_path = 'http://'+str(self.config["serverip"])+":"+ str(self.config["serverport"])+"/"
        self.telegram_alarm = TelegramAlarm()
        self.gm_worker = gearman.GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("newsletter_html_worker", self.nlInterface)
        self.gm_worker.register_task("tata_analyst_newsletter_html", self.analystInterface)
        self.fromaddr = "asmi.marketing.insights@gmail.com"
        print "Waiting For Requests............"


    def telegramAlert(self,error):
        try:
            error_dict = {"worker_name" : "newsletter_html_worker", "error_desc" : str(error)}
            if self.config["production_server"] : self.telegram_alarm.telegramAlert(error_dict)
        except Exception:
            print "TELEGRAM ALARM ERROR : ",traceback.format_exc()

    def login(self):
        try:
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

    def intentPath(self,e_n):
        intent_path = ""
        if e_n["company_id"] :                
                intent_chart_path = "docs/All/"+e_n["company_id"]+"/intent_chart.png"
                if os.path.exists("web/"+ intent_chart_path):
                     intent_path = self.server_path + intent_chart_path
        return intent_path
            
    def changeStructure(self, data):
        news_json = {}
        company_names = []
        try:
            company_names = filter(None,map(lambda x: x["company_name"] if "company_name" in x else "" , data))
            for each_dict in data:
                for key, value in each_dict["news"].items():
                    # temp = map(lambda x:{"news":x,"company_id":each_dict["company_id"], "news_related_to":each_dict["company_name"],"intent_chart_path":self.intentPath(each_dict)}, filter(None,value))
                    temp = map(lambda x:{"company_domain":each_dict["company_domain"],"news":x,"company_id":each_dict["company_id"], "news_related_to":each_dict["company_name"],"intent_chart_path":self.intentPath(each_dict)}, filter(None,value))
                    if key in news_json:
                        news_json[key].extend(temp)
                    else:
                        news_json[key] = temp
        except Exception:
            print "-------IMPORTANT-------",traceback.format_exc()
            self.telegramAlert(str(traceback.format_exc()))
            
        return news_json,company_names
    
    def exists(self,path):
        status = False
        try:
            r = requests.get(path)
            if r.status_code == requests.codes.ok : status = True
        except Exception:
            pass
        return status
    
    def createHtml(self, json_data, company_names):
        add_category = """
        <div align="center">
        <table class="m_1204201370749609083MsoNormalTable" border="0" cellspacing="0" cellpadding="0" width="750" style="width:562.5pt;background:white">
        <tbody>
          <tr>
            <td style="padding:0in 0in 0in 0in">
              <p class="MsoNormal"><span style="font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;">&nbsp;<u></u><u></u></span></p>
            </td>
            <td width="782" colspan="2" style="width:586.5pt;padding:0in 0in 0in 0in">
              <p class="MsoNormal">&nbsp;<u></u><u></u></p>
            </td>
          </tr>
          <tr>
            <td style="padding:0in 0in 0in 0in">
              <p class="MsoNormal"><span style="font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;"><img width="17" height="34" id="m_1204201370749609083_x0000_i1027" src="https://ci4.googleusercontent.com/proxy/TX4fpP07If3-DpX78eQg13a-N-HI2sRQ9zY6dQOz4wTMjpq-ybEZgsjAXpX9PVFmZnaEdvOZiDlqEPrEeo7DQtmQwFeQS0afygFzIioBz-3fh8W1mE0o-QDuazUT6efB1GZR-g1ZXqljJAQAVID_5ZkooNcgFN1WMe-3xZ4=s0-d-e1-ft#https://gallery.mailchimp.com/bc2f3f778d5a441f3107caa05/images/c1dab234-e3d7-4372-a1e3-66a6f3f5352b.png" alt="https://gallery.mailchimp.com/bc2f3f778d5a441f3107caa05/images/c1dab234-e3d7-4372-a1e3-66a6f3f5352b.png" class="CToWUd"><u></u><u></u></span></p>
            </td>
            <td width="100%" style="width:100.0%;background:#b0bc25;padding:0in 0in 0in 0in">
              <p align="center" style="margin:0in;margin-bottom:.0001pt;text-align:center"><b><span style="font-size:10.0pt;font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;;color:white"> {}<u></u><u></u></span></b></p>
            </td>
            <td style="padding:0in 0in 0in 0in">
              <p class="MsoNormal"><span style="font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;"><img width="17" height="34" id="m_1204201370749609083_x0000_i1028" src="https://ci5.googleusercontent.com/proxy/akdo0fC2VwAQR80gDC0F6gjqx1BJfLeAMb-rrwQjLlUJ9PgEL1e-iPYqwJvLjTBEe-SM7IJFqU5GYcIbnDPBEv5aGSI1UKLNKt5ChmEzOzz7k_cEB29RMpdYGX0Y91Z6erRMOaLkC_qqBz__t77HxEB1Xb926wjfcdWtJJA=s0-d-e1-ft#https://gallery.mailchimp.com/bc2f3f778d5a441f3107caa05/images/8a3f7fbb-6439-4b5b-87a5-232349b42df9.png" alt="https://gallery.mailchimp.com/bc2f3f778d5a441f3107caa05/images/8a3f7fbb-6439-4b5b-87a5-232349b42df9.png" class="CToWUd"><u></u><u></u></span></p>
            </td>
          </tr>
          <tr>
            <td style="padding:0in 0in 0in 0in">
              <p class="MsoNormal"><span style="font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;">&nbsp;<u></u><u></u></span></p>
            </td>
            <td style="padding:0in 0in 0in 0in"></td>
            <td style="padding:0in 0in 0in 0in"></td>
          </tr>
          </tbody>
        </table>
        </div>
        """
        add_contents_for_category = """
          <p class="MsoNormal"><span style="font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;;display:none"><u></u>&nbsp;<u></u></span></p>
          <div align="center">
              <table class="m_1204201370749609083MsoNormalTable" border="1" cellspacing="0" cellpadding="0" width="740" style="width:555.0pt;background:white;border:none;border-bottom:solid #cccccc 1.0pt">
                <tbody>
                  <tr>
                    <td width="149" style="width:111.85pt;border:none;padding:0in 0in 0in 0in">
                      <p class="MsoNormal"><span style="font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;">&nbsp;<u></u><u></u></span></p>
                    </td>
                    <td width="591" colspan="2" style="width:443.25pt;border:none;padding:0in 0in 0in 0in">
                      <p class="MsoNormal">&nbsp;<u></u><u></u></p>
                    </td>
                  </tr>
                  <tr style="height:70pt">
                    <td width="100" style="width:111.85pt;border:solid #cccccc 1.0pt;padding:0in 0in 0in 0in;height:105.0pt">
                      <p class="MsoNormal" align="center" style="text-align:center"><span style="font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;;color:#1f497d"><img border="0" width="120" height="75" id="m_1204201370749609083_x0000_i1030" src="{}" alt="Image could not be loaded" class="CToWUd"></span><span style="font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;"><u></u><u></u></span></p>
                    </td>
                    <td width="17" style="width:12.65pt;border:none;padding:0in 0in 0in 0in;height:105.0pt">
                      <p class="MsoNormal"><span style="font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;">&nbsp;<u></u><u></u></span></p>
                    </td>
                    <td width="574" valign="top" style="width:430.5pt;border:none;padding:0in 0in 0in 0in;height:105.0pt">
                      <p><span style="font-size:10.0pt;font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;;color:#3d86c6"> {}<u></u><u></u></span></p>
                     <p><span class="m_1204201370749609083MsoHyperlink"><b><span style="font-size:9.0pt;font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;;color:#3d86c6;text-decoration:none"><a href="{}"target="_blank" data-saferedirecturl=""><span style="color:#3d86c6;text-decoration:none">View
                       more</span></a></span></b></span><span style="font-size:9.0pt;font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;"><u></u><u></u></span></p>
                    </td>
                  </tr>
                  <tr>
                    <td width="149" style="width:111.85pt;border:none;padding:0in 0in 0in 0in">
                      <p class="MsoNormal"><span style="font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;">&nbsp;<u></u><u></u></span></p>
                    </td>
                    <td width="17" style="width:12.65pt;border:none;padding:0in 0in 0in 0in"></td>
                    <td width="574" style="width:430.5pt;border:none;padding:0in 0in 0in 0in">
                    {}
                    </td>
                  </tr>
                </tbody>
              </table>
          </div>

        """

        html_end = """
                    </tbody>
                  </table>
              </div>

            <p class="MsoNormal"><span style="font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;"><u></u>&nbsp;</span></p>
            <p class="MsoNormal"><span style="font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;"><u></u>&nbsp;<u></u></span></p>
          </div>
          </body>
        </html>

        """
        asmi_logo = self.server_path +"images/icon1.png"
        tata_logo = 'https://logo.clearbit.com/tatacommunication.com'
        html_head = """<!DOCTYPE html>
        <html lang="en">
        <head>
          <title>Bootstrap Example</title>
          <meta charset="utf-8">
          <meta name="viewport" content="width=device-width, initial-scale=1">
          <link rel="stylesheet" href="https://maxcdn.bootstrapcdn.com/bootstrap/3.3.7/css/bootstrap.min.css">
          <script src="https://ajax.googleapis.com/ajax/libs/jquery/3.2.1/jquery.min.js"></script>
          <script src="https://maxcdn.bootstrapcdn.com/bootstrap/3.3.7/js/bootstrap.min.js"></script>
        </head>
        <body>

        <div class="container">
          <div bgcolor="#D8E7F4" lang="EN-US" link="blue" vlink="purple">
            <div class="adM">
            </div>
            <div class="m_1204201370749609083WordSection1"><div class="adM">
            </div>
            <div align="center">
              <div class="adM">
              </div>

                <table class="m_1204201370749609083MsoNormalTable" border="0" cellspacing="0" cellpadding="0" width="820" style="width:615.0pt;background:white">
                  <tbody>

                    <div align="center">
                  <table class="m_1204201370749609083MsoNormalTable" border="0" cellspacing="0" cellpadding="0" width="820" style="width:615.0pt;background:#3d86c6">
                    <tbody>
                      <tr>
                        <td style="padding:0in 15.0pt 0in 15.0pt">
                          <div align="center">
                              <table class="m_1204201370749609083MsoNormalTable" border="0" cellspacing="0" cellpadding="0" width="778" style="width:583.5pt;background:#3d86c6">
                                <tbody>
                                  <tr style="height:94.15pt">
                                    <td width="190" style="width:142.5pt;padding:0in 15.0pt 0in 15.0pt;height:94.15pt">
                                      <p class="MsoNormal" align="center" style="text-align:center"><span style="font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;;color:#1f497d"><img width="200" height="140" id="m_1204201370749609083_x0000_i1025" src='"""+tata_logo+"""' alt="tata_logo" class="CToWUd"></span><span style="font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;"><u></u><u></u></span></p>
                                    </td>
                                    <td width="404" style="width:303.0pt;padding:0in 15.0pt 0in 15.0pt;height:94.15pt">
                                      <p class="MsoNormal" align="center" style="text-align:center"><span style="font-size:1.0pt;font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;"><u></u>&nbsp;<u></u></span></p>
                                      <p class="MsoNormal"><span style="font-size:1.0pt;font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;"><u></u>&nbsp;<u></u></span></p>
                                      <p class="MsoNormal"><span style="font-size:20px;color:#fff;font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;"><u>ASMI ACCOUNT -  NEWSLETTER <br/></u>"""+datetime.datetime.now().strftime("%a, %d %b %Y")+"""<u></u></span></p>
                                    </td>
                                    <td width="184" style="width:138.0pt;padding:0in 15.0pt 0in 15.0pt;height:94.15pt">
                                      <p class="MsoNormal" align="center" style="text-align:center"><span style="font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;;color:#1f497d"><img width="125" height="50" id="m_1204201370749609083_x0000_i1025" src='"""+asmi_logo+"""' alt="asmi_logo" class="CToWUd"></span><span style="font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;"><u></u><u></u></span></p>
                                    </td>
                                  </tr>
                                </tbody>
                              </table>
                          </div>
                        </td>
                      </tr>
                    </tbody>
                  </table>
                  </div>
        """
        html_mid = ""
        list_count = 0
        intent_charts_list = list()
        link_flag = False
        html_flag = False
        news_flag = False
        link_list = []
        link_div_old = '''
        <p style ="float: right;margin-right: 5px;margin-top: 10px;">For more information about {} please visit our bot at <a href="asmiuat.com/bot?companyId={}&tabName=recent_development" >ASMI</a></p>
        '''
        intent_div = '''

        <table class="m_-2014596343659881558m_1204201370749609083MsoNormalTable" border="0" cellspacing="0" cellpadding="0" width="750" style="width:562.5pt;background:white">
        <tbody>
          <tr>
            <td width="100%" style="background:#3d86c6;">
              <p align="center" style="margin:0in;margin-bottom:.0001pt;text-align:center"><b><span style="font-size:10.0pt;font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;;color:white">Know what employees of {} are searching for <u></u></span></b></p>
            </td>
          </tr>
          </tbody>
        </table>
        '''
        image_div = '''
        <table class="m_-2014596343659881558m_1204201370749609083MsoNormalTable" border="0" cellspacing="0" cellpadding="0" width="750" style="width:562.5pt;background:white">
        <tbody>
          <tr>
            <td width="100%" >
              <p align="center" style="margin:0in;margin-bottom:.0001pt;text-align:center">{}</p>
            </td>
          </tr>
          <tr>
            <td width="100%" >
              <p style ="float: right;margin-right: 75px;margin-top: 10px;">For more information about {} please visit our bot at <a href="asmiuat.com/bot?companyId={}&tabName=recent_development" >ASMI</a></p>
            </td>
          </tr>
          </tbody>
        </table>
        '''
        try:
            for each_key in json_data.keys():
                link_flag = False
                intent_image_html = []
                html_mid = html_mid + add_category.format(str(each_key))
                for each_value in json_data[each_key]:
                    news_flag = False
                    link_found = False
                    v_l = re.search(r"(.*)\s?[Ss]ource\s?\:\s?(.*)",each_value["news"])
                    if v_l: v_l = v_l.groups()
                    value = v_l[0] if v_l else ""
                    link = str(v_l[1]).strip() if v_l else ""
                    if link and link.startswith("//") and len(link)>1:
                        link = link[2:]
                    # image_link = "https://logo.clearbit.com/"+each_value["news_related_to"].split()[0]+".com"
                    image_link =  (self.server_path + str(each_value["company_domain"])) if each_value["company_domain"] else "https://logo.clearbit.com/"+each_value["news_related_to"].split()[0]+".com"
                    if value and link and image_link : news_flag = True; html_flag = True
                    # print each_value["news_related_to"], " >>>>>>>>>>>>>>>> ID >>>>>>>>>> ", each_value["company_id"]
                    if not each_value.get('intent_chart_path','') and not self.exists(each_value.get('intent_chart_path','')) and each_value.get("company_id","") not in link_list :
                        link_div = link_div_old.format(each_value.get("news_related_to", ""), each_value.get("company_id",""))
                        link_list.append(each_value["company_id"])
                        link_found = True

                    if news_flag :
                        html_mid = html_mid + add_contents_for_category.format(image_link, value.encode('utf-8'), link, link_div if link_found else "")
                        list_count += 1
                        link_found = False
                    if list_count == 5 : link_flag = True


                    intent_chart = [each_value.get('intent_chart_path',''), each_value.get('news_related_to', ''), each_value.get('company_id','')]
                    # print self.exists(intent_chart[0]),"--->",intent_chart

                    if self.exists(intent_chart[0]) and all(intent_chart) and intent_chart not in intent_charts_list :
                        intent_image_html.append(intent_chart)
                        intent_charts_list.append(intent_chart)

                if intent_image_html:
                    html_mid = html_mid + '<p class="MsoNormal"><span style="font-family:&quot;Trebuchet MS&quot;,&quot;sans-serif&quot;;display:none"><u></u>&nbsp;<u></u></span></p><div align="center">'
                    for intent_image in intent_image_html:
                        html_mid = html_mid + intent_div.format(intent_image[1])
                        html_mid = html_mid + image_div.format('<img src="'+intent_image[0].encode('utf-8')+'" alt="" style="width:400px">', intent_image[1],intent_image[2])
                    html_mid = html_mid + '</div >'

            if not link_flag and list_count<5: html_mid=html_mid + '<p style ="float: right;margin-right: 75px;margin-top: 10px;">For more information please visit our bot at <a href="asmiuat.com/bot?companyId=b3JhY2xlIGNvcnBvcmF0aW9uIGphcGFuX21pbmF0by1rdV9qYXBhbg==" >ASMI</a></p>'
        except Exception:
            print "EXCEPTION :", traceback.format_exc()
            self.telegramAlert(str(traceback.format_exc()))

        if html_flag : html = html_head + html_mid + html_end
        else :
            print("No News To Send..........")
            html=""
        return html
    
    
    def mailStructure(self,email_id,newsletter,company_names):
        text = ""
        if newsletter:
            try:    
                msg = MIMEMultipart()
                msg['To'] = email_id
                msg['Subject'] = "Asmi Accounts Newsletter Mail for " +", ".join(company_names[:-1]) + " and "+ str(company_names[-1]) if company_names else "NEWSLETTER MAIL"
                msg.attach(MIMEText(newsletter, 'html'))
                text = msg.as_string()
            except Exception:
                print "Error in Mail Struture : ",traceback.format_exc()
                self.telegramAlert(str(traceback.format_exc()))
        return text
    
    def mailNewsletter(self,email_id,text):
        status = False
        try:
            if email_id and text:
                print "Notified to : ",email_id
                self.reLoginStatus()
                self.server.sendmail(self.fromaddr, email_id, text)
            else:
                print "Skipped to : ",email_id
                text = "MAIL NOT SENT TO :"+ str(email_id)
                status = True
        except Exception as e :
            status = True
            self.telegramAlert(str(traceback.format_exc()))
        return status
    
    def reLoginStatus(self):
        try:
            status = 0
            try:
                status = self.server.noop()[0]
            except Exception:
                status = 0
            if not (status == 250):
                print "SESSION TIMEOUT"
                self.login()
                print "ACTIVE SESSION"
            else: print "ACTIVE SESSION"
        except Exception:
            print '\n\n """IMPORTANT""" Error on Sending'
            self.telegramAlert(str(traceback.format_exc()))
    
    def nlInterface(self,g_j,g_d):
        subscribed_news = json.loads(g_d.data)
        print "SUBSCRIBED NEWSLETTER REQUEST.........."
        self.login()
        try:
            for email_id,newsletter in subscribed_news.items():
                miss_newsletter = True
                if newsletter:
                    newsletter_,company_names = self.changeStructure(newsletter)
                    html_newsletter = self.createHtml(newsletter_,company_names)
                    try:    
                        Html_file= open("newsletter/"+str(email_id)+".html","w")
                        Html_file.write(html_newsletter)
                        Html_file.close()
                    except Exception:
                        print "Error During Saving Html_file",traceback.format_exc()
                    text = self.mailStructure(email_id,html_newsletter,company_names)
                    miss_newsletter = self.mailNewsletter(email_id,text)
                if miss_newsletter:
                    print "MISSED TO NOTIFY :",str(email_id)
            print "---------------"
        except Exception:
            print "EXCEPTION IN NLINTERFACE : ",traceback.format_exc()
        self.logout()
        return ""
    
    def analystInterface(self,g_j,g_d):
        analyst_news = json.loads(g_d.data)
        print "ANALYST NEWSLETTER REQUEST.........."
        recipients = analyst_news["recipients"]
        newsletter = analyst_news["news"]
        preview = analyst_news.get("preview",False)
        miss_newsletter = []
        newsletter,company_names = self.changeStructure(newsletter)
        self.login()
        if preview:
            print "SOCKET CALL TO PREVIEW"
        else:
            html_newsletter = self.createHtml(newsletter,company_names)
            miss_newsletter = filter(None,map(lambda email_id: self.mailNewsletter(email_id,self.mailStructure(email_id,html_newsletter,company_names)),recipients))
        if miss_newsletter or not newsletter:
            print "MISSED TO NOTIFY :",json.dumps(miss_newsletter,indent = 4)
        self.logout()
        return ""
    

if __name__ == '__main__':
    newsletter_obj = HtmlCreater()
    newsletter_obj.gm_worker.work()
