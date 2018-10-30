import traceback
import json

with open("./opportunity/mapping.json") as file1 : mapping_json=json.load(file1)
def finalDict(main_key,f_dict,jsonFormat,future_pred_dict,predicted_percentage=''):
        if main_key not in future_pred_dict:
                future_pred_dict[main_key]={}
        for key,value in f_dict.items():
                if key in jsonFormat:
                        future_pred_dict[main_key][value] = round(float(jsonFormat[key]),2)
        if predicted_percentage:
                future_pred_dict[main_key][main_key] =  round(float( predicted_percentage),2)
        return future_pred_dict
  
def generateICTinsights(LOB,jsonFormat):
        insight_present,insight_future,future_dict = "","",{}
        LOB = LOB.lower().strip()
        future_dict={}
        try:
                if LOB=='nws':
                    SD_WAN = 'P_SBAP_SDNSDWAN'
                    Broadband = 'P_TBP_BB'
                    Network_services ='P_TBP_NS'
                    total_value = 'P_EITBP_Com'
                    Others ='P_TBP_Other'
                    total_value = float(jsonFormat[total_value])+float(jsonFormat[Others])
        
                    f_dict = mapping_json['Network(Service)']
                    value_dict = {}
                    value_dict['Broadband'] = jsonFormat.get(Broadband,"")
                    value_dict['Network services'] = jsonFormat.get(Network_services,"")
                    value_dict['SD_WAN'] = jsonFormat[SD_WAN]
                    value_spent = value_dict.values()
                    value_spent = [float(x) for x in value_dict.values()]
                    value_spent = sum(value_spent)
                    
                    
                    percentage_spent = (value_spent/float(total_value))*100
                    predicted_percentage = jsonFormat['P_TPNTW_P']       
                    insight_present  = "The company's spending budget for Network and Communications is $"+str(round(total_value,2))+" Million of which "+str(round(percentage_spent,2))+"% is allocted to network services (SD-WAN, Broadband, and Network Services)."      
                    insight_future = "The likelihood of the company investing in Network (services) over the next 2 years is "+ str(round(float(predicted_percentage),2)) +"%."
                    future_dict = finalDict('Network(Service)',f_dict,jsonFormat,future_dict,predicted_percentage)
        
                            
                elif LOB=="cloud & mhs":
                    cloud_management_service = 'P_TPITSBP'
                    hosting_and_data_center_services ='P_TPITSBP_HDCS'
                    storage_services = 'P_TPITSBP_SS'
                    others ='P_TPITSBP_Othr'
                    total_value = float(jsonFormat['P_EITBP_Srv'])
                    f_dict = mapping_json['Data center & virtualization(Service)']
                    f_dict_1 = mapping_json['Cloud computing']
            
                    value_dict = {}
                    value_dict['hosting_and_data_center_services'] = jsonFormat.get(hosting_and_data_center_services,"")
                    value_dict['storage_services'] = jsonFormat.get(storage_services,"")
                    value_dict['cloud_management_service'] = jsonFormat.get(cloud_management_service,"")
                    
                    value_spent = value_dict.values()
                    value_spent = [float(x) for x in value_dict.values()]
                    value_spent = sum(value_spent)
                    percentage_spent = ((value_spent/float(total_value))*100)
                    predicted_percentage_data_centre = jsonFormat['P_TPDCV_P']
                    predicted_percentage_cloud = jsonFormat['P_TPCld_P']
                    
                    insight_present  ="The company's spending budget for ICT Services is $"+ str(round(total_value,2))+" Million of which "+ str(round(percentage_spent,2))+"% is allocted to cloud and DC services (Hosting & Data Center Services, Storage Services, and Cloud Management Services)."
                    insight_future = "The likelihood of the company investing in Cloud Computing and Data Center & Virtualization (services) over the next 2 years is "+ str(round(float(predicted_percentage_cloud),2))+" and " +str(round(float(predicted_percentage_data_centre),2)) +" respectively."
                    future_dict = finalDict('Data center & virtualization(Service)',f_dict,jsonFormat,future_dict,predicted_percentage_data_centre)
                    future_dict = finalDict('Cloud computing',f_dict_1,jsonFormat,future_dict,predicted_percentage_cloud)
            
                elif LOB=='mobility':
                    predicted_percentage = jsonFormat['P_TPIOTP_A']
                    f_dict = mapping_json['Internet of things (IoT)-Connectivity']
                    f_dict_1 = mapping_json['Internet of things (IoT)-Software']
                    f_dict_2 = mapping_json['Internet of things (IoT)-Hardware']
                    insight_present = ''
                    future_dict = finalDict('Internet of things (IoT)-Connectivity',f_dict,jsonFormat,future_dict,predicted_percentage)
                    future_dict = finalDict('Internet of things (IoT)-Software',f_dict_1,jsonFormat,future_dict,predicted_percentage)
                    future_dict = finalDict('Internet of things (IoT)-Hardware',f_dict_2,jsonFormat,future_dict,predicted_percentage)
                    insight_future = "The likelihood of the company investing in Internet of things over the next 2 years is "+ str(round(float(predicted_percentage),2))+"%."   
                
                elif LOB=='mss':
                    security_private_services = 'P_TPITSBP_SPS'
                    security = 'P_SBAaTP_Scrt'
                    value_dict = {}
                    value_dict['security_private_services'] = jsonFormat.get(security_private_services,"")
                    value_dict['security'] = jsonFormat.get(security,"")
                    total_value = float(jsonFormat['P_EITBP_Srv'])
                    value_spent = value_dict['security_private_services']
                    
                    f_dict = mapping_json['Security(Software)']
                    f_dict_1 = mapping_json['Security(Service)']
                    
                    percentage_spent = ((float(value_spent)/float(total_value))*100)
                    predicted_percentage_security = jsonFormat['P_TPSrty_P']
          
                    insight_present = "The company's spending budget for ICT Services is $"+str(round(total_value,2))+ " Million of which "+str(round(percentage_spent,2))+ "% is allocted to Security & Privacy Services."
                    insight_future = "The likelihood of the company investing in Security over the next 2 years is "+str(round(float(predicted_percentage_security),2)) +"%."
                    
                    future_dict = finalDict('Security(Software)',f_dict,jsonFormat,future_dict,predicted_percentage_security)
                    future_dict = finalDict('Security(Service)',f_dict_1,jsonFormat,future_dict,predicted_percentage_security)
                    
                    
                elif LOB=='ucc':
                    communication_software = 'P_SBaTP_CS'
                    managed_ip_telephony_service = "P_TBP_MHIPPBX"
                    fixed_voice = "P_TBP_FV"
                    conferencing_services = 'P_TBP_CS'
                    total_value = 'P_EITBP_Com'
                    Others ='P_TBP_Other'
                    f_dict = mapping_json['Communications & collaboration']
                    total_value = float(jsonFormat[total_value])+float(jsonFormat[Others])
                    value_dict = {}
                    value_dict['communication_software'] = jsonFormat.get(communication_software,"")
                    value_dict['managed_ip_telephony_service'] = jsonFormat.get(managed_ip_telephony_service,"")
                    value_dict['fixed_voice'] = jsonFormat.get(fixed_voice,"")
                    value_dict['conferencing_services'] = jsonFormat.get(conferencing_services,"")
                    value_spent = value_dict.values()
                    value_spent = [float(x) for x in value_dict.values()]
                    value_spent = sum(value_spent)
                    percentage_spent = ((value_spent/float(total_value))*100)
                    predicted_percentage = jsonFormat["P_TPCC_P"]
                    
                    insight_present = "The company's spending budget for Network and Communications is $"+str(round(total_value,2))+" Million of which "+str(round(percentage_spent,2))+"% is allocted to Communications (Managed IP Telephony, Fixed Voice, Conferencing Services)."
                    insight_future = "The likelihood of the company investing in Communications & Collaboration over the next 2 years is "+ str(round(float(predicted_percentage),2)) +"%."
                    future_dict = finalDict('Communications & collaboration',f_dict,jsonFormat,future_dict,predicted_percentage)
                else:
                        if "P_FITB_P" in jsonFormat:
                                insight_present = "Total ICT Expenditure of the Company for this year is $"+ str(round(float(jsonFormat["P_FITB_P"]),2))+" Million."
        except Exception as e:
            print  "Error in generateICTinsights:\n", traceback.format_exc(),e
        return insight_present,insight_future,future_dict