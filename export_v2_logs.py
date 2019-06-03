import json
import time
import MySQLdb
import traceback
import pandas as pd
from datetime import datetime
from pymongo import MongoClient
from gearman import GearmanClient
from collections import OrderedDict, Counter
from dateutil.relativedelta import relativedelta

class V2Logs(object):

    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        uri = "mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db"
        self.client = MongoClient(uri)
        self.gm_client = GearmanClient(["localhost:4730"])
        self.sfdeals_collection = self.client["tata_sfdc_data"]["SFDeals"]
        self.sfaccounts_collection = self.client["tata_sfdc_data"]["SFAccounts"]
        self.mailer_collection = self.client["tata_sfdc_data"]["OpportunityMailer"]
        self.db = MySQLdb.connect("localhost", "root", self.config["mysql_password"], "tataDb", charset='utf8', use_unicode=True)
        self.db.ping(True)
        self.cursor = self.db.cursor()
        self.tab_mapping = {
            "relationshipTagTag": "Relationship analysis",
            "contactsTag": "Contact",
            "contracts_info_dataTag": "Vendor landscape",
            "newstag": "Recent news",
            "weeklyTag": "Intent",
            "competitorTag": "Competitor Analysis",
            "icptag": "Products With Potential to Sell",
            "casestudiesTag": "Case Studies"
            }
        if self.config["production_server"]:
            self.server_path = "https://asmiuat.com"
        else:
            self.server_path = "http://{}:7054".format(self.config["serverip"])

    def save_user_clicks(self, writer, threshold_timestamp):
        logs = []
        try:
            accounts_mapping = {}
            opprtunity_mapping = {}
            sql_query = """select
                                userDb.firstName as first_name,
                                userDb.emailId as email_id,
                                trackv2_logs.tabname as widget_clicks,
                                trackv2_logs.source,
                                trackv2_logs.page,
                                DATE_FORMAT(FROM_UNIXTIME(trackv2_logs.createdOn),'%d-%b-%Y %H:%m:%S %p') as date,
                                trackv2_logs.accountId as account_id,
                                trackv2_logs.opportunityId as opportunity_id
                            from trackv2_logs
                            JOIN userDb ON trackv2_logs.user_id = userDb.id
                            WHERE userDb.id NOT IN (1,2,3,4,298,397) AND trackv2_logs.createdOn >= """ + str(threshold_timestamp)
            self.cursor.execute(sql_query)
            field_names = [i[0] for i in self.cursor.description]
            acc_index, opp_index, tabname_index = field_names.index('account_id'), field_names.index('opportunity_id'), field_names.index('widget_clicks')
            sql_results = self.cursor.fetchall()
            self.db.commit()
            if sql_results:
                all_accounts_ids, all_opp_ids = zip(*map(lambda x:(x[acc_index], x[opp_index]), sql_results))
                all_accounts_ids = list(set(filter(None,all_accounts_ids)))
                all_opp_ids = list(set(filter(None,all_opp_ids)))

                if all_accounts_ids:
                    mongo_doc = list(self.sfaccounts_collection.find({"Id":{"$in":all_accounts_ids}},{"Id":1,"Name":1,"_id":0}))
                    accounts_mapping = {i["Id"]:i["Name"] for i in mongo_doc}

                if all_opp_ids:
                    mongo_doc = list(self.sfdeals_collection.find({"Id":{"$in":all_opp_ids}},{"Id":1,"Name":1,"_id":0}))
                    opprtunity_mapping = {i["Id"]:i["Name"] for i in mongo_doc}

                field_names.extend(["account_name","opprtunity_name"])
                for each in sql_results:
                    each_row = list(each)
                    each_row[tabname_index] = self.tab_mapping.get(each_row[tabname_index],each_row[tabname_index])
                    each_row.append(accounts_mapping.get(each[acc_index]))
                    each_row.append(opprtunity_mapping.get(each[opp_index]))
                    logs.append(each_row)

                logs = sorted(logs, key=lambda x:(datetime.strptime(x[field_names.index('date')],"%d-%b-%Y %H:%m:%S %p"),x[0].strip().lower(), x[acc_index], x[opp_index]), reverse=True)
                my_df = pd.DataFrame(logs)
                my_df.to_excel(writer, index=False, header=field_names, encoding='utf-8', sheet_name="User Clicks")
                print "User clicks logs saved successfully...!!"
        except Exception as e:
            print "Error in save_user_clicks:\n", traceback.format_exc(), e
        return logs

    def save_email_logs(self, writer, threshold_timestamp):
        mail_logs = []
        try:
            key_order = ["analyst_name", "analyst_email","recipient_mail", "account_name", "opportunity_name", "sent_date", "status", "read_time"]
            mail_mapping = {}
            utc_start_date = datetime.strptime("1970-01-01","%Y-%m-%d")
            mail_history = list(self.mailer_collection.aggregate([
                {"$match":{"sent_time":{"$gte": threshold_timestamp*1000}}},
                {"$project":{
                    "_id":0,
                    "id":"$id",
                    "analyst_name":"$data_received.analyst_name",
                    "analyst_email":"$data_received.analyst_email",
                    "opportunity_name":"$data_received.opportunity_name",
                    "account_name":"$data_received.account_name",
                    "sent_date":{"$dateToString": {"format": "%d-%m-%Y %H:%m:%S", "date":{"$add": [utc_start_date, "$sent_time"]}}},
                    "recipient_mail":{
                        '$reduce': {
                            'input': '$toaddrs_dict.to',
                            'initialValue': '',
                            'in': {
                                '$concat': [
                                    '$$value',
                                    {'$cond': [{'$eq': ['$$value', '']}, '', ', ']},
                                    '$$this']
                            }
                        }
                    }
                    }}
                ]))
            if mail_history:
                all_mail_ids = list(set(map(lambda x:x["id"], mail_history)))
                sql_query = """SELECT
                                id,
                                DATE_FORMAT(timeStamp,'%d-%b-%Y %H:%m:%S %p') as read_time,
                                status
                                FROM emailTracker
                                where id in (""" + "'" + "', '".join(all_mail_ids) + """')"""
                self.cursor.execute(sql_query)
                field_names = [i[0] for i in self.cursor.description]
                sql_results = self.cursor.fetchall()
                self.db.commit()
                for each_mail in sql_results:
                    mail_dict = dict(zip(field_names, each_mail))
                    mail_mapping[mail_dict["id"]] = mail_dict

                for each in mail_history:
                    each.update(mail_mapping.get(each["id"], {"read_time":None, "status":"no"}))
                    mail_logs.append(map(lambda x:each.get(x,""), key_order))

                mail_logs = sorted(mail_logs, key=lambda x:datetime.strptime(x[key_order.index("sent_date")],"%d-%m-%Y %H:%M:%S"), reverse=True)
                my_df = pd.DataFrame(mail_logs)
                my_df.to_excel(writer, index=False, header=key_order, encoding='utf-8', sheet_name="Mail Logs")
                print "Mail logs saved successfully...!!"
        except Exception as e:
            print "Error in save_email_logs:\n", traceback.format_exc(), e
        return mail_logs

    def save_new_users(self, writer, threshold_timestamp):
        new_users = []
        try:
            sql_query = """SELECT
                userDb.firstName as "Name",
                userDb.emailId as "Email Id",
                userDb.type as "User Type",
                DATE_FORMAT(userDb.insert_time,'%d-%b-%Y %H:%m:%S %p') as 'Login Time',
                COUNT(DISTINCT(trackv2_logs.accountId)) as "Number of Accounts Visited",
                DATE_FORMAT(FROM_UNIXTIME(MAX(trackv2_logs.createdOn)),'%d-%b-%Y %H:%m:%S %p') as "Recent Usage Time"
                FROM userDb
                JOIN trackv2_logs ON trackv2_logs.user_id = userDb.id
                WHERE UNIX_TIMESTAMP(userDb.insert_time) >= {timestamp} AND userDb.id NOT IN (1,2,3,4,298,397)
                GROUP BY userDb.id
                ORDER BY userDb.id DESC""".format(timestamp=threshold_timestamp)

            self.cursor.execute(sql_query)
            field_names = [i[0] for i in self.cursor.description]
            sql_results = self.cursor.fetchall()
            self.db.commit()
            for user in sql_results:
                user = OrderedDict(zip(field_names, user))
                new_users.append(user)
            if new_users:
                my_df = pd.DataFrame(new_users)
                my_df.to_excel(writer, index=False, header=field_names, encoding='utf-8', sheet_name="New Users")
                print "New users saved successfully..!!"
        except Exception as e:
            print "Error in save_new_users:\n", traceback.format_exc(), e
        return new_users

    def main(self, send_mail=False):
        filepath = 'usage_report.xlsx'
        writer = pd.ExcelWriter(filepath, engine='xlsxwriter')
        current_date = datetime.today()
        previous_month_date = current_date - relativedelta(days=7)
        threshold_timestamp = int(time.mktime(previous_month_date.timetuple()))
        user_clicks = self.save_user_clicks(writer, threshold_timestamp)
        email_logs = self.save_email_logs(writer, threshold_timestamp)
        new_users = self.save_new_users(writer, threshold_timestamp)
        writer.save()
        if any([user_clicks,email_logs,new_users]) and send_mail:
            if self.config["production_server"]:
                toaddrs_dict = {"to":["Raunaq.Bathija@tatacommunications.com"], "cc":["shashank@lightinfosys.com", "chinmaya@lightinfosys.com", "vishwvir@lightinfosys.com"]}
            else:
                toaddrs_dict = {"to":["shashank@lightinfosys.com"], "cc":["chinmaya@lightinfosys.com", "vishwvir@lightinfosys.com"]}

            active_users, searched_accounts = zip(*map(lambda x:(x[0], x[8]), user_clicks))
            html_text = """Hi {recipient_name},<br>
            Please find attached excel for latest usage report on ASMI.<br><br>
            <b>Start Date:</b> {start_date} <br>
            <b>End Date:</b> {end_date} <br><br>

            <b>Statistics:</b>
            <li>Total Clicks: {total_clicks} </li>
            <li>Active Users: {active_users} </li>
            <li>Most Active User: {most_active_user} </li>
            <li>Most Searched Account: {account_name} </li>
            <li>New Users: {new_users} </li>
            <li>Number of Mail sent: {mail_count} </li>
            """.format(
                recipient_name=toaddrs_dict['to'][0].split("@")[0].split(".")[0].title(),
                start_date=datetime.strftime(previous_month_date,"%d %b, %Y %H:%M:%S %p"),
                end_date=datetime.strftime(current_date,"%d %b, %Y %H:%M:%S %p"),
                total_clicks=str(len(user_clicks)),
                active_users=str(len(set(active_users))),
                most_active_user=str(Counter(active_users).most_common(1)[0][0]) if active_users else "-",
                account_name=str(Counter(searched_accounts).most_common(1)[0][0]) if searched_accounts else "-",
                new_users=str(len(new_users)),
                mail_count=str(len(email_logs))
                )
            send_dict = {
                "html_txt": html_text,
                "toaddrs_dict": toaddrs_dict,
                "subject": "ASMI Usage Report",
                "attachment_dict": {filepath: filepath}
                }
            print "Sending Mail to: ", send_dict["toaddrs_dict"]
            self.gm_client.submit_job('smtp_mailer_worker', json.dumps(send_dict), background=True)
            print "Mail Sent..!!"

if __name__ == '__main__':
    obj = V2Logs()
    obj.main()
