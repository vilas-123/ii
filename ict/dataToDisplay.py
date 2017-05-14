import json
from pprint import pprint
import traceback

class DisplayData(object):

    def __init__(self):
        pass


    def readJson(self,  company_id ,filename = ""):
        try:
            dicti = {}
            with open("./data/" + company_id + filename + ".json", "r") as rj:
                dicti = json.load(rj)
        except Exception as e:
            print "\n Error in readJson : ", traceback.format_exc()
        return dicti


    def writeJson(self, company_id , filename = "", dicti = {}):
        try:
            with open('./data/' +  company_id  + filename+".json", "w") as wj:
                json.dump(dicti, wj, indent = 4)
        except Exception as e:
            print "\n Error in writeJson : ", traceback.format_exc()

    def arrangeKeys( self , dictToArrange = {} ):
        try:
            pass
        except Exception as e:
            print "\n Error in writeJson : ", traceback.format_exc()
    
    def generateFinalData(self ,  company_id , channel , function , segment ):
        try:
            dataToVisualise = { "byChannel" : [] ,
                                "byFunction" : [] ,
                                "bySegment" : {}
                            }
            dataToVisualise['byChannel'] = channel
            dataToVisualise['byFunction'] = function
            dataToVisualise['bySegment'] = segment
            self.writeJson( company_id ,'dataToVisualize',dataToVisualise)
        except Exception as e:
            print "\n Error in generateFinalData : ", traceback.format_exc()
        return dataToVisualise


    def getDataByChannel(self ,  company_id , byChannel):
        try:
            channelData = []
            readFile = self.readJson( company_id , byChannel)
            for key in readFile:
                dicti = { "name" : "" , "y" : ""}
                if key == 'P_FITB_P':
                    dicti["name"] = readFile[key]["key_representation"]
                    dicti["y"] = readFile[key]["budget_representation"]
                    channelData.append(dicti)
                else:
                    dicti["name"] = readFile[key]["key_representation"]
                    dicti["y"] = readFile[key]["budget_percentage"]
                    channelData.append(dicti)
        except Exception as e:
            print "\n Error in getDataByChannel : ", traceback.format_exc()
        return channelData


    def getDataByFunction(self ,  company_id , byFunction):
        try:
            functionData = []
            readFile = self.readJson( company_id , byFunction)
            for key in readFile:
                dicti = { "name" : "" , "y" : ""}
                if key == 'P_FITB_P':
                    dicti["name"] = readFile[key]["key_representation"]
                    dicti["y"] = readFile[key]["budget_representation"]
                    functionData.append(dicti)
                else:
                    dicti["name"] = readFile[key]["key_representation"]
                    dicti["y"] = readFile[key]["budget_percentage"]
                    functionData.append(dicti)
        except Exception as e:
            print "\n Error in getDataByFunction : ", traceback.format_exc()
        return functionData


    def generateDetailedSegment(self ,  company_id , bySegmentFile, readFilemap ):
        try:
            detailedSegment = {}
            readFile = self.readJson( company_id , bySegmentFile)
            for key in readFile:
                if readFile[key]['key_representation'] == 'Total ICT Expenditure' or readFile[key]['key_representation'] == 'Internal development and maintenance':
                    pass
                #elif readFile[key]['key_representation'] == 'Other':
                #   detailedSegment['Other'] = readFile[key]['budget_percentage']
                else:
                    segment = readFile[key]['key_representation']
                    detailedSegment[segment] = {}
                    detailedSegment[segment]["value"] = readFile[key]['budget_representation']
                    detailedSegment[segment]["subSegment"] = []

            for key in detailedSegment.keys():
                if key == 'Other':
                    pass
                else:
                    if key in readFilemap:
                        keyFile = readFilemap[key]
                        detailedSegment = self.getSubDict(keyFile , detailedSegment , key)
        except Exception as e:
            print "\n Error in generateDetailedSegment : ", traceback.format_exc()
        return detailedSegment


    def getSubDict(self, FileObj , detailedSegment = {} , key = ""):
        try:
            detailedSegmentLocal = detailedSegment
            lastSubDict = { "name" : "" , "value" : ""}
            totalDict = { "name" : "" , "value" : ""}
            for subkey in FileObj:
                subSegDict = { "name" : "" , "value" : ""}
                if FileObj[subkey]['key_representation'] == key:
                    lastSubDict['name'] = FileObj[subkey]['key_representation']
                    lastSubDict['value'] = FileObj[subkey]['budget_representation']
                elif FileObj[subkey]['key_representation'] == 'Total ICT Expenditure':
                    totalDict['name'] = FileObj[subkey]['key_representation']
                    totalDict['value'] = FileObj[subkey]['budget_representation']
                else:
                    subSegDict['name'] = FileObj[subkey]['key_representation']
                    subSegDict['value'] = FileObj[subkey]['budget_representation']
                    detailedSegmentLocal[key]["subSegment"].append(subSegDict)
            detailedSegmentLocal[key]["subSegment"].append(lastSubDict)
            detailedSegmentLocal[key]["subSegment"].append(totalDict)
        except Exception as e:
            print "\n Error in getSubDict : ", traceback.format_exc()
        return detailedSegmentLocal


    def main(self , company_id = "" ):
            try:
                #print "inside DataToDisplay"
                byChannel = "by_channel_processed"
                byFunction = "by_function_processed"
                bySegment = "by_segment_processed"
                readFilemap = {
                    'Consulting' : self.readJson( company_id ,"consulting_processed"),
                    'Hardware' : self.readJson(  company_id , "hardware_processed") ,
                    'IT services' : self.readJson(  company_id , "it_services_processed") ,
                    'Communications services' : self.readJson(  company_id , "communications_services_processed") ,
                    'Software' : self.readJson(  company_id , "software_segment_processed")
                }
                channelData  = self.getDataByChannel(  company_id , byChannel)
                functionData  = self.getDataByFunction( company_id , byFunction)
                segmentData = self.generateDetailedSegment( company_id , bySegment, readFilemap)
                FinalJson = self.generateFinalData(  company_id , channelData , functionData , segmentData)
            except Exception as e:
                print "\n Error in main : ", traceback.format_exc()


if __name__ == "__main__":
    obj = DisplayData()
    obj.main()
