from __future__ import print_function
import gearman
import httplib2
import os
from apiclient import discovery
from apiclient import errors
from oauth2client import client
from oauth2client import tools
from oauth2client.file import Storage
import uuid
import time
import json
import traceback
import finance as Finance
import swot as Swot
import ict as Ict
import strategy as Strategy
import key_people as People
import overview as Overview
import recent as Recent
import vendor as Vendor
import geo as Geography
import common_object as Common
import io
from apiclient.http import MediaIoBaseDownload
import copy

class GoogleSlideWorker(object):
    
    def __init__(self):
        with open("../web/config.json") as filename:
            self.config = json.load(filename)
        with open("../common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        # self.service_sheet,self.service_drive,self.service_slides,self.access_token = self.getCredentials()
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("google_api_pptx",self.main)
        self.pageSize = {'width': {'magnitude': 9144000,'unit': 'EMU'},'height': {'magnitude': 5143500,'unit': 'EMU'}}             
        self.background_image_0 = 'http://www.powerpointhintergrund.com/uploads/2017/06/wallpapers-for--navy-blue-background-18.jpeg'
        self.background_image_1 = 'http://www.powerpointhintergrund.com/uploads/2017/06/navy-blue-hd-wallpapers-navy-blue-hd-wallpaper-navy-blue-backgrounds--11.png'
        self.background_image_2 = 'http://monc.se/wp-content/uploads/btn2.png'
        self.default_profile_url = ''
        serverip = self.config["serverip"]
        # serverip = '52.163.227.28'
        path = '../web/images/'
        self.public_access = 'http://'+str(serverip)+':'+str(self.config["serverport"])
        if os.path.exists(path+'background_image_1.png'): self.background_image_0 = self.public_access+'/images/background_image_1.png'
        if os.path.exists(path+'background_image_2.png'):self.background_image_1 = self.public_access+'/images/background_image_2.png'
        if os.path.exists(path+'background_image_3.png'):self.background_image_2 = self.public_access+'/images/background_image_3.png'
        if os.path.exists(path+'icon-person1.png'):self.default_profile_url= self.public_access+'/images/icon-person1.png'
        print ("Google Slide Worker listening ......!")
        
    def getCredentials(self):
        '''Gets valid user credentials from storage.
    
        If nothing has been stored, or if the stored credentials are invalid,
        the OAuth2 flow is completed to obtain the new credentials.
    
        Returns:
            Credentials, the obtained credential.
        '''
        try:
            import argparse
            flags = argparse.ArgumentParser(parents=[tools.argparser]).parse_args()
        except ImportError:
            flags = None
        
        # If modifying these scopes, delete your previously saved credentials
        # at ~/.credentials/sheets.googleapis.com-python-quickstart.json
        SCOPES = 'https://www.googleapis.com/auth/drive'
        CLIENT_SECRET_FILE = 'client_secret.json'
        APPLICATION_NAME = 'Google Sheets API Python Quickstart'
        
        home_dir = os.path.expanduser('~')
        credential_dir = os.path.join(home_dir, '.credentials')
        if not os.path.exists(credential_dir):os.makedirs(credential_dir)
        credential_path = os.path.join(credential_dir,'slides.googleapis.com-python-quickstart.json')
    
        store = Storage(credential_path)
        credentials = store.get()
        if not credentials or credentials.invalid:
            flow = client.flow_from_clientsecrets(CLIENT_SECRET_FILE,SCOPES)
            flow.user_agent = APPLICATION_NAME
            if flags: credentials = tools.run_flow(flow, store, flags)
            else: credentials = tools.run(flow, store)
            print('Storing credentials to ' + credential_path)
        # print(json.dumps(credentials.access_token))
        http = credentials.authorize(httplib2.Http())
        discoveryUrl = ('https://sheets.googleapis.com/$discovery/rest?''version=v4')
        service_sheet = discovery.build('sheets', 'v4', http=http,discoveryServiceUrl=discoveryUrl)
        service_drive = discovery.build('drive', 'v3', http=http)
        service_slides= discovery.build('slides', 'v1', http=http)
        
        return service_sheet,service_drive,service_slides,credentials.access_token
    
    def createPresentations(self,service_slides,file_name,company_name,requests):
        presentationId=""
        try:
            if service_slides and file_name and company_name:
                body = dict()              
                body.update({'title':file_name})
                body.update({'locale':'en'})
                body.update({'pageSize':self.pageSize})        
                presentation = service_slides.presentations().create(body=body).execute()
                presentationId = presentation.get('presentationId','')
                print('------------New PPT------------ with ID: {0}'.format(presentationId))
                print('Request- 1')
                if presentationId:
                    slides = presentation.get('slides')              
                    if self.background_image_0:
                        requests.append({'updatePageProperties': {
                                        'objectId': slides[0]['objectId'],
                                        'pageProperties': {'pageBackgroundFill': { 'stretchedPictureFill': {'contentUrl': self.background_image_0}}},
                                        'fields': 'pageBackgroundFill'
                                    }
                                })
                    requests.append({'insertText':{'objectId': slides[0]['pageElements'][0]['objectId'],'text': company_name.upper()}})            
                    requests.append({'updateTextStyle': {
                        'objectId': slides[0]['pageElements'][0]['objectId'],
                        'style': {'fontSize': {'magnitude': 28,'unit': 'PT'},
                                  "foregroundColor": {"opaqueColor": {"rgbColor": {"red": 0.99607843,"green": 0.99607843,"blue": 0.99607843}}}},
                        'fields': 'fontSize,foregroundColor'
                    }})
        except errors.HttpError, error:
            print ('An error occurred: %s' % error)
                    
        return presentationId,requests
        
    def main(self,gearman_worker, gearman_job):
        start_time = time.time()
        json_data = json.loads(gearman_job.data)
        
        presentationId = json_data.get('presentation_id','')
        file_name = json_data.get('file_name','')
        tab = json_data.get('tab','')        
        ppt_data = json_data.get('ppt_data',dict())       
        sourcelink = ppt_data.get('data_link','')
        company_name = ppt_data.get('company_name','')
        
        if tab != "people" and ppt_data : ppt_data = ppt_data.get('data',dict())
                                
        if not company_name : company_name = ppt_data.get('company_name','')
        company_id = ppt_data.get('company_id','')
        
        if "company_id" not in ppt_data.keys():ppt_data.update({'company_id':company_id})
        if "company_name" not in ppt_data.keys():ppt_data.update({'company_name':company_name})

        google_slide_ppt_link=''
        if tab and ppt_data:
            file_path=''
            requests=[]
            # service_drive = copy.deepcopy(self.service_drive)
            # service_slides = copy.deepcopy(self.service_slides)
            # service_sheet = copy.deepcopy(self.service_sheet)
            service_sheet,service_drive,service_slides,access_token = self.getCredentials()
            if not presentationId and file_name:
                presentationId,requests = self.createPresentations(service_slides,file_name,company_name,requests)                
           
            if presentationId:
                file_path = json_data.get('file_path','')
                if tab == "overview" :
                    requests = Overview.main(service_drive,service_slides,ppt_data,presentationId,requests,self.background_image_1,sourcelink,self.background_image_2)                
                if tab == "finance" :
                    requests = Finance.main(service_sheet,service_drive,service_slides,ppt_data,presentationId,requests,self.background_image_1,sourcelink,file_path,self.background_image_2)
                if tab == "swot" :
                    requests = Swot.main(service_slides,ppt_data,presentationId,requests,self.background_image_1,sourcelink,self.background_image_2)
                if tab == "strategy" :
                    requests = Strategy.main(service_slides,ppt_data,presentationId,requests,self.background_image_1,sourcelink,self.background_image_2)
                if tab == "ict" :
                    requests = Ict.main(service_sheet,service_drive,service_slides,ppt_data,presentationId,requests,self.background_image_1,sourcelink,file_path,self.background_image_2)
                if tab == "key_people" :
                    requests = People.main(access_token,service_drive,service_slides,ppt_data,presentationId,requests,self.background_image_1,sourcelink,self.default_profile_url,self.background_image_2)
                if tab == "recent_development":
                    requests = Recent.main(service_sheet,service_drive,service_slides,ppt_data,presentationId,requests,self.background_image_1,sourcelink,self.background_image_2,file_path)                
                if tab == "vendor":
                    requests = Vendor.main(service_drive,service_slides,ppt_data,presentationId,requests,self.background_image_1,sourcelink,self.background_image_2)
                if tab == "geographic":
                    file_path = json_data.get('file_path','')
                    requests = Geography.main(service_sheet,service_drive,service_slides,access_token,ppt_data,presentationId,requests,self.background_image_1,sourcelink,file_path,self.background_image_2)           
                    time.sleep(30)
                    
                if requests:
                    print ("Request-",len(requests))
                    try:
                        body = {'requests': requests } 
                        response = service_slides.presentations().batchUpdate(presentationId=presentationId,body=body).execute()
                        google_slide_ppt_link = "https://docs.google.com/presentation/d/"+ presentationId
                    except errors.HttpError, error:
                        print ('An error occurred: %s' % error)
        
        
        if presentationId and tab == "download":
            file_path = json_data.get('file_path','')
            if file_path:
                try:
                    
                    # request = self.service_drive.files().export_media(fileId=presentationId,mimeType='application/vnd.openxmlformats-officedocument.presentationml.presentation').execute()                           
                    request = service_drive.files().export_media(fileId=presentationId,mimeType='application/pdf').execute()                                        
                    if request:
                        with open(file_path,'wb') as file_data :
                            file_data.write(request)
                    print ("Downloading Completed")                
                except errors.HttpError, error:
                    print ('An error occurred: %s' % error)
                    # print (traceback.format_exc())
                    
        if tab == "download": print ('------------Emmited------------')
        # print('--- %s seconds ---' % (time.time() - start_time))
        return json.dumps({"company_name":company_name,"presentation_id":presentationId,"google_slide_ppt_link":google_slide_ppt_link,'file_path':file_path})         
        
if __name__ == '__main__':
    run_obj = GoogleSlideWorker()            
    run_obj.gm_worker.work()


