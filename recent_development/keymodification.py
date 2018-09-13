class KeyModification():
    """docstring for SnippetModification."""
    def __init__(self):
        self.i = 0

    def changeKeys(self, news_dict, source_name, timestamp):
        try:
            if "heading" in news_dict:
                self.i = self.i+1
                news_key = "headline@#@upvote:0@#@downvote:0@#@net_result:0@#@id:"+source_name+"_"+str(timestamp).replace(".", "_")+"_"+str(self.i)
                news_dict[news_key] = news_dict["Description"] if "Description" in news_dict else news_dict["heading"]
                news_dict.pop('heading')
                news_dict["source_name"] = source_name
            news_dict["news_id"] = source_name+"_"+str(timestamp).replace(".", "_")+"_"+str(self.i)

            if "Description" in news_dict:
                del news_dict['Description']

            if 'hostname' in news_dict:
                news_dict.pop('hostname')

            if 'page_url' in news_dict:
                news_dict.pop('page_url')
                
            if 'Id' in news_dict:
                news_dict.pop('Id')
                
            if 'Title' in news_dict:
                news_dict.pop('Title')
                
            if 'PublishedDate' in news_dict:
                news_dict.pop('PublishedDate')
                
            if 'Id' in news_dict:
                news_dict.pop('Id')
                
                
        except Exception as e:
            print "Exception : ",e
        return news_dict
