import json
import os
import traceback

class IctDataTransformation(object):

    def __init__(self):
        self.ict_dict = {
                "overview" : ["FITB_P", "EITB_P", "IITB_P", "FITB_C"],
                "by_segment" : ["FITB_P", "EITBP_HW", "EITBP_SW", "EITBP_Srv", "EITBP_Con", "EITBP_Com", "EITBP_Otr", "EISP_ITS"],
                "by_channel" : ["FITB_P", "EISP_TV", "EISP_LRTP", "EISP_Telco", "EISP_SI", "EISP_SO", "EISP_CF", "EISP_ITS"],
                "by_function" : ["FITB_P", "ITBAP_DC", "ITBAP_SD", "ITBAP_EUC", "ITBAP_Net", "ITBAP_App", "ITBAP_Com", "ITBAP_Mnt"],
                "operational_ict" : ["FITB_P", "OITBP_ENITP", "OITBP_RESA", "ITSD_Total"],
                "hardware" : ["EITBP_HW", "FITB_P","HBAP_NCE", "HBAP_Scrt", "HBAP_Srvs", "HBAP_DLTC", "HBAP_MD", "HBAP_Prpls", "HBAP_Strg", "HBAP_IaaS"],
                "software_segment" : ["EITBP_SW", "FITB_P", "SBAaTP_EA", "SBAaTP_IM", "SBAaTP_ITMS", "SBAaTP_Scrt", "SBAaTP_SWInf", "SBAaTP_Othr"],
                "software_breakdown" : ["EITBP_SW", "FITB_P", "SBAP_SWL", "SBAP_SWVSC", "SBAP_SaaS", "SBAP_PaaS", "SBAP_Othr"],
                "it_services" : ["EITBP_Srv", "FITB_P", "TPITSBP_AS", "TPITSBP_HDCS", "TPITSBP_SPS", "TPITSBP_DSUS", "TPITSBP_SS", "TPITSBP_SI", "TPITSBP_Othr"],
                "consulting" : ["EITBP_Con", "FITB_P", "ITCSP_SPDC", "ITCSP_DRBCP", "ITCSP_TEOC"],
                "communications_services" : ["EITBP_Com", "FITB_P", "TBP_CS", "TBP_NS", "TBP_FV", "TBP_BB", "TBP_MV", "TBP_MD", "TBP_MHIPPBX", "TBP_SDWAN", "TBP_Other"],
                "other" : ["FITB_P", "EITBP_Otr"],
                "internal_development_and_maintenance" : ["FITB_P", "EISP_ITS"]
                }

        self.preprocess_dict = {
                                "overview" : {"total" : "FITB_P" , "subsection_total" : ""},
                                "by_segment" : {"total" : "FITB_P", "subsection_total" : ""},
                                "by_channel" : {"total" : "FITB_P", "subsection_total" : ""},
                                "by_function" : {"total" : "FITB_P" , "subsection_total" : ""},
                                "operational_ict" : {"total" : "FITB_P", "subsection_total" : ""},
                                "hardware" : {"total" : "EITBP_HW", "subsection_total" : "FITB_P"},
                                "software_segment" : {"total" : "EITBP_SW", "subsection_total" : "FITB_P"},
                                "software_breakdown" : {"total" : "EITBP_SW", "subsection_total" : "FITB_P"},
                                "it_services" : {"total" : "EITBP_Srv", "subsection_total" : "FITB_P"},
                                "consulting" : {"total" : "EITBP_Con", "subsection_total" : "FITB_P"},
                                "communications_services" : {"total" : "EITBP_Com", "subsection_total" : "FITB_P"},
                                "other" : {"total" : "FITB_P", "subsection_total" : ""},
                                "internal_development_and_maintenance" : {"total" : "FITB_P", "subsection_total" : ""}
                                }

    def readJson(self, filename = ""):
        try:
            dicti = {}
            with open(filename, "r") as rj:
                dicti = json.load(rj)
        except Exception as e:
            print "\n Error in readJson : ", traceback.format_exc()
        return dicti

    def writeJson(self, filename = "", dicti = {}):
        try:
            with open(filename, "w") as wj:
                json.dump(dicti, wj, indent = 4)
        except Exception as e:
            print "\n Error in writeJson : ", traceback.format_exc()

    def getPercentage(self, denominator = "" , numerator = "") :
        try:
            percentage = "0"
            percentage = ((float(numerator) * 100.0 )/ float(denominator))
            percentage = str(round(percentage, 2))
        except Exception as e:
            print "\n Error in getPercentage : ", traceback.format_exc()
        return percentage

    def valRepresentation(self, val_rep = "0"):
       try:
           val_rep = str(round(float(val_rep), 2))
           int_val = val_rep.split('.')[0]
           dec_val = val_rep.split('.')[1]
           val_rep = format(int(int_val), ",d")
           val_rep = val_rep + "." + dec_val
           # val_rep = format(float(val_rep), ",f")
       except Exception as e:
           print "\n Error in valRepresentation : ", traceback.format_exc()
       return val_rep

    def changeInBudget(self, prev_yr_val, cur_yr_val):
        try:
            diff_val = "0"
            diff_val = str(round(float(cur_yr_val) - float(prev_yr_val)))
        except Exception as e:
            print "\n Error in changeInBudget : ", traceback.format_exc()
        return diff_val

    def createDict(self , raw_ict_dict = {} ):
        try:
            output_dict = {}
            # raw_ict_dict = self.readJson("./ict/data/"+ company_id +"ict_raw_data.json")
            for key in self.ict_dict:
                dicti = {}
                for val in self.ict_dict[key]:
                    if val in raw_ict_dict and val not in dicti:
                        dicti[val] = raw_ict_dict[val]
                        output_dict[key] = dicti 
                        # self.writeJson("./ict/data/" + company_id  + key + ".json", dicti)
        except Exception as e:
            print "\n Error in preprocessData : ", traceback.format_exc()
        return output_dict    

    def processDict(self , output_dict = {} ):
        try:
            processed_dict = {}
            file_list = self.ict_dict.keys()
            for f1 in file_list:
                if f1 in output_dict:
                    dicti = output_dict[f1]
                    for key in self.ict_dict[f1]:
                        if key in dicti:
                            if float(dicti[key]["budget_numerical"]) <= 0.005:
                                dicti[key]["budget_representation"] = dicti[key]["budget_numerical"]
                            else:
                               dicti[key]["budget_representation"] = self.valRepresentation(dicti[key]["budget_numerical"])
                            if f1 in self.preprocess_dict and key == self.preprocess_dict[f1]["total"]:
                                 total = "0"
                                 total = dicti[key]["budget_numerical"]
                            # if key not in ["FITB_C"]:
                            if key == self.preprocess_dict[f1]["subsection_total"]:
                                dicti[key]["budget_percentage"] = "100.0"
                            else:
                                dicti[key]["budget_percentage"] = self.getPercentage(total, dicti[key]["budget_numerical"])
                            if key in ["FITB_C"]:
                                dicti[key]["change_in_budget_numerical"] =  self.changeInBudget(dicti[key]["budget_numerical"], total)
                                dicti[key]["change_in_budget_representation"] = self.valRepresentation(dicti[key]["change_in_budget_numerical"])
                                dicti[key]["change_in_percentage"] = str(round(float(100.00) - float(self.getPercentage(total, dicti[key]["budget_numerical"])), 2))
                            # dicti[key]["budget_percentage"] = self.getPercentage(total, dicti[key]["budget_numerical"])
                    processed_dict[f1 +"_processed"] = dicti
                # self.writeJson("./ict/data/"+ company_id + f1 +"_processed.json", dicti)
        except Exception as e:
            print "\n Error in processDict : ", traceback.format_exc()
        return processed_dict    
        
    def main(self, ict_raw_data_dict ):
        try:
            output_dict = {}
            #print "\n Inside ICT data transformation Main : "
            output_dict = self.createDict( ict_raw_data_dict )
            processed_dict = self.processDict( output_dict )
            #print "done ictDATAtransformation"
        except Exception as e:
            print "\n Error in main : ", traceback.format_exc()
        return processed_dict 
            
if __name__ == "__main__":
    obj = IctDataTransformation()
    obj.main()
