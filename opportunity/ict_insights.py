import json
import traceback

def generateICTinsights(ict_data,lob):
    response = ""
    if ict_data:
        company_name = ict_data["company_name"]
        try:
            lob = lob.strip().lower()
            value = []
            if lob =='nws' or lob =='ucc':
                sub_key  = "Network services"
                main_key  = "bySegment"
                segment = "Communications services"

            elif lob == "cloud & mhs":
                sub_key = "Data centre"
                main_key = "byFunction"
                value_dict = ict_data['company_data'][main_key]
                if value_dict:
                    dict_list = sorted(value_dict,key=lambda k:float(k['y']),reverse =True)[0]
                    value = [d for d in value_dict if d['name'].lower()==sub_key.lower()][0]
                    if value:
                        if not( dict_list == value):
                            response = "The ICT budget of "+ company_name + " for " + sub_key +" is " +value['y']+" Million USD for year 2018. The Company has mainly focused on"+" "+ dict_list['name']+" "+"with a budget of "+str(dict_list['y'])+" Million USD."
                        else:
                            response = "The ICT budget of "+ company_name + " for " + sub_key +" is " +value['y']+" Million USD for year 2018."

            elif lob == 'security':
                sub_key = "Security"
                segment = "Hardware"
                main_key = "bySegment"

            elif lob == 'move':
                main_key = "bySegment"
                segment ="Services"
                sub_key = "Internet of Things (IoT)"

            else:
                response = "Total ICT Expenditue of the Company is "+str(ict_data["widget_data"]["total_ict_expenditure"]) + " Million USD for year 2018."

            if not response:
                value_dict = ict_data['company_data'].get(main_key,{},).get(segment,{}).get('subSegment',{})
                if not value_dict and lob=='nws':
                     segment = "Services"

                if not value_dict and lob=='cloud & mhs':
                    sub_key = "Cloud Services"
                    main_key = "bySegment"
                    segment ="Services"



                value_dict = ict_data['company_data'].get(main_key,{},).get(segment,{}).get('subSegment',{})
                if value_dict:
                    dict_list = sorted(value_dict,key=lambda k:float(k['value']),reverse =True)[0]
                    value = [d for d in value_dict if d['name'].lower()==sub_key.lower()][0]

                    if value:
                        if not( dict_list == value):
                            response = "The ICT budget of "+ company_name + " for " + sub_key +" is " +str(value['value'])+" Million USD for year 2018.The Company has mainly focused on"+" "+ dict_list['name']+" "+"with a budget of "+str(dict_list['value'])+" Million USD."
                        else:
                            response = "The ICT budget of "+ company_name + " for " + sub_key +" is " +str(value['value'])+" Million USD for year 2018."


            if not response:
                response = "Total ICT Expenditue of the Company is "+str(ict_data["widget_data"]["total_ict_expenditure"]) + " Million USD for year 2018."
        except Exception as e:
            print "Error in generateICTinsights:\n", traceback.format_exc(),e
    return {"statement":response}



# with open('/home/user/Desktop/ict_json.json') as file_name:
#     ict_data = json.load(file_name)
#
#
#
# print(generateICTinsights(ict_data,"nws"))
