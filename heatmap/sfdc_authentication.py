import json
import MySQLdb

with open("./web/config.json", "r") as filename:
    config = json.load(filename)
with open("./heatmap/user.json", "r") as emailidfile:
    authorized_emails = json.load(emailidfile)

sqldb = MySQLdb.connect("localhost", "root", str(config["mysql_password"]), "tataDb", charset='utf8', use_unicode=True)
sqldb.ping(True)
sql_cursor = sqldb.cursor()

def checkAccess(user_id):
    """To check whether user is Authozied to access SFDC data."""
    access_flag = False
    sql_list = []
    try:
        if user_id:
            fetch_query = "select emailId from userDb where id = "+str(user_id)
            sql_cursor.execute(fetch_query)
            sql_results = sql_cursor.fetchall()
            sqldb.commit()
            if sql_results:
                sql_list = [each[0].lower() for each in sql_results if each[0]]
            if any(map(lambda x:x.lower() in sql_list, authorized_emails)):
                access_flag = True
    except Exception as e:
        print "Error in checkAcces:\n",e
    print "SFDC authentication: ", access_flag, "user_id: ", user_id
    return access_flag
