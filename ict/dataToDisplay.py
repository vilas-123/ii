import json
from pprint import pprint
import traceback

class DisplayData(object):

    def __init__(self):
        pass


    def readJson(self,  processed_dict ,filename = ""):
        try:
            dicti = {}
            # with open("./ict/data/" + company_id + filename + ".json", "r") as rj:
                # dicti = json.load(rj)
            if filename in processed_dict:    
                dicti = processed_dict[filename]   
        except Exception as e:
            print "\n Error in readJson : ", traceback.format_exc()
        return dicti


    def writeJson(self, company_id , filename = "", dicti = {}):
        try:
            with open('./ict/data/' +  company_id  + filename+".json", "w") as wj:
                json.dump(dicti, wj, indent = 4)
        except Exception as e:
            print "\n Error in writeJson : ", traceback.format_exc()

    def arrangeKeys( self , dictToArrange = {} ):
        try:
            pass
        except Exception as e:
            print "\n Error in writeJson : ", traceback.format_exc()

    def generateFinalData(self , channel , function , segment, source ):
        try:
            dataToVisualise = { "byChannel" : [] ,
                                "byFunction" : [] ,
                                "bySegment" : {},
                                "source_link" : []
                              }
            dataToVisualise['byChannel'] = channel
            dataToVisualise['byFunction'] = function
            dataToVisualise['bySegment'] = segment
            dataToVisualise['source_link'].append(source)
            # self.writeJson( company_id ,'dataToVisualize',dataToVisualise)
        except Exception as e:
            print "\n Error in generateFinalData : ", traceback.format_exc()
        return dataToVisualise


    def getDataByChannel(self ,  processed_dict , byChannel):
        try:
            channelData = []
            readFile = self.readJson( processed_dict , byChannel)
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


    def getDataByFunction(self ,  processed_dict , byFunction):
        try:
            functionData = []
            readFile = self.readJson( processed_dict , byFunction)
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


    def generateDetailedSegment(self ,  processed_dict , bySegmentFile, readFilemap ):
        try:
            detailedSegment = {}
            readFile = self.readJson( processed_dict , bySegmentFile)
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
            subDict = {}
            for subkey in FileObj:
                if FileObj[subkey]['key_representation'] == key or FileObj[subkey]['key_representation'] == 'Total ICT Expenditure':
                    pass
                else:
                    subSegDict = { "name" : "" , "value" : ""}
                    subSegDict['name'] = FileObj[subkey]['key_representation']
                    subSegDict['value'] = FileObj[subkey]['budget_representation']
                    detailedSegmentLocal[key]["subSegment"].append(subSegDict)
        except Exception as e:
            print "\n Error in getSubDict : ", traceback.format_exc()
        return detailedSegmentLocal


    def main(self , processed_dict = {}, source = "" ):
        try:
            #print "inside DataToDisplay"
            dataToVisualise = { "byChannel" : [] ,
                                "byFunction" : [] ,
                                "bySegment" : {},
                                "source_link" : []
                              }
            byChannel = "by_channel_processed"
            byFunction = "by_function_processed"
            bySegment = "by_segment_processed"
            readFilemap = {
                'Consulting' : self.readJson( processed_dict ,"consulting_processed"),
                'Hardware' : self.readJson(  processed_dict , "hardware_processed") ,
                'IT services' : self.readJson(  processed_dict , "it_services_processed") ,
                'Communications services' : self.readJson(  processed_dict , "communications_services_processed") ,
                'Software' : self.readJson(  processed_dict , "software_segment_processed")
            }
            channelData  = self.getDataByChannel(  processed_dict , byChannel)
            functionData  = self.getDataByFunction( processed_dict , byFunction)
            segmentData = self.generateDetailedSegment( processed_dict , bySegment, readFilemap)
            dataToVisualise = self.generateFinalData(  channelData , functionData , segmentData, source)
        except Exception as e:
            print "\n Error in main : ", traceback.format_exc()
        return dataToVisualise

if __name__ == "__main__":
    obj = DisplayData()
    obj.main()
