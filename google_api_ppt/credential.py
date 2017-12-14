from __future__ import print_function
import httplib2
import os
from apiclient import discovery
from oauth2client import client
from oauth2client import tools
from oauth2client.file import Storage
import uuid
import time
import json
import traceback


class Credentials(object):
# If modifying these scopes, delete your previously saved credentials
# at ~/.credentials/slides.googleapis.com-python-quickstart.json
    def __init__(self):
        self.SCOPES = ['https://www.googleapis.com/auth/drive']
        self.CLIENT_SECRET_FILE = 'client_secret.json'
        self.APPLICATION_NAME = 'Google Slides API Python Quickstart'
        
    def getCredentials(self):
        '''Gets valid user credentials from storage.
    
        If nothing has been stored, or if the stored credentials are invalid,
        the OAuth2 flow is completed to obtain the new credentials.
    
        Returns:
            Credentials, the obtained credential.
        '''
        home_dir = os.path.expanduser('~')
        credential_dir = os.path.join(home_dir, '.credentials')
        if not os.path.exists(credential_dir):
            os.makedirs(credential_dir)
        credential_path = os.path.join(credential_dir,
                                       'slides.googleapis.com-python-quickstart.json')
    
        store = Storage(credential_path)
        credentials = store.get()
        if not credentials or credentials.invalid:
            flow = client.flow_from_clientsecrets(self.CLIENT_SECRET_FILE, self.SCOPES)
            flow.user_agent = self.APPLICATION_NAME
            if flags:
                credentials = tools.run_flow(flow, store, flags)
            else: # Needed only for compatibility with Python 2.6
                credentials = tools.run(flow, store)
            print('Storing credentials to ' + credential_path)
        
        http = credentials.authorize(httplib2.Http())
        service_slides= discovery.build('slides', 'v1', http=http)
        service_drive = discovery.build('drive', 'v3', http=http)
        return service_slides,service_drive
    
    def createPresentations(self,service_slides,**kwargs):
        pageElements = dict()
        pageSize = {'width': {'magnitude': 9144000,'unit': 'EMU'},'height': {'magnitude': 5143500,'unit': 'EMU'}}
        title ='New Presentation'
        body = {}
        body.update({'title':kwargs.get('title',title)})
        body.update({'locale':kwargs.get('locale','en')})
        body.update({'pageSize':kwargs.get('pageSize',pageSize)})   
        presentation = service_slides.presentations().create(body=body).execute()
        presentationId = presentation.get('presentationId','')
        if presentationId:    
                slides = presentation.get('slides')
                pageElements.update({'titleId':slides[0]['pageElements'][0]['objectId']})
        print('Created presentation with ID: {0}'.format(presentationId))
        return presentationId,slides[0]['objectId'],pageElements    
    
    def firstSlide(self,data):
        ''' https://docs.google.com/presentation/d/1ClXADzWm8JUVqQn_F46in0eyO0nYjSdy59dHMVSnJf8/edit#slide=id.p/edit'''
        with open('overview.json') as data_file:    
            data = json.load(data_file)
        service_slides,service_drive = self.getCredentials()    
        requests =[]
        company_name = data.get('company_name','')
        print (company_name)
        # overview_data = self.overviewData(data['data'].get('overview',{}))
        # if overview_data:
            # presentationId,pageElements = copyTemplate(service_slides,service_drive,'New Presentation')
            # requests.append({'insertText':{'objectId': pageElements.get('titleId'),'text': company_name}})
        if company_name:  
            print ('Creating new presentation')
            presentationId,pageId,pageElements = self.createPresentations(service_slides)
            # print (pageElements)
            requests.append({
                                'updatePageProperties': {
                                  'objectId': pageId,
                                  'pageProperties': {
                                    'pageBackgroundFill': {
                                      'stretchedPictureFill': {
                                        'contentUrl': 'https://poiglobal.files.wordpress.com/2013/02/freegreatpicture-com-19820-blue-vintage-wallpaper-background-2.jpg'
                                      }
                                    }
                                  },
                                  'fields': 'pageBackgroundFill'
                                }
                            })
            requests.append({'insertText':{'objectId': pageElements.get('titleId'),'text': company_name.upper()}})
            print ('id:{0}'.format(presentationId))
            body = {'requests': requests }        
            # presentationId='1wOXwv3eZX47pCy4Du6_8MSgXPRwL8pW2gUhOMb6kBqo' 
            response = service_slides.presentations().batchUpdate(presentationId=presentationId,body=body).execute()
            create_slide_response = response.get('replies')[0].get('createSlide')
        return presentationId,pageElements,pageId
if __name__ == '__main__':
    Credentials()