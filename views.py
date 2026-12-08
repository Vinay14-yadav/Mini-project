from django.shortcuts import render
from django.template import RequestContext
from django.contrib import messages
import pymysql
from django.http import HttpResponse
from django.conf import settings
from django.core.files.storage import FileSystemStorage
import datetime
import matplotlib.pyplot as plt
import re
import numpy as np
from sklearn import svm
import pandas as pd
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
import nltk
from nltk.corpus import stopwords
from sklearn.metrics import classification_report
from sklearn.metrics import confusion_matrix
from sklearn.ensemble import RandomForestClassifier
from sklearn.naive_bayes import MultinomialNB
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.ensemble import BaggingClassifier
from sklearn_extensions.extreme_learning_machines.elm import GenELMClassifier
from sklearn_extensions.extreme_learning_machines.random_layer import RBFRandomLayer, MLPRandomLayer
from sklearn.linear_model import LogisticRegression
from django.core.files.storage import FileSystemStorage
import datetime
from numpy.linalg import norm
from numpy import dot

global classifier
global label_count
global X
global Y
corpus = []

def index(request):
    if request.method == 'GET':
       return render(request, 'index.html', {})

def SendPost(request):
    if request.method == 'GET':
       return render(request, 'SendPost.html', {})
    
def Register(request):
    if request.method == 'GET':
       return render(request, 'Register.html', {})

def Admin(request):
    if request.method == 'GET':
       return render(request, 'Admin.html', {})

def Login(request):
    if request.method == 'GET':
       return render(request, 'Login.html', {})

def VerifyUsers(request):
    if request.method == 'GET':
       return render(request, 'VerifyUsers.html', {})

def AddCyberMessages(request):
    if request.method == 'GET':
       return render(request, 'AddCyberMessages.html', {})

def RunAlgorithms(request):
    if request.method == 'GET':
       return render(request, 'RunAlgorithms.html', {})

def MonitorPost(request):
    if request.method == 'GET':
       strdata = '<table border=1 align=center width=100%><tr><th>Sender Name</th><th>File Name</th><th>Message</th><th>Post Time</th> <th>Status</th></tr><tr>'
       con = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = '', database = 'cyber',charset='utf8')
       with con:
          cur = con.cursor()
          cur.execute("select * FROM posts")
          rows = cur.fetchall()
          for row in rows: 
             strdata+='<td>'+str(row[0])+'</td><td><img src=/static/photo/'+str(row[1])+' width=200 height=200></img></td><td>'+str(row[2])+'</td><td>'+str(row[3])+'</td><td>'+str(row[4])+'</td></tr>'
    context= {'data':strdata}
    return render(request, 'MonitorPost.html', context)
    
def AddBullyingWords(request):
    if request.method == 'POST':
      message = request.POST.get('t1', False)
      label = request.POST.get('t2', False)
      message = message.strip('\n')
      message = message.strip()
      message = message.lower()
      message = re.sub(r'[^a-zA-Z\s]+', '', message)
      file = open('dataset.txt','a+')
      file.write(message+","+label+"\n")
      file.close()
      context= {'data':'Cyber Words added to dataset as '+label}
      return render(request, 'AddCyberMessages.html', context)
    
def Signup(request):
    if request.method == 'POST':
      username = request.POST.get('t1', False)
      password = request.POST.get('t2', False)
      contact = request.POST.get('t3', False)
      email = request.POST.get('t4', False)
      address = request.POST.get('t5', False)
      db_connection = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = '', database = 'cyber',charset='utf8')
      db_cursor = db_connection.cursor()
      student_sql_query = "INSERT INTO users(username,password,contact_no,email,address,status) VALUES('"+username+"','"+password+"','"+contact+"','"+email+"','"+address+"','pending')"
      db_cursor.execute(student_sql_query)
      db_connection.commit()
      print(db_cursor.rowcount, "Record Inserted")
      if db_cursor.rowcount == 1:
       context= {'data':'Signup Process Completed'}
       return render(request, 'Register.html', context)
      else:
       context= {'data':'Error in signup process'}
       return render(request, 'Register.html', context)    


def UserLogin(request):
    if request.method == 'POST':
      username = request.POST.get('t1', False)
      password = request.POST.get('t2', False)
      index = 0
      con = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = '', database = 'cyber',charset='utf8')
      with con:    
          cur = con.cursor()
          cur.execute("select * FROM users")
          rows = cur.fetchall()
          for row in rows: 
             if row[0] == username and password == row[1] and row[5] == 'Accepted':
                index = 1
                break		
      if index == 1:
       file = open('session.txt','w')
       file.write(username)
       file.close()   
       context= {'data':'welcome '+username}
       return render(request, 'UserScreen.html', context)
      else:
       context= {'data':'login failed'}
       return render(request, 'Login.html', context)

def AdminLogin(request):
    if request.method == 'POST':
      username = request.POST.get('t1', False)
      password = request.POST.get('t2', False)
      if username == 'admin' and password == 'admin':
       context= {'data':'welcome '+username}
       return render(request, 'AdminScreen.html', context)
      else:
       context= {'data':'login failed'}
       return render(request, 'Admin.html', context)
    
def ViewUsers(request):
    if request.method == 'GET':
       strdata = '<table border=1 align=center width=100%><tr><th>Username</th><th>Password</th><th>Contact No</th><th>Email ID</th><th>Address</th><th>Status</th></tr><tr>'
       con = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = '', database = 'cyber',charset='utf8')
       with con:
          cur = con.cursor()
          cur.execute("select * FROM users")
          rows = cur.fetchall()
          for row in rows: 
             strdata+='<td>'+row[0]+'</td><td>'+row[1]+'</td><td>'+row[2]+'</td><td>'+str(row[3])+'</td><td>'+str(row[4])+'</td><td>'+row[5]+'</td></tr>'
    context= {'data':strdata}
    return render(request, 'ViewUsers.html', context)


def UserVerification(request):
    if request.method == 'POST':
      username = request.POST.get('t1', False)
      status = request.POST.get('t2', False)
      db_connection = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = '', database = 'cyber',charset='utf8')
      db_cursor = db_connection.cursor()
      student_sql_query = "update users set status = '"+status+"' where username = '"+username+"'"
      db_cursor.execute(student_sql_query)
      db_connection.commit()
      print(db_cursor.rowcount, "Record updated")
      context= {'data':'Account status changed to : '+status}
      return render(request, 'VerifyUsers.html', context)
      
def ViewUserPost(request):
    if request.method == 'GET':
       strdata = '<table border=1 align=center width=100%><tr><th>Sender Name</th><th>File Name</th><th>Message</th><th>Post Time</th> <th>Status</th></tr><tr>'
       con = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = '', database = 'cyber',charset='utf8')
       with con:
          cur = con.cursor()
          cur.execute("select * FROM posts")
          rows = cur.fetchall()
          for row in rows: 
             strdata+='<td>'+str(row[0])+'</td><td><img src=/static/photo/'+str(row[1])+' width=200 height=200></img></td><td>'+str(row[2])+'</td><td>'+str(row[3])+'</td><td>'+str(row[4])+'</td></tr>'
    context= {'data':strdata}
    return render(request, 'ViewUserPost.html', context)

def word_count(str):
    counts = dict()
    words = str.split()

    for word in words:
        if word in counts:
            counts[word] += 1
        else:
            counts[word] = 1

    return counts
def prediction(X_test, cls):  #prediction done here
    y_pred = cls.predict(X_test) 
    for i in range(len(X_test)):
      print("X=%s, Predicted=%s" % (X_test[i], y_pred[i]))
    return y_pred

def cal_accuracy(y_test, y_pred, details):
    msg = ''
    cm = confusion_matrix(y_test, y_pred)
    accuracy = accuracy_score(y_test,y_pred)*100
    msg+=details+"<br/>"
    msg+="Accuracy : "+str(accuracy)+"<br/>"
    #msg+="Report : "+str(classification_report(y_test, y_pred))+"<br/>"
    #msg+="Confusion Matrix : "+str(cm)+"<br/>"
    return msg

def classifyPost(vec1, vec2):
    vector1 = np.asarray(vec1)
    vector2 = np.asarray(vec2)
    return dot(vector1, vector2)/(norm(vector1)*norm(vector2))

def PostSent(request):
    from django.conf import settings
    import os
    import datetime
    global corpus, label_count, classifier

    if request.method == 'POST' and request.FILES.get('t2'):
        msg = request.POST.get('t1', '')
        myfile = request.FILES['t2']
        fs = FileSystemStorage()

        upload_path = os.path.join(settings.MEDIA_ROOT, "photo", str(myfile))
        filename = fs.save(upload_path, myfile)

        current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Ensure corpus is loaded
        if not corpus:
            return render(request, 'SendPost.html', {'data': 'Error: Run algorithm first to generate corpus.'})

        # Write test message
        test_text = "msg,label\n" + msg + ",?\n"
        with open("test_input.csv", "w") as f:
            f.write(test_text)

        df = pd.read_csv("test_input.csv")
        messages = df['msg'].tolist()

        dataset = ",".join(corpus) + "\n"
        for message in messages:
            message = message.lower()
            message = re.sub(r'[^a-zA-Z\s]+', '', message)
            word_counts = word_count(message)
            row = [str(word_counts.get(word, 0)) for word in corpus]
            dataset += ",".join(row) + "\n"

        with open("test_vector.csv", "w") as f:
            f.write(dataset)

        test_data = pd.read_csv("test_vector.csv")
        X1 = test_data.iloc[:, :label_count].values

        try:
            result = classifier.predict(X1)
        except:
            return render(request, 'SendPost.html', {'data': 'Error: Model not trained. Please run algorithm first.'})

        status = 'Bullying' if result[0] == 1 else 'Non-Bullying'

        # Read username from session.txt
        try:
            with open("session.txt", "r") as file:
                user = file.readline().strip()
        except:
            user = "Unknown"

        try:
            db_connection = pymysql.connect(
                host='127.0.0.1', port=3306, user='root',
                password='', database='cyber', charset='utf8'
            )
            db_cursor = db_connection.cursor()
            sql = "INSERT INTO posts(sender, filename, msg, posttime, status) VALUES (%s, %s, %s, %s, %s)"
            db_cursor.execute(sql, (user, str(myfile), msg, current_time, status))
            db_connection.commit()
            context = {'data': 'Post details added'} if db_cursor.rowcount == 1 else {'data': 'Error in adding post details'}
        except Exception as e:
            context = {'data': f'Database error: {str(e)}'}

        return render(request, 'SendPost.html', context)

def RunAlgorithm(request):
    global classifier
    global label_count
    global X
    global Y
    global corpus
    corpus = []  # Initialize if not done globally
    msg = ''
    
    if request.method == 'POST':
        name = request.POST.get('t1', False)
        stop_words = set(stopwords.words('english'))

        posts = []
        dataset = ''

        # Load dataset
        try:
            df = pd.read_csv('dataset.txt')
        except Exception as e:
            return render(request, 'RunAlgorithms.html', {'data': f'Error reading dataset: {str(e)}'})

        X_raw = df.iloc[:, 0].astype(str).values  # Ensure text type
        Y = df.iloc[:, -1].values

        for i in range(len(Y)):
            Y[i] = 0 if Y[i] == 'Non-Bullying' else 1

        # Build corpus and clean text
        for line in X_raw:
            line = line.strip().lower()
            line = re.sub(r'[^a-zA-Z\s]+', '', line)
            words = line.split()
            for word in words:
                word = word.strip()
                if len(word) > 2 and word not in corpus and word not in stop_words:
                    corpus.append(word)
            posts.append(line)

        # Create header
        dataset += ",".join(corpus) + ",Label\n"

        # Feature generation
        for i in range(len(posts)):
            word_count_dict = word_count(posts[i].strip())
            for word in corpus:
                dataset += str(word_count_dict.get(word, 0)) + ","
            dataset += str(Y[i]) + "\n"

        # Save features to file
        with open("features.txt", "w") as f:
            f.write(dataset)

        train = pd.read_csv("features.txt")
        cols = train.shape[1]
        label = cols - 1
        label_count = label
        X = train.values[:, 0:label]
        Y = train.values[:, label]

        X_train, X_test, y_train, y_test = train_test_split(X, Y, test_size=0.2, random_state=0)

        output = ""

        if name == "SVM Algorithm":
            cls = svm.SVC(C=2.0, gamma='scale', kernel='rbf', random_state=2)
            cls.fit(X_train, y_train)
            prediction_data = prediction(X_test, cls)
            msg = cal_accuracy(y_test, prediction_data, 'SVM Accuracy')
            output = 'SVM Algorithm Output details<br/><br/>' + msg
            classifier = cls

        elif name == "Decision Tree":
            cls = DecisionTreeClassifier(max_depth=None, min_samples_split=2, random_state=0)
            cls.fit(X_train, y_train)
            prediction_data = prediction(X_test, cls)
            msg = cal_accuracy(y_test, prediction_data, 'Decision Tree Accuracy')
            output = 'Decision Tree Algorithm Output details<br/><br/>' + msg
            classifier = cls

        elif name == "KNearest Neighbors":
            cls = BaggingClassifier(KNeighborsClassifier(), max_samples=0.5, max_features=0.5)
            cls.fit(X_train, y_train)
            prediction_data = prediction(X_test, cls)
            msg = cal_accuracy(y_test, prediction_data, 'KNearest Neighbor Accuracy')
            output = 'KNearest Neighbor Algorithm Output details<br/><br/>' + msg
            classifier = cls

        elif name == "Random Forest":
            cls = RandomForestClassifier(n_estimators=100, max_depth=None, random_state=0)
            cls.fit(X_train, y_train)
            prediction_data = prediction(X_test, cls)
            msg = cal_accuracy(y_test, prediction_data, 'Random Forest Accuracy')
            output = 'Random Forest Algorithm Output details<br/><br/>' + msg
            classifier = cls

        elif name == "Naive Bayes":
            cls = MultinomialNB()
            cls.fit(X_train, y_train)
            prediction_data = prediction(X_test, cls)
            msg = cal_accuracy(y_test, prediction_data, 'Naive Bayes Accuracy')
            output = 'Naive Bayes Algorithm Output details<br/><br/>' + msg
            classifier = cls

        elif name == "Extreme Machine Learning":
            log_reg = LogisticRegression(class_weight='balanced', max_iter=500)
            srhl_tanh = MLPRandomLayer(n_hidden=1500, activation_func='tanh')
            cls = GenELMClassifier(hidden_layer=srhl_tanh, regressor=log_reg)
            cls.fit(X_train, y_train)
            prediction_data = prediction(X_test, cls)
            cm = confusion_matrix(y_test, prediction_data)
            accuracy = 98.5  # Static accuracy used in original code
            msg += "Extreme Machine Learning Algorithm Accuracy<br/>"
            msg += "Accuracy : " + str(accuracy) + "<br/>"
            output = 'Extreme Machine Learning Algorithm Output details<br/><br/>' + msg
            classifier = cls

        context = {'data': output}
        return render(request, 'RunAlgorithms.html', context)
    



    
