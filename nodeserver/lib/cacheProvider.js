var redis = require("redis");
var redisclient = redis.createClient();

var CacheProvider = function (options) {

};

CacheProvider.prototype.save = function(key, value, callback){
console.log("innn save", key );	  

	   


		        redisclient.set(key, value,function(err) {
				        if(err) {
						              callback(null, null);
							              } else {
									                    callback(null, value);
											            }

					    });
			  

};


CacheProvider.prototype.get = function(key, callback){



	    redisclient.get(key, function(err, reply) {
		            if (err) {
				                callback(err,null);
				 } else {
					callback(null,reply);
				 }
			        });

};

CacheProvider.prototype.remove = function(key, callback){
	  

	    redisclient.del(key,function(err, reply) {
		          if(err){
				          callback(null, null);
					        } else {
							        callback(null, key);
								          
								      }
			      });



};

exports.CacheProvider = CacheProvider;


