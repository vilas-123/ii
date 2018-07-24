import json
import os
import traceback

class IctDataTransformation(object):

    def __init__(self):
        self.ict_dict = {
                "overview" : ["P_FITB_P", "P_EITB_P", "P_IITB_P", "P_FITB_C"],
                "by_segment" : ["P_FITB_P", "P_EITBP_HW", "P_EITBP_SW", "P_EITBP_Srv", "P_EITBP_Con", "P_EITBP_Com", "P_EITBP_Otr", "P_EISP_ITS"],
                "by_channel" : ["P_FITB_P", "P_EISP_TV", "P_EISP_LRTP", "P_EISP_Telco", "P_EISP_SI", "P_EISP_SO", "P_EISP_CF", "P_EISP_ITS"],
                "by_function" : ["P_FITB_P", "P_ITBAP_DC", "P_ITBAP_SD", "P_ITBAP_EUC", "P_ITBAP_Net", "P_ITBAP_App", "P_ITBAP_Com", "P_ITBAP_Mnt"],
                "operational_ict" : ["P_FITB_P", "P_OITBP_ENITP", "P_OITBP_RESA", "P_ITSD_Total"],
                "hardware" : ["P_EITBP_HW", "P_FITB_P","P_HBAP_NCE", "P_HBAP_Scrt", "P_HBAP_Srvs", "P_HBAP_DLTC", "P_HBAP_MD", "P_HBAP_Prpls", "P_HBAP_Strg", "P_HBAP_IaaS"],
                "software_segment" : ["P_EITBP_SW", "P_FITB_P", "P_SBAaTP_EA", "P_SBAaTP_IM", "P_SBAaTP_ITMS", "P_SBAaTP_Scrt", "P_SBAaTP_SWInf", "P_SBAaTP_Othr"],
                "software_breakdown" : ["P_EITBP_SW", "P_FITB_P", "P_SBAP_SWL", "P_SBAP_SWVSC", "P_SBAP_SaaS", "P_SBAP_PaaS", "P_SBAP_Othr"],
                "it_services" : ["P_EITBP_Srv", "P_FITB_P", "P_TPITSBP_AS", "P_TPITSBP_HDCS", "P_TPITSBP_SPS", "P_TPITSBP_DSUS", "P_TPITSBP_SS", "P_TPITSBP_SI", "P_TPITSBP_Othr"],
                "consulting" : ["P_EITBP_Con", "P_FITB_P", "P_ITCSP_SPDC", "P_ITCSP_DRBCP", "P_ITCSP_TEOC"],
                "communications_services" : ["P_EITBP_Com", "P_FITB_P", "P_TBP_CS", "P_TBP_NS", "P_TBP_FV", "P_TBP_BB", "P_TBP_MV", "P_TBP_MD", "P_TBP_MHIPPBX", "P_TBP_SDWAN", "P_TBP_Other"],
                "other" : ["P_FITB_P", "P_EITBP_Otr"],
                "internal_development_and_maintenance" : ["P_FITB_P", "P_EISP_ITS"]
                }

        self.preprocess_dict = {
                                "overview" : {"total" : "P_FITB_P" , "subsection_total" : ""},
                                "by_segment" : {"total" : "P_FITB_P", "subsection_total" : ""},
                                "by_channel" : {"total" : "P_FITB_P", "subsection_total" : ""},
                                "by_function" : {"total" : "P_FITB_P" , "subsection_total" : ""},
                                "operational_ict" : {"total" : "P_FITB_P", "subsection_total" : ""},
                                "hardware" : {"total" : "P_EITBP_HW", "subsection_total" : "P_FITB_P"},
                                "software_segment" : {"total" : "P_EITBP_SW", "subsection_total" : "P_FITB_P"},
                                "software_breakdown" : {"total" : "P_EITBP_SW", "subsection_total" : "P_FITB_P"},
                                "it_services" : {"total" : "P_EITBP_Srv", "subsection_total" : "P_FITB_P"},
                                "consulting" : {"total" : "P_EITBP_Con", "subsection_total" : "P_FITB_P"},
                                "communications_services" : {"total" : "P_EITBP_Com", "subsection_total" : "P_FITB_P"},
                                "other" : {"total" : "P_FITB_P", "subsection_total" : ""},
                                "internal_development_and_maintenance" : {"total" : "P_FITB_P", "subsection_total" : ""}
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
                            # if key not in ["P_FITB_C"]:
                            if key == self.preprocess_dict[f1]["subsection_total"]:
                                dicti[key]["budget_percentage"] = "100.0"
                            else:
                                dicti[key]["budget_percentage"] = self.getPercentage(total, dicti[key]["budget_numerical"])
                            if key in ["P_FITB_C"]:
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
