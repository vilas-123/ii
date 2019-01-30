import re
import pandas
import datetime
import traceback
import dateutil.relativedelta
from calendar import monthrange
from pymongo import MongoClient

uri = "mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db"
client = MongoClient(uri)
sfdc_database = client.tata_sfdc_data

abbr_month_dict = {'':0,
                 'Jan':1,
                 'Feb':2,
                 'Mar':3,
                 'Apr':4,
                 'May':5,
                 'Jun':6,
                 'Jul':7,
                 'Aug':8,
                 'Sep':9,
                 'Oct':10,
                 'Nov':11,
                 'Dec':12}

full_month_dict = {'': 0,
                 'January':1,
                 'February':2,
                 'March':3,
                 'April':4,
                 'May':5,
                 'June':6,
                 'July':7,
                 'August':8,
                 'September':9,
                 'October':10,
                 'November':11,
                 'December':12}

abbr_month_list = abbr_month_dict.keys()
full_month_list = full_month_dict.keys()
l_word_to_num = ["","one","two","three","four","five","six","seven","eight","nine","ten","eleven","twelve"]

def get_start_date():
    try:
        cursor = sfdc_database.SFDeals.aggregate([ { "$group": {
        "_id": None,
        "start date": { "$min": "$LastModifiedDate" }
        }}])
        date = [doc for doc in cursor]
        start_date = [each_dic["start date"].split('T')[0] for each_dic in date if each_dic["start date"]][0]
    except Exception as e:
        print traceback.format_exc()

    return start_date

def yearCheck(year1):
    try:
        start_date, end_date = "", ""
        year_rec = int(year1)
        year_check = datetime.datetime.today()
        year_check = year_check.year
        if year_rec == year_check:
            start_date =str(year_rec)+"-01-01"
            end_date = datetime.datetime.now().date().strftime('%Y-%m-%d')
        else:
            start_date = str(year_rec)+"-01-01"
            end_date = str(year_rec)+"-12-31"

    except Exception as e:
        print traceback.format_exc()
    return start_date,end_date

def getDateUptowords(upto_words,month="",year_from_re="",year_end=False,prev=False,day_present=False,day=""):
    start_date, end_date = "", ""
    try:
        if prev:
            year =datetime.datetime.today().year - 1
        else:
            year = year_from_re if year_from_re else datetime.datetime.today().year
        start_date = get_start_date()
        if month:
            if day_present:
                end_date = str(year)+"-"+month+"-"+str(day)
            else:
                end_date = monthrange(int(year),int(month))[1]
                end_date = str(year) +"-"+str(month)+"-"+ str(end_date)
        else:
            end_date = datetime.datetime.now().date().strftime("%Y-%m-%d")
        if year_end:
            end_date = str(year)+"-12-31"

    except Exception as e:
        print traceback.format_exc()
    return start_date,end_date

def getDateFromWords(from_words,month="",year_from_re="",year_end=False,prev=False,day_present=False,day="",query=""):
    start_date, end_date = "", ""

    try:
        if prev:
            year1 =datetime.datetime.today().year - 1
        else:
            year1 = year_from_re if year_from_re else datetime.datetime.today().year
        if month:
            if day_present:
                start_date = str(year1)+"-"+month+"-"+str(day)
            else:
                start_date=str(year1)+"-"+month+"-"+ "01"
        else:
            start_date = str(year1)+"-01-01"

        end_date = datetime.datetime.now().date().strftime("%Y-%m-%d")
    except Exception as e:
        print traceback.format_exc()
    return start_date,end_date

def getQueryDate(month="",year_from_re="",year_end=False,prev=False):
    start_date, end_date = "", ""
    try:
        year_of_month = datetime.datetime.today().year - 1 if prev else datetime.datetime.today().year
        year_of_month = year_from_re if year_from_re else year_of_month
        if month:
            start_date=str(year_of_month)+"-"+month+"-"+"01"
            end_date = monthrange(int(year_of_month),int(month))[1]
            end_date = str(year_of_month)+ "-"+ month+"-"+str(end_date)
    except Exception as e:
        print traceback.format_exc()
    return start_date,end_date

def CheckifMon(query1, replace_words, from_upto_words=False):
    month = ""
    day = ""
    mon_number = ""
    try:
        query_split = query1.split()
        mon_number = ""

        for each in query_split:
            if each.title() in abbr_month_list or each.title() in full_month_list:
                month = each
        if not month:
            month = re.search(r'\s?((jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)(\w+)?)\s?',query1.lower())
            if month:
                month = month.group().strip()
                month = re.sub(r'[\d\s]','',month)

        if month:
            replace_words.append(month)
            if len(month)>3:
                mon_number = full_month_dict[month.title()]
            else:
                mon_number = abbr_month_dict[month.title()]

        mon_number = "0"+str(mon_number) if len(str(mon_number))==1 else str(mon_number)
        day = re.search(r'(\d+){1,2}\s?(th|rd|st|nd|of)(\s?(|jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)(\w+)?)\s?',query1.lower())
        if day:
            day = day.group()
            day = re.search(r'\s?\d+',day).group().strip()
        return day,mon_number,month
    except Exception as e:
        print traceback.format_exc()

def getOnlyStartDate(from_words,query_from, replace_words):
        month,year,day = "","",""
        try:
            day,month,m_name = CheckifMon(query_from, replace_words,True)

            if m_name:
                re_pattern = m_name+'?(19|20|20k|20k)?\s?(\d+)'
            else:
                re_pattern = from_words[0]+'\s?(\w+)?\s?(19|20|20k|20k)?\s?(\d+)'

            year = re.search(re_pattern,query_from).group().strip()
            year_from_re = re.search(r'(\d+)',year).group()
            replace_words.append(year_from_re)
            if len(year_from_re)==2:
                year_from_re="20"+str(year_from_re)

            if month and year_from_re and day:
                start_date,end_date = getDateFromWords(from_words,month,year_from_re,False,False,True,day)
            elif month and day:
                start_date,end_date = getDateFromWords(from_words,month,"",False,False,True,day)

            elif month and year_from_re:
                start_date,end_date = getDateFromWords(from_words,month,year_from_re,False)
            elif month:
                start_date,end_date = getDateFromWords(from_words,month,"",False)
            elif year_from_re:
                start_date,end_date = getDateFromWords(from_words,"",year_from_re,"",False)
            start_date_from = start_date
            if day.isdigit(): replace_words.append(day)

        except Exception as e:
            print traceback.format_exc()
        return start_date_from

def CheckDayEndDate(day,month):
    try:
        if (day=="1" or day=="01") and int(month) in[1,2,4,6,8,9,11]:
            day = "31"
            month = int(month)-1
            if month==0:
                month = 12
                year_from_re = int(year_from_re) - 1
        elif (day=="1" or day=="01") and int(month) in [5,7,10,12]:
            day = "30"
            month = int(month)-1
        elif (day=="1" or day=="01") and int(month) == 3:
            if (int(year_from_re)%4==0):
                day = "29"
            else:
                day = "28"
                month = int(month)-1
    except Exception as e:
        print traceback.format_exc()
    return day,month

def getOnlyEndDate(upto_words,query_upto, replace_words):
        month,year,day = "","",""
        try:
            day,month,m_name = CheckifMon(query_upto, replace_words,True)
            if m_name:
                re_pattern = m_name+'?(19|20|20k|20k)?\s?(\d+)'
            else:
                re_pattern = upto_words[0]+'\s?(\w+)?\s?(19|20|20k|20k)?\s?(\d+)'

            year = re.search(re_pattern,query_upto).group().strip()
            year_from_re = re.search(r'(\d+)',year).group()
            replace_words.append(year_from_re)
            if len(year_from_re)==2:
                year_from_re="20"+str(year_from_re)

            if month and year_from_re and day:
                start_date,end_date = getDateUptowords(upto_words,month,year_from_re,False,False,True,day)
            elif month and day:
                start_date,end_date = getDateUptowords(upto_words,month,"",False,False,True,day)
            elif month and year_from_re:
                start_date,end_date = getDateUptowords(upto_words,month,year_from_re,False)
            elif month:
                start_date,end_date = getDateUptowords(upto_words,month,"",False)
            elif year_from_re:
                start_date,end_date = getDateUptowords(upto_words,"",year_from_re,True,True)

            end_date_upto = end_date
            if day.isdigit(): replace_words.append(day)

        except Exception as e:
            print traceback.format_exc()
        return end_date_upto

def extract_multiple_dates(replace_words,upto_words=[],from_words=[],query=""):
    start_date,end_date="",""
    empty_upto = False
    empty_from = False
    match_from,match_upto="",""
    try:
        if from_words and upto_words:
            query_from  = query.split(upto_words[0])[0]
            query_upto = str(upto_words[0]) + str(query.split(upto_words[0])[1])
        if from_words:
            re_pattern_from = from_words[0]+'\s?(\w+)?\s?(19|20|20k|20k)?\s?(\d+)'
            match_from = re.search(re_pattern_from,query)
            if not match_from:
                empty_from = True

        if upto_words:
            re_pattern_upto = upto_words[0]+'\s?(\w+)?\s?(19|20|20k|20k)?\s?(\d+)'
            match_upto = re.search(re_pattern_upto,query)
            if not match_upto:
                empty_upto = True

        if match_from and match_upto:
            start_date = getOnlyStartDate(from_words,query_from, replace_words)
            end_date = getOnlyEndDate(upto_words,query_upto, replace_words)

    except Exception as e:
        print traceback.format_exc()
    return start_date, end_date , empty_from  , empty_upto

def getQuarterDetails(quarter_words,query,prev,prev_2,present,present_2,quarter_mapping,from_words,upto_words,start_date,end_date,replace_words):
        quarter_num,quarter = "", ""
        quarter_before=["1st","2nd","3rd","4th"]
        quarter_after=["1","2","3","4"]

        try:
            year_asking_about = datetime.datetime.today().year
            if start_date:
                year_asking_about = start_date.split('-')[0]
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
                        replace_words.append(number_of_quarters)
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

                        d = datetime.datetime.strptime(end_date, "%Y-%m-%d")
                        d2 = d - dateutil.relativedelta.relativedelta(months=number_of_months)
                        month = d2.date().month
                        year = year_asking_about
                        if int(month) == 12:
                            month = 1
                            year = int(d2.date().year)+1
                            start_date = str(year)+"-"+str(month)+"-01"

                        else:
                            start_date = str(d2.date().year)+"-"+str(int(month)+1)+"-01"

                    if not start_date and not end_date:
                        quarter_running = pandas.Timestamp(today).quarter
                        if quarter_running == 1:
                            quarter_num = 4
                            year_asking_about = datetime.datetime.today().year-1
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
                before_part = [x for x in quarter_before if x in query_list[0].split()]
                after_part = [x for x in quarter_after if x in query_list[2].split()]

                if before_part:
                    before_key = before_part[0]
                    for k,v in quarter_mapping.iteritems():
                        if before_key in v:
                            replace_words.append(before_key)
                            quarter = k
                if not quarter:
                    if after_part:
                        after_key = after_part[0]
                        for k,v in quarter_mapping.iteritems():
                            if after_key in v:
                                replace_words.append(after_key)
                                quarter = k
            if quarter:
                today  = datetime.datetime.now().date()
                #quarter_running = pandas.Timestamp(today).quarter
                # if int(year_asking_about)>=int(datetime.datetime.today().year):
                #     if int(quarter.replace('quarter',''))>quarter_running:
                #         print "Quarter Not Started Yet"
                #         q_n_f = True
                if quarter=="quarter1":
                    start_date= str(year_asking_about) + "-04-01"
                    end_date= str(year_asking_about) + "-06-30"
                elif quarter=="quarter2":
                    start_date= str(year_asking_about) + "-07-01"
                    end_date= str(year_asking_about) + "-09-30"
                elif quarter=="quarter3":
                    start_date=str(year_asking_about) + "-10-01"
                    end_date=str(year_asking_about)+ "-12-31"
                else:
                    year_asking_about = int(year_asking_about)+1
                    start_date= str(year_asking_about) + "-01-01"
                    end_date= str(year_asking_about) + "-03-31"
                if start_date and end_date:
                    if from_words:
                        end_date = datetime.datetime.now().date().strftime("%Y-%m-%d")
                    if upto_words:
                        start_date = get_start_date()
        except Exception as e:
            print traceback.format_exc()
        return start_date,end_date,replace_words

def lastFirst(start_words,end_words,query):
    start = False
    end = False
    re_pattern = ""
    jump_month_num=""
    jump_factor = ""
    try:
        if start_words:
            re_pattern = str(start_words[0])+'\s?(\d+)?\s?(months?)'
            start = True
        elif end_words:
            re_pattern = str(end_words[0])+'\s?(\d+)?\s?(months?)'
            end = True
        jump_factor = re.search(re_pattern,query)
        if jump_factor:
            jump_month = jump_factor.group()
            jump_month_num = re.search(r'\s?\d+',jump_month)
            if jump_month_num:
                jump_month_num = jump_month_num.group().strip()
            else:
                if 'half' in jump_month:
                    jump_month_num  = '6'
    except Exception as e:
        print traceback.format_exc()
    return start,end,jump_month_num

def daylimitCheck(day,month):
    try:
        if month in ["01","03","05","07","08","10","12"] and int(day)>31:
            day = "31"
        elif month in ["04","06","09","11"] and int(day)>30:
            day="30"
        elif month in ["02"]:
            if (int(year_from_re)%4)==0 and int(day)>29:
                day="29"
            elif int(day)>28:
                day="28"
    except Exception as e:
        print traceback.format_exc()
    return day

def DateOfFinancialYear(query,fiscal_words,prev,present,words_start,words_end,replace_words):
    after_word_year = ""
    query_year = ""
    year_digit = 0
    year = 0
    try:
        before_word = query.partition(fiscal_words[0])[0]
        if before_word:
            indicative_words = [x for x in prev if x in before_word.strip()]
            if not indicative_words:
                indicative_words = [x for x in present if x in before_word.strip()]
            if (any(x in prev for x in indicative_words)):
                re_pattern ='(last|previous|past)\s?\d+\s?'+str(fiscal_words[0])
                pastyear = re.search(re_pattern,before_word+str(fiscal_words[0]))
                if pastyear:
                    year_digit = [each for each in pastyear.group().split() if each.isdigit()][0]
                year = datetime.datetime.today().year

            if (any(x in present for x in indicative_words)):
                year = datetime.datetime.today().year+1
        if not year:
            re_pattern = str(fiscal_words[0])+'\s?(\d+)\-(\d+)\s?'
            match = re.search(re_pattern,query)
            if match:
                after_word_year = match.group().split("-")[-1]

            if not after_word_year:
                re_pattern = str(fiscal_words[0])+'\s?(\d+)+(\s\d+)\s?'
                match = re.search(re_pattern,query)
                if match:
                    after_word_year = match.group().split()[-1]

            if not after_word_year:
                re_pattern = str(fiscal_words[0])+'(\s?(\w+)?\s?(\d{4}))'
                match = re.search(re_pattern,query)
                if match:
                    after_word_year = re.search(r'\d{4}',match.group()).group()

            if not after_word_year:
                re_pattern = str(fiscal_words[0])+'\s?\d{2}'
                match = re.search(r'\d{2}',query)
                if match:
                    after_word_year = re.search(r'\d{2}',match.group()).group()

            if after_word_year:
                if len(after_word_year)==4:
                    year = after_word_year
                if len(after_word_year)==2:
                    year = "20"+str(after_word_year)
                replace_words.append(after_word_year)
        if year and year_digit != 0:
            start_date =str(int(year) - int(year_digit))+"-04-01"
            end_date = str(year)+"-03-31"
        elif year:
            start_date =str(int(year)-1)+"-04-01"
            end_date = str(year)+"-03-31"
        else:
            year = datetime.datetime.today().year
            start_date =str(year)+"-04-01"
            end_date = str(int(year) +1)+"-03-31"

        start_date_last = False
        query_mod = re.sub(r'\d+[nd]+',"second",query)
        query_mod = re.sub(r'\d+[st]+',"first",query)
        start_words = [x for x in words_start if x in query_mod.split()]
        end_words = [x for x in words_end if x in query_mod.split()]

        if start_date and end_date and(start_words or end_words):
            start,end,jump_month_num = lastFirst(start_words,end_words,query_mod)
            if start and jump_month_num:
                replace_words.append(jump_month_num)
                start_date_last = True
                end_date_day = start_date.split("-")[2]
                end_date_month = int(start_date.split("-")[1])+int(jump_month_num)
                end_date_year = start_date.split("-")[0]
                day,month = CheckDayEndDate(end_date_day,end_date_month)
                end_date = str(end_date_year)+"-"+str(month)+"-"+str(day)
            if end and jump_month_num:
                d = datetime.datetime.strptime(end_date, "%Y-%m-%d")
                d2 = d - dateutil.relativedelta.relativedelta(months=int(jump_month_num))
                d2 = d2 + datetime.timedelta(days=1)
                start_date = d2.strftime("%Y-%m-%d")
    except Exception as e:
        print traceback.format_exc()
    return start_date,end_date,start_date_last,replace_words

def JumpYears(query,prev,present,replace_words):
    start_date,end_date = "",""
    years_to_jump,num_years = '',''
    try:
        if (any(x in ["year","years"] for x in query.split())):
            num_years  = re.search(r'(last|previous|past)\s?\d+',query)
            if num_years:
               years_to_jump = [each for each in num_years.group().split() if each.isdigit()][0]
            year_prev = [x for x in prev if x in query]
            year_present = [x for x in present if x in query]
            if year_prev:
                if not years_to_jump:
                    present_y = datetime.datetime.now().year
                    start_date = str(int(present_y)-1)+"-"+"1"+"-"+"1"
                    end_date = str(int(present_y)-1)+"-"+"12"+"-"+"31"
                else:
                    replace_words.extend(years_to_jump)
                    end_date = datetime.datetime.now().date().strftime("%Y-%m-%d")
                    d = datetime.datetime.strptime(end_date, "%Y-%m-%d")
                    d2 = d - dateutil.relativedelta.relativedelta(years=int(years_to_jump))
                    start_date = d2.strftime("%Y-%m-%d")
            if not start_date and not end_date and year_present:

                end_date = datetime.datetime.now().date().strftime("%Y-%m-%d")
                start_date = datetime.datetime.today().replace(day=1,month=1).date().strftime("%Y-%m-%d")

    except Exception as e:
        print traceback.format_exc()
    return start_date,end_date,replace_words

def jumpMonths(query,prev,present,replace_words):
    start_date,end_date = "",""
    months_to_jump,num_months = [],''
    try:
        if (any(x in ["month","months"] for x in query.split())):
            num_months  = re.search(r'(last|previous|past)\s?\d+',query)
            if num_months:
                months_to_jump = [each for each in num_months.group().split() if each.isdigit()][0]
            mon_prev = [x for x in prev if x in query]
            mon_present = [x for x in present if x in query]
            if mon_prev:
                if not months_to_jump:
                    present_m = datetime.datetime.now().month
                    present_y = datetime.datetime.now().year
                    start_date = str(present_y)+"-"+str(int(present_m)-1)+"-"+"1"
                    end_date = monthrange(int(present_y),int(present_m-1))[1]
                    end_date = str(present_y)+"-"+str(int(present_m-1))+"-"+str(end_date)
                else:
                    replace_words.extend(months_to_jump)
                    end_date = datetime.datetime.now().date().strftime("%Y-%m-%d")
                    d = datetime.datetime.strptime(end_date, "%Y-%m-%d")
                    d2 = d - dateutil.relativedelta.relativedelta(months=int(months_to_jump))
                    start_date = d2.strftime("%Y-%m-%d")
            if not start_date and not end_date:
                if mon_present:
                    end_date = datetime.datetime.now().date().strftime("%Y-%m-%d")
                    start_date = datetime.datetime.today().replace(day=1).date().strftime("%Y-%m-%d")
    except Exception as e:
        print traceback.format_exc()
    return start_date,end_date,replace_words

def fiscalYearExtractor(query):
    quarter_mapping={
    "quarter1":["1st","1"],
    "quarter2":["2nd","2"],
    "quarter3":["3rd","3"],
    "quarter4":["4th","4"]}
    quarter_list =["quarters","quarter","q1","q2","q3","q4","Q1","Q2","Q3","Q4"]
    date_dict = {}
    term_words = ["fiscal year","FY","fy","financial year"]
    return_element = []
    replace_words = []
    start_date = ""
    end_date = ""
    q_n_f =  False
    empty_from = False
    empty_upto = False
    year_digit = 0
    prev = ["previous","last", "past"]
    present = ["this","current","ongoing","present"]
    prev_2 = ["upto", "until", "till", "prior to", "uptil", "to","untill","uptill"]
    present_2 = ["since","from","between"]
    words_start = ["first","initial","starting"]
    words_end = ["second","ending","other","last","latter"]
    try:
        fiscal_words = [x for x in term_words if x in query]
        upto_words = [x for x in prev_2 if x in query.split()]
        from_words = [x for x in present_2 if x in query.split()]
        quarter_words = [x for x in quarter_list if x in query.split()]

        r_words = [x for x in l_word_to_num if x in query.split()]
        if r_words:
            for each in r_words:
                if each in l_word_to_num:
                    index = l_word_to_num.index(each)
                    query = query.replace(each,str(index))

        if from_words and upto_words:
            start_date,end_date,empty_from,empty_upto = extract_multiple_dates(replace_words, upto_words,from_words,query)
        elif from_words:
            start_date,end_date,empty_from,empty_upto = extract_multiple_dates(replace_words, upto_words,from_words,query)
        elif upto_words:
            start_date,end_date,empty_from,empty_upto = extract_multiple_dates(replace_words, upto_words,from_words,query)

        if empty_from:from_words=[]
        if empty_upto:upto_words=[]

        if not start_date and not end_date:
            if fiscal_words:
                replace_words.extend(fiscal_words)
                start_date,end_date,start_date_end,replace_words = DateOfFinancialYear(query,fiscal_words,prev,present,words_start,words_end,replace_words)

        if quarter_words:
            replace_words.extend(quarter_words)
            if start_date and end_date and not(start_date_end):
                start_date,end_date,replace_words = getQuarterDetails(quarter_words,query,prev,prev_2,present,present_2,quarter_mapping,from_words,upto_words,start_date,end_date,replace_words)
            elif not start_date and not end_date:
                start_date,end_date,replace_words = getQuarterDetails(quarter_words,query,prev,prev_2,present,present_2,quarter_mapping,from_words,upto_words,start_date,end_date,replace_words)


        if not start_date and not end_date:
            day, month, m_name = CheckifMon(query, replace_words)
            no_fin_year_prev = [x for x in prev if x in query]
            if len(no_fin_year_prev)>=1 and month:
                if upto_words:
                    start_date,end_date = getDateUptowords(upto_words,month,"",False,True)
                elif from_words:
                    start_date,end_date = getDateFromWords(from_words,month,"",False,True)
                elif not from_words and not upto_words:
                    start_date,end_date =  getQueryDate(month,"",False,True)

            if len(no_fin_year_prev)>=1 and not month:
                if upto_words:
                    start_date,end_date = getDateUptowords(upto_words,"","",True,True)
                if from_words:
                    start_date,end_date = getDateFromWords(from_words,"","",False,True)

        if not start_date and not end_date:
            no_fin_year_present = [x for x in present if x in query]
            if len(no_fin_year_present)>=1 and month:
                if from_words:
                    start_date,end_date = getDateFromWords(from_words,month,"",False)
                elif upto_words:
                    start_date,end_date = getDateUptowords(upto_words,month,"",False)

                elif not from_words and not upto_words:
                    start_date,end_date = getQueryDate(month,"",False,False)

            if len(no_fin_year_present)>=1 and not month:
                if upto_words:
                    start_date,end_date = getDateUptowords(upto_words,"","",False)
                elif from_words:
                    start_date,end_date = getDateFromWords(from_words,"","",False)


        if not start_date and not end_date:
                #match_date = re.search(r'(?<!than) \d{4} ?(?!USD|INR|dollar\w?\.[0-9])',query,flags=re.I)
                match_date = re.search(r'(?!.*(max[\w+]?|min[\w+]?|than|atleast).*)\s?\d{4}?(?!.*(USD|INR|dollars?|m|millions?|billions?|b).*)',query,flags=re.I)
                year_from_re = ""
                if match_date:
                    year_from_re = match_date.group().strip()
                if not year_from_re:
                    #match_date = re.search(r'(?<!than) \d{2} ?(?!USD|INR|dollar|million|millions|billion|billions|m|b\w?\.[0-9])',query,flags=re.I)
                    match_date = re.search(r'(?!.*(max[\w+]?|min[\w+]?|than|atleast).*)\s?\d{4}?(?!.*(USD|INR|dollars?|m|millions?|billions?|b).*)',query,flags=re.I)
                    if match_date:
                        year_from_re = match_date.group().strip()
                        year_from_re = "20"+year_from_re

                if year_from_re:

                    replace_words.append(year_from_re)
                    query_mod = re.sub(r'\d+[nd]+',"second",query)
                    query_mod = re.sub(r'\d+[st]+',"first",query)
                    start_words = [x for x in words_start if x in query_mod.split()]
                    end_words = [x for x in words_end if x in query_mod.split()]
                    start,end,jump_month_num = lastFirst(start_words,end_words,query_mod)
                    if start and jump_month_num:
                        start_date = str(year_from_re)+"-01-01"
                        d = datetime.datetime.strptime(start_date, "%Y-%m-%d")
                        d2 = d + dateutil.relativedelta.relativedelta(months=int(jump_month_num))
                        end_date = d2.strftime("%Y-%m-%d")
                        day,month = CheckDayEndDate("1",end_date.split("-")[1])
                        end_date = str(year_from_re)+"-"+str(month)+"-"+str(day)

                    if end and jump_month_num:
                        end_date = str(year_from_re)+"-12-31"
                        d = datetime.datetime.strptime(end_date, "%Y-%m-%d")
                        d2 = d - dateutil.relativedelta.relativedelta(months=int(jump_month_num))
                        d2 = d2 + datetime.timedelta(days=1)
                        start_date = d2.strftime("%Y-%m-%d")

                    if not start_date and not end_date:
                        day,month,m_n = CheckifMon(query, replace_words,True)
                        if month:
                            if day:
                                day = daylimitCheck(day,month)
                                replace_words.extend([day,m_n])
                            if upto_words and day:
                                start_date,end_date = getDateUptowords(upto_words,month,year_from_re,False,False,True,day)
                            elif upto_words:
                                start_date,end_date = getDateUptowords(upto_words,month,year_from_re,False)

                            if from_words and day:
                                start_date,end_date = getDateFromWords(from_words,month,year_from_re,False,False,True,day)
                            elif from_words:
                                start_date,end_date = getDateFromWords(from_words,month,year_from_re,False)

                            if not upto_words and not from_words:
                                start_date,end_date =  getQueryDate(month,year_from_re,False,False)
                        else:
                            start_date,end_date = yearCheck(year_from_re)

                else:
                    day,month,m_n = CheckifMon(query,replace_words, True)
                    if month:
                        if day:
                            day = daylimitCheck(day,month)
                            replace_words.extend([day,m_n])
                        if upto_words and day:
                            start_date,end_date = getDateUptowords(upto_words,month,"",False,False,True,day)
                        elif upto_words:
                            start_date,end_date = getDateUptowords(upto_words,month,"",False)

                        if from_words and day:
                            start_date,end_date = getDateFromWords(from_words,month,"",False,False,True,day)
                        elif from_words:
                            start_date,end_date = getDateFromWords(from_words,month,"",False)

        if not start_date and not end_date:
            start_date,end_date,replace_words = JumpYears(query,prev,present,replace_words)

        if not start_date and not end_date:
            start_date,end_date,replace_words = jumpMonths(query,prev,present,replace_words)

        if end_date and start_date:
            date_dict["fin date"] = end_date
            date_dict["start date"] = start_date

        if date_dict:
            return_element = [date_dict]

    except Exception:
        print "Error in Date Extractor"
    return return_element, replace_words


if __name__ == '__main__':
    query = raw_input("enter query\n")
    op = fiscalYearExtractor(query.lower())
    print op
