#############
import json
import redis
#############

############# DATABASE CLASS
class DBase(object):
    def __init__(self):
        super(DBase, self).__init__()
        self.redis_obj = redis.StrictRedis(host="localhost",db=10)
        self.ttl = 80000
    
    def replicaStruct(self):
        replica_struct = {}
        try:
            with open("tatabot/product_marketing/db/product_redis.json") as def_redis:
                replica_struct = json.load(def_redis)
        except Exception as e:
            print "\n\n Error In Loading Default Replica Structure :",e
        return replica_struct
    
    def reloadStatus(self,key_in_redis):
        replica = self.replicaStruct()
        try:
            if self.redis_obj.exists(key_in_redis):
                replica_temp = json.loads(self.redis_obj.get(key_in_redis))
                if replica_temp : replica = replica_temp
        except Exception as e:
            print "\n\n Error In Loading Replica :",e
        return replica
            
    def saveStatus(self,key_in_redis,replica):
        try:
            self.redis_obj.setex(key_in_redis,self.ttl,json.dumps(replica))
        except Exception as e:
            print "\n\n Error In Dumping Replica :",e
            