import pandas as pd
import numpy as np
import re
import os

import openai

import torch
from transformers import AutoTokenizer, AutoModel
from transformers import DistilBertTokenizer
from transformers import TFDistilBertForSequenceClassification
import tensorflow as tf

from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier

import warnings

# Ignore all warnings
warnings.filterwarnings("ignore")


openai.api_key = os.getenv("OPENAI_API")

def run_summarization(content, subject): 
    message = {"role": "user", 
               "content": f'''This is customer support ticket decription with subject. 
               If ticket description in non-English language translate to English and summarize only ticket description in 50 words max.
               Display only content of the description and show only in English language
               Description: {content}, Subject: {subject}'''} 
    
    response = openai.chat.completions.create(model='gpt-4o', messages=[message], temperature=0.2) 
    
    return str(response.choices[0].message.content) 

def perform_classification(content = None, subject = None, summary = None):
    if summary is None:
        summary = run_summarization(content, subject)

    save_directory = "Multitext_Classification_model"
    loaded_tokenizer = DistilBertTokenizer.from_pretrained(save_directory)
    loaded_model = TFDistilBertForSequenceClassification.from_pretrained(save_directory)

    predict_input = loaded_tokenizer.encode(summary,
    truncation=True,
    padding=True,
    return_tensors="tf")
    
    output = loaded_model(predict_input)[0]
    prediction_value = tf.argmax(output, axis=1).numpy()[0]

    lable_mapping = {4: "Technical issue",
                     0: "Billing inquiry", 
                     1: "Cancellation request",
                     2: "Product inquiry", 
                     3: "Refund request"}

    return lable_mapping[prediction_value]

def generate_automated_mail(content, subject): 
    summary = run_summarization(content, subject)
    mail_type = perform_classification(summary)
    
    message = {"role": "user", 
               "content": f'''Write a short reply email to customer for the issue and display without subject: Summary: {summary}. 
               Email type: {mail_type}'''} 
    
    response = openai.chat.completions.create(model='gpt-4o', messages=[message], temperature=0.2) 
    
    return str(response.choices[0].message.content)

def translator(style, content):
    prompt_string = f"""Translate the text
            that is delimited by backticks
            into a style that is {style}.
            text: ```{content}```
            and give 
            detected language =
            translated text = 
            only in text format and don't create new line in the starting 
            """
    message = {
        "role": "user",
        "content": prompt_string
    }
    response = openai.chat.completions.create(model='gpt-4o', messages=[message], temperature=0.2) 
        
    res = response.choices[0].message.content
    
    detect_lang_pattern = r'detected language = ([^\n]+)'
    translated_text_pattern = r'translated text = (.+)'

    detect_lang_match = re.search(detect_lang_pattern, res)
    translated_text_match = re.search(translated_text_pattern, res, re.DOTALL)

    detect_lang = detect_lang_match.group(1) if detect_lang_match else ""
    translated_text = translated_text_match.group(1) if translated_text_match else res
    # print(f'{detect_lang=}')
    # print(f'{translated_text=}')

    return detect_lang, translated_text

def lang_detector(content):
    prompt_string = f"""Detect the language of the text
            that is delimited by backticks and display only name of the detected language
            text: ```{content}```
            """
    message = {
        "role": "user",
        "content": prompt_string
    }

    response = openai.chat.completions.create(model='gpt-4o', messages=[message], temperature=0.2) 
        
    res = response.choices[0].message.content

    return res