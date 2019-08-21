import re
import math
import json
import time
import MySQLdb
import traceback
import pandas as pd
from datetime import datetime
from pymongo import MongoClient
from vincent.colors import brews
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
        self.tata_comm_employees_collection = self.client["tata_sfdc_data"]["tata_comm_employees"]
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

    def save_graphs(self, writer, new_users):
        email_list = map(lambda x: x["Email Id"].strip().lower(), new_users)
        regex_pattern = r'^(' + r'|'.join(email_list) + r')$'
        user_data = list(self.tata_comm_employees_collection.aggregate([
            {"$match":{"Business  Email Information Email Address":{"$regex":regex_pattern,"$options":"i"}}},
            {"$project":{
                "_id":0,
                "email_id":"$Business  Email Information Email Address",
                "segment":"$LOB/Segment Description",
                "region":"$International Region",
                "job_level":"$Job Level"
                }}
            ]))
        user_data = {i["email_id"].strip().lower():i for i in user_data}
        default_val = "Other"
        for email in email_list:
            if email not in user_data:
                user_data[email] = {"email_id":email,"segment":default_val,"region":default_val,"job_level":default_val}
        user_data = user_data.values()

        user_split_data = {}
        user_split_types = ["segment", "region", "job_level"]
        for each in user_data:
            for stype in user_split_types:
                val = each[stype].split("-")[0].strip().lower().title()
                user_split_data.setdefault(stype,{}).setdefault(val,0)
                user_split_data[stype][val] += 1

        for stype, usage_dict in user_split_data.items():
            usage_dict = OrderedDict(sorted(usage_dict.items(), key=lambda x:x[1]))
            data_for_excel = OrderedDict()
            data_for_excel[stype] = usage_dict.keys()
            data_for_excel["No. of Users"] = usage_dict.values()

            usage_df = pd.DataFrame.from_dict(data_for_excel)
            sheet_name = 'New_Users_{}_wise'.format(stype.title())
            usage_df.to_excel(writer, sheet_name=sheet_name, header=True, index=False)
            workbook = writer.book
            worksheet = writer.sheets[sheet_name]
            chart = workbook.add_chart({'type': 'column'})

            chart.add_series({
                'name':'Users split by {}'.format(stype.replace("_"," ").title()),
                'categories':'={}!$A$2:$A${}'.format(sheet_name, len(usage_dict) + 1),
                'values':'={}!$B$2:$B${}'.format(sheet_name, len(usage_dict) + 1),
                })
            # chart.set_plotarea({'gradient': {'colors': ['#e8f1fc','#e8f1fc']}})

            chart.set_x_axis({'name': stype.replace("_"," ").title()})
            chart.set_y_axis({'name': 'No. of Users', 'major_gridlines': {'visible': False}})
            chart.set_legend({'position': 'none'})
            worksheet.insert_chart('D2', chart)
        return user_split_data

    def generate_insights(self, usage_dict, threshold_timestamp):
        insights = []
        sql_query_mapping = {
            "total_users": {
                "query": "SELECT COUNT(DISTINCT(user_id)) FROM `trackv2_logs` WHERE createdOn >= {} AND id NOT IN (1,2,3,4,298,397)".format(threshold_timestamp),
                "text": "Total users: {}"
                },
            "unique_accounts": {
                "query": "SELECT COUNT(DISTINCT(accountId)) FROM `trackv2_logs` WHERE createdOn >= {} AND user_id NOT IN (1,2,3,4,298,397)".format(threshold_timestamp),
                "text": "Unique Accounts Searched: {}"
                },
            "active_users": {
                "query": "SELECT COUNT(DISTINCT(user_id)) FROM (SELECT user_id, COUNT(DISTINCT(accountId)) as 'account_search_count' FROM `trackv2_logs` WHERE createdOn >= {} AND user_id NOT IN (1,2,3,4,298,397) GROUP BY user_id ORDER BY account_search_count DESC) AS SUBQUERY WHERE account_search_count > 5".format(threshold_timestamp),
                "text": "Active users searched for more than 5 accounts: {}"
                },
            "engaged_users": {
                "query": "SELECT COUNT(user_id) FROM (SELECT user_id, COUNT(tabname) as 'widget_clicks' FROM `trackv2_logs` WHERE createdOn >= {} AND user_id NOT IN (1,2,3,4,298,397) GROUP BY user_id) AS SUBQUERY WHERE widget_clicks >10".format(threshold_timestamp),
                "text": "Actively enagaged users with more than 10 widget clicks: {}"
                },
            "avg_account_searched": {
                "query": "SELECT AVG(account_search_count) as 'avg_accounts' FROM (SELECT user_id, COUNT(DISTINCT(accountId)) AS 'account_search_count' from trackv2_logs  WHERE createdOn >= {} AND user_id NOT IN (1,2,3,4,298,397) GROUP BY user_id) AS SUBQUERY".format(threshold_timestamp),
                "text": "Average unique accounts per user searched: {}"
                }
            }
        for q_type, data in sql_query_mapping.items():
            sql_query = data["query"]
            self.cursor.execute(sql_query)
            sql_results = self.cursor.fetchall()[0][0]
            self.db.commit()
            insights.append(data["text"].format("<b>" + str(int(math.ceil(sql_results)))) + "</b>")
        if usage_dict.get("segment",{}):
            # top_segment = filter(lambda x:x[0]!="Other",sorted(usage_dict['segment'].items(), key=lambda x:x[1], reverse=True))[0][0]
            top_segment = filter(lambda x:x[0]!="Other",sorted(usage_dict['segment'].items(), key=lambda x:x[1], reverse=True))
            top_segment = top_segment[0][0] if top_segment and top_segment[0] else ""
            if top_segment : insights.append("<b>" + top_segment + "</b>" + " team has highest number of users")
        return insights

    def save_new_users(self, writer, threshold_timestamp):
        new_users = []
        insights = []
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
                usage_dict = self.save_graphs(writer, new_users)
                insights = self.generate_insights(usage_dict, threshold_timestamp)
        except Exception as e:
            print "Error in save_new_users:\n", traceback.format_exc(), e
        return new_users, insights

    def save_all_users(self, writer, threshold_timestamp):
        thres_date = datetime.strftime(datetime.fromtimestamp(threshold_timestamp),"%d-%b-%Y")

        ytd_date_obj = datetime.strptime("1-Jan-2019","%d-%b-%Y")
        ytd_timestamp = int(time.mktime(ytd_date_obj.timetuple()))
        ytd_date_str = datetime.strftime(ytd_date_obj, "%d-%b-%Y")

        current_month_date_obj = datetime.strptime("1-Aug-2019","%d-%b-%Y")
        current_month_timestamp = int(time.mktime(current_month_date_obj.timetuple()))
        current_month_date_str = datetime.strftime(current_month_date_obj, "%d-%b-%Y")

        query_mapping = {
            "all_time": """SELECT
                firstName as "name",
                emailId as "email_id",
                type as "user_type"
                FROM userDb
                WHERE id NOT IN (1,2,3,4,298,397)""",

            "since_{}".format(thres_date): """SELECT name, email_id, user_type FROM (SELECT
                userDb.firstName as "name",
                userDb.emailId as "email_id",
                userDb.type as "user_type"
                FROM userDb
                LEFT OUTER JOIN trackv2_logs ON trackv2_logs.user_id = userDb.id
                WHERE userDb.id NOT IN (1,2,3,4,298,397) AND trackv2_logs.createdOn >= {}
                ) as SUBQ
                GROUP BY name, email_id, user_type""".format(threshold_timestamp),

            "since_{}".format(current_month_date_str): """SELECT name, email_id, user_type FROM (SELECT
                userDb.firstName as "name",
                userDb.emailId as "email_id",
                userDb.type as "user_type"
                FROM userDb
                LEFT OUTER JOIN trackv2_logs ON trackv2_logs.user_id = userDb.id
                WHERE userDb.id NOT IN (1,2,3,4,298,397) AND trackv2_logs.createdOn >= {}
                ) as SUBQ
                GROUP BY name, email_id, user_type""".format(current_month_timestamp),

            "since_{}".format(ytd_date_str): """SELECT name, email_id, user_type FROM (SELECT
                userDb.firstName as "name",
                userDb.emailId as "email_id",
                userDb.type as "user_type"
                FROM userDb
                LEFT OUTER JOIN trackv2_logs ON trackv2_logs.user_id = userDb.id
                WHERE userDb.id NOT IN (1,2,3,4,298,397) AND trackv2_logs.createdOn >= {}
                ) as SUBQ
                GROUP BY name, email_id, user_type""".format(ytd_timestamp)
            }

        count_dict = {}
        user_type_count_dict ={}
        for q_type, sql_query in query_mapping.items():
            self.cursor.execute(sql_query)
            field_names = [i[0] for i in self.cursor.description]
            sql_results = self.cursor.fetchall()
            self.db.commit()
            sql_results = sorted(sql_results, key=lambda x:x[1].strip().lower())
            sql_results = [dict(zip(field_names, row)) for row in sql_results]
            employee_data = list(self.tata_comm_employees_collection.aggregate([
                {"$match":{"Business  Email Information Email Address":{"$exists":True}}},
                {"$project":{
                    "_id":0,
                    "email_id":"$Business  Email Information Email Address",
                    "segment":"$LOB/Segment Description",
                    }}
                ]))
            segment_mapping = {i["email_id"].strip().lower():i["segment"].split("-")[0].strip().lower().title() for i in employee_data}
            segments_count = {}
            for each in sql_results:
                segment_val = segment_mapping.get(each["email_id"].strip().lower(), "Other")
                each["segment"] = segment_val
                segments_count.setdefault(segment_val,0)
                segments_count[segment_val] += 1

                if q_type not in user_type_count_dict:user_type_count_dict[q_type] ={}
                user_type = each.get('user_type',"Other")
                if user_type not in user_type_count_dict[q_type] : user_type_count_dict[q_type][user_type] = 1
                else : user_type_count_dict[q_type][user_type] = user_type_count_dict[q_type][user_type] +1

            count_dict[q_type] = segments_count
            ordered_columns = ["name", "email_id", "user_type", "segment"]
            sql_results = map(lambda x:OrderedDict(map(lambda k:(k, x.get(k)), ordered_columns)), sql_results)
            df_users = pd.DataFrame(sql_results)
            df_users.to_excel(writer, index=False, sheet_name="Users_{}".format(q_type.title()))

        for name,count_dict in {"Segment" :count_dict,"User_Type":user_type_count_dict}.items():
            if count_dict:
                count_df = pd.DataFrame(count_dict)
                count_df = count_df.T
                count_df.index = [each.replace('_',' ').title() for each in count_df.index.tolist()]
                count_df = count_df.fillna(0).astype(int)
                count_df.to_excel(writer, sheet_name='User_Count_BY_'+name)
                self.addChart(writer,count_df,name,len(count_df.index.tolist()),count_df.columns.tolist())

    def addChart(self,writer,chart_df,name,rows,columns):
        sheet_name = 'User_Count_BY_'+name
        workbook = writer.book
        chart = workbook.add_chart({'type': 'column'})
        for col_num in range(1, len(columns) + 1):
            chart.add_series({
                'name':       [sheet_name, 0, col_num],
                'categories': [sheet_name, 1, 0, rows, 0],
                'values':     [sheet_name, 1, col_num, rows, col_num],
                'fill':       {'color': brews['Spectral'][col_num - 1]},
                'gap':        300,
            })
        chart.set_title({'name': 'Users Counts By '+ name.replace('_',' ')})
        chart.set_style(37)
        chart.set_size({'x_scale': 1.3, 'y_scale': 1})
        chart.set_y_axis({'major_gridlines': {'visible': True,'line': {'width': 0.25, 'dash_type': 'dash'}}})
        writer.sheets[sheet_name].insert_chart('G7', chart)

    def main(self, send_mail=False):
        filepath = 'usage_report.xlsx'
        writer = pd.ExcelWriter(filepath, engine='xlsxwriter')
        current_date = datetime.today()
        # current_date = datetime.strptime("28-Jun-2019","%d-%b-%Y")
        previous_month_date = current_date - relativedelta(days=7)
        previous_month_date = datetime.strptime("14-Aug-2019","%d-%b-%Y")

        threshold_timestamp = int(time.mktime(previous_month_date.timetuple()))
        user_clicks = self.save_user_clicks(writer, threshold_timestamp)
        email_logs = self.save_email_logs(writer, threshold_timestamp)
        new_users, insights = self.save_new_users(writer, threshold_timestamp)
        self.save_all_users(writer, threshold_timestamp)
        writer.save()
        if any([user_clicks,email_logs,new_users]) and send_mail:
            if self.config["production_server"]:
                toaddrs_dict = {"to":["Raunaq.Bathija@tatacommunications.com"], "cc":["shashank@lightinfosys.com"]}
            else:
                toaddrs_dict = {"to":["shashank@lightinfosys.com"], "cc":[]}

            active_users, searched_accounts = zip(*map(lambda x:(x[0], x[8]), user_clicks))
            html_text = """Hi {recipient_name},<br>
            Please find attached excel for latest usage report on ASMI.<br><br>
            <b>Start Date:</b> {start_date} <br>
            <b>End Date:</b> {end_date} <br><br>

            <b>Statistics:</b>
            """.format(
                recipient_name=toaddrs_dict['to'][0].split("@")[0].split(".")[0].title(),
                start_date=datetime.strftime(previous_month_date,"%d %b, %Y %H:%M:%S %p"),
                end_date=datetime.strftime(current_date,"%d %b, %Y %H:%M:%S %p"),
                # total_clicks=str(len(user_clicks)),
                # active_users=str(len(set(active_users))),
                # most_active_user=str(Counter(active_users).most_common(1)[0][0]) if active_users else "-",
                # account_name=str(Counter(searched_accounts).most_common(1)[0][0]) if searched_accounts else "-",
                # new_users=str(len(new_users)),
                # mail_count=str(len(email_logs))
               )
            # <li>Total Clicks: {total_clicks} </li>
            # <li>Active Users: {active_users} </li>
            # <li>Most Active User: {most_active_user} </li>
            # <li>Most Searched Account: {account_name} </li>
            # <li>New Users: {new_users} </li>
            # <li>Number of Mail sent: {mail_count} </li>
            html_text += "".join(map(lambda x: "<li>" + x + "</li>", insights))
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
