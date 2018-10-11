import json
import traceback

def generateICTinsights(ict_data,lob):
    response = ""
    try:
        company_name = ict_data["company_name"]
        value = ""
        lob = lob.strip().lower()
        if lob =='nws' or lob =='ucc':
            sub_key  = "Network services"
            main_key  = "bySegment"
            segment = "Communications"

        elif lob == "cloud & mhs":
            sub_key = "Data centre"
            main_key = "byFunction"
            value_dict = ict_data['company_data'][main_key]
            if value_dict:
                dict_list = sorted(value_dict,key=lambda k:float(k['y']),reverse =True)[0]
                value = [d for d in value_dict if d['name']==sub_key][0]
                if not( dict_list == value[0]):
                    response = "The ICT budget of "+ company_name + " for " + sub_key +" is " +value+" Million USD for year 2018.The Company has mainly focused on"+" "+ dict_list['name']+" "+"with a budget of "+dict_list['y']+" Million USD."
                else:
                    response = "The ICT budget of "+ company_name + " for " + sub_key +" is " +value+" Million USD for year 2018."

            print response

        elif lob == 'security':
            sub_key = "Security"
            segment = "Hardware"
            main_key = "bySegment"

        elif lob == 'move':
            main_key = "bySegment"
            segment ="Services"
            sub_key = "Internet of Things (IoT)"

        else:
            response = "Total ICT Expenditue of the Company is "+ str(ict_data["widget_data"]["total_ict_expenditure"]) + " Million USD for year 2018."

        if not response:
            value_dict = ict_data['company_data'].get(main_key,{},).get(segment,{}).get('subSegment',{})
            if value_dict:
                dict_list = sorted(value_dict,key=lambda k:float(k['value']),reverse =True)[0]
                value = [d['value'] for d in value_dict if d['name']==sub_key][0]

                if not( dict_list == value[0]):
                    response = "The ICT budget of "+ company_name + " for " + sub_key +" is " +value+" Million USD for year 2018.The Company has mainly focused on"+" "+ dict_list['name']+" "+"with a budget of "+dict_list['value']+" Million USD."
                else:
                    response = "The ICT budget of "+ company_name + " for " + sub_key +" is " +value+" Million USD for year 2018."


        if not response:
            response = "Total ICT Expenditue of the Company is "+ str(ict_data["widget_data"]["total_ict_expenditure"]) + " Million USD for year 2018."
    except Exception as e:
        print "Error in generateICTinsights:\n", traceback.format_exc(),e
    return {"statement":response}
