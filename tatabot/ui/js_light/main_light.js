
var serverIp = "";
var serverPort = '';
$.ajax({
    type: 'GET',
    url: '../ui_config.json',
    dataType: 'json',
    success: function(config) {
        serverIp = config.serverip;
        serverPort = config.serverport;
        username = config.bot_name;

    },
    async: false
});


var username = "light";
var otherUsername = "nlpbot";
var imageFile = "thelightapp-logo.png";
var serverUrl = "http://" + serverIp + ":" + serverPort;
var socket = io.connect(serverUrl);

var myId = "";
var oldHtml = "";
var sockId = [];
var allSockId = [];
var stats = {status: false, nlpbot: 0, bot: 0 , light: 0};

angular.module('lightApp', []).controller('chatArea', ['$scope', '$rootScope', function ($scope, $rootScope) {
    $scope.imageFile = imageFile;
    $scope.chat = function () {
        var statusTab = $(".active_tab").find('.red').attr("title");
        if ($scope.stats.status === true) {
            if ($scope.textModel.trim() !== "" && allSockId.length != 0) {
                if (statusTab != "Disconnected") {
                    //var dataTosSend = {"message": $scope.textModel, "username": username, "type": $rootScope.selindex, "id": $rootScope.tab, "myId": $rootScope.myId, "escpSendId": $rootScope.escpSendId, "escpRecvId": $rootScope.escpRecvId};
                    
                    //if tracking id request   "myId": $rootScope.myId   "sendToId": $rootScope.tab
                    var dataTosSend = {"chat_text": $scope.textModel, "username": username, "escpSendId": $rootScope.tab};
                    socket.emit('light_message', dataTosSend);
                    console.log("msg: ", dataTosSend );
                    dataTosSend.username = "You";
                    console.log("----", $rootScope.tab);
                    appendChatToBox(dataTosSend, $rootScope.tab);
                    document.getElementById("textModel").focus();
                    $scope.textModel = "";
                } else {
                    alert("Unable to send message to this client, Client is disconnected!!!");
                }
            }
        } else {
            alert("Communication status is offline!");
        }
    };
}]).config(['$locationProvider', function($locationProvider){
    $locationProvider.html5Mode(true);    
}]).controller( 'c-header', [ '$scope', function( $scope ) {
    
    username = "light";
    otherUsername = "customer";
    imageFile = "thelightapp-logo.png";
    $scope.imageFile = imageFile;
    $scope.imageFileLoaded = true;
    connect();
}]).controller('TabController', ['$scope', '$rootScope', '$http', function($scope, $rootScope, $http) {
    $scope.tab = '';
    $scope.oldHtml = '';
    $rootScope.tab = '';
    $rootScope.escpRecvId = '';
    $scope.escpRecvId = '';

    $scope.tabsLoaded = false;

    escpSendId = myId.replace(/[^a-zA-Z0-9]/gi,'');
    $rootScope.escpSendId = escpSendId;
    $scope.escpSendId = escpSendId;

    $rootScope.myId = myId;
    $scope.myId = myId;

    $scope.chats = [];
    $scope.setTab = function(newTab){
        $scope.tab = newTab;
        $rootScope.tab = newTab;

        escpRecvId = newTab.replace(/[^a-zA-Z0-9]/gi,'');
        $rootScope.escpRecvId = escpRecvId;
        $scope.escpRecvId = escpRecvId;

        escpSendId = myId.replace(/[^a-zA-Z0-9]/gi,'');
        $rootScope.escpSendId = escpSendId;
        $scope.escpSendId = escpSendId;

        $rootScope.myId = myId;
        $scope.myId = myId;
    };
    $scope.chatLoad = function(bol) {
        $scope.tabsLoaded = bol;
    };
    $scope.isSet = function(tabNum){
        retVal = ($scope.tab === tabNum);
        return retVal;
    };
    $scope.remTab = function(tabNum){
        var activeDeleted = false;
        for(var i = 0; i < $scope.chats.length; i++) {
            var obj = $scope.chats[i];
            if([tabNum].indexOf(obj.id) !== -1) {
                if (obj.id == $scope.tab) {
                    activeDeleted = true;
                }
                $scope.chats.splice(i, 1);
                allSockId.splice(i, 1);
                i--;
            }
        }
        if ($scope.chats.length <= 0) {
            $scope.chatLoad(false);
            $scope.tab = '';
            $rootScope.tab = '';
            $rootScope.escpRecvId = '';
            $scope.escpRecvId = '';
        }
        if (activeDeleted === true) {
            if ($scope.chats.length >= 1) {
                $scope.tab = $scope.chats[0].id;
                $rootScope.tab = $scope.chats[0].id;
                $rootScope.escpRecvId = $scope.chats[0].id.replace(/[^a-zA-Z0-9]/gi,'');
                $scope.escpRecvId = $scope.chats[0].id.replace(/[^a-zA-Z0-9]/gi,'');
            }
        }
        $scope.$apply;
    };
}]);

$(document).ready(function(){
    $("#modelClose").click(function(){
        $("#modelData").css("display", "none");
    });
});

function changeStats(stats) {
    var appElement = document.querySelector('[ng-app=lightApp]');
    var $scope = angular.element(appElement).scope();
    $scope.$apply(function() {
        $scope.stats = stats;
        $scope.loaded = true;
    });
}

Array.prototype.diffA = function(a) {
    return this.filter(function(i) {return a.indexOf(i) < 0;});
};

//Sockets and Events 
window.onload = function () {
    changeStats(stats);
}

function connect() {
    socket.on('connect', function(){
        socket.emit('authenticate', {token: username});
    });
}


socket.on('fb_connected', function(data) { //connected event
        //here add user name
    data = JSON.parse(data);
    console.log("data: ", data);
    otherUsername = data.username;
    //
    //if (allSockId.indexOf("fb_"+data.uId) !== -1){
    //    createTabs("new", "fb_"+data.uId);
    //}else
    //{
    //    createTabs("con", "fb_"+data.uId);
    //}
    createTabs("con", "fb_"+data.uId);
    appendChatToBox(data, "fb_"+data.uId);

});

socket.on('cli_connected', function(data) { //connected event
    otherUsername = "customer";
    stats = data.stats;
    changeStats(stats);
    conId = data.conId;
    if (data.connected != username && data.connected != "bot") {
        //here add user name
        console.log("cli_connected");
        createTabs("con", conId);
    }
});

socket.on('disc_count', function(data) { //check count event
    stats = data.stats;
    disconId = data.disconId;
    disconnectType = data.disconnectType;
    changeStats(stats);
    console.log("disc count");
    createTabs("disc", disconId);
});

socket.on('disconnect', function(msg) { //disconnect event
    if (msg == "io server disconnect") {
        alert("Not authorized, only one login at a time. You are online from somewhere else. !!!");
    }
    stats = {status: false, light: 0, bot: 0, connection: {title: "Communication not possible", class: "red"}};
    changeStats(stats);
});

socket.on('reconnect', function() { //reconnect event
    
});
    
socket.on('initial_msg', function(data){

    appendChatToBox(data, data.escpSendId);
   //addMsg(initial_msg, "bot-chat");
});

socket.on('ur_id', function(data) { //self connected event
    otherUsername = "customer";
    myId = data.conId;
    stats = data.stats;
    changeStats(stats);
    if (username == "light") {
        sockId = data.nlpbotId;
    } else {
        sockId = data.lightId;
    }
    var diffArr = allSockId.diffA( sockId );
    console.log("list: ", allSockId);
    for (var d in diffArr) {
        createTabs("disc", diffArr[d]);
    }
    createTabs("new", "");
});

socket.on('to_agent', function(data) { //response chat event
        
        otherUsername = "customer";
        var condition = allSockId.indexOf(data.escpSendId) !== -1;
        if (allSockId.indexOf(data.escpSendId) !== -1){
            console.log("customer socket found!", data.escpSendId, typeof(data.escpSendId))
        }else
        {
            console.log("customer socket not found! New tab created", data.escpSendId, typeof(data.escpSendId))
            createTabs("con", data.escpSendId);
        }
        appendChatToBox(data, data.escpSendId);
});

function gotoBottom(){
    $( ".chatWrapper" ).each(function() {
        $( this ).scrollTop($( this )[0].scrollHeight);
    });
}

function createTabs(typeOfCall, refId) {
    var tabContElement = document.querySelector('[ng-controller=TabController]');
    var $scope = angular.element(tabContElement).scope();
    if (typeOfCall == "new") {
        if(sockId.length >= 1) {
            for (var id = 0; id < sockId.length; id++) {
                var alSockIdIndex = allSockId.indexOf(sockId[id]);
                if(alSockIdIndex == -1) {
                    if ($scope.tab === '') {
                        $scope.setTab(sockId[id]);
                    }
                    escpId = sockId[id].replace(/[^a-zA-Z0-9]/gi,'');
                    $scope.chats.push({"id": sockId[id], "type": otherUsername, "class": "green", "title": "Connected", "escpId": escpId});
                    $scope.chatLoad(true);
                    allSockId.push(sockId[id]);
                } else {
                    $scope.chats[alSockIdIndex].class = "green";
                    $scope.chats[alSockIdIndex].title = "Connected";
                }
            }
            

        }
    } else if (typeOfCall == "con") {
        var alSockIdIndex = allSockId.indexOf(refId);
        if(alSockIdIndex == -1) {
            if ($scope.tab === '') {
                $scope.setTab(refId);
            }
            escpId = refId.replace(/[^a-zA-Z0-9]/gi,'');
            $scope.chats.push({"id": refId, "type": otherUsername, "class": "green", "title": "Connected", "escpId": escpId});
            $scope.chatLoad(true);
            allSockId.push(refId);
        } else {
            $scope.chats[alSockIdIndex].class = "green";
            $scope.chats[alSockIdIndex].title = "Connected";
        }
    } else if (typeOfCall == "disc") {
        //if (username == "light") {
            for (var id = 0; id < allSockId.length; id++) {
                if (allSockId[id] == refId && $scope.chats[id].class == "green") {
                    $scope.chats[id].class = "red";
                    $scope.chats[id].title = "Disconnected";
                    var dataToAppend = {};
                    dataToAppend.chat_text = "Oops!!! This user got disconnected.";
                    dataToAppend.type = 2;
                    dataToAppend.username = "";
                    appendChatToBox(dataToAppend, $scope.chats[id].escpId);
                }
            }
        //} else {
        //    if ($scope.chats.length >= 1 && disconnectType == "light") {
        //        oldHtml = $(".chatText").html();
        //        ref_id = $(".closeMe").attr("ref-id");
        //        if (typeof ref_id !== undefined && ref_id !== "") {
        //            $scope.remTab(ref_id);
        //        }
        //    }
        //}
    }
    $scope.$apply(function(){
        if (typeOfCall == "con" || typeOfCall == "new") {
            if (username == "light" && typeof oldHtml !== "undefined" && oldHtml !== "") {
                $scope.oldHtml = oldHtml;
            }
        }
    });
}

//data.username can be blank
//data.type
//data.message
//htmlid
var getTypeMsgText = function(index, uname) {
    if (index === 0) {
        if (uname == "You") {
            return '(chat-send)';
        } else {
            return '(chat-received)';
        }
    } else if(index == 2) {
        return '(client-disconnect)';
    } else{
        return '';
    }
}

function appendChatToBox(data, htmlid) {
    console.log("\n in appendChatToBox :",data);
    htmlid = htmlid.replace(/[^a-zA-Z0-9]/gi,'');
    var myEl = angular.element( document.querySelector("#chatsText_" + htmlid) );
    //var typeStr = (angular.element(document.getElementById('selectFilter')).scope().getTypeMsgText(0, data.username));
    var typeStr = getTypeMsgText(0, data.username);
    var htmlStr = "";
    if (data.username.trim() !== "") {
        htmlStr = "<b><i>" + data.username + " : </i></b>";
    } else {
        htmlStr = "<b><i>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</i></b>";
    }
    
    if(data.username == "customer" || data.username == "You"){
    htmlStr = "<div class='row'><div class='col s9'>" + htmlStr + "&nbsp;&nbsp;" + data.chat_text + "</div>" +
        "<div class='col s2 green-text'><b>" + typeStr + "</b></div></div>";
    }
    else if(data.username == "bot"){
        htmlStr = "<div class='row'><div class='col s9'>" + htmlStr + "&nbsp;&nbsp;" + data.response_text + "</div>" +
        "<div class='col s2 green-text'><b>" + typeStr + "</b></div></div>";
    }
    myEl.append(htmlStr);
    gotoBottom();
}
