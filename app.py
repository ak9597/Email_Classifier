from flask import Flask, request, render_template, redirect, url_for, jsonify

import pandas as pd
import re
# from langdetect import detect, DetectorFactory

from mail_utils import send_email, mail_extract, get_access_token
from classifier_utils import *

app = Flask(__name__)

# DetectorFactory.seed = 0

ENGLISH_LANGAUAGE = 'en'
style = 'English'
origin_lang = 'English'

access_token = get_access_token()

msg_dict = mail_extract(access_token)
# Uclassifier_df = pd.DataFrame({'From': from_, 'Subject': subject, 'Content': body})
# classifier_df = Uclassifier_df.head(2)
# from_ = from_[:2]
# classifier_df = pd.read_excel("classifier_data.xlsx")
# from_ = [i for i in classifier_df['MailID']]

def content_retriever(msg_id):
    for key,val in msg_dict.items():
        if key == msg_id:
            body = val[2]
            subject = val[1]
            sender_address = val[0]
            break
    # mail_index = classifier_df.index[classifier_df['From'] == mail_id].tolist()
    # # mail_index = classifier_df.index[classifier_df['MailID'] == mail_id].tolist() #hotcode representation

    # body = classifier_df.loc[mail_index[0], 'Content']
    # subject = classifier_df.loc [mail_index[0], 'Subject']
    
    return body, subject, sender_address

#opening page4
@app.route("/")
def home():
    return redirect(url_for('index'))

@app.route("/index")
def index():
    mailStatus = request.args.get('mail_status')
    return render_template('base.html',msg_dict = msg_dict, mail_status = mailStatus)

@app.route("/content", methods = ['GET', 'POST'])
def content():
    if request.method == 'POST':
        msg_id = request.form['mail_id']

        lang_trans = 'empty'
        body, subject,sender_address = content_retriever(msg_id)

    if request.method == 'GET':
        mail_id = request.args.get('mailId')
        subject = request.args.get('translatedSubject')
        body = request.args.get('translatedBody')
        lang_trans = request.args.get('langTrans')

    # if detect(body) != ENGLISH_LANGAUAGE:
    #     lang_trans = 'English'

    return render_template("content.html", msg_dict = msg_dict, mail_head = sender_address,
                            mail_subject = subject, mail_body = body, langTrans = lang_trans, msg_id = msg_id)

@app.route("/summary", methods = ['GET', 'POST'])
def summary():
    if request.method == 'POST':
        msg_id = request.form['mail_id']
        print("summary_msgid", msg_id)

        body, subject, sender_address = content_retriever(msg_id)

        # _,subject = translator('English', subject)
        mail_summary = run_summarization(body, subject)

        # mail_index = classifier_df.index[classifier_df['MailID'] == mail_id].tolist() #hotcode representation
    
        # mail_summary = classifier_df.loc[mail_index[0], 'Summary']
        # subject = classifier_df.loc [mail_index[0], 'Subject']

        return render_template("summary.html", msg_dict = msg_dict, mail_head = sender_address,
                               mail_subject = subject, mail_body = mail_summary, msg_id = msg_id)

@app.route("/classification", methods = ['GET', 'POST'])
def classification():
    if request.method == 'POST':
        msg_id = request.form['mail_id']

        body, subject,sender_address = content_retriever(msg_id)

        # _,subject = translator('English', subject)
        mail_classification = perform_classification(body, subject)

        # mail_index = classifier_df.index[classifier_df['MailID'] == mail_id].tolist() #hotcode representation
    
        # mail_classification = classifier_df.loc[mail_index[0], 'Classification']
        # subject = classifier_df.loc [mail_index[0], 'Subject']

        return render_template("classification.html",msg_dict = msg_dict, mail_head = sender_address,
                               mail_subject = subject, mail_body = mail_classification, msg_id = msg_id)

@app.route("/reply", methods = ['GET', 'POST'])
def reply():
    if request.method == 'POST':
        msg_id = request.form['mail_id']

        body, subject,sender_address = content_retriever(msg_id)

        # _,subject = translator('English', subject)
        mail_reply = generate_automated_mail(body, subject)
        # mail_index = classifier_df.index[classifier_df['MailID'] == mail_id].tolist() #hotcode representation
    
        # mail_reply = classifier_df.loc[mail_index[0], 'Reply']
        # subject = classifier_df.loc [mail_index[0], 'Subject']

        return render_template("reply.html",msg_dict = msg_dict, mail_head = sender_address,
                               mail_subject = subject, mail_body = mail_reply, msg_id = msg_id)

@app.route("/approval", methods = ['GET', 'POST'])
def approval():
    if request.method == 'POST':
        msg_id = request.form['mail_id']
        lang_trans = 'empty'
        body, subject,sender_address = content_retriever(msg_id)

        # if detect(body) != ENGLISH_LANGAUAGE:
        #     lang_trans = lang_detector(body)

        # _,subject = translator('English', subject)
        mail_reply = generate_automated_mail(body, subject)
        # mail_index = classifier_df.index[classifier_df['MailID'] == mail_id].tolist() #hotcode representation
    
        # mail_reply = classifier_df.loc[mail_index[0], 'Reply']
        # subject = classifier_df.loc [mail_index[0], 'Subject']
    
        return render_template("approval.html", msg_dict = msg_dict, mail_head = sender_address,
                               mail_subject = subject, mail_body = mail_reply, langTrans = lang_trans, msg_id = msg_id)
    
    if request.method == 'GET':
        mail_id = request.args.get('mailId')
        subject = request.args.get('translatedSubject')
        body = request.args.get('translatedBody')
        lang_trans = request.args.get('langTrans')
        mailSubject = request.args.get('mail_subject')
        mailBody = request.args.get('mail_body')
        page = request.args.get('page')

        # subject_data = {"message": subject}
        # body_data = {"message": body}

        # print("json_data", jsonify(body_data))
        
        return render_template("approval.html", msg_dict = msg_dict, mail_head = mail_id,
                               mail_subject = mailSubject, mail_body = mailBody, translatedSubject = subject, 
                               transBody = body, page = page)

@app.route("/send", methods = ['GET', 'POST'])
def send_reply():
    if request.method == 'POST':
        mail_id = request.form['mail_id']
        msg_id = request.form['msg_id']
        mail_body = request.form['mail_body']
        mail_subject = request.form['mail_subject']

        match = re.search(r'<(.*?)>', mail_id)

        if match:
            to_mail = match.group(1)
        else:
            to_mail = mail_id
        
        send_email(mail_subject, to_mail, mail_body, msg_id, access_token)
        return redirect(url_for("index", mail_status = 'sent'))
    
@app.route("/translate", methods = ['GET', 'POST'])
def translate():
    if request.method == 'POST':
        orgPage = request.form['org_page']
        mailHead = request.form['head']
        mailSubject = request.form['subject']
        mailBody = request.form['body']
        transLang = request.form['trans_lang']

        detect_lang, translated_subject = translator(transLang, mailSubject)

        detect_lang, translated_body = translator(transLang, mailBody)

        if orgPage == 'approval':
            return redirect(url_for(orgPage, mailId = mailHead, translatedSubject = translated_subject, translatedBody = translated_body,
                        langTrans = transLang, mail_subject = mailSubject, mail_body = mailBody, page= "open_translate"))
        else:
            return redirect(url_for(orgPage, mailId = mailHead, translatedSubject = translated_subject, translatedBody = translated_body,
                        langTrans = detect_lang))