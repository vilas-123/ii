import json
import gearman
import MySQLdb
import traceback


class MysqlInterface(object):
    def __init__(self):
        try:
            with open("web/config.json") as filename:self.config = json.load(filename)
            self.mysql_db = MySQLdb.connect("localhost", "root", self.config["mysql_password"], "tataDb", charset='utf8', use_unicode=True)
            self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
            self.gm_worker.register_task("get_set_mysql", self.mysqlInterface)
            self.operation_mapper = {
                "newsletter_sent_status" : self.newsletterStatusMysqlDb,
                "newsletter_select" : self.newsletterDetailsMysqlDb,
                "get_user_detail_by_email_id": self.get_user_detail_by_email_id
            }
        except Exception:
            print traceback.format_exc()  
            
    def mysqlLifeLine(self):
        try:
            self.mysql_db.ping()
            print "Active"
        except MySQLdb.MySQLError:
            print "Trying To reconnect"
            self.mysql_db = MySQLdb.connect("localhost", "root", self.config["mysql_password"], "tataDb", charset='utf8', use_unicode=True)
            print "Reconnected"
        except :
            print traceback.format_exc()
        
    def newsletterStatusMysqlDb(self,instant):
        try:
            mysql_cursor = self.mysql_db.cursor()
            if "fresh_news_count" in instant:
                insert_query = "UPDATE newsLetterDb SET fresh_news_count = {} , status = 'Y' WHERE id = {}".format(instant["fresh_news_count"],instant["newsletter_id"])
            else:
                insert_query = "UPDATE newsLetterDb SET last_notified_time = {} WHERE id = {}".format(str(instant["last_notified_time"]),instant["newsletter_id"])
            try:
                mysql_cursor.execute(insert_query)
            except Exception:
                print traceback.format_exc()
            mysql_cursor.close() 
            self.mysql_db.commit()
        except Exception:
            print traceback.format_exc()
        return ()
    
    def newsletterDetailsMysqlDb(self,instant):
        response = ()
        try:
            mysql_cursor = self.mysql_db.cursor()
            mysql_cursor.execute(instant["select_query"])
            response = mysql_cursor.fetchall()
            mysql_cursor.close() 
            self.mysql_db.commit()
        except Exception:
            print traceback.format_exc()
        return response
    
    def get_user_detail_by_email_id(self,instant):
        response = []
        try:
            mysql_cursor = self.mysql_db.cursor()
            mysql_cursor.execute(instant["select_query"])
            response = mysql_cursor.fetchall()
            mysql_cursor.close() 
            self.mysql_db.commit()
        except Exception:
            print traceback.format_exc()
        return response
            
    def mysqlInterface(self,_,g_d):
        try:
            response = ()
            instant = json.loads(g_d.data)
            self.mysqlLifeLine()
            response = self.operation_mapper[instant["operation"]](instant)
            print "DONE WITH THE JOB"
        except Exception:
            print traceback.format_exc()
        return json.dumps(response)
if __name__ == '__main__':
    try:
        MysqlInterface().gm_worker.work()
    except Exception:
        print traceback.format_exc()
    