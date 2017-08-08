(function(){
		if(typeof $___w != "undefined"){
			window.alert("fusion.api init error : Name Collision");
		}
		
		$___w = window;
		
		
		$___w.fusion = {};
		$___w.fusion.core = {};
		$___w.fusion.utils = {};
		
		$___w.__runtimeTopic = "fusion.runtime.executor";
		$___w.genEventMsg = "{"
				+ "eventId: \"<<0>>\"," + "pageId: '<<1>>'," + "msg: '<<2>>'," + "notification: { " + "mode: \"DIRECT\","
				+ "method: 'RuntimeAction'," + "params: {" + "actionId:\"event.generate\"" 
				+ "}}}";
		
		
		$___w.fusion.core={
			retryCount:2,
			retryDelay:300,
			timerInstance:null,
			debugOn:true	,
			log:function(msg){;},
			debug:function(msg){
				if(!this.debugOn)return;
			},
			mergeArr:function(){
				var resArr = [];
				for(var vz=0; vz < arguments.length; vz++){
					arr = arguments[vz];
					//ONLY ARRAY
					for(var cz=0; cz < arr.length; cz++){
						resArr.push(arr[cz]);
					}
				}
				return resArr;
			},
			getAnonClosure:function(obj,Fn,FnArgs){
				return(function(){        
						var FnArgs_app = (FnArgs != null && typeof FnArgs != "undefined")?$___w.fusion.core.mergeArr(FnArgs,arguments):null;
						//OLD STATE  + CONTINUED STATE
						if(typeof Fn == "string"){
							fusion.core.debug(obj + "::" + Fn);
							return obj[Fn].apply(obj,FnArgs_app);
						}else{
							if(typeof obj == "undefined"){
								return Fn.apply(this,FnArgs_app);
							}else{
								return Fn.apply(obj,FnArgs_app);
							}
						}
					}
				);
			},
			waitForTrue:function(verifyObj,verifyFn,verifyFnArgs,cb_obj,cb_Fn,cb_FnArgs,freq,maxIteration,count){
				fusion.core.debug("waiting..." + count + " typeof verifyObj " +  typeof verifyObj);
				count=(typeof count == "undefined")?0:count;
				count++;
				if(count > maxIteration){
					//WAITED TOO LONG
					//alert("waited too long to load : quitting ");
					clearTimeout(this.timerInstance);
					this.timerInstance = null;
					count=0;
					return;
				}
				//alert(typeof verifyFnArgs);
				verifyFnArgs = (typeof verifyFnArgs == "undefined" || verifyFnArgs == null)?[]:verifyFnArgs;
				fusion.core.debug(verifyFnArgs + " , verifyObj[verifyFn]-" + typeof verifyObj[verifyFn]);
				var result = verifyObj[verifyFn].apply(verifyObj,verifyFnArgs); // FIXME : VERIFY VALIDITY
				fusion.core.debug("isLoaded::"+result);
				if(result != true){
					var FnRef = this.getAnonClosure(fusion.core,'waitForTrue',arguments);
					this.timerInstance = setTimeout(FnRef,freq);
					fusion.core.debug("sa : " +  this.timerInstance);
				}else{
					fusion.core.debug("done..loading clearing timer to wait" + this.timerInstance + "::");
					if(this.timerInstance != null){
						clearTimeout(this.timerInstance);
						this.timerInstance = null;
					}
					count=0;
					cb_FnArgs = (typeof cb_FnArgs == "undefined" || cb_FnArgs == null)?[]:cb_FnArgs;
					if(cb_obj == null && cb_Fn != null){
						cb_Fn.apply(fusion.core,cb_FnArgs);
					}else{
						fusion.core.debug(cb_obj.toString());
						cb_obj[cb_Fn].apply(cb_obj,cb_FnArgs);
					}
					
				}
			}
		};

		$___w.fusion.utils = {
			o:null,
			spawnDelay:10,
			__init:function(){
				if(this.o==null){
					try{
						this.o=new ActiveXObject("Inventys.Fusion.Messaging.MessageFacade");
					}catch(ex){
						throw "fusion.api init error : Cannot create object";
					}
				}
				this.o.Connect();
				
	
			},
			
			__publishEvent:function(msg){
				var topic = __runtimeTopic;
				$___w.fusion.utils.o.Publish(topic,msg);
			},
			
			__getGenerateEventMessage:function(eventId){
				var genMsgId = "GENAPP";
				var msg = $___w.genEventMsg.replace(/<<0>>/gi,eventId);
				msg = msg.replace(/<<1>>/gi,genMsgId);
				msg = msg.replace(/<<2>>/gi,genMsgId);
				return msg;
			},
			
			__get:function(msg){
				if(typeof msg != "object"){
					msg=null;//FIXME:Meaningful response format
					return msg;
				}
				msg.type = (typeof msg != "undefined") ? "value": msg.type;
				switch(msg.type){
					case "value":
					break;
					case "expressioneval":
					break;
				}

				$___w.fusion.utils.o.Publish(topic,msg);
			},
			
			
			generate:function (list){
				if(typeof list=="undefined"){
					//undefined list, no action;
					return;
				}
				for(var q=0;q<list.length;q++){
					if(typeof list[q] == "string" && list[q].length > 0){
						var msg = $___w.fusion.utils.__getGenerateEventMessage(list[q]);
						setTimeout($___w.fusion.core.getAnonClosure($___w.fusion.utils,"__publishEvent",[msg]),$___w.fusion.utils.spawnDelay);
					}
				}
			},
			
			get:function(request){
				if(typeof request=="undefined")return null;				
				request.type = (typeof request.type == "undefined") ? "registry":request.type;
				
				switch(request.type){
					case "registry":
						return $___w.fusion.utils.registry.get();
					break;
				}
			},
			
			registry:{
				get:function(){
					
				},
				set:function(){
					
				}
			},
			
			getRegistry:function(){
				
			}
		
		};
		
		$___w.fsnmake$ = document.createElement;
		$___w.fsn$ = document.getElementById;
		
		$___w.fsnget$ = fusion.utils.get;
		$___w.fsngen$ = fusion.utils.generate;
		
		$___w.fusion.utils.__init();
})();


function LaunchApp(appId,pageId) {                                        
var runtimeMsgTemplate = "{"
				+ "eventId: \"__LOAD_EVENT_ID__\"," + "pageId: '<<1>>'," + "appId: '<<2>>'," + "status: 'success',"
				+ "collationId: \"_NO_COLLATION_\"," + "notification: { " + "mode: \"DIRECT\","
				+ "method: 'RuntimeAction'," + "params: {" + "actionId:\"<<0>>\"," + "pageId: '<<1>>',"
				+ "pid: '<<3>>'," + "appId: '<<2>>'," + "onComplete: \"<<1>>\"" + "}}}";
var runtimeMsg = runtimeMsgTemplate.replace("<<0>>","app.launch");
runtimeMsg = runtimeMsg.replace(/<<1>>/g,pageId);
runtimeMsg = runtimeMsg.replace(/<<2>>/g,appId);

fusion.utils.o.Publish("fusion.runtime.executor", runtimeMsg);
}
function init() {
	fusion.utils.__init();	//onload of cutom page.
}

function launchApp(){
	LaunchApp("Gateway_AppId","Gateway_PageId");	// set application.
}