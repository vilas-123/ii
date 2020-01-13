import httplib2
import os
from datetime import datetime
from apiclient import http
import io
import traceback
from apiclient.discovery import build
from oauth2client.file import Storage
from oauth2client.client import flow_from_clientsecrets
from syncDataScripts.blended_intent_excel_to_json import BlendedIntent
from oauth2client.tools import run_flow

class GoogleDriveIntent():

    def __init__(self):
        self.blended_intent_sync = BlendedIntent()
        # CLIENT_SECRETS, name of a file containing the OAuth 2.0 information for this
        # application, including client_id and client_secret, which are found
        # on the API Access tab on the Google APIs
        # Console <http://code.google.com/apis/console>
        CLIENT_SECRETS = './syncDataScripts/client_secrets.json'
        self.GDRIVE_FOLDER_ID = '0AIw3HzB8vIIrUk9PVA' #ID of Team Drive named "(TC) Tata Communications Client Share"
        self.EXCEL_FOLDER_PATH = './syncDataScripts/Intent 360 Reports/'
        # Helpful message to display in the browser if the CLIENT_SECRETS file
        # is missing.
        MISSING_CLIENT_SECRETS_MESSAGE = """
        WARNING: Please configure OAuth 2.0
        To make this sample run you will need to populate the client_secrets.json file
        found at:
           %s
        with information from the APIs Console <https://code.google.com/apis/console>.
        """ % os.path.join(os.path.dirname(__file__), CLIENT_SECRETS)

        # Set up a Flow object to be used if we need to authenticate.
        self.FLOW = flow_from_clientsecrets(CLIENT_SECRETS,
            scope='https://www.googleapis.com/auth/drive',
            message=MISSING_CLIENT_SECRETS_MESSAGE)

    def ensure_dir(self, directory):
        if not os.path.exists(directory):
            print("Creating directory: %s" % directory)
            os.makedirs(directory)

    def get_folder_contents(self, service, http):
        latest_downloaded_files = []
        try:
            folder_contents = service.files().list(
                corpora="drive",
                driveId=self.GDRIVE_FOLDER_ID,
                includeItemsFromAllDrives=True,
                q="name contains 'Intent 360' and mimeType != 'application/vnd.google-apps.folder'",
                fields='files(createdTime,modifiedTime,driveId,exportLinks,id,mimeType,name,parents,sharingUser/displayName,teamDriveId,viewersCanCopyContent,webContentLink,webViewLink,originalFilename)',
                supportsAllDrives=True).execute()
            folder_contents = folder_contents['files']
            already_saved_files = {i["file_name"]:i["created_date"] for i in self.get_saved_intent_excels()}
            for item in folder_contents:
                file_name = item["name"]
                file_modified_date = datetime.strptime(item["modifiedTime"],'%Y-%m-%dT%H:%M:%S.%fZ')
                if file_name not in already_saved_files.keys() or already_saved_files.get(file_name, ) < file_modified_date:
                    parent_details = service.files().get(fileId=item['parents'][0], supportsAllDrives=True).execute()
                    dest_path = self.EXCEL_FOLDER_PATH + parent_details['name'] + "/"
                    self.ensure_dir(dest_path)
                    self.download_file(service, item, dest_path)
                    latest_downloaded_files.append(file_name)
        except Exception as e:
            print "Error in get_folder_contents:\n", traceback.format_exc(), e
        return latest_downloaded_files

    def download_file(self, service, drive_file, dest_path):
        try:
            file_location = dest_path + drive_file['name'].replace( '/', '_' )
            fh = io.FileIO(file_location, 'wb')
            request = service.files().get_media(fileId=drive_file["id"])
            downloader = http.MediaIoBaseDownload(fh, request)
            done = False
            while done is False:
                status, done = downloader.next_chunk()
                print "\t",drive_file["name"],"---> Download %d%%." % int(status.progress() * 100)
        except Exception as e:
            print "Error in download_file:\n", traceback.format_exc(), e

    def get_saved_intent_excels(self):
        saved_files = []
        try:
            saved_files = [{
                "file_name":f,
                "created_date": datetime.utcfromtimestamp(os.path.getmtime(os.path.join(dp, f))),
                "file_path": os.path.join(dp, f)}
                for dp, dn, filenames in os.walk(self.EXCEL_FOLDER_PATH) for f in filenames]
        except Exception as e:
            print "Error in get_saved_intent_excels:\n", traceback.format_exc(), e
        return saved_files

    def main(self):
        try:
            # If the Credentials don't exist or are invalid run through the native client
            # flow. The Storage object will ensure that if successful the good
            # Credentials will get written back to a file.
            storage = Storage('drive.dat')
            credentials = storage.get()
            if credentials is None or credentials.invalid:
                credentials = run_flow(self.FLOW, storage)

            # Create an httplib2.Http object to handle our HTTP requests and authorize it
            # with our good Credentials.
            http = httplib2.Http()
            http = credentials.authorize(http)
            service = build("drive", "v3", http=http)
            downloaded_files = self.get_folder_contents(service, http)
            already_saved_files = self.get_saved_intent_excels()
            synced_intents = self.blended_intent_sync.collection.distinct("file_name")
            for each in already_saved_files:
                file_name, file_path = each["file_name"], each["file_path"]
                if file_name not in synced_intents or file_name in downloaded_files:
                    print "Syncing {} to MongoDB".format(file_name)
                    self.blended_intent_sync.collection.delete_many({"file_name":file_name})
                    try:
                       self.blended_intent_sync.main(file_path)
                    except Exception:
                       self.blended_intent_sync.collection.delete_many({"file_name":file_name})
                       print "On Error deleted {} from MongoDB".format(file_name)
                       print "Error in main loop:\n", traceback.format_exc()

            print "Updated Blended Intent data..!!"
        except Exception as e:
            print "Error in main:\n", traceback.format_exc(), e

if __name__ == '__main__':
    obj = GoogleDriveIntent()
    obj.main()
