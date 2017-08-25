import json

class GetProxyClass(object):
    
    def __init__(self):
        with open("tatabot/proxy_config.json", "r") as pf:
            self.proxy_dict = json.load(pf)
    
    def getProxy(self):
        return self.proxy_dict
    

# if __name__ == '__main__':
#     print type(GetProxyClass().getProxy())
