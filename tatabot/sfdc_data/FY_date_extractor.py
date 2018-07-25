import re
import calendar
import pandas
import datetime
import dateutil.relativedelta
from calendar import monthrange
from pymongo import MongoClient

uri = "mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db"
client = MongoClient(uri)
sfdc_database = client.tata_sfdc_data

abbr_month_dict = {v: k for k,v in enumerate(calendar.month_abbr)}
full_month_dict = {v: k for k,v in enumerate(calendar.month_name)}
abbr_month_list = abbr_month_dict.keys()
full_month_list = full_month_dict.keys()

def get_start_date():
    cursor = sfdc_database.Deals.aggregate([ { "$group": {
    "_id": None,
    "start date": { "$min": "$LastModifiedDate" }
    }}])
    date = [doc for doc in cursor]
    start_date = [each_dic["start date"].split('T')[0] for each_dic in date if each_dic["start date"]][0]
    return start_date

def yearCheck(year1):
    year_rec = int(year1)
    year_check = datetime.datetime.today()
    year_check = year_check.year
    if year_rec == year_check:
        start_date ="1-1-"+str(year_rec)
        end_date = datetime.now().date().strftime('%d-%m-%Y')
    else:
        start_date ="1-1-"+str(year_rec)
        end_date="31-12-"+str(year_rec)
        #= datetime.now().date().strftime('%d-%m-%Y')
    return start_date,end_date


def CheckifMon(query1):
    month = ""
    mon_number = ""
    query = query1
    query_split = query.split()
    mon_number = ""
    for each in query_split:
        if each.title() in abbr_month_list or each.title() in full_month_list:
            month = each

    if month:
        if len(month)>3:
            mon_number = full_month_dict[month.title()]
        else:
            mon_number = abbr_month_dict[month.title()]
    return str(mon_number)

def fiscalYearExtractor(query):
    quarter_mapping={
    "quarter1":["1st","1"],
    "quarter2":["2nd","2"],
    "quarter3":["3rd","3"],
    "quarter4":["4th","4"]}
    quarter_list =["quarters","quarter","q1","q2","q3","q4","Q1","Q2","Q3","Q4"]

    date_dict = {}
    term_words = ["fiscal year","FY","fy","financial year"]
    year = 0
    return_element = []
    start_date = ""
    end_date = ""
    q_n_f =  False
    year_digit = 0
    prev = ["previous","last", "past"]
    present = ["this","current","ongoing","present"]
    prev_2 = ["upto","until","till","prior to","uptil"]
    present_2 = ["since","from"]
    try:
        fiscal_words = [x for x in term_words if x in query]
        if fiscal_words:
            after_word = query.partition(fiscal_words[0])[2]
            if after_word:
                match = re.search(r'\d{4}',after_word)
                if match:
                    after_word = match.group()
                else:
                    match = re.search(r'\d{2}',after_word)
                    if match:
                        after_word = match.group()

            before_word = query.partition(fiscal_words[0])[0]

            if before_word:
                indicative_words = [x for x in prev if x in before_word.strip()]
                if not indicative_words:
                    indicative_words = [x for x in present if x in before_word.strip()]

                if (any(x in prev for x in indicative_words)):
                    pastyear = re.search(r'(last|previous|past)\s?\d+', before_word)
                    if pastyear:
                        year_digit = [each for each in pastyear.group().split() if each.isdigit()][0]
                    year = datetime.datetime.today().year

                if (any(x in present for x in indicative_words)):
                    year = datetime.datetime.today().year+1


            if after_word:
                if len(after_word)>=4:
                    after_word = after_word[:4]
                    year = after_word
                else:
                    after_word = after_word[:2]
                if any(i.isdigit() for i in after_word):
                    if len(after_word)==2:
                        year = "20"+str(after_word)

            if year_digit:
                start_date =str(int(year) - int(year_digit))+"-04-01"
                end_date = str(year)+"-03-31"
            else:
                start_date =str(int(year)-1)+"-04-01"
                end_date = str(year)+"-03-31"
        quarter_words = [x for x in quarter_list if x in query.split()]

        if quarter_words:
            quarter_num=""
            quarter=""
            quarter_before=["1st","2nd","3rd","4th"]
            quarter_after=["1","2","3","4"]
            year_asking_about = datetime.datetime.today().year
            if start_date:
                year_asking_about = start_date.split('-')[2]
            if len(quarter_words[0])>=2:
                match = re.search(r'\d{1}',quarter_words[0])
                if match:
                    quarter_num = match.group()

            if quarter_num:
                for k,v in quarter_mapping.iteritems():
                        if quarter_num in v:
                            quarter = k


            if not quarter:
                indicative_words = [x for x in prev if x in query.split()]
                if not indicative_words:
                    indicative_words = [x for x in present if x in query.split()]

                if (any(x in prev for x in indicative_words)):
                    today  = datetime.datetime.now().date()
                    match = re.search(r'(last|previous|past)\s?\d+',query)
                    quarter_running = pandas.Timestamp(today).quarter
                    if match:
                        number_of_quarters = match.group().split()[1]
                        number_of_months = int(number_of_quarters)*3
                        if quarter_running == 1:
                            quarter_num = 4
                            year_asking_about = year_asking_about-1
                            end_date =str(year_asking_about) + "-12-31"

                        if quarter_running == 2:
                            quarter_num = 1
                            end_date=str(year_asking_about)+ "-03-31"
                        if quarter_running == 3:
                            quarter_num = 2
                            end_date=str(year_asking_about)+ "-06-30"
                        if quarter_running == 4:
                            quarter_num = 3
                            end_date=str(year_asking_about)+ "-09-30"

                        d = datetime.datetime.strptime(end_date, "%d-%m-%Y")
                        d2 = d - dateutil.relativedelta.relativedelta(months=number_of_months)
                        month = d2.date().month
                        year = year_asking_about
                        if int(month)==12:
                            month = 1
                            year = int(d2.date().year)+1
                            start_date ="1-"+str(month)+"-"+str(year)

                        else:
                            start_date = "1-"+str(int(month)+1)+"-"+str(d2.date().year)

                    if not start_date and not end_date:
                        quarter_running = pandas.Timestamp(today).quarter
                        if quarter_running == 1:
                            quarter_num = 4
                            year_asking_about = datetime.today().year-1
                            quarter_num_asking = int(quarter_num)-1
                        if quarter_running == 2:
                            quarter_num = 1
                            quarter_num_asking = 4
                        if quarter_running == 3:
                            quarter_num = 2
                            quarter_num_asking =1
                        else:
                            quarter_num = 3
                            qaurter_num_asking = 2
                        for k,v in quarter_mapping.iteritems():
                            if str(quarter_num_asking) in v:
                                    quarter = k

                    if (any(x in present for x in indicative_words)):
                        today  = datetime.datetime.now().date()
                        quarter_running = pandas.Timestamp(today).quarter - 1
                        quarter_num = quarter_running
                        for k,v in quarter_mapping.iteritems():
                                if str(quarter_num) in v:
                                    quarter = k

                query_list = query.partition(quarter_words[0])
                before_part = [x for x in quarter_before if x in query_list[0]]
                after_part = [x for x in quarter_after if x in query_list[2]]
                if before_part:
                    before_key = before_part[0]
                    for k,v in quarter_mapping.iteritems():
                        if before_key in v:
                            quarter = k
                if after_part:
                    after_key = after_part[0]
                    for k,v in quarter_mapping.iteritems():
                        if after_key in v:
                            quarter = k

            if quarter:
                today  = datetime.datetime.now().date()
                quarter_running = pandas.Timestamp(today).quarter - 1
                if int(year_asking_about)>=int(datetime.datetime.today().year):
                    if int(quarter.replace('quarter',''))>quarter_running:
                        print "Quarter Not Started Yet"
                        q_n_f = True

                if quarter=="quarter1":
                    start_date= str(year_asking_about) + "-04-01"
                    end_date= str(year_asking_about) + "-06-30"
                elif quarter=="quarter2":
                    start_date= str(year_asking_about) + "-07-01"
                    end_date= str(year_asking_about) + "-09-30"

                elif quarter=="quarter3":
                    start_date=str(year_asking_about) + "-10-1"
                    end_date=str(year_asking_about)+ "-12-31"
                else:
                    year_asking_about = int(year_asking_about)+1
                    start_date= str(year_asking_about) + "-01-01"
                    end_date= str(year_asking_about) + "-03-31"

                if int(quarter.replace('quarter','')) == quarter_running:
                    end_date = datetime.now().date().strftime("%Y-%m-%d")
       
        if not start_date and not end_date:
            monthss=''
            if (any(x in ["month","months"] for x in query.split())):
                num_months  = re.search(r'(last|previous|past)\s?\d+',query)
                if num_months:
                    monthss = num_months.group()
                mon_prev = [x for x in prev if x in query]
                mon_present = [x for x in present if x in query]
                if mon_prev:
                    if not monthss:
                        present_m = datetime.datetime.now().month
                        present_y = datetime.datetime.now().year
                        start_date = str(present_y)+"-"+str(int(present_m)-1)+"-"+"1"
                        end_date = monthrange(int(present_y),int(present_m-1))[1]
                        end_date = str(present_y)+"-"+str(int(present_m-1))+"-"+str(end_date)
                    else:      
                        end_date = datetime.datetime.now().date().strftime("%Y-%m-%d")
                    #pandas.Timestamp(end_date).to_datetime()
                        d = datetime.datetime.strptime(end_date, "%Y-%m-%d")
                        d2 = d - dateutil.relativedelta.relativedelta(months=int(monthss))
                        start_date = d2.strftime("%Y-%m-%d")  
                    
                if mon_present:
                    end_date = datetime.datetime.now().date().strftime("%Y-%m-%d")
                    start_date = datetime.datetime.today().replace(day=1).date().strftime("%Y-%m-%d") 

        if not start_date and not end_date:
            month = CheckifMon(query)
            no_fin_year_prev = [x for x in prev if x in query]
            upto_words = [x for x in prev_2 if x in query.split()]
            from_words = [x for x in present_2 if x in query.split()]
            if len(no_fin_year_prev)>=1 and month:
                if upto_words:
                    year = datetime.datetime.today().year - 1
                    start_date = get_start_date()#write logic to fetch from DB
                    month = int(month)-1
                    end_date = monthrange(int(year),int(month))[1]
                    end_date = str(year) +"-"+str(month)+"-"+ str(end_date)
                if from_words:
                    year1 = datetime.datetime.today().year - 1
                    start_date = start_date=str(year1)+"-"+month+"-"+ "01"
                    end_date = datetime.now().date().strftime("%Y-%m-%d")
                if not from_words and not upto_words:
                    year_of_month = datetime.datetime.today().year - 1
                    start_date=str(year_of_month)+"-"+month+"-"+"01"
                    end_date = monthrange(int(year_of_month),int(month))[1]
                    end_date = str(year_of_month)+ "-"+ month+"-"+str(end_date)


            if len(no_fin_year_prev)>=1 and not month:
                if upto_words:
                    year = datetime.datetime.today().year - 1
                    start_date = get_start_date()#write logic to fetch from DB
                    end_date = str(year)+"-12-31"
                if from_words:
                    year1 = datetime.datetime.today().year - 1
                    start_date = start_date=str(year1)+ "-01-01"
                    end_date = datetime.now().date().strftime("%Y-%m-%d")
                    #start_date,end_date = yearCheck(year1)

            if not start_date and not end_date:
                no_fin_year_present = [x for x in present if x in query]
                upto_words = [x for x in prev_2 if x in query.split()]
                from_words = [x for x in present_2 if x in query.split()]
                if len(no_fin_year_present)>=1 and month:
                    if from_words:
                        year = datetime.datetime.today().year
                        start_date=str(year) + "-"+month+"-" + "01"
                        end_date = datetime.now().date().strftime("%Y-%m-%d")
                    if upto_words:
                        year = datetime.datetime.today().year
                        start_date = get_start_date()#write logic to fetch from DB
                        month = int(month)-1
                        end_date = monthrange(int(year),int(month))[1]
                        end_date = str(year) + "-"+str(month) + "-" +str(end_date)

                    if not from_words and not upto_words and not month:
                        year_of_month = datetime.datetime.today().year
                        start_date=str(year_of_month) + "-"+month+"-"+"01"
                        end_date = monthrange(int(year_of_month),int(month))[1]
                        end_date = str(year_of_month)+"-"+month+"-"+ str(end_date)

                if len(no_fin_year_present)>=1 and not month:
                    if upto_words:
                        year = datetime.datetime.today().year
                        start_date = get_start_date()#write logic to fetch from DB
                        #end_date = "31-12-"+str(year)
                        end_date = datetime.datetime.now().date().strftime("%Y-%m-%d")
                    if from_words:
                        year1 = datetime.datetime.today().year
                        start_date = start_date=str(year1)+"-01-01"
                        end_date = datetime.now().date().strftime("%Y-%m-%d")
                        #start_date,end_date = yearCheck(year1)

            if not start_date and not end_date:
                blacklist_words = ["greater","more","less","than","having","equal","USD","INR","lesser","value","with"]
                match_date = re.search(r'(?<!than) \d{4} ?(?!USD|INR|dollar\w?\.[0-9])',query,flags=re.I)
                year_from_re = ""
                if match_date:
                    year_from_re = match_date.group()
                if not year_from_re:
                    match_date = re.search(r'(?<!than) \d{2} ?(?!USD|INR|dollar\w?\.[0-9])',query,flags=re.I)
                    if match_date:
                        year_from_re = match_date.group()
                        year_from_re = "20"+year_from_re

                if year_from_re:
                    black_words = [x for x in blacklist_words if x in query]
                    if not black_words:
                        month = CheckifMon(query)
                        if month:
                            upto_words = [x for x in prev_2 if x in query.split()]
                            from_words = [x for x in present_2 if x in query.split()]
                            if upto_words:
                                start_date =get_start_date()
                                month = int(month)-1
                                end_date = monthrange(int(year_from_re),int(month))[1]
                                end_date = str(end_date)+"-"+str(month)+"-"+year_from_re
                            if from_words:
                                start_date=year_from_re+ month+"-"+ "01"
                                end_date = datetime.datetime.now().date().strftime("%Y-%m-%d")

                            if not upto_words and not from_words:
                                start_date=year_from_re+"-"+month+"-"+"01"
                                end_date = monthrange(int(year_from_re),int(month))[1]
                                end_date = year_from_re +"-"+str(month)+"-"+str(end_date)

                        else:
                            start_date,end_date = yearCheck(year_from_re)
                    else:
                        month = CheckifMon(query)
                        if month:
                            upto_words = [x for x in prev_2 if x in query.split()]
                            from_words = [x for x in present_2 if x in query.split()]
                            if upto_words:
                                start_date =get_start_date()
                                month = int(month)-1
                                end_date = monthrange(int(year_from_re),int(month))[1]
                                end_date = year_from_re +"-"+str(month)+ "-" +str(end_date)
                            if from_words:
                                start_date=year_from_re+"-"+month+"-"+"01"
                                end_date = datetime.datetime.now().date().strftime("%Y-%m-%d")

                            if not upto_words and not from_words:
                                start_date=year_from_re+"-"+month+"-"+"01"
                                end_date = monthrange(int(year_from_re),int(month))[1]
                                end_date = year_from_re +"-"+month+"-"+ str(end_date)

                        else:
                            start_date,end_date = yearCheck(year_from_re)
                else:
                    month = CheckifMon(query)
                    if month:
                        upto_words = [x for x in prev_2 if x in query.split()]
                        from_words = [x for x in present_2 if x in query.split()]
                        if upto_words:
                            year_of_month = datetime.datetime.today().year
                            start_date = get_start_date()
                            month = int(month)-1
                            end_date = monthrange(int(year_of_month),int(month))[1]
                            end_date = str(year_of_month)+"-"+str(month)+"-"+str(end_date)

                        if from_words:
                            year_of_month = datetime.datetime.today().year
                            start_date=str(year_of_month)+"-"+str(month)+"-"+"01"
                            end_date = datetime.datetime.now().date().strftime("%Y-%m-%d")


                    else:
                        start_date,end_date = yearCheck(year_from_re)
            else:
                month = CheckifMon(query)
                if month:
                    if upto_words:
                        year_of_month = datetime.datetime.today().year
                        start_date="2016-01-01"
                        month = int(month)-1
                        end_date = monthrange(int(year_of_month),int(month))[1]
                        end_date = str(year_of_month)+"-"+str(month)+"-"+str(end_date)
                    if from_words:
                        year_of_month = datetime.datetime.today().year
                        start_date=str(year_of_month)+"-"+str(month)+"-"+"01"
                        end_date = datetime.datetime.now().date().strftime("%d-%m-%Y")
        if end_date and start_date:
            date_dict["fin date"] = end_date
            date_dict["start date"] = start_date

        if date_dict:
            if q_n_f:
                date_dict={}

        return_element = [date_dict]

    except Exception:
        print "Error in Date Extractor"
    return return_element
