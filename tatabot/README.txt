1. cd http_server
   node http_server.js

2. cd ui
   node nodeserver.js

3. python -m worker/chatworker

4. cd alice/program-ab1
    
    If you are running the project for the first time -
        create folder aimlif inside tatabot/alice/program-ab1/bots/alice2		

    - Compiling command	
  
    /usr/lib/jvm/java-8-oracle/bin/javac -d ./bin -cp ./lib/commons-codec-1.6.jar:./lib/commons-logging-1.1.1.jar:./lib/hamcrest-all-1.3.jar:./lib/httpclient-4.2.1.jar:./lib/httpclient-cache-4.2.1.jar:./lib/httpcore-4.2.1.jar:./lib/httpmime-4.2.1.jar:program-ab1/lib/jgoodies-common.jar:./lib/jgoodies-forms.jar:./lib/joda-time-2.1.jar:./lib/json-20090211.jar:./lib/junit-4.11.jar:./lib/sanmoku-0.0.5.jar:./lib/sanmoku-feature-ex-0.0.1.jar:./lib/java-gearman-service-0.6.6.jar:./lib/log4j-1.2.17.jar:./lib/slf4j-api-1.7.7.jar:./lib/slf4j-log4j12-1.7.7.jar:./lib/gson-2.2.2.jar src/Main.java src/org/alicebot/ab/utils/*.java src/org/alicebot/ab/*.java
    
    (for redhat)
  /usr/java/jdk1.8.0_131/bin/javac -d ./bin -cp ./lib/commons-codec-1.6.jar:./lib/commons-logging-1.1.1.jar:./lib/hamcrest-all-1.3.jar:./lib/httpclient-4.2.1.jar:./lib/httpclient-cache-4.2.1.jar:./lib/httpcore-4.2.1.jar:./lib/httpmime-4.2.1.jar:program-ab1/lib/jgoodies-common.jar:./lib/jgoodies-forms.jar:./lib/joda-time-2.1.jar:./lib/json-20090211.jar:./lib/junit-4.11.jar:./lib/sanmoku-0.0.5.jar:./lib/sanmoku-feature-ex-0.0.1.jar:./lib/java-gearman-service-0.6.6.jar:./lib/log4j-1.2.17.jar:./lib/slf4j-api-1.7.7.jar:./lib/slf4j-log4j12-1.7.7.jar:./lib/gson-2.2.2.jar src/Main.java src/org/alicebot/ab/utils/*.java src/org/alicebot/ab/*.java

    - Running command

    /usr/lib/jvm/java-8-oracle/bin/java -Dfile.encoding=UTF-8 -classpath ./bin:./lib/commons-codec-1.6.jar:./lib/commons-logging-1.1.1.jar:./lib/hamcrest-all-1.3.jar:./lib/httpclient-4.2.1.jar:./lib/httpclient-cache-4.2.1.jar:./lib/httpcore-4.2.1.jar:./lib/httpmime-4.2.1.jar:./lib/jgoodies-common.jar:./lib/jgoodies-forms.jar:./lib/joda-time-2.1.jar:./lib/json-20090211.jar:./lib/junit-4.11.jar:./lib/sanmoku-0.0.5.jar:./lib/sanmoku-feature-ex-0.0.1.jar:./lib/java-gearman-service-0.6.6.jar:./lib/log4j-1.2.17.jar:./lib/slf4j-api-1.7.7.jar:./lib/slf4j-log4j12-1.7.7.jar:./lib/gson-2.2.2.jar Main

    (for redhat)
     /usr/java/jdk1.8.0_131/jre/bin/java -Dfile.encoding=UTF-8 -classpath ./bin:./lib/commons-codec-1.6.jar:./lib/commons-logging-1.1.1.jar:./lib/hamcrest-all-1.3.jar:./lib/httpclient-4.2.1.jar:./lib/httpclient-cache-4.2.1.jar:./lib/httpcore-4.2.1.jar:./lib/httpmime-4.2.1.jar:./lib/jgoodies-common.jar:./lib/jgoodies-forms.jar:./lib/joda-time-2.1.jar:./lib/json-20090211.jar:./lib/junit-4.11.jar:./lib/sanmoku-0.0.5.jar:./lib/sanmoku-feature-ex-0.0.1.jar:./lib/java-gearman-service-0.6.6.jar:./lib/log4j-1.2.17.jar:./lib/slf4j-api-1.7.7.jar:./lib/slf4j-log4j12-1.7.7.jar:./lib/gson-2.2.2.jar Main

NOTE : Following workers can run on lightapp

5. cd /helper
   python get_peopledata.py

6. cd channels/sfb
    node app.js

7. cd calendar/node-calendar-sync-master
    node app.js

8. python calendar_worker.py

9. python cron.py

10. download ngrock (to run on local)
    unzip /path/to/ngrok.zip
    cd channels/sfb
    edit app.js
    change server.listen(process.env.port || process.env.PORT || 3980, host, function ()	
    to server.listen(process.env.port || process.env.PORT || 3980, function () 		    
    ./ngrok http 3980
    

       
